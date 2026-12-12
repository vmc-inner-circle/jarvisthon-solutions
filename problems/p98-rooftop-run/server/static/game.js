// p98 브라우저 화면 — 물리는 서버에만 있다. 화면은 조작(틱마다 16진수 한 글자)을 0.05초마다 서버로 보내고,
// 서버가 돌려준 위치(frames)를 받아 그린다. 기록·완료코드도 서버가 정한다.
const TICK = 60;
const $ = (id) => document.getElementById(id);
const keys = { l: 0, r: 0, j: 0, d: 0 };
const KEYMAP = {
  ArrowLeft: "l", KeyA: "l", ArrowRight: "r", KeyD: "r",
  KeyZ: "j", Space: "j", ArrowUp: "j", KeyW: "j",
  KeyX: "d", ShiftLeft: "d", ShiftRight: "d",
};
addEventListener("keydown", (e) => { const k = KEYMAP[e.code]; if (k) { keys[k] = 1; e.preventDefault(); } });
addEventListener("keyup", (e) => { const k = KEYMAP[e.code]; if (k) { keys[k] = 0; e.preventDefault(); } });
addEventListener("blur", () => { keys.l = keys.r = keys.j = keys.d = 0; });
const bitsNow = () => keys.r | (keys.l << 1) | (keys.j << 2) | (keys.d << 3);

const VW = 320, VH = 240; // 화면 논리 크기(px) — 타일 20×15
const cv = $("view");
const ctx = cv.getContext("2d");
let scale = 1;
function fit() {
  scale = Math.max(1, Math.floor(Math.min(innerWidth / VW, innerHeight / VH)));
  cv.width = VW; cv.height = VH;
  cv.style.width = `${VW * scale}px`; cv.style.height = `${VH * scale}px`;
}
addEventListener("resize", fit);
fit();

let S = null;
$("start").addEventListener("click", begin);

async function begin() {
  $("start").disabled = true;
  $("start").textContent = "코스를 받는 중…";
  const r = await fetch("/api/start", { method: "POST" }).then((x) => x.json());
  $("intro").style.display = "none";
  $("sid").textContent = `세션 ${r.sid}`;
  S = { sid: r.sid, world: r.world, frame: r.frame, t0: performance.now() + r.startIn, n: 0, buf: "", sent: 0, sending: false, over: false, face: 1, lastX: r.frame.p[0] };
  setInterval(tick, 4);
  setInterval(flush, 50);
  requestAnimationFrame(draw);
}

function tick() {
  if (!S || S.over) return;
  const now = performance.now();
  if (now < S.t0) return;
  const target = Math.min(Math.floor(((now - S.t0) / 1000) * TICK), 60 * 180);
  while (S.n < target) {
    S.buf += bitsNow().toString(16);
    S.n += 1;
  }
}

async function flush() {
  if (!S || S.sending || S.over || !S.buf.length) return;
  const chunk = S.buf.slice(0, 900);
  S.buf = S.buf.slice(chunk.length);
  S.sending = true;
  try {
    const r = await fetch("/api/input", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ sid: S.sid, from: S.sent, bits: chunk }) }).then((x) => x.json());
    if (r.error) { show({ state: "error", why: r.error }); return; }
    S.sent += chunk.length;
    if (r.frames && r.frames.length) S.frame = r.frames[r.frames.length - 1];
    if (r.state && r.state !== "running") show(r);
  } catch {
    S.buf = chunk + S.buf;
  } finally {
    S.sending = false;
  }
}

function show(r) {
  S.over = true;
  S.result = r.state;
  const el = $("result");
  el.style.display = "flex";
  let h = "";
  if (r.state === "finished" && r.code) {
    h = `<h1>배달 완료 — ${r.seconds.toFixed(3)}초</h1><p>기록 ${r.ticks}틱</p><p>완료코드</p><pre>${r.code}</pre><p>세션ID</p><pre>${r.sid}</pre>`;
  } else if (r.state === "dead") {
    h = `<h1>실패</h1><p>${r.why}</p>`;
  } else if (r.state === "timeout") {
    h = `<h1>시간 초과</h1><p>${r.why || "제한 시간 안에 도착하지 못했습니다"}</p>`;
  } else {
    h = `<h1>무효</h1><p>${r.why || "기록이 맞지 않습니다"}</p>`;
  }
  el.innerHTML = h + '<button onclick="location.reload()">다시 하기</button>';
}

