// p97 판 만들기 — 서버에서만 돈다. 트랙·봇·조명을 seed로 만들고, 브라우저에는 숫자로 넘긴다.
import { VMAX, omegaMax, GRAVEL_V, TICK } from "./sim.mjs";

export function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const r2 = (v) => Math.round(v * 100) / 100;
const r4 = (v) => Math.round(v * 10000) / 10000;

function makeCurve(R) {
  const R0 = 150 + R() * 40;
  const sx = 1.25 + R() * 0.35;
  const h = [
    [2, 0.08 + R() * 0.08, R() * 6.283],
    [3, 0.14 + R() * 0.08, R() * 6.283],
    [4, 0.08 + R() * 0.06, R() * 6.283],
  ];
  const M = 2000;
  const pts = [];
  for (let k = 0; k < M; k++) {
    const th = (k / M) * Math.PI * 2;
    let r = 1;
    for (const [n, a, p] of h) r += a * Math.sin(n * th + p);
    // 시계 반대 방향
    pts.push([Math.cos(th) * R0 * r * sx, Math.sin(th) * R0 * r]);
  }
  return pts;
}

function resample(pts, N) {
  const M = pts.length;
  const cum = [0];
  for (let k = 1; k <= M; k++) {
    const a = pts[k - 1], b = pts[k % M];
    cum.push(cum[k - 1] + Math.hypot(b[0] - a[0], b[1] - a[1]));
  }
  const L = cum[M];
  const out = [];
  let k = 0;
  for (let i = 0; i < N; i++) {
    const s = (i / N) * L;
    while (cum[k + 1] < s) k++;
    const t = (s - cum[k]) / (cum[k + 1] - cum[k]);
    const a = pts[k], b = pts[(k + 1) % M];
    out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
  }
  return out;
}

function radiusAt(p, i, N, w = 4) {
  const a = p[(i - w + N) % N], b = p[i], c = p[(i + w) % N];
  const ab = Math.hypot(b[0] - a[0], b[1] - a[1]);
  const bc = Math.hypot(c[0] - b[0], c[1] - b[1]);
  const ca = Math.hypot(a[0] - c[0], a[1] - c[1]);
  const cross = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]));
  if (cross < 1e-9) return 1e9;
  return (ab * bc * ca) / (2 * cross);
}

// 반지름 R을 돌 수 있는 최고 속도 — v / omegaMax(v) = R 을 이분법으로
function cornerSpeed(R) {
  let lo = 0, hi = VMAX;
  if (hi / omegaMax(hi) <= R) return VMAX;
  for (let k = 0; k < 50; k++) {
    const mid = (lo + hi) / 2;
    if (mid / omegaMax(mid) <= R) lo = mid; else hi = mid;
  }
  return lo;
}


// 열린 선을 같은 간격으로
function resampleOpen(pts, step) {
  const cum = [0];
  for (let k = 1; k < pts.length; k++) cum.push(cum[k - 1] + Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]));
  const L = cum[cum.length - 1], M = Math.max(2, Math.round(L / step));
  const out = [];
  let k = 0;
  for (let i = 0; i <= M; i++) {
    const s = (i / M) * L;
    while (k < pts.length - 2 && cum[k + 1] < s) k++;
    const t = (s - cum[k]) / (cum[k + 1] - cum[k] || 1);
    out.push([pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t]);
  }
  return out;
}

function speedProfile(p, seg, cap, closed) {
  const M = p.length, v = [];
  for (let i = 0; i < M; i++) {
    let R = 1e9;
    if (closed || (i > 2 && i < M - 3)) R = radiusAt(p, i, M, closed ? 6 : 3);
    v.push(Math.min(cap, cornerSpeed(R)));
  }
  for (let pass = 0; pass < 3; pass++)
    for (let i = M - 1; i >= 0; i--) {
      const j = (i + 1) % M;
      if (!closed && i === M - 1) continue;
      v[i] = Math.min(v[i], Math.sqrt(v[j] * v[j] + 2 * 20 * seg[i]));
    }
  return v;
}

