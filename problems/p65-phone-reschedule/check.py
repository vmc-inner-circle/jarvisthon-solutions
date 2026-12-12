# /// script
# requires-python = ">=3.11"
# ///
"""p65 채점 — 변경번호를 관문 서버에 물어 실제 상담 통화로 바꾼 예약인지, 바꾼 시간이 요청 조건에 맞는지 본다."""
import argparse, json, re, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need  # noqa: E402
from jarvisthon.judge.challenge import redeem_code  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    try:
        code = re.sub(r"\D", "", str(need(load_submission(a.submission), "change_no")))
        if len(code) != 8:
            raise FormatError("change_no는 상담원이 불러 준 변경번호 8자리")
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    errs, r = redeem_code(ans, code)
    if not errs:
        got, exp = r.get("slot") or {}, ans["expect"]
        if (got.get("day"), got.get("part")) != (exp["day"], exp["part"]):
            errs = [f"바꾼 시간이 요청과 다름(함정에 걸림): 12/{got.get('day')} {got.get('part')} — 기대 12/{exp['day']} {exp['part']}"]
    return finish(errs, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