// ---------- 그리기 (도트) ----------
// 모든 그림은 1px 사각형으로 찍는다 — 원·선·글자 같은 부드러운 그리기는 쓰지 않는다.
ctx.imageSmoothingEnabled = false;
function hash(n) { n = (n ^ 61) ^ (n >>> 16); n = (n + (n << 3)) | 0; n ^= n >>> 4; n = Math.imul(n, 0x27d4eb2d); return (n ^ (n >>> 15)) >>> 0; }
const px = (c, x, y, w = 1, h = 1) => { ctx.fillStyle = c; ctx.fillRect(x, y, w, h); };

// 스프라이트: 글자 한 칸 = 1px. '.'는 투명
const PAL = {
  K: "#1a1020", O: "#ff7a1a", o: "#c4520c", W: "#fff4d6", S: "#f2c9a0", s: "#d39a72", E: "#1a1020",
  B: "#3a7be0", b: "#24509e", P: "#2c3554", X: "#a8703a", x: "#e0b070", G: "#9aa3b8", g: "#5f677d",
  R: "#ff3344", r: "#8a1a2a", D: "#2b2b3a", d: "#454560", C: "#43e0ff", Y: "#ffcc33", L: "#c9ccd6",
};
const sprite = (rows) => rows.map((r) => r.padEnd(14, ".").slice(0, 14));
const BODY = [
  "......KKKKK...",
  ".....KOOOOOK..",
  "....KOWOOOOOK.",
  "....KooooOOOOK",
  "....KSSSSEKKK.",
  "....KSSsSSSK..",
  ".KKKKKsSSSK...",
  "KxxXXKBBBBBK..",
  "KXXXXKBBBBSK..",
  "KXxXXKbBBBSK..",
  "KXXXXKbBBBK...",
  ".KKKKKPPPPK...",
];
const COURIER = {
  run0: sprite([...BODY, "....KPPKKPPK..", "...KPPK..KPPK.", "...KKK....KKK."]),
  run1: sprite([...BODY, ".....KPPPK....", ".....KPPK.....", ".....KKKK....."]),
  air: sprite([...BODY, "....KPPKPPK...", "...KPPK.KPPK..", "....KK...KK..."]),
};
const ROBOT = (eye) => sprite([
  "......KK......",
  `......K${eye}......`,
  "..KKKKKKKKKK..",
  ".KLGGGGGGGGGK.",
  ".KGKKKKKKKKgK.",
  `.KGK${eye.repeat(6)}KgK.`,
  ".KGKKKKKKKKgK.",
  ".KGGGGGGGGGgK.",
  ".KggggggggggK.",
  "..KKKKKKKKKK..",
  "..KDDK..KDDK..",
  ".KDddDKKDddDK.",
  ".KDDDDKKDDDDK.",
  "..KKKK..KKKK..",
]);
const DRONE = (spin) => sprite([
  spin ? "LLLL......LLLL" : ".LL........LL.",
  "..K........K..",
  "..KKKKKKKKKK..",
  "...KDDDDDDK...",
  "..KDDCCDddDK..",
  "..KDDCCDddDK..",
  "...KdddddDK...",
  "....KKKKKK....",
  ".....KRRK.....",
  "......KK......",
]);
function blit(sp, x, y, flip = false) {
  for (let r = 0; r < sp.length; r++) {
    const row = sp[r];
    for (let c = 0; c < row.length; c++) {
      const ch = row[flip ? row.length - 1 - c : c];
      if (ch !== ".") px(PAL[ch], x + c, y + r);
    }
  }
}

// 하늘 — 색 띠 + 띠 사이 바둑판 디더링, 줄무늬 노을 해, 별. 한 번 그려 두고 쓴다
const SKY_BANDS = ["#160f38", "#22195a", "#352169", "#552a78", "#7d3480", "#a8437f", "#cf5a76", "#ec7a64", "#ff9e5e"];
const skyCanvas = document.createElement("canvas");
skyCanvas.width = VW; skyCanvas.height = VH;
{
  const g = skyCanvas.getContext("2d");
  const bandH = 24;
  for (let y = 0; y < VH; y++) {
    const b = Math.min(SKY_BANDS.length - 1, Math.floor(y / bandH));
    const inB = y % bandH;
    for (let x = 0; x < VW; x++) {
      let c = SKY_BANDS[b];
      // 띠 아래쪽 4줄은 다음 색과 바둑판으로 섞는다
      if (b + 1 < SKY_BANDS.length && inB >= bandH - 4) {
        const k = inB - (bandH - 4); // 0..3
        const on = k < 2 ? (x + y) % 2 === 0 && (k === 1 || x % 4 === 0) : (x + y) % 2 === 0 || k === 3;
        if (on) c = SKY_BANDS[b + 1];
      }
      g.fillStyle = c; g.fillRect(x, y, 1, 1);
    }
  }
  // 해 — 줄무늬가 아래로 갈수록 굵어진다
  const cx = 236, cy = 150, R = 30;
  for (let y = -R; y <= R; y++) {
    const half = Math.floor(Math.sqrt(R * R - y * y));
    const yy = cy + y;
    if (y > 4) { const gapEvery = Math.max(3, 9 - Math.floor((y - 4) / 4)); if ((y % gapEvery) === 0 || (y % gapEvery) === 1 && y > 16) continue; }
    g.fillStyle = y < -12 ? "#fff1a8" : y < 4 ? "#ffd56b" : "#ffb04a";
    g.fillRect(cx - half, yy, half * 2 + 1, 1);
  }
  // 별
  for (let i = 0; i < 40; i++) {
    const x = hash(i * 17 + 3) % VW, y = hash(i * 31 + 7) % 70;
    g.fillStyle = i % 5 === 0 ? "#ffffff" : "#b9a8ff";
    g.fillRect(x, y, 1, 1);
  }
}

