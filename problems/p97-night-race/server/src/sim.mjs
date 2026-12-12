// p97 레이스 물리 — 브라우저와 문항 서버가 같은 코드를 돌린다.
// 서버는 받은 입력 기록을 이 코드로 다시 돌려 순위를 정한다(브라우저가 보낸 순위는 믿지 않는다).
// 엔진마다 결과가 같도록 + - * / sqrt만 쓴다(sin·cos 같은 초월함수 금지 — 그런 값은 서버가 만들어 숫자로 넘긴다).

export const TICK = 60; // 초당 물리 단계
export const DT = 1 / TICK;
export const VMAX = 55; // m/s
const ACCEL = 17;
const BRAKE = 32;
const COAST = 3;
const STEER = 2.2;
const GRASS_V = 12;
export const GRAVEL_V = 30; // 비포장 지름길 최고 속도
const CAR_R = 1.55; // 차 반지름(충돌)
export const MAX_TICKS = TICK * 420; // 7분 안에 못 들어오면 끝

// 속도별 최대 회전 각속도(rad/s) — 빠를수록 크게 돈다. 봇 속도표도 이 식에서 나온다(worldgen.mjs).
export function omegaMax(v) {
  const low = v < 8 ? v / 8 : 1;
  return (STEER * low) / (1 + v / 25);
}

// 차단기: 주기 period 틱 중 앞 open 틱 동안 열린다(정수 계산 — 브라우저·서버 같음)
export function gateOpen(g, tick) { return ((tick + g.phase) % g.period) < g.open; }

