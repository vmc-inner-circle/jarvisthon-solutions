# /// script
# requires-python = ">=3.11"
# ///
"""p51 채점 — 본인·아이 의료비 합계 두 값이 정확히 같아야 PASS. 규약: docs/requirements.md §통과 조건."""
import argparse, json, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, to_int  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=["all", "p51"], default="all")  # 질문 하나 — 문항 번호 p51
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    try:
        sub = load_submission(a.submission)
        got = {k: to_int(need(sub, k)) for k in ("self", "child")}
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    return finish([f"{k} {got[k]} != {ans[k]}" for k in got if got[k] != ans[k]], a.verbose)


if __name__ == "__main__":
    sys.exit(main())
