// p98 물리 — 문항 서버에만 있다(브라우저로 보내지 않는다). 받은 조작 기록을 이 코드로 돌려 위치와 완주 시각(틱)을 정한다.
// 엔진마다 결과가 같도록 정수 덧셈·곱셈·나눗셈 내림만 쓴다(소수·삼각함수 없음).
//
// 단위: 1타일 = 16px = 256서브. 좌표는 서브 단위 정수, y는 아래로 증가. 1틱 = 1/60초.
// 조작 비트: 1 오른쪽 · 2 왼쪽 · 4 점프 · 8 달리기

export const TICK = 60;
export const SUB = 16;
export const TS = 256;
export const MAX_TICKS = TICK * 180; // 3분 안에 못 들어오면 끝
export const PW = 12 * SUB;
export const PH = 14 * SUB;
export const EW = 14 * SUB; // 순찰 로봇
export const EH = 14 * SUB;
export const DW = 14 * SUB; // 드론
export const DH = 10 * SUB;
export const LH = 6 * SUB; // 곤돌라 두께(그리기용 — 위 판만 밟힌다)

const WALK = 28;
const RUN = 48;
const ACC_G = 2;
const ACC_A = 1;
const SKID = 4;
const FRIC = 3;
const JUMP = 96;
const G_HOLD = 5;
const G = 13;
const VY_MAX = 100;
const STOMP = 64;
const STOMP_HOLD = 96;
const WALKER_V = 12;

// 곤돌라 x(서브) — 시각 t의 닫힌 식이라 미리 계산할 수 있다
export function liftX(l, t) {
  const span = l.x1 - l.x0;
  const p = (t * l.v + l.off) % (2 * span);
  return l.x0 + (p < span ? p : 2 * span - p);
}

// 드론 y(서브) — 위아래 삼각파
export function droneY(d, t) {
  const p = (t + d.phase) % d.period;
  const half = d.period >> 1;
  const k = p < half ? p : d.period - p;
  return d.y0 - d.amp + Math.floor((2 * d.amp * k) / half);
}

// world(타일 단위 저작) → 서브 단위 정적 데이터
export function compile(world) {
  const rows = world.rows;
  const H = rows.length;
  const W = rows[0].length;
  const solid = new Uint8Array(W * H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) solid[y * W + x] = rows[y][x] === "." ? 0 : 1;
  return {
    W, H, solid,
    flagX: world.flag.x * TS,
    lifts: world.lifts.map((l) => ({ x0: l.x0 * TS, x1: l.x1 * TS, y: l.y * TS, w: l.w * TS, v: l.v, off: l.off || 0 })),
    drones: world.drones.map((d) => ({ x: d.x * TS, y0: d.y * TS, amp: d.amp * TS, period: d.period, phase: d.phase })),
    walkers: world.walkers,
    start: world.start,
  };
}

export function initState(C) {
  return {
    t: 0,
    x: C.start.x * TS + 2 * SUB, y: C.start.y * TS - PH, vx: 0, vy: 0,
    g: 1, jp: 0, ride: -1, fin: -1, dead: 0,
    en: C.walkers.map((w) => ({ x: w.x * TS + SUB, y: w.y * TS - EH, vx: w.dir < 0 ? -WALKER_V : WALKER_V, on: 1 })),
  };
}

export function cloneState(s) {
  return { t: s.t, x: s.x, y: s.y, vx: s.vx, vy: s.vy, g: s.g, jp: s.jp, ride: s.ride, fin: s.fin, dead: s.dead, en: s.en.map((e) => ({ x: e.x, y: e.y, vx: e.vx, on: e.on })) };
}

function isSolid(C, tx, ty) {
  if (tx < 0 || tx >= C.W) return 1;
  if (ty < 0 || ty >= C.H) return 0;
  return C.solid[ty * C.W + tx];
}

function overlap(ax, ay, aw, ah, bx, by, bw, bh) {
  return ax < bx + bw && bx < ax + aw && ay < by + bh && by < ay + ah;
}

export function isOver(s) {
  return s.fin >= 0 || s.dead !== 0 || s.t >= MAX_TICKS;
}

