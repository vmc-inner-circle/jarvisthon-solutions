// p97 브라우저 화면 — 물리는 sim.mjs(서버와 같은 코드), 그리기는 three.js.
// 조작 기록은 0.25초마다 서버로 보낸다. 순위·완료코드는 서버가 기록을 다시 돌려 정한다.
import * as THREE from "/static/three.module.min.js";
import { createSim, TICK, gateOpen, GRAVEL_V } from "./sim.mjs";

const $ = (id) => document.getElementById(id);
const keys = { up: 0, dn: 0, lf: 0, rt: 0 };
const KEYMAP = { ArrowUp: "up", KeyW: "up", ArrowDown: "dn", KeyS: "dn", ArrowLeft: "lf", KeyA: "lf", ArrowRight: "rt", KeyD: "rt" };
addEventListener("keydown", (e) => { const k = KEYMAP[e.code]; if (k) { keys[k] = 1; e.preventDefault(); } });
addEventListener("keyup", (e) => { const k = KEYMAP[e.code]; if (k) { keys[k] = 0; e.preventDefault(); } });
addEventListener("blur", () => { keys.up = keys.dn = keys.lf = keys.rt = 0; });
const bitsNow = () => keys.up | (keys.dn << 1) | (keys.lf << 2) | (keys.rt << 3);

let S = null; // 레이스 상태

$("start").addEventListener("click", begin);

async function begin() {
  $("start").disabled = true;
  $("start").textContent = "트랙을 받는 중…";
  const r = await fetch("/api/start", { method: "POST" }).then((r) => r.json());
  $("intro").style.display = "none";
  $("sid").textContent = `세션 ${r.sid}`;
  const world = r.world;
  const sim = createSim(world);
  const t0 = performance.now() + r.startIn;
  S = { sid: r.sid, world, sim, t0, buf: "", sent: 0, sending: false, over: false };
  buildScene(world, sim);
  setInterval(stepLoop, 8);
  setInterval(drawMap, 250); // 미니맵은 1초에 4번만 그린다 — 경로 판단용이지 조향용이 아니다
  drawMap();
  setInterval(flush, 250);
  requestAnimationFrame(frame);
}

function stepLoop() {
  if (!S || S.over) return;
  const now = performance.now();
  if (now < S.t0) return;
  const target = Math.floor(((now - S.t0) / 1000) * TICK);
  let n = 0;
  while (S.sim.tick < target && n < 30 && !S.sim.done()) {
    const b = bitsNow();
    S.sim.step(b);
    S.buf += b.toString(16);
    n += 1;
  }
}

async function flush() {
  if (!S || S.sending || S.over) return;
  if (!S.buf.length && !S.sim.done()) return;
  const bits = S.buf;
  S.buf = "";
  S.sending = true;
  try {
    const r = await fetch("/api/input", {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ sid: S.sid, from: S.sent, bits }),
    }).then((r) => r.json());
    if (r.error) { showResult({ state: "error", why: r.error }); return; }
    S.sent += bits.length;
    if (r.state && r.state !== "racing") showResult(r);
  } catch (e) {
    S.buf = bits + S.buf; // 다시 보낸다
  } finally { S.sending = false; }
}

function showResult(r) {
  S.over = true;
  const box = $("result");
  box.style.display = "flex";
  let html = "";
  if (r.state === "finished" && r.code) {
    html = `<h1>🏆 1위</h1><p>완료코드</p><pre id="code">${r.code}</pre><p>세션ID</p><pre id="session">${r.sid}</pre>`;
  } else if (r.state === "finished") {
    html = `<h1>${r.rank}위</h1><p>1위만 완료코드를 받습니다.</p>`;
  } else if (r.state === "timeout") {
    html = `<h1>시간 초과</h1><p>제한 시간 안에 3바퀴를 돌지 못했습니다.</p>`;
  } else {
    html = `<h1>무효</h1><p>${r.why || "기록이 맞지 않습니다"}</p>`;
  }
  html += `<button onclick="location.reload()">새 레이스</button>`;
  box.innerHTML = html;
}

// ───────────────────────── 그리기 ─────────────────────────
const gates = [];
let renderer, scene, camera, hemi, fogColor, lampPool = [], lamps = [], carMeshes = [], headlight, sweeps = [];
const camPos = new THREE.Vector3(), camLook = new THREE.Vector3();
const V = (x, z, y = 0) => new THREE.Vector3(x, y, -z); // 물리 (x, z) → 화면 (x, y, -z)

