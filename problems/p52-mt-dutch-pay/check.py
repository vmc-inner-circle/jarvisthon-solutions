# /// script
# requires-python = ">=3.11"
# ///
"""p52 채점 — 총무를 뺀 모든 사람의 보낼 금액이 정확히 같아야 PASS. 규약: docs/requirements.md §통과 조건."""
import argparse, json, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, norm_name, to_int  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=["all", "p52"], default="all")  # 질문 하나 — 문항 번호 p52
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    try:
        t = need(load_submission(a.submission), "transfers")
        got = {norm_name(k): to_int(v) for k, v in t.items()}
    except (FormatError, AttributeError) as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    want = ans["transfers"]
    why = [f"{p} {got.get(p)} != {v}" for p, v in want.items() if got.get(p) != v]
    extra = sorted(set(got) - set(want))
    if extra:
        why.append(f"보낼 사람이 아닌데 들어감: {extra}")
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