// 지름길 후보 — 본 트랙 두 점을 이어 붙는 3차 베지에(양 끝에서 본 트랙과 같은 방향)
function shortcutCandidate(R, p, T, vc, N) {
  const A = Math.floor(N * (0.08 + R() * 0.22));
  const ia = 12 + Math.floor(R() * (N - 60 - A));
  const ib = ia + A;
  const P0 = p[ia], P3 = p[ib];
  const chord = Math.hypot(P3[0] - P0[0], P3[1] - P0[1]);
  const h = chord * (0.2 + R() * 0.15);
  const P1 = [P0[0] + T.tx[ia] * h, P0[1] + T.tz[ia] * h], P2 = [P3[0] - T.tx[ib] * h, P3[1] - T.tz[ib] * h];
  const raw = [];
  for (let k = 0; k <= 200; k++) {
    const t = k / 200, u = 1 - t;
    raw.push([u * u * u * P0[0] + 3 * u * u * t * P1[0] + 3 * u * t * t * P2[0] + t * t * t * P3[0],
              u * u * u * P0[1] + 3 * u * u * t * P1[1] + 3 * u * t * t * P2[1] + t * t * t * P3[1]]);
  }
  const q = resampleOpen(raw, 3);
  const M = q.length;
  let len = 0;
  for (let i = 1; i < M; i++) len += Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]);
  const arc = T.cum[ib] - T.cum[ia];
  if (len > arc * 0.72) return null;
  for (let i = 3; i < M - 3; i++) if (radiusAt(q, i, M, 3) < 30) return null;
  // 다른 구간의 본 트랙과는 멀리, 가운데는 본 트랙에서 충분히 떨어지게
  let far = 0;
  for (const pt of q) {
    let dmin = 1e9, imin = 0;
    for (let i = 0; i < N; i++) { const d = Math.hypot(p[i][0] - pt[0], p[i][1] - pt[1]); if (d < dmin) { dmin = d; imin = i; } }
    far = Math.max(far, dmin);
    if ((imin < ia - 8 || imin > ib + 8) && dmin < 36) return null;
  }
  if (far < 45) return null;
  return { ia, ib, q, len, arc };
}

function finishShortcut(c, kind, R, vc, segMain, T) {
  const q = c.q, M = q.length;
  const x = q.map((v) => r2(v[0])), z = q.map((v) => r2(v[1]));
  x[0] = T.x[c.ia]; z[0] = T.z[c.ia]; x[M - 1] = T.x[c.ib]; z[M - 1] = T.z[c.ib];
  const seg = [], cum = [], tx = [], tz = [], nx = [], nz = [];
  let acc = 0;
  for (let i = 0; i < M; i++) {
    cum.push(r4(acc));
    if (i < M - 1) { const d = r4(Math.hypot(x[i + 1] - x[i], z[i + 1] - z[i])); seg.push(d); acc = r4(acc + d); }
    else seg.push(0);
    const a = Math.max(0, i - 1), b = Math.min(M - 1, i + 1);
    const dx = x[b] - x[a], dz = z[b] - z[a], m = Math.hypot(dx, dz);
    tx.push(r4(dx / m)); tz.push(r4(dz / m)); nx.push(r4(-dz / m)); nz.push(r4(dx / m));
  }
  const prof = speedProfile(q, seg, kind === "gravel" ? GRAVEL_V : VMAX, false).map(r2);
  let tMain = 0, tShort = 0;
  for (let i = c.ia; i < c.ib; i++) tMain += segMain[i] / vc[i];
  for (let i = 0; i < M - 1; i++) tShort += seg[i] / prof[i];
  const sc = {
    kind, ia: c.ia, ib: c.ib, sa: T.cum[c.ia], arc: r4(T.cum[c.ib] - T.cum[c.ia]), len: acc,
    width: 10, runoff: 6, x, z, seg, cum, tx, tz, nx, nz, profile: prof,
    saving: r2(tMain - tShort), // 운영진 확인용(봇 속도 기준 아낀 초)
  };
  if (kind === "gate") {
    const period = Math.round(TICK * (9 + R() * 4));
    sc.gate = { u: r2(acc * (0.45 + R() * 0.2)), period, open: Math.round(period * (0.3 + R() * 0.1)), phase: Math.floor(R() * period) };
  }
  return sc;
}

function makeShortcuts(R, p, T, vc, N) {
  // 후보를 모은 뒤 고른다: 포장+차단기 1~2개(봇 기준 지날 때마다 1초 이상 이득) + 비포장 1개(함정 — 손해)
  const cands = [];
  for (let tries = 0; tries < 2500 && cands.length < 80; tries++) {
    const c = shortcutCandidate(R, p, T, vc, N);
    if (c) cands.push(c);
  }
  const clash = (c, o) => !(c.ib + 12 < o.ia || c.ia > o.ib + 12) || c.q.some((a) => o.q.some((b) => Math.hypot(a[0] - b[0], a[1] - b[1]) < 30));
  const paved = cands.map((c) => ({ c, sc: finishShortcut(c, "gate", R, vc, T.seg, T) })).filter((o) => o.sc.saving >= 1.0).sort((a, b) => b.sc.saving - a.sc.saving);
  if (!paved.length) return null;
  const pick = [paved[0]]; // 가장 이득인 곳 = 포장 + 차단기
  const rest = cands.filter((c) => !clash(c, pick[0].c)).map((c) => ({ c, sc: finishShortcut(c, "gravel", R, vc, T.seg, T) }));
  if (!rest.length) return null;
  rest.sort((a, b) => Math.abs(a.sc.saving + 1.5) - Math.abs(b.sc.saving + 1.5)); // 비포장 = 지도로는 짧아 보이는데 실제로는 1.5초쯤 손해
  pick.push(rest[0]);
  const more = paved.find((o) => !pick.some((q) => clash(o.c, q.c))); // 자리가 있으면 차단기 하나 더
  if (more) pick.push(more);
  return pick.map((o) => o.sc).sort((a, b) => a.ia - b.ia);
}