function noiseTexture(base, spread, size = 256, rep = 1) {
  const c = document.createElement("canvas");
  c.width = c.height = size;
  const g = c.getContext("2d");
  const img = g.createImageData(size, size);
  let a = 12345;
  const rnd = () => ((a = (a * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
  for (let i = 0; i < size * size; i++) {
    const n = (rnd() - 0.5) * spread;
    img.data[i * 4] = base[0] + n; img.data[i * 4 + 1] = base[1] + n; img.data[i * 4 + 2] = base[2] + n; img.data[i * 4 + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rep, rep);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function ribbon(T, inner, outer, colorAt, tex) {
  const N = T.x.length;
  const pos = [], col = [], uv = [], idx = [];
  for (let i = 0; i <= N; i++) {
    const k = i % N;
    const a = V(T.x[k] + T.nx[k] * inner, T.z[k] + T.nz[k] * inner, 0.02);
    const b = V(T.x[k] + T.nx[k] * outer, T.z[k] + T.nz[k] * outer, 0.02);
    pos.push(a.x, a.y, a.z, b.x, b.y, b.z);
    const c = colorAt(i);
    col.push(c[0], c[1], c[2], c[0], c[1], c[2]);
    const v = (T.cum[k] + (i === N ? T.L : 0)) / 8;
    uv.push(0, v, 1, v);
    if (i < N) { const o = i * 2; idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, map: tex || null, side: THREE.DoubleSide });
  return new THREE.Mesh(g, m);
}

function openRibbon(sc, inner, outer, tex) {
  const M = sc.x.length, pos = [], uv = [], idx = [];
  for (let i = 0; i < M; i++) {
    const a = V(sc.x[i] + sc.nx[i] * inner, sc.z[i] + sc.nz[i] * inner, 0.03);
    const b = V(sc.x[i] + sc.nx[i] * outer, sc.z[i] + sc.nz[i] * outer, 0.03);
    pos.push(a.x, a.y, a.z, b.x, b.y, b.z);
    const v = sc.cum[i] / 8;
    uv.push(0, v, 1, v);
    if (i < M - 1) { const o = i * 2; idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide }));
}

function carMesh(color) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.BoxGeometry(2.0, 0.7, 4.2), new THREE.MeshLambertMaterial({ color }));
  body.position.y = 0.55;
  const cab = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.55, 2.0), new THREE.MeshLambertMaterial({ color: new THREE.Color(color).multiplyScalar(0.6) }));
  cab.position.set(0, 1.15, 0.3);
  g.add(body, cab);
  const wm = new THREE.MeshLambertMaterial({ color: 0x111111 });
  for (const [x, z] of [[-1, 1.3], [1, 1.3], [-1, -1.3], [1, -1.3]]) {
    const w = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.3, 10), wm);
    w.rotation.z = Math.PI / 2; w.position.set(x, 0.38, z); g.add(w);
  }
  const tail = new THREE.MeshBasicMaterial({ color: 0xff2020 });
  const head = new THREE.MeshBasicMaterial({ color: 0xfff6d0 });
  for (const x of [-0.7, 0.7]) {
    const t = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.18, 0.05), tail); t.position.set(x, 0.7, 2.12); g.add(t);
    const h = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.18, 0.05), head); h.position.set(x, 0.7, -2.12); g.add(h);
  }
  return g;
}

