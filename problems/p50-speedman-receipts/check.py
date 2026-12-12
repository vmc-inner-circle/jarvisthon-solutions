# /// script
# requires-python = ">=3.11"
# ///
"""p50 채점 — 경비 7개 분류 합계 정확 일치 + 판독 불가 사진 집합 일치. 규약: docs/requirements.md §통과 조건."""
import argparse, json, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, on, finish, load_submission, need, to_int  # noqa: E402

CATS = ["fuel", "repair", "gear", "parking", "telecom", "lease", "insurance"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--part", default="all", help="질문 하나만 채점(meta.parts 키). all = 전부(운영 TC용)")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    try:
        sub = load_submission(a.submission)
        P = a.part
        got = {k: to_int(need(sub, k)) for k in CATS} if on(P, "p50") else {}
        unread = {Path(str(x).strip()).name for x in need(sub, "unreadable")} if on(P, "p96") else set()
    except (FormatError, TypeError) as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    why = [f"{k} {got[k]} != {ans[k]}" for k in CATS if on(P, "p50") and got[k] != ans[k]]
    want = set(ans["unreadable"])
    if on(P, "p96") and unread != want:
        why.append(f"판독 불가 불일치 — 빠짐 {sorted(want - unread)} / 잘못 넣음 {sorted(unread - want)}")
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