// 구름 — 동그라미 몇 개를 겹친 모양을 픽셀로 찍고, 위는 밝게·아래는 그늘
function makeCloud(seed, w, h, tones) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  const g = c.getContext("2d");
  // 평평한 밑면(캡슐) 위에 크고 작은 봉우리를 겹친다
  const j = (i, m) => (hash(seed * 31 + i) % m) / m; // 0~1 흔들림
  const baseY = Math.floor(h * 0.62), baseR = Math.floor(h * 0.3);
  const blobs = [
    [Math.floor(w * (0.26 + 0.06 * j(1, 7))), Math.floor(h * 0.56), Math.floor(h * (0.3 + 0.06 * j(2, 5)))],
    [Math.floor(w * (0.5 + 0.06 * j(3, 7))), Math.floor(h * 0.48), Math.floor(h * (0.42 + 0.06 * j(4, 5)))],
    [Math.floor(w * (0.74 + 0.04 * j(5, 7))), Math.floor(h * 0.6), Math.floor(h * (0.27 + 0.05 * j(6, 5)))],
    [baseR + 1, baseY, baseR], [w - baseR - 2, baseY, baseR],
  ];
  const inCapsule = (x, y) => x >= baseR + 1 && x <= w - baseR - 2 && Math.abs(y - baseY) <= baseR;
  const inside = (x, y) => (inCapsule(x, y) || blobs.some(([bx, by, r]) => (x - bx) ** 2 + (y - by) ** 2 <= r * r)) && y < h - 1 && y >= 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    if (!inside(x, y)) continue;
    let col = tones[1];
    if (!inside(x, y - 2)) col = tones[0];
    else if (!inside(x, y + 3) || y > h * 0.72) col = tones[2];
    if (col === tones[1] && y > h * 0.6 && (x + y) % 2 === 0) col = tones[2];
    g.fillStyle = col; g.fillRect(x, y, 1, 1);
  }
  return c;
}
const CLOUDS_FAR = Array.from({ length: 6 }, (_, i) => ({ img: makeCloud(100 + i, 46 + (hash(i) % 24), 18 + (hash(i + 9) % 6), ["#f5b7c8", "#d98aa6", "#b06a92"]), y: 18 + (hash(i * 3) % 50), gap: 90 }));
const CLOUDS_NEAR = Array.from({ length: 5 }, (_, i) => ({ img: makeCloud(200 + i, 72 + (hash(i + 4) % 30), 26 + (hash(i + 2) % 8), ["#ffe2d0", "#ffb8a0", "#e2867f"]), y: 40 + (hash(i * 5 + 1) % 60), gap: 130 }));
function clouds(list, camX, k, drift) {
  const span = list.length * list[0].gap;
  for (let i = 0; i < list.length; i++) {
    const c = list[i];
    let x = i * c.gap + (hash(i * 11) % 40) - ((camX * k + drift) % span);
    if (x < -c.img.width) x += span;
    for (let rep = 0; rep < 2; rep++) {
      const xx = Math.round(x + rep * span);
      if (xx < VW && xx > -c.img.width) ctx.drawImage(c.img, xx, c.y);
    }
  }
}

