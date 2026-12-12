// p98 문항 서버 — 옥상 배달 한 판. 물리는 서버에만 있다: 브라우저가 실시간으로 보낸 조작을 sim.mjs로 돌려 위치를 돌려주고, 완주 시각(틱)을 정한다.
// 깃발에 닿으면 완료코드(세션ID·틱의 HMAC — 채점은 scripts/check.py가 다시 계산)를 준다. 순위는 완주 틱이 작은 팀 순.
// 의존성 없음(node 표준 라이브러리만). 상태는 메모리에만 있다 — 행사 중 재배포 금지.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { createSim, liftX, droneY, TICK, MAX_TICKS, SUB, PW, PH, EW, EH, DW, DH, LH } from "./sim.mjs";
import { makeCourse } from "./course.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const STATIC = path.join(HERE, "..", "static");
const PREFIX = "JVT-P98";
const SECRET = process.env.P98_SECRET || "p98-practice-5b2e91c7d04a8f36"; // scripts/gen.py answer.json과 같은 값
const COUNTDOWN_MS = 3000;
const AHEAD_SLACK = 45; // 틱 — 네트워크 흔들림 여유. 이보다 앞선 기록 = 실제 시간보다 빨리 돈 것
const SESSION_TTL_MS = 15 * 60 * 1000;
const MAX_SESSIONS = 2000;

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const PORT = Number(opt("--port", process.env.PORT || 8098));
const HOST = opt("--host", "0.0.0.0");

const COURSE = makeCourse();
// 브라우저에는 지형과 크기만 준다. 물리(sim.mjs)·로봇·드론·곤돌라의 움직임 규칙은 서버에만 있다 — 화면은 서버가 돌린 위치를 받아 그린다.
const PUBLIC_WORLD = {
  name: COURSE.name, rows: COURSE.rows, flag: COURSE.flag,
  size: { player: [PW / SUB, PH / SUB], robot: [EW / SUB, EH / SUB], drone: [DW / SUB, DH / SUB], gondola: [COURSE.lifts[0].w * 16, LH / SUB] },
};
const q = (v) => v / SUB; // 서브 → px(1/16 단위까지 그대로)

// 한 틱의 모습 — 위치만(속도·상태값은 주지 않는다)
function frameOf(sim) {
  const s = sim.s, C = sim.C;
  return {
    t: s.t,
    p: [q(s.x), q(s.y)],
    r: s.en.map((e) => (e.on ? [q(e.x), q(e.y)] : null)),
    d: C.drones.map((d) => [q(d.x), q(droneY(d, s.t))]),
    g: C.lifts.map((l) => [q(liftX(l, s.t)), q(l.y)]),
  };
}
const sessions = new Map();

function b32(buf) {
  const A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
  let bits = 0, val = 0, out = "";
  for (const byte of buf) {
    val = ((val << 8) | byte) & 0xffff; bits += 8;
    while (bits >= 5) { out += A[(val >>> (bits - 5)) & 31]; bits -= 5; }
  }
  if (bits > 0) out += A[(val << (5 - bits)) & 31];
  return out;
}

export function codeFor(sid, ticks) {
  const t = String(ticks).padStart(5, "0");
  const h = b32(crypto.createHmac("sha256", SECRET).update(`${sid}.${t}`).digest()).slice(0, 8);
  return `${PREFIX}-${t}-${h.slice(0, 4)}-${h.slice(4)}`;
}

function log(ev, o) {
  console.log(JSON.stringify({ t: new Date().toISOString(), ev, ...o }));
}

function gc() {
  const now = Date.now();
  for (const [k, s] of sessions) if (now - s.created > SESSION_TTL_MS) sessions.delete(k);
}
setInterval(gc, 60 * 1000).unref();

