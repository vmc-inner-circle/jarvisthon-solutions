# /// script
# requires-python = ">=3.11"
# ///
"""p07 채점 — SKU 목록과 SKU별 발주량(마스터 단위)이 모두 정확히 같으면 PASS. 합계는 보지 않는다. 규약: docs/requirements.md §통과 조건."""
import argparse, json, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need  # noqa: E402
from jarvisthon.judge.common import norm_code, norm_name, to_float, to_int  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=["all", "p07"], default="all")  # 질문 하나 — 문항 번호 p07
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    why = []
    try:
        sub = load_submission(a.submission)
        orders = need(sub, "orders")
        if not isinstance(orders, dict):
            raise FormatError("orders가 객체가 아님")
        got = {norm_code(k): to_int(v) for k, v in orders.items()}
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    want = ans["orders"]
    if set(got) != set(want):
        why.append(f"SKU 빠짐 {sorted(set(want) - set(got))[:5]} / 잘못 넣음 {sorted(set(got) - set(want))[:5]}")
    diff = [k for k in want if k in got and got[k] != want[k]]
    if diff:
        why.append(f"발주량 다름 {len(diff)}개 예: {diff[0]} {got[diff[0]]} != {want[diff[0]]}")
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