function skyline(camX, k, color, lit, base, hMin, hMax, w) {
  const off = Math.round(camX * k);
  const first = Math.floor(off / w) - 1;
  for (let i = first; i < first + Math.ceil(VW / w) + 3; i++) {
    const hh = hMin + (hash(i * 7 + w) % (hMax - hMin));
    const x = i * w - off;
    px(color, x, base - hh, w - 2, hh + 200);
    const top = hash(i * 19 + w) % 4;
    if (top === 0) { px(color, x + 4, base - hh - 8, 1, 8); px("#ff4466", x + 4, base - hh - 9); } // 안테나
    else if (top === 1) { px(color, x + 3, base - hh - 5, 7, 5); px(color, x + 4, base - hh - 7, 5, 2); } // 물탱크
    if (lit) for (let wy = base - hh + 5; wy < base + 30; wy += 7) for (let wx = 3; wx < w - 5; wx += 5) if (hash(i * 131 + wy * 7 + wx) % 3 === 0) px(lit, x + wx, wy, 2, 3);
  }
}

function tile(ch, x, y, rows, tx, ty) {
  const at = (cx, cy) => (cy < 0 || cx < 0 || cx >= rows[0].length || cy >= rows.length ? "." : rows[cy][cx]);
  if (ch === "#") {
    const top = at(tx, ty - 1) === ".";
    const lft = at(tx - 1, ty) === ".", rgt = at(tx + 1, ty) === ".";
    px("#4a4166", x, y, 16, 16);
    // 벽돌 줄눈
    for (let r = 0; r < 16; r += 4) { px("#3d3557", x, y + r, 16, 1); px("#3d3557", x + ((r >> 2) % 2 ? 4 : 12), y + r, 1, 4); }
    if (top) {
      px("#c8c0e0", x, y, 16, 1); px("#a29ac0", x, y + 1, 16, 2); px("#6e6690", x, y + 3, 16, 1); px("#2c2642", x, y + 4, 16, 1);
      for (let i = 1; i < 16; i += 4) px("#e6e0f5", x + i, y + 1);
    } else if ((tx * 3 + ty) % 4 < 2) {
      // 창문: 테두리 + 불빛 + 커튼
      px("#2c2642", x + 3, y + 4, 9, 9);
      const lit = hash(tx * 977 + ty * 131) % 5 !== 0;
      px(lit ? "#ffd27a" : "#3a3460", x + 4, y + 5, 7, 7);
      if (lit) { px("#ffefb0", x + 4, y + 5, 3, 2); px("#e0a84a", x + 4, y + 10, 7, 2); }
      px("#2c2642", x + 7, y + 5, 1, 7);
    }
    if (lft) { px("#2c2642", x, y, 1, 16); px("#5a5280", x + 1, y + (top ? 5 : 0), 1, top ? 11 : 16); }
    if (rgt) { px("#2c2642", x + 15, y, 1, 16); px("#352e50", x + 14, y + (top ? 5 : 0), 1, top ? 11 : 16); }
  } else if (ch === "B") { // 실외기
    px("#1a1020", x, y, 16, 16); px("#c9ccd6", x + 1, y + 1, 14, 14); px("#8a8fa0", x + 2, y + 2, 12, 12);
    px("#3b3f4d", x + 4, y + 3, 8, 10); px("#3b3f4d", x + 3, y + 4, 10, 8);
    const s = (Math.floor(performance.now() / 120) % 2);
    px("#c9ccd6", x + 7, y + 4, 2, 8); px("#c9ccd6", x + 4, y + 7, 8, 2);
    if (s) { px("#3b3f4d", x + 7, y + 4, 2, 2); px("#3b3f4d", x + 7, y + 10, 2, 2); px("#c9ccd6", x + 5, y + 5, 2, 2); px("#c9ccd6", x + 9, y + 9, 2, 2); }
    px("#e6e8ee", x + 1, y + 1, 14, 1);
  } else if (ch === "T") { // 물탱크·벽
    px("#1a1020", x, y, 16, 16); px("#5c87a8", x + 1, y, 14, 16);
    px("#8fbbd9", x + 3, y, 2, 16); px("#3f6280", x + 12, y, 2, 16);
    px("#2f4a63", x + 1, y + 7, 14, 1); px("#7aa6c6", x + 1, y + 8, 14, 1);
  } else if (ch === "S") { // 벽돌 계단
    px("#a5533f", x, y, 16, 16);
    for (let r = 0; r < 16; r += 4) { px("#6e2f22", x, y + r + 3, 16, 1); px("#6e2f22", x + ((r >> 2) % 2 ? 3 : 11), y + r, 1, 3); px("#d07a60", x, y + r, 16, 1); }
    px("#1a1020", x, y, 1, 16); px("#1a1020", x + 15, y, 1, 16);
  } else if (ch === "K") { // 공사 간판(줄무늬 발판)
    for (let yy = 0; yy < 16; yy++) for (let xx = 0; xx < 16; xx++) px(((tx * 16 + xx + yy) >> 2) % 2 ? "#ffcc33" : "#262028", x + xx, y + yy);
    px("#1a1020", x, y, 16, 1); px("#fff1a0", x, y + 1, 16, 1); px("#1a1020", x, y + 15, 16, 1);
    if (at(tx - 1, ty) !== "K") px("#1a1020", x, y, 1, 16);
    if (at(tx + 1, ty) !== "K") px("#1a1020", x + 15, y, 1, 16);
  }
}