export const SKILL = Number(process.env.P97_SKILL || 0.97);

export function makeWorld(seed) {
  for (let attempt = 0; attempt < 200; attempt++) {
    const R = rng(seed * 7919 + attempt);
    const N = 480;
    let p = resample(makeCurve(R), N);
    // 출발선을 움푹 들어간 곳(중심에서 가장 가까운 점)에 둔다 — 지름길이 결승선을 건너지 않게
    { let i0 = 0, d0 = 1e18; p.forEach((q, i) => { const d = q[0] * q[0] + q[1] * q[1]; if (d < d0) { d0 = d; i0 = i; } }); p = p.slice(i0).concat(p.slice(0, i0)); }
    // 검사: 트랙끼리 너무 가깝지 않게, 너무 급한 커브 없게
    let ok = true, minR = 1e9;
    for (let i = 0; i < N && ok; i++) {
      minR = Math.min(minR, radiusAt(p, i, N));
      for (let j = i + 40; j <= i + N - 40; j++) {
        const q = p[j % N];
        if (Math.hypot(q[0] - p[i][0], q[1] - p[i][1]) < 70) { ok = false; break; }
      }
    }
    if (!ok || minR < 22) continue;
    // 숫자 고정(브라우저·서버가 같은 값을 쓰게 반올림)
    const x = p.map((q) => r2(q[0])), z = p.map((q) => r2(q[1]));
    const seg = [], cum = [], tx = [], tz = [], nx = [], nz = [];
    let acc = 0;
    for (let i = 0; i < N; i++) {
      const j = (i + 1) % N;
      const d = Math.hypot(x[j] - x[i], z[j] - z[i]);
      cum.push(r4(acc)); seg.push(r4(d)); acc = r4(acc + r4(d));
      const a = (i - 1 + N) % N;
      const dx = x[j] - x[a], dz = z[j] - z[a], m = Math.hypot(dx, dz);
      tx.push(r4(dx / m)); tz.push(r4(dz / m));
      nx.push(r4(-dz / m)); nz.push(r4(dx / m));
    }
    const L = acc;
    // 봇 속도표: 코너 한계 속도 → 감속 거리 반영(뒤에서 앞으로)
    const vc = [];
    for (let i = 0; i < N; i++) vc.push(Math.min(VMAX, cornerSpeed(radiusAt(p, i, N, 6))));
    for (let pass = 0; pass < 3; pass++)
      for (let i = N - 1; i >= 0; i--) {
        const j = (i + 1) % N;
        vc[i] = Math.min(vc[i], Math.sqrt(vc[j] * vc[j] + 2 * 20 * seg[i]));
      }
    const profile = vc.map(r2);
    const shortcuts = makeShortcuts(R, p, { x, z, seg, cum, tx, tz, L }, vc, N);
    if (!shortcuts) continue;
    const lanes = [-3.5, 3.5, -1.5, 1.5, -4.5];
    const bots = [];
    const NB = 5;
    for (let k = 0; k < NB; k++) {
      bots.push({
        lane: lanes[k],
        skill: r4(SKILL - k * 0.012 - R() * 0.01), // 앞 격자일수록 빠르다
        accel: r2(11 + R() * 3),
        profile,
        color: Math.floor(R() * 0xffffff),
      });
    }
    return {
      seed, laps: 3, width: 16, runoff: 10, gridGap: 12, playerLane: 0,
      // 송년회 레이스의 1인칭 화자 — 기획팀 곽태환 팀장(world/characters.json)
      narrator: {
        name: "곽태환",
        title: "팀장",
        team: "기획팀",
        line: "운전은 영 소질이 없지만 1등은 하고 싶어요! 다들 괜찮죠?",
      },
      track: { x, z, seg, cum, tx, tz, nx, nz, L },
      bots, shortcuts,
      look: { hue: R(), tilt: R(), flash: 7 + R() * 6 },
    };
  }
  throw new Error("트랙 생성 실패");
}
