// p97 문항 서버 — 레이스 판을 나눠 주고, 브라우저가 실시간으로 보낸 조작 기록을 같은 물리로 다시 돌려 순위를 정한다.
// 1등이면 완료코드(세션ID의 HMAC — 채점은 src/jarvisthon/judge/hmac_code.py가 다시 계산)를 준다.
// 의존성 없음(node 표준 라이브러리만). 상태는 메모리에만 있다 — 행사 중 재배포 금지.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { createSim, TICK, MAX_TICKS } from "./sim.mjs";
import { makeWorld } from "./worldgen.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const STATIC = path.join(HERE, "..", "static");
const PREFIX = "JVT-P97";
const SECRET = process.env.P97_SECRET || "p97-practice-3c81e5d0a94b27f6"; // scripts/gen.py answer.json과 같은 값
const COUNTDOWN_MS = 3000;
const AHEAD_SLACK = 45; // 틱 — 네트워크 흔들림 여유. 이보다 앞선 기록 = 실제 시간보다 빨리 돈 것
const BEHIND_SLACK = 120; // 틱(2초) — 이보다 뒤처진 기록 = 게임을 멈추거나 느리게 돌린 것(슬로 모션 차단)
const SESSION_TTL_MS = 30 * 60 * 1000;

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const PORT = Number(opt("--port", process.env.PORT || 8097));
const HOST = opt("--host", "0.0.0.0");

const RECORDS = process.env.P97_RECORDS || "";
const sessions = new Map();

function b32(buf) {
  const A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
  let bits = 0, val = 0, out = "";
  for (const byte of buf) {
    val = (val << 8) | byte; bits += 8;
    while (bits >= 5) { out += A[(val >>> (bits - 5)) & 31]; bits -= 5; }
  }
  if (bits > 0) out += A[(val << (5 - bits)) & 31];
  return out;
}

export function codeFor(sid) {
  const t = b32(crypto.createHmac("sha256", SECRET).update(sid).digest()).slice(0, 8);
  return `${PREFIX}-${t.slice(0, 4)}-${t.slice(4)}`;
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
  const seed = crypto.randomInt(0, 100000);
  const world = makeWorld(seed);
  const sid = crypto.randomBytes(12).toString("base64url");
  const now = Date.now();
  const s = {
    sid, seed, world, created: now, raceStart: now + COUNTDOWN_MS,
    sim: createSim(world), n: 0, state: "racing", rank: null, why: null,
    ip: req.socket.remoteAddress, ua: String(req.headers["user-agent"] || "").slice(0, 160),
  };
  sessions.set(sid, s);
  log("start", { sid, seed, ip: s.ip, ua: s.ua });
  return { sid, startIn: COUNTDOWN_MS, tick: TICK, world: clientWorld(world) };
}

function clientWorld(w) {
  return {
    laps: w.laps, width: w.width, runoff: w.runoff, gridGap: w.gridGap, playerLane: w.playerLane,
    narrator: w.narrator,
    track: w.track, look: w.look,
    shortcuts: w.shortcuts.map(({ saving, ...sc }) => sc), // 아낀 초는 운영진 확인용이라 안 보낸다
    bots: w.bots.map((b) => ({ lane: b.lane, skill: b.skill, accel: b.accel, profile: b.profile, color: b.color })),
  };
}

function finish(s, state, why) {
  s.state = state; s.why = why || null;
  s.rank = s.sim.finalRank();
  const out = { sid: s.sid, state, rank: s.rank, ticks: s.sim.tick, why };
  if (state === "finished" && s.rank === 1) { s.code = codeFor(s.sid); out.code = s.code; }
  log("finish", { ...out, code: undefined, win: !!s.code, ip: s.ip });
  // 운영 서버는 P97_RECORDS(/data/p97-races.jsonl)에 결과를 남긴다 — 행사장 화면 '최단기록'용(12/12 최수민). 재시작해도 남는다
  if (RECORDS) fs.appendFile(RECORDS, JSON.stringify({ t: new Date().toISOString(), sid: s.sid, state, rank: s.rank, ticks: s.sim.tick, win: !!s.code }) + "\n", () => {});
}

function input(body) {
  const s = sessions.get(String(body.sid || ""));
  if (!s) return { error: "세션이 없습니다. 새 레이스를 시작하세요." };
  if (s.state !== "racing") return view(s);
  const from = Number(body.from), bits = String(body.bits || "");
  if (!/^[0-9a-f]{0,900}$/.test(bits)) return { error: "형식 오류" };
  if (from !== s.n) return { error: "순서 어긋남", expect: s.n };
  const now = Date.now();
  const elapsed = ((now - s.raceStart) / 1000) * TICK;
  if (from + bits.length > elapsed + AHEAD_SLACK) {
    finish(s, "void", "실제 시간보다 빨리 진행된 기록");
    return view(s);
  }
  if (elapsed > 0 && from + bits.length < elapsed - BEHIND_SLACK) {
    finish(s, "void", "실제 시간보다 늦게 진행된 기록(게임이 멈추거나 느려짐)");
    return view(s);
  }
  for (const ch of bits) {
    s.sim.step(parseInt(ch, 16));
    s.n += 1;
    if (s.sim.done()) break;
  }
  if (s.sim.done()) finish(s, s.sim.player.fin >= 0 ? "finished" : "timeout");
  else if (elapsed > MAX_TICKS + TICK * 30) finish(s, "timeout");
  return view(s);
}

function view(s) {
  const o = { sid: s.sid, state: s.state, n: s.n };
  if (s.state !== "racing") { o.rank = s.rank; o.why = s.why; if (s.code) o.code = s.code; }
  return o;
}

const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".mjs": "text/javascript; charset=utf-8", ".css": "text/css", ".png": "image/png" };

function serveStatic(res, rel) {
  const p = path.normalize(path.join(STATIC, rel));
  if (!p.startsWith(STATIC) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end("not found"); }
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
    if (req.method === "GET" && url.pathname === "/") return serveStatic(res, "index.html");
    if (req.method === "GET" && url.pathname.startsWith("/static/")) return serveStatic(res, url.pathname.slice(8));
    res.writeHead(404); res.end("not found");
  } catch (e) {
    json({ error: String(e.message || e) }, 400);
  }
});

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  server.listen(PORT, HOST, () => log("listen", { port: PORT }));
}