// 입력 비트: 1 가속 · 2 브레이크 · 4 왼쪽 · 8 오른쪽
export function createSim(world) {
  const T = world.track;
  const N = T.x.length;
  const L = T.L;
  const half = world.width / 2;
  const wall = half + world.runoff;

  // 트랙 위 위치 s(0~L) → 점과 법선
  function at(s, lane) {
    let ss = s % L;
    if (ss < 0) ss += L;
    // 이분 탐색
    let lo = 0, hi = N - 1;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (T.cum[mid] <= ss) lo = mid; else hi = mid - 1;
    }
    const i = lo, j = (i + 1) % N;
    const seg = T.seg[i];
    const t = seg > 0 ? (ss - T.cum[i]) / seg : 0;
    const x = T.x[i] + (T.x[j] - T.x[i]) * t;
    const z = T.z[i] + (T.z[j] - T.z[i]) * t;
    const nx = T.nx[i] + (T.nx[j] - T.nx[i]) * t;
    const nz = T.nz[i] + (T.nz[j] - T.nz[i]) * t;
    const tx = T.tx[i] + (T.tx[j] - T.tx[i]) * t;
    const tz = T.tz[i] + (T.tz[j] - T.tz[i]) * t;
    return { x: x + nx * lane, z: z + nz * lane, tx, tz, i };
  }

  const cars = [];
  // 출발 격자: 봇이 앞, 플레이어가 맨 뒤
  const nb = world.bots.length;
  world.bots.forEach((b, k) => {
    const s0 = L - (k + 1) * world.gridGap;
    cars.push({ bot: true, prof: b.profile, skill: b.skill, acc: b.accel, lane: b.lane, lap: -1, s: s0, v: 0, fin: -1, x: 0, z: 0, hx: 0, hz: 0, i: 0 });
  });
  const ps0 = L - (nb + 1) * world.gridGap;
  const p0 = at(ps0, world.playerLane);
  const player = { bot: false, lap: -1, s: ps0, i: p0.i, x: p0.x, z: p0.z, hx: p0.tx, hz: p0.tz, v: 0, fin: -1, lat: 0, off: false, half: false, road: -1, su: 0 };
  cars.push(player);

  for (const c of cars) if (c.bot) place(c);

  function place(c) {
    const p = at(c.s, c.lane);
    c.x = p.x; c.z = p.z; c.hx = p.tx; c.hz = p.tz; c.i = p.i;
  }

  let tick = 0;

  function stepBot(c) {
    if (c.fin >= 0) { // 들어온 봇은 천천히 계속 돈다(화면용)
      c.v = c.v > 20 ? c.v - 0.3 : c.v;
    } else {
      const target = c.prof[c.i] * c.skill;
      if (c.v < target) { c.v += c.acc * DT; if (c.v > target) c.v = target; }
      else { c.v -= BRAKE * DT; if (c.v < target) c.v = target; }
    }
    c.s += c.v * DT;
    if (c.s >= L) { c.s -= L; c.lap += 1; if (c.lap >= world.laps && c.fin < 0) c.fin = tick; }
    place(c);
  }

  const SC = world.shortcuts || [];

  // 트랙 위 거리 s → 구간 번호
  function idxOf(s) {
    let ss = s % L;
    if (ss < 0) ss += L;
    let lo = 0, hi = N - 1;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (T.cum[mid] <= ss) lo = mid; else hi = mid - 1;
    }
    return lo;
  }

  // 본 트랙 — 지금 구간 앞뒤 몇 칸만 찾는다
  function projMain(c) {
    let best = -1, bestD = 1e18, bestT = 0;
    for (let k = -4; k <= 8; k++) {
      const i = (c.i + k + N) % N, j = (i + 1) % N;
      const ax = T.x[i], az = T.z[i];
      const dx = T.x[j] - ax, dz = T.z[j] - az;
      const len2 = dx * dx + dz * dz;
      let t = ((c.x - ax) * dx + (c.z - az) * dz) / len2;
      if (t < 0) t = 0; else if (t > 1) t = 1;
      const px = ax + dx * t, pz = az + dz * t;
      const d = (c.x - px) * (c.x - px) + (c.z - pz) * (c.z - pz);
      if (d < bestD) { bestD = d; best = i; bestT = t; }
    }
    const j = (best + 1) % N;
    const px = T.x[best] + (T.x[j] - T.x[best]) * bestT;
    const pz = T.z[best] + (T.z[j] - T.z[best]) * bestT;
    const nx = T.nx[best], nz = T.nz[best];
    const lat = (c.x - px) * nx + (c.z - pz) * nz;
    return { i: best, px, pz, nx, nz, tx: T.tx[best], tz: T.tz[best], d: lat, half, wall: world.runoff, s: T.cum[best] + T.seg[best] * bestT };
  }

  // 지름길 — 점이 적어 전부 찾는다(열린 선)
  function projShort(sc, x, z) {
    const M = sc.x.length;
    let best = 0, bestD = 1e18, bestT = 0;
    for (let i = 0; i < M - 1; i++) {
      const ax = sc.x[i], az = sc.z[i];
      const dx = sc.x[i + 1] - ax, dz = sc.z[i + 1] - az;
      const len2 = dx * dx + dz * dz;
      let t = ((x - ax) * dx + (z - az) * dz) / len2;
      if (t < 0) t = 0; else if (t > 1) t = 1;
      const px = ax + dx * t, pz = az + dz * t;
      const d = (x - px) * (x - px) + (z - pz) * (z - pz);
      if (d < bestD) { bestD = d; best = i; bestT = t; }
    }
    const px = sc.x[best] + (sc.x[best + 1] - sc.x[best]) * bestT;
    const pz = sc.z[best] + (sc.z[best + 1] - sc.z[best]) * bestT;
    const nx = sc.nx[best], nz = sc.nz[best];
    const lat = (x - px) * nx + (z - pz) * nz, dist = Math.sqrt(bestD); // 끝점 밖에서는 옆 거리 대신 실제 거리
    return { i: best, px, pz, nx, nz, tx: sc.tx[best], tz: sc.tz[best], d: lat < 0 ? -dist : dist, half: sc.width / 2, wall: sc.runoff, u: sc.cum[best] + sc.seg[best] * bestT };
  }

  function shortPoint(sc, u) {
    let i = 0;
    while (i < sc.x.length - 2 && sc.cum[i + 1] <= u) i++;
    const t = (u - sc.cum[i]) / sc.seg[i];
    return { x: sc.x[i] + (sc.x[i + 1] - sc.x[i]) * t, z: sc.z[i] + (sc.z[i + 1] - sc.z[i]) * t, nx: sc.nx[i], nz: sc.nz[i] };
  }

  // 결승선 넘기(앞으로·뒤로). 반 바퀴 표식은 넓게 둬서 지름길로도 건너뛰지 못한다
  function lapUpdate(c, prev, now) {
    if (prev > N * 0.8 && now < N * 0.2) { if (c.half || c.lap < 0) { c.lap += 1; c.half = false; } }
    else if (prev < N * 0.2 && now > N * 0.8) { c.lap -= 1; c.half = true; }
    if (now > N * 0.3 && now < N * 0.7) c.half = true;
  }

  function stepPlayer(bits) {
    const c = player;
    if (c.fin >= 0) bits = 2;
    const up = bits & 1, dn = bits & 2, lf = bits & 4, rt = bits & 8;
    if (up && !dn) c.v += ACCEL * (1 - (c.v / VMAX) * (c.v / VMAX)) * DT;
    else if (dn) { c.v -= BRAKE * DT; }
    else c.v -= COAST * DT;
    if (c.v < 0) c.v = 0;
    const steer = (lf ? 1 : 0) - (rt ? 1 : 0);
    if (steer !== 0 && c.v > 0.01) {
      const k = steer * omegaMax(c.v) * DT;
      // 왼쪽 = 법선(n = (-hz, hx)) 쪽
      let hx = c.hx - c.hz * k, hz = c.hz + c.hx * k;
      const m = Math.sqrt(hx * hx + hz * hz);
      c.hx = hx / m; c.hz = hz / m;
    }
    c.x += c.hx * c.v * DT;
    c.z += c.hz * c.v * DT;

    // 어느 길 위에 있나 — 본 트랙 노면 안이면 본 트랙, 아니면 가장자리에서 가장 가까운 길
    const pm = projMain(c);
    let road = -1, pr = pm, over = (pm.d < 0 ? -pm.d : pm.d) - half;
    if (over > 0) {
      for (let k = 0; k < SC.length; k++) {
        const ps = projShort(SC[k], c.x, c.z);
        let o = (ps.d < 0 ? -ps.d : ps.d) - ps.half;
        // 지름길 한가운데로 순간이동하지 않게 — 이미 그 길 위이거나, 그 노면 위이거나, 입구·출구 근처일 때만 그 길로 본다
        if (c.road !== k && o > 0 && ps.u > 40 && ps.u < SC[k].len - 40) continue;
        if (c.road === k) o -= 0.5; // 경계에서 깜빡이지 않게 지금 길을 조금 더 쳐 준다
        if (o < over) { over = o; road = k; pr = ps; }
      }
    }
    // 차단기 — 닫혀 있을 때 그 선을 넘으면 바로 앞에 멈춘다
    if (road >= 0 && c.road === road && SC[road].gate) {
      const g = SC[road].gate;
      if (c.su < g.u && pr.u >= g.u && !gateOpen(g, tick)) {
        const q = shortPoint(SC[road], g.u - 1.2);
        c.x = q.x + q.nx * pr.d; c.z = q.z + q.nz * pr.d;
        c.v = 0;
        pr = projShort(SC[road], c.x, c.z);
      }
    }
    if (road >= 0) over = (pr.d < 0 ? -pr.d : pr.d) - pr.half;
    c.road = road;
    c.su = road >= 0 ? pr.u : 0;
    c.lat = pr.d;
    c.off = over > 0;
    if (c.off) { if (c.v > GRASS_V) c.v -= (c.v - GRASS_V) * 0.06; }
    else if (road >= 0 && SC[road].kind === "gravel" && c.v > GRAVEL_V) c.v -= (c.v - GRAVEL_V) * 0.08;
    if (over > pr.wall) { // 방벽
      const sgn = pr.d < 0 ? -1 : 1, w = pr.half + pr.wall;
      c.x = pr.px + pr.nx * sgn * w;
      c.z = pr.pz + pr.nz * sgn * w;
      c.v *= 0.5;
      c.lat = sgn * w;
      // 벽을 따라 미끄러지게 — 머리를 길 방향(앞뒤 중 가까운 쪽)으로 돌린다. 안 그러면 저속에서 벽에 붙어 못 빠져나온다
      const dir = c.hx * pr.tx + c.hz * pr.tz < 0 ? -1 : 1;
      c.hx = pr.tx * dir; c.hz = pr.tz * dir;
    }
    // 진행 거리 — 지름길 위에서는 입구~출구 본 트랙 구간에 비례해 나눠 준다
    const prev = c.i;
    if (road < 0) { c.i = pm.i; c.s = pm.s; }
    else {
      const sc = SC[road];
      let s = sc.sa + (pr.u / sc.len) * sc.arc;
      if (s >= L) s -= L;
      c.s = s; c.i = idxOf(s);
    }
    lapUpdate(c, prev, c.i);
    // 봇과 부딪힘 — 플레이어만 밀려나고 느려진다
    for (const b of cars) {
      if (!b.bot) continue;
      const dx = c.x - b.x, dz = c.z - b.z;
      const d2 = dx * dx + dz * dz;
      const r = CAR_R * 2;
      if (d2 < r * r) {
        const d = Math.sqrt(d2) || 0.001;
        c.x = b.x + (dx / d) * r;
        c.z = b.z + (dz / d) * r;
        c.v *= 0.93;
        if (c.v > b.v) c.v = b.v * 0.95;
      }
    }
    if (c.fin < 0 && c.lap >= world.laps) c.fin = tick;
  }

  function step(bits) {
    tick += 1;
    for (const c of cars) if (c.bot) stepBot(c);
    stepPlayer(bits);
  }

  function progress(c) { return c.lap * L + c.s; }

  // 지금 순위(1부터) — 들어온 차는 들어온 순서, 나머지는 진행 거리
  function rank() {
    const order = cars.slice().sort((a, b) => {
      if (a.fin >= 0 && b.fin >= 0) return a.fin - b.fin || (a.bot ? -1 : 1);
      if (a.fin >= 0) return -1;
      if (b.fin >= 0) return 1;
      return progress(b) - progress(a);
    });
    return order.indexOf(player) + 1;
  }

  return {
    cars, player, at, step, rank, shortcuts: SC,
    get tick() { return tick; },
    done() { return player.fin >= 0 || tick >= MAX_TICKS; },
    // 최종 순위: 플레이어보다 먼저(같은 틱 포함) 들어온 봇 수 + 1. 못 들어오면 꼴찌
    finalRank() {
      if (player.fin < 0) return cars.length;
      let r = 1;
      for (const c of cars) if (c.bot && c.fin >= 0 && c.fin <= player.fin) r += 1;
      return r;
    },
  };
}
