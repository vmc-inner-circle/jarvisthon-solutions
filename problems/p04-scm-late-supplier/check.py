# /// script
# requires-python = ">=3.11"
# ///
"""p04 채점 — 공급사(이름 또는 ID)가 같고 지연율이 ±0.05 안이면 PASS. 규약: docs/requirements.md §통과 조건."""
import argparse, json, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, on, finish, load_submission, need  # noqa: E402
from jarvisthon.judge.common import norm_code, norm_name, to_float, to_int, trap_reasons  # noqa: E402


def same_trap(key, want, got):
    """함정 답 비교 — 공급사는 이름 표기만, 지연율은 채점 허용 오차(±0.05)와 같게."""
    if key == "supplier":
        return norm_name(want) == norm_name(got)
    return abs(to_float(want) - to_float(got)) <= 0.05


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--part", default="all", help="질문 하나만 채점(meta.parts 키). all = 전부(운영 TC용)")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    why = []
    try:
        sub = load_submission(a.submission)
        P = a.part
        sup = need(sub, "supplier") if on(P, "p04") else None
        rate = to_float(need(sub, "decoy_late_rate")) if on(P, "p41") else None
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    if on(P, "p04") and norm_name(sup) != norm_name(ans["supplier"]) and norm_code(sup) != ans["supplier_id"]:
        why.append(f"공급사 {sup!r} != {ans['supplier']!r}")
    if on(P, "p41") and abs(rate - ans["decoy_late_rate"]) > 0.05:
        why.append(f"{ans['_grading']['decoy']} 지연율 {rate} != {ans['decoy_late_rate']}")
    if why:
        why = trap_reasons(ans, sub, P, same=same_trap) + why
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