function start(req) {
  if (sessions.size >= MAX_SESSIONS) gc();
  const sid = crypto.randomBytes(12).toString("base64url");
  const now = Date.now();
  const s = {
    sid, created: now, raceStart: now + COUNTDOWN_MS, sim: createSim(COURSE), n: 0, state: "running", why: null,
    ip: req.headers["fly-client-ip"] || req.socket.remoteAddress, ua: String(req.headers["user-agent"] || "").slice(0, 160),
  };
  sessions.set(sid, s);
  log("start", { sid, ip: s.ip, ua: s.ua });
  return { sid, startIn: COUNTDOWN_MS, tick: TICK, maxTicks: MAX_TICKS, world: PUBLIC_WORLD, frame: frameOf(s.sim) };
}

const WHY = { 1: "순찰 로봇에 부딪힘", 2: "드론에 부딪힘", 3: "골목으로 떨어짐" };

function finish(s, state, why) {
  s.state = state; s.why = why || null;
  const st = s.sim.s;
  if (state === "finished") { s.ticks = st.fin; s.code = codeFor(s.sid, st.fin); }
  log("finish", { sid: s.sid, state, ticks: s.ticks ?? null, why: s.why, ip: s.ip, ua: s.ua });
}

function input(body) {
  const s = sessions.get(String(body.sid || ""));
  if (!s) return { error: "세션이 없습니다. 새 판을 시작하세요." };
  if (s.state !== "running") return view(s);
  const from = Number(body.from), bits = String(body.bits || "");
  if (!/^[0-9a-f]{0,900}$/.test(bits)) return { error: "형식 오류 — bits는 틱마다 16진수 한 글자" };
  if (from !== s.n) return { error: "순서 어긋남", expect: s.n };
  const elapsed = ((Date.now() - s.raceStart) / 1000) * TICK;
  if (from + bits.length > elapsed + AHEAD_SLACK) {
    finish(s, "void", "실제 시간보다 빨리 진행된 기록");
    return view(s);
  }
  const frames = [];
  for (const ch of bits) {
    s.sim.step(parseInt(ch, 16));
    s.n += 1;
    frames.push(frameOf(s.sim));
    if (s.sim.done()) break;
  }
  const st = s.sim.s;
  if (st.fin >= 0) finish(s, "finished");
  else if (st.dead) finish(s, "dead", WHY[st.dead]);
  else if (s.sim.done() || elapsed > MAX_TICKS + TICK * 30) finish(s, "timeout", "제한 시간(3분) 초과");
  return { ...view(s), frames };
}

function view(s) {
  const o = { sid: s.sid, state: s.state, n: s.n };
  if (s.state !== "running") {
    o.why = s.why;
    if (s.code) { o.ticks = s.ticks; o.seconds = Math.round((s.ticks / TICK) * 1000) / 1000; o.code = s.code; }
  }
  return o;
}

const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8", ".css": "text/css", ".png": "image/png" };

function serveFile(res, p) {
  if (!fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end("not found"); }
  res.writeHead(200, { "content-type": TYPES[path.extname(p)] || "application/octet-stream", "cache-control": "no-cache" });
  fs.createReadStream(p).pipe(res);
}

function readJson(req) {
  return new Promise((ok, bad) => {
    let d = "";
    req.on("data", (c) => { d += c; if (d.length > 20000) { bad(new Error("too big")); req.destroy(); } });
    req.on("end", () => { try { ok(d ? JSON.parse(d) : {}); } catch (e) { bad(e); } });
  });
}

const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://x");
  const json = (o, code = 200) => { res.writeHead(code, { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" }); res.end(JSON.stringify(o)); };
  try {
    if (req.method === "POST" && url.pathname === "/api/start") return json(start(req));
    if (req.method === "POST" && url.pathname === "/api/input") return json(input(await readJson(req)));
    if (req.method === "GET" && url.pathname === "/health") return json({ ok: true, sessions: sessions.size });
    if (req.method === "GET" && url.pathname === "/") return serveFile(res, path.join(STATIC, "index.html"));
    if (req.method === "GET" && url.pathname === "/static/game.js") return serveFile(res, path.join(STATIC, "game.js"));
    res.writeHead(404); res.end("not found");
  } catch (e) {
    json({ error: String(e.message || e) }, 400);
  }
});

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  server.listen(PORT, HOST, () => log("listen", { port: PORT }));
}