function buildScene(world, sim) {
  const T = world.track, N = T.x.length, half = world.width / 2;
  renderer = new THREE.WebGLRenderer({ canvas: $("view"), antialias: false });
  renderer.setPixelRatio(1);
  renderer.setSize(innerWidth, innerHeight);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.1;
  addEventListener("resize", () => { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); });
  scene = new THREE.Scene();
  fogColor = new THREE.Color(0x0b0e1a);
  scene.fog = new THREE.FogExp2(fogColor, 0.0065);
  scene.background = fogColor;
  camera = new THREE.PerspectiveCamera(68, innerWidth / innerHeight, 0.3, 900);
  hemi = new THREE.HemisphereLight(0x5a6aa0, 0x1a1408, 0.35);
  scene.add(hemi);

  // 땅 — 얼룩 무늬
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.MeshLambertMaterial({ map: noiseTexture([46, 70, 40], 60, 256, 220) }));
  ground.rotation.x = -Math.PI / 2;
  scene.add(ground);
  // 노면
  const asphalt = noiseTexture([92, 92, 98], 70, 256, 1);
  scene.add(ribbon(T, -half, half, () => [1, 1, 1], asphalt));
  // 연석(빨강·흰색 번갈아)
  const curb = (i) => (Math.floor(i / 2) % 2 ? [0.85, 0.1, 0.1] : [0.9, 0.9, 0.9]);
  scene.add(ribbon(T, half, half + 1.1, curb));
  scene.add(ribbon(T, -half - 1.1, -half, curb));
  // 출발선
  const sx = T.x[0], sz = T.z[0];
  const line = new THREE.Mesh(new THREE.PlaneGeometry(world.width, 1.2), new THREE.MeshLambertMaterial({ color: 0xdddddd }));
  line.rotation.x = -Math.PI / 2;
  line.rotation.z = Math.atan2(-T.tz[0], T.tx[0]) + Math.PI / 2;
  line.position.copy(V(sx, sz, 0.04));
  scene.add(line);
  // 지름길 노면
  const SC = world.shortcuts || [];
  const gravelTex = noiseTexture([128, 100, 72], 120, 64, 1);
  for (const sc of SC) {
    const h = sc.width / 2;
    scene.add(openRibbon(sc, -h, h, sc.kind === "gravel" ? gravelTex : asphalt));
  }
  // 방벽 — 다른 길이 지나가는 자리는 비운다(지름길 입구·출구)
  const roads = [{ x: T.x, z: T.z, closed: true, h: half, r: world.runoff }].concat(SC.map((sc) => ({ x: sc.x, z: sc.z, closed: false, h: sc.width / 2, r: sc.runoff })));
  const distTo = (rd, x, z) => {
    let best = 1e18;
    const M = rd.x.length, last = rd.closed ? M : M - 1;
    for (let i = 0; i < last; i++) {
      const j = (i + 1) % M, ax = rd.x[i], az = rd.z[i], dx = rd.x[j] - ax, dz = rd.z[j] - az;
      let t = ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz);
      t = t < 0 ? 0 : t > 1 ? 1 : t;
      const ex = ax + dx * t - x, ez = az + dz * t - z;
      best = Math.min(best, ex * ex + ez * ez);
    }
    return Math.sqrt(best);
  };
  const wallMat = new THREE.MeshLambertMaterial({ color: 0x30343d, side: THREE.DoubleSide });
  roads.forEach((rd, ri) => {
    const src = ri === 0 ? T : SC[ri - 1];
    const M = rd.x.length, steps = rd.closed ? M : M - 1;
    for (const sgn of [-1, 1]) {
      const w = sgn * (rd.h + rd.r);
      const pts = [];
      for (let i = 0; i <= steps; i++) {
        const k = i % M;
        const x = rd.x[k] + src.nx[k] * w, z = rd.z[k] + src.nz[k] * w;
        const inside = roads.some((o, oi) => oi !== ri && distTo(o, x, z) < o.h + o.r - 0.5);
        pts.push(inside ? null : [x, z]);
      }
      const pos = [], idx = [];
      for (let i = 0; i < pts.length - 1; i++) {
        if (!pts[i] || !pts[i + 1]) continue;
        const o = pos.length / 3;
        pos.push(pts[i][0], 0, -pts[i][1], pts[i][0], 1.3, -pts[i][1], pts[i + 1][0], 0, -pts[i + 1][1], pts[i + 1][0], 1.3, -pts[i + 1][1]);
        idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
      g.setIndex(idx); g.computeVertexNormals();
      scene.add(new THREE.Mesh(g, wallMat));
    }
  });
  // 차단기 — 열리면 막대가 위로 선다
  const stripeA = new THREE.MeshLambertMaterial({ color: 0xeeeeee }), stripeB = new THREE.MeshLambertMaterial({ color: 0xcc2222 });
  const postM = new THREE.MeshLambertMaterial({ color: 0x444444 });
  SC.forEach((sc) => {
    if (!sc.gate) return;
    let i = 0;
    while (i < sc.x.length - 2 && sc.cum[i + 1] <= sc.gate.u) i++;
    const t = (sc.gate.u - sc.cum[i]) / sc.seg[i];
    const gx = sc.x[i] + (sc.x[i + 1] - sc.x[i]) * t, gz = sc.z[i] + (sc.z[i + 1] - sc.z[i]) * t;
    const W = sc.width + 2 * sc.runoff, nx = sc.nx[i], nz = sc.nz[i];
    const root = new THREE.Group();
    root.position.copy(V(gx - nx * W / 2, gz - nz * W / 2));
    root.rotation.y = Math.atan2(nz, nx);
    const post = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.6, 0.5), postM); post.position.set(0, 0.8, 0); root.add(post);
    const post2 = post.clone(); post2.position.set(W, 0.8, 0); root.add(post2);
    const arm = new THREE.Group(); arm.position.set(0, 1.3, 0); root.add(arm);
    const n = 12;
    for (let k = 0; k < n; k++) {
      const seg = new THREE.Mesh(new THREE.BoxGeometry(W / n, 0.35, 0.25), k % 2 ? stripeA : stripeB);
      seg.position.set((k + 0.5) * (W / n), 0, 0); arm.add(seg);
    }
    scene.add(root);
    gates.push({ sc, arm, angle: 0 });
  });

  // 가로등 — 실제 광원은 플레이어 앞쪽 몇 개만(나머지는 전구만 빛난다)
  const poleG = new THREE.CylinderGeometry(0.12, 0.15, 7, 6), bulbG = new THREE.SphereGeometry(0.45, 8, 6);
  const poleM = new THREE.MeshLambertMaterial({ color: 0x222222 });
  for (let i = 0, k = 0; i < N; i += 8, k++) {
    const side = k % 2 ? 1 : -1;
    const off = side * (half + 3.5);
    const x = T.x[i] + T.nx[i] * off, z = T.z[i] + T.nz[i] * off;
    const pole = new THREE.Mesh(poleG, poleM); pole.position.copy(V(x, z, 3.5));
    const bulb = new THREE.Mesh(bulbG, new THREE.MeshBasicMaterial({ color: 0xffffff }));
    bulb.position.copy(V(x, z, 7.1));
    scene.add(pole, bulb);
    lamps.push({ i, k, pos: V(x, z, 6.5), bulb });
  }
  for (let j = 0; j < 6; j++) {
    const l = new THREE.PointLight(0xffffff, 260, 45, 1.6);
    scene.add(l); lampPool.push(l);
  }
  // 하늘에서 훑는 색 조명 둘
  for (let j = 0; j < 2; j++) {
    const s = new THREE.SpotLight(0xffffff, 9000, 320, 0.22, 0.6, 1.4);
    s.position.set(0, 120, 0);
    scene.add(s, s.target);
    sweeps.push(s);
  }

  // 차
  const pc = new THREE.Color().setHSL((world.look.hue + 0.5) % 1, 0.7, 0.5).getHex();
  world.bots.forEach((b) => { const m = carMesh(b.color); scene.add(m); carMeshes.push(m); });
  const pm = carMesh(pc); scene.add(pm); carMeshes.push(pm);
  headlight = new THREE.SpotLight(0xfff2d0, 600, 90, 0.42, 0.5, 1.3);
  scene.add(headlight, headlight.target);
}

