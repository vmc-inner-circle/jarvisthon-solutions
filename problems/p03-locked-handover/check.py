# /// script
# requires-python = ">=3.11"
# ///
"""p03 채점 — 그 질문의 칸 모두 정확 일치해야 PASS(p03: 매출 합계·거래처 수 / p10: 지점명). 규약: docs/requirements.md §통과 조건."""
import argparse, json, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, on  # noqa: E402
from jarvisthon.judge.common import norm_branch, to_int  # noqa: E402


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
        total = to_int(need(sub, "total_sales")) if on(P, "p03") else None
        branch = norm_branch(need(sub, "top_receivable_branch")) if on(P, "p10") else None
        clients = to_int(need(sub, "client_count")) if on(P, "p03") else None
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    why = []
    if on(P, "p03") and total != ans["total_sales"]:
        why.append(f"total_sales {total} != {ans['total_sales']}")
    if on(P, "p10") and branch != norm_branch(ans["top_receivable_branch"]):
        why.append(f"top_receivable_branch {branch} != {ans['top_receivable_branch']}")
    if on(P, "p03") and clients != ans["client_count"]:
        why.append(f"client_count {clients} != {ans['client_count']}")
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
