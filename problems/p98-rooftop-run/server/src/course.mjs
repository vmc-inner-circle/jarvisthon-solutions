// p98 코스 — 모든 팀이 같은 한 판을 달린다(완주 시간으로 순위를 매기므로 코스가 같아야 한다).
// 타일 문자: . 빈칸 · # 옥상 바닥 · B 실외기 · T 물탱크 · S 계단 · K 간판(떠 있는 발판)
// 행 0이 맨 위, 바닥 아래(행 H 밖)로 떨어지면 끝.

const H = 15;

export function makeCourse() {
  const cols = []; // 열마다 { top: 옥상 윗면 행 | null }
  const walkers = [];
  const drones = [];
  const lifts = [];
  const blocks = []; // [x, y, ch]
  let x = 0;

  const roof = (n, top) => { for (let i = 0; i < n; i++) cols.push({ top }); const at = x; x += n; return at; };
  const gap = (n) => { for (let i = 0; i < n; i++) cols.push({ top: null }); const at = x; x += n; return at; };
  const col = (cx, fromRow, toRow, ch) => { for (let r = fromRow; r <= toRow; r++) blocks.push([cx, r, ch]); };

  // A. 출발 옥상
  roof(16, 12);
  // B. 좁은 골목 하나, 로봇 하나
  gap(2);
  let a = roof(11, 12);
  walkers.push({ x: a + 6, y: 12, dir: -1 });
  // C. 실외기와 물탱크
  gap(3);
  a = roof(18, 11);
  col(a + 4, 9, 10, "B");
  col(a + 11, 8, 10, "T");
  col(a + 12, 8, 10, "T");
  walkers.push({ x: a + 7, y: 11, dir: 1 });
  walkers.push({ x: a + 15, y: 11, dir: -1 });
  // D. 한 층 높은 건물
  gap(3);
  roof(8, 9);
  // E. 간판 발판과 로봇 둘
  gap(2);
  a = roof(14, 11);
  for (let i = 3; i <= 8; i++) blocks.push([a + i, 7, "K"]);
  walkers.push({ x: a + 5, y: 11, dir: -1 });
  walkers.push({ x: a + 10, y: 11, dir: 1 });
  // F. 곤돌라 골목(7칸) — 기다려서 타도 되고, 최고 속도로 끝에서 뛰면 바로 건너간다
  a = gap(7);
  lifts.push({ x0: a, x1: a + 4, y: 11, w: 3, v: 16, off: 0 });
  // G. 드론 구간
  a = roof(24, 11);
  drones.push({ x: a + 6, y: 8, amp: 2, period: 96, phase: 0 });
  drones.push({ x: a + 12, y: 8, amp: 2, period: 120, phase: 40 });
  drones.push({ x: a + 18, y: 8, amp: 2, period: 80, phase: 10 });
  // H. 계단 올라 골목 건너 계단 내려가기
  a = roof(9, 11);
  for (let i = 0; i < 4; i++) col(a + 4 + i, 10 - i, 10, "S");
  gap(3);
  a = roof(10, 11);
  for (let i = 0; i < 4; i++) col(a + i, 7 + i, 10, "S");
  // I. 좁은 옥상 징검다리 + 로봇
  gap(2);
  a = roof(5, 12);
  walkers.push({ x: a + 2, y: 12, dir: 1 });
  gap(2);
  a = roof(5, 10);
  walkers.push({ x: a + 1, y: 10, dir: -1 });
  gap(3);
  roof(6, 12);
  // I2. 공사 중인 건물 — 벽(6층)은 한 번에 못 넘는다. 비계 발판을 밟고 올라간다
  gap(2);
  a = roof(20, 11);
  for (let i = 3; i <= 6; i++) blocks.push([a + i, 8, "K"]);
  for (let r = 5; r <= 10; r++) { blocks.push([a + 8, r, "T"]); blocks.push([a + 9, r, "T"]); }
  drones.push({ x: a + 12, y: 7, amp: 3, period: 110, phase: 30 });
  walkers.push({ x: a + 15, y: 11, dir: -1 });
  gap(2);
  roof(6, 12);
  // J. 넓은 골목(10칸) — 곤돌라를 타야만 건넌다
  a = gap(10);
  lifts.push({ x0: a, x1: a + 7, y: 11, w: 3, v: 24, off: 0 });
  roof(4, 11);
  gap(2);
  // L. 갈림길 — 아래 길은 로봇 넷·낮은 드론 둘, 위 간판 길은 끊긴 곳이 있지만 막는 것이 없다
  a = roof(34, 11);
  for (const [from, to] of [[3, 9], [12, 17], [20, 27]]) for (let i = from; i <= to; i++) blocks.push([a + i, 7, "K"]);
  for (const [dx, dir] of [[6, -1], [11, 1], [19, -1], [25, 1]]) walkers.push({ x: a + dx, y: 11, dir });
  drones.push({ x: a + 15, y: 9, amp: 1, period: 70, phase: 5 });
  drones.push({ x: a + 30, y: 9, amp: 1, period: 90, phase: 50 });
  // M. 곤돌라 두 대를 이어 타기 — 둘째 곤돌라와 박자가 어긋나면 한 바퀴를 기다린다
  a = gap(9);
  lifts.push({ x0: a, x1: a + 6, y: 10, w: 3, v: 16, off: 40 });
  a = roof(3, 9);
  walkers.push({ x: a + 1, y: 9, dir: 1 });
  a = gap(9);
  lifts.push({ x0: a, x1: a + 6, y: 10, w: 3, v: 12, off: 200 });
  roof(5, 11);
  // N. 드론 문 — 세 대가 엇갈려 오르내린다
  a = roof(18, 11);
  drones.push({ x: a + 4, y: 9, amp: 2, period: 60, phase: 0 });
  drones.push({ x: a + 8, y: 9, amp: 2, period: 60, phase: 20 });
  drones.push({ x: a + 12, y: 9, amp: 2, period: 60, phase: 40 });
  gap(3);
  // K. 마지막 옥상 — 로봇 하나, 깃발
  a = roof(22, 11);
  walkers.push({ x: a + 7, y: 11, dir: -1 });
  const flagX = a + 15;

  const W = cols.length;
  const rows = [];
  for (let r = 0; r < H; r++) {
    let s = "";
    for (let c = 0; c < W; c++) s += cols[c].top !== null && r >= cols[c].top ? "#" : ".";
    rows.push(s.split(""));
  }
  for (const [bx, by, ch] of blocks) rows[by][bx] = ch;

  return {
    name: "옥상 배달 1라운드",
    rows: rows.map((r) => r.join("")),
    start: { x: 2, y: 12 },
    flag: { x: flagX },
    walkers,
    drones,
    lifts,
  };
}
