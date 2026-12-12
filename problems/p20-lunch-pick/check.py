# /// script
# requires-python = ">=3.11"
# ///
"""p20 채점 — 서로 다른 식당 정확히 5곳, 모두 조건을 만족하면 PASS(정답이 여러 개인 조건 검사). 규약: docs/requirements.md §3."""
import argparse, json, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, norm_code, norm_name  # noqa: E402

PICKS = 5


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=["all", "p20"], default="all")  # 질문 하나 — 문항 번호 p20
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    by_name = {norm_name(n): i for i, n in ans["names"].items()}
    try:
        picks = need(load_submission(a.submission), "picks")
        if not isinstance(picks, list):
            raise FormatError("picks가 목록이 아님")
        ids = []
        for p in picks:
            k = norm_code(p)
            if k in ans["names"]:
                ids.append(k)
            elif norm_name(p) in by_name:
                ids.append(by_name[norm_name(p)])
            else:
                raise FormatError(f"목록에 없는 식당: {p!r}")
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    why = []
    if len(set(ids)) != PICKS:
        why.append(f"서로 다른 식당 {len(set(ids))}곳 (정확히 {PICKS}곳)")
    for i in sorted(set(ids)):
        if i not in ans["valid"]:
            hit = "함정에 걸림: " if i in ans["traps"] else ""
            why.append(f"{hit}{i} {ans['names'][i]} — {ans['why_not'][i]}")
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