// 한 틱 진행. s를 바꾼다.
export function step(C, s, bits) {
  if (isOver(s)) return;
  const R = bits & 1, L = (bits >> 1) & 1, J = (bits >> 2) & 1, D = (bits >> 3) & 1;
  const edge = J && !s.jp;
  s.jp = J;
  const t1 = s.t + 1;

  // 가로 가속
  const dir = R - L;
  const max = D ? RUN : WALK;
  const acc = s.g ? ACC_G : ACC_A;
  if (dir !== 0) {
    if (s.vx * dir < 0) s.vx += dir * SKID;
    else if (s.vx * dir < max) { s.vx += dir * acc; if (s.vx * dir > max) s.vx = dir * max; }
    else if (s.vx * dir > max) s.vx -= dir;
  } else if (s.g) {
    if (s.vx > 0) s.vx = Math.max(0, s.vx - FRIC);
    else if (s.vx < 0) s.vx = Math.min(0, s.vx + FRIC);
  }

  // 곤돌라에 타 있으면 같이 움직인다
  if (s.ride >= 0) {
    const l = C.lifts[s.ride];
    s.x += liftX(l, t1) - liftX(l, s.t);
  }

  // 점프 — 빠를수록 조금 더 높이
  if (s.g && edge) {
    s.vy = -(JUMP + ((s.vx < 0 ? -s.vx : s.vx) >> 2));
    s.g = 0;
    s.ride = -1;
  }
  s.vy += s.vy < 0 && J ? G_HOLD : G;
  if (s.vy > VY_MAX) s.vy = VY_MAX;

  // 가로 이동
  s.x += s.vx;
  if (s.x < 0) { s.x = 0; s.vx = 0; }
  {
    const r0 = Math.floor(s.y / TS), r1 = Math.floor((s.y + PH - 1) / TS);
    if (s.vx > 0) {
      const c = Math.floor((s.x + PW - 1) / TS);
      for (let r = r0; r <= r1; r++) if (isSolid(C, c, r)) { s.x = c * TS - PW; s.vx = 0; break; }
    } else if (s.vx < 0) {
      const c = Math.floor(s.x / TS);
      for (let r = r0; r <= r1; r++) if (isSolid(C, c, r)) { s.x = (c + 1) * TS; s.vx = 0; break; }
    }
  }

  // 세로 이동
  const bottom0 = s.y + PH;
  s.y += s.vy;
  s.g = 0;
  s.ride = -1;
  {
    const c0 = Math.floor(s.x / TS), c1 = Math.floor((s.x + PW - 1) / TS);
    if (s.vy > 0) {
      const r = Math.floor((s.y + PH - 1) / TS);
      for (let c = c0; c <= c1; c++) if (isSolid(C, c, r)) { s.y = r * TS - PH; s.vy = 0; s.g = 1; break; }
    } else if (s.vy < 0) {
      const r = Math.floor(s.y / TS);
      for (let c = c0; c <= c1; c++) if (isSolid(C, c, r)) { s.y = (r + 1) * TS; s.vy = 0; break; }
    }
  }
  // 곤돌라는 위에서 내려앉을 때만 밟힌다
  if (!s.g && s.vy >= 0) {
    for (let i = 0; i < C.lifts.length; i++) {
      const l = C.lifts[i];
      const lx = liftX(l, t1);
      if (s.x + PW > lx && s.x < lx + l.w && bottom0 <= l.y && s.y + PH >= l.y) {
        s.y = l.y - PH; s.vy = 0; s.g = 1; s.ride = i; break;
      }
    }
  }
  s.t = t1;

  // 순찰 로봇 — 벽이나 낭떠러지 앞에서 돌아선다
  for (const e of s.en) {
    if (!e.on) continue;
    const nx = e.x + e.vx;
    const front = e.vx > 0 ? nx + EW - 1 : nx;
    const tc = Math.floor(front / TS);
    const midRow = Math.floor((e.y + (EH >> 1)) / TS);
    const footRow = Math.floor((e.y + EH) / TS);
    if (isSolid(C, tc, midRow) || !isSolid(C, tc, footRow)) e.vx = -e.vx;
    else e.x = nx;
  }

  // 부딪힘 — 로봇은 위에서 밟으면 멈추고, 옆으로 닿거나 드론에 닿으면 끝
  for (const e of s.en) {
    if (!e.on || !overlap(s.x, s.y, PW, PH, e.x, e.y, EW, EH)) continue;
    if (s.vy > 0 && bottom0 <= e.y + 4 * SUB) {
      e.on = 0;
      s.vy = -(J ? STOMP_HOLD : STOMP);
      s.g = 0;
      s.ride = -1;
    } else { s.dead = 1; return; }
  }
  for (const d of C.drones) {
    if (overlap(s.x, s.y, PW, PH, d.x, droneY(d, s.t), DW, DH)) { s.dead = 2; return; }
  }
  if (s.y > C.H * TS) { s.dead = 3; return; }
  if (s.x + PW >= C.flagX) s.fin = s.t;
}

// 서버·운영 TC용 묶음
export function createSim(world) {
  const C = compile(world);
  const s = initState(C);
  return {
    C, s,
    step: (bits) => step(C, s, bits),
    done: () => isOver(s),
    get tick() { return s.t; },
  };
}