function gondola(x, y, w, h) {
  px("#9aa1b0", x + 3, 0, 1, y); px("#9aa1b0", x + w - 4, 0, 1, y);
  px("#1a1020", x, y, w, h + 1);
  px("#e6e8ee", x + 1, y + 1, w - 2, 1);
  px("#7d8496", x + 1, y + 2, w - 2, h - 2);
  for (let i = 3; i < w - 4; i += 6) px("#ffcc33", x + i, y + 3, 3, 2);
}

function flag(fx, groundY, t) {
  px("#1a1020", fx - 1, groundY - 66, 4, 66); px("#e6e8ee", fx, groundY - 65, 2, 65); px("#ffcc33", fx - 1, groundY - 68, 4, 3);
  const wave = (t >> 3) % 2;
  for (let r = 0; r < 12; r++) {
    const len = 18 - Math.floor(r / 3) - (wave && r % 4 < 2 ? 1 : 0);
    px(r === 0 || r === 11 ? "#1a1020" : r < 4 ? "#7cf0a8" : "#3ddc84", fx + 2, groundY - 64 + r, len, 1);
  }
  // 소포 더미
  for (const [bx, bw, bh] of [[6, 12, 10], [9, 8, 7]]) {
    const by = bx === 6 ? groundY - 10 : groundY - 17;
    px("#1a1020", fx + bx - 1, by - 1, bw + 2, bh + 1); px("#a8703a", fx + bx, by, bw, bh); px("#e0b070", fx + bx, by, bw, 2); px("#6e4520", fx + bx + Math.floor(bw / 2), by, 1, bh);
  }
}

function draw() {
  requestAnimationFrame(draw);
  if (!S) return;
  const { world, frame: f } = S;
  const rows = world.rows, W = rows[0].length, H = rows.length;
  const [gw, gh] = world.size.gondola;
  if (f.p[0] > S.lastX + 0.01) S.face = 1; else if (f.p[0] < S.lastX - 0.01) S.face = -1;
  const air = S.lastY !== undefined && Math.abs(f.p[1] - S.lastY) > 0.01;
  S.lastX = f.p[0]; S.lastY = f.p[1];
  const camX = Math.round(Math.max(0, Math.min(f.p[0] - 120, W * 16 - VW)));
  ctx.drawImage(skyCanvas, 0, 0);
  const drift = performance.now() / 160;
  clouds(CLOUDS_FAR, camX, 0.06, drift * 0.5);
  skyline(camX, 0.15, "#3a2a66", null, 200, 40, 110, 34);
  clouds(CLOUDS_NEAR, camX, 0.12, drift);
  skyline(camX, 0.35, "#271c48", "#ffcf7a", 236, 30, 95, 26);
  const c0 = Math.floor(camX / 16), c1 = Math.min(W - 1, c0 + 21);
  for (let ty = 0; ty < H; ty++) for (let tx = c0; tx <= c1; tx++) {
    const ch = rows[ty][tx];
    if (ch !== ".") tile(ch, tx * 16 - camX, ty * 16, rows, tx, ty);
  }
  for (const [x, y] of f.g) gondola(Math.round(x) - camX, Math.round(y), gw, gh);
  const fcol = world.flag.x;
  let fTop = 0; while (fTop < H && rows[fTop][fcol] === ".") fTop++;
  flag(fcol * 16 - camX, fTop * 16, f.t);
  for (const e of f.r) if (e) blit(ROBOT((f.t >> 4) & 1 ? "R" : "r"), Math.round(e[0]) - camX, Math.round(e[1]));
  for (const [x, y] of f.d) blit(DRONE((f.t >> 1) & 1), Math.round(x) - camX, Math.round(y));
  if (!(S.over && S.result === "dead")) {
    const sp = air ? COURIER.air : (f.t >> 2) & 1 ? COURIER.run0 : COURIER.run1;
    blit(sp, Math.round(f.p[0]) - camX - 1, Math.round(f.p[1]) - 1, S.face < 0);
  }
  const left = (S.t0 - performance.now()) / 1000;
  $("count").textContent = left > 0 ? String(Math.ceil(left)) : left > -0.8 ? "출발!" : "";
  $("hud").textContent = `${(f.t / TICK).toFixed(2)}초`;
}