function hueAt(base, k, t) { return (base + k * 0.173 + t * 0.021) % 1; }

function frame(now) {
  requestAnimationFrame(frame);
  if (!S) return;
  const { sim, world } = S;
  const t = now / 1000;
  const look = world.look;
  // 차 위치
  sim.cars.forEach((c, j) => {
    const m = carMeshes[j];
    m.position.copy(V(c.x, c.z));
    m.rotation.y = Math.atan2(-c.hx, c.hz); // 차 머리(-z)를 진행 방향으로
  });
  const p = sim.player;
  // 카메라 — 뒤 11m, 위 4.6m
  const fwd = new THREE.Vector3(p.hx, 0, -p.hz);
  const want = V(p.x, p.z, 4.6).addScaledVector(fwd, -11);
  camPos.lerp(want, camPos.lengthSq() ? 0.18 : 1);
  camLook.copy(V(p.x, p.z, 1.0)).addScaledVector(fwd, 12);
  camera.position.copy(camPos);
  camera.lookAt(camLook);
  headlight.position.copy(V(p.x, p.z, 1.0)).addScaledVector(fwd, 1.8);
  headlight.target.position.copy(V(p.x, p.z, 0)).addScaledVector(fwd, 30);

  // 가로등 — 플레이어 앞쪽 6개에 광원을 옮기고 색을 돌린다
  const N = world.track.x.length;
  const ahead = lamps
    .map((l) => ({ l, d: (l.i - p.i + N) % N }))
    .filter((o) => o.d < N * 0.25 || o.d > N - 10)
    .sort((a, b) => ((a.d + 10) % N) - ((b.d + 10) % N))
    .slice(0, 6);
  ahead.forEach((o, j) => {
    const L = lampPool[j];
    L.position.copy(o.l.pos);
    L.color.setHSL(hueAt(look.hue, o.l.k, t), 0.85, 0.55);
  });
  for (const l of lamps) l.bulb.material.color.setHSL(hueAt(look.hue, l.k, t), 0.9, 0.7);
  // 하늘 조명
  sweeps.forEach((s, j) => {
    const a = t * (0.35 + j * 0.2) + j * 3;
    s.position.copy(V(p.x + 60 * Math.cos(a), p.z + 60 * Math.sin(a), 120));
    s.target.position.copy(V(p.x + 40 * Math.cos(a * 1.7), p.z + 40 * Math.sin(a * 1.3), 0));
    s.color.setHSL((look.tilt + j * 0.5 + t * 0.05) % 1, 1, 0.5);
  });
  // 하늘·안개 색, 번개
  const ph = (t % look.flash) / look.flash;
  const flash = ph > 0.97 ? 1 - (ph - 0.97) / 0.03 : 0;
  hemi.intensity = 0.3 + flash * 3.2;
  hemi.color.setHSL((look.hue + t * 0.013) % 1, 0.5, 0.55);
  fogColor.setHSL((look.tilt + t * 0.017) % 1, 0.5, 0.012 + flash * 0.12);
  renderer.toneMappingExposure = 1.0 + 0.25 * Math.sin(t * 0.7);

  // 차단기 막대 — 물리와 같은 틱 기준
  for (const g of gates) {
    const want = gateOpen(g.sc.gate, sim.tick) ? Math.PI / 2 : 0;
    g.angle += (want - g.angle) * 0.35;
    g.arm.rotation.z = g.angle;
  }
  // 계기판
  const lap = Math.min(world.laps, Math.max(1, p.lap + 1));
  const cd = (S.t0 - performance.now()) / 1000;
  $("hud").textContent = `랩 ${lap}/${world.laps}   순위 ${sim.rank()}/${sim.cars.length}   ${Math.round(p.v * 3.6)} km/h`;
  $("count").textContent = cd > 0 ? String(Math.ceil(cd)) : cd > -0.8 ? "출발!" : "";
  renderer.render(scene, camera);
}

// ───────────────────────── 미니맵 ─────────────────────────
let MAP = null;
function drawMap() {
  if (!S) return;
  const { world, sim } = S, T = world.track, SC = world.shortcuts || [];
  const cv = $("map"), g = cv.getContext("2d"), W = cv.width, H = cv.height, pad = 12;
  if (!MAP) {
    let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    for (let i = 0; i < T.x.length; i++) { x0 = Math.min(x0, T.x[i]); x1 = Math.max(x1, T.x[i]); z0 = Math.min(z0, T.z[i]); z1 = Math.max(z1, T.z[i]); }
    const k = Math.min((W - 2 * pad) / (x1 - x0), (H - 2 * pad) / (z1 - z0));
    const ox = (W - (x1 - x0) * k) / 2, oy = (H - (z1 - z0) * k) / 2;
    MAP = { P: (x, z) => [ox + (x - x0) * k, H - (oy + (z - z0) * k)] };
  }
  const P = MAP.P;
  g.clearRect(0, 0, W, H);
  g.fillStyle = "rgba(0,0,0,0.55)"; g.fillRect(0, 0, W, H);
  g.lineCap = g.lineJoin = "round";
  const line = (xs, zs, closed) => { g.beginPath(); xs.forEach((x, i) => { const [a, b] = P(x, zs[i]); i ? g.lineTo(a, b) : g.moveTo(a, b); }); if (closed) g.closePath(); g.stroke(); };
  g.strokeStyle = "#cfcfcf"; g.lineWidth = 5; line(T.x, T.z, true);
  for (const sc of SC) {
    g.lineWidth = 3;
    if (sc.kind === "gravel") { g.strokeStyle = "#c9a26b"; g.setLineDash([4, 4]); } else { g.strokeStyle = "#cfcfcf"; g.setLineDash([]); }
    line(sc.x, sc.z, false);
    g.setLineDash([]);
    if (sc.gate) {
      let i = 0;
      while (i < sc.x.length - 2 && sc.cum[i + 1] <= sc.gate.u) i++;
      const [a, b] = P(sc.x[i], sc.z[i]);
      g.fillStyle = gateOpen(sc.gate, sim.tick) ? "#2ee66b" : "#ff3b3b";
      g.beginPath(); g.arc(a, b, 5, 0, Math.PI * 2); g.fill();
    }
  }
  // 출발선
  { const [a, b] = P(T.x[0] + T.nx[0] * 12, T.z[0] + T.nz[0] * 12), [c, d] = P(T.x[0] - T.nx[0] * 12, T.z[0] - T.nz[0] * 12);
    g.strokeStyle = "#fff"; g.lineWidth = 2; g.beginPath(); g.moveTo(a, b); g.lineTo(c, d); g.stroke(); }
  for (const c of sim.cars) {
    const [a, b] = P(c.x, c.z);
    g.fillStyle = c.bot ? "#9aa4b5" : "#ffd23f";
    g.beginPath(); g.arc(a, b, c.bot ? 3 : 5, 0, Math.PI * 2); g.fill();
  }
}
