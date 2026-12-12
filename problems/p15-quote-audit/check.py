# /// script
# requires-python = ">=3.11"
# ///
"""p15 채점기. 종료 코드 0 PASS · 1 FAIL · 2 FORMAT.

  uv run check.py --answer answer.json --submission sub.json [--part p15|p66|p67] [--verbose]

a wrong(견적번호 집합) · b totals(견적번호 → 원) · c late(견적번호 집합). 견적번호는 대소문자·공백 무시, 금액은 to_int.
함정 카드: answer.json `_traps[].data`의 흔적이 제출에 있으면 FAIL 이유 맨 앞에 「함정에 걸림: <id>」(운영진만 본다).
  wrong_extra / wrong_missing — 그 실수를 하면 a에 더 들어가는 / 빠지는 견적번호 · totals — 그 실수를 하면 b에 나오는 금액 ·
  late_extra / late_missing — 그 실수를 하면 c에 더 들어가는 / 빠지는 견적번호
  다른 실수가 섞여 집합 전체가 함정 답과 달라도 흔적이 있으면 찍는다(풀이 시뮬이 이 줄로 함정을 센다).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, norm_code, to_int  # noqa: E402

PARTS = {"p15": "wrong", "p66": "totals", "p67": "late"}


def as_set(v) -> frozenset:
    if not isinstance(v, list):
        raise FormatError(f"목록이 아님: {type(v).__name__}")
    out = set()
    for x in v:
        if isinstance(x, (dict, list)) or x is None:
            raise FormatError("견적번호가 글자가 아님")
        out.add(norm_code(x))
    return frozenset(out)


def as_map(v) -> dict:
    if not isinstance(v, dict) or not v:
        raise FormatError("객체가 아니거나 비어 있음")
    return {norm_code(k): to_int(x) for k, x in v.items()}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=list(PARTS))
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    key = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    parts = [a.part] if a.part else list(PARTS)

    try:
        sub = load_submission(a.submission)
        got = {}
        for p in parts:
            f = PARTS[p]
            if f not in sub or sub[f] is None:
                raise FormatError(f"필수 키 없음: {f}")
            got[f] = as_map(sub[f]) if f == "totals" else as_set(sub[f])
    except (FormatError, TypeError, AttributeError) as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")

    why, traps = [], []
    for p in parts:
        f = PARTS[p]
        if f == "totals":
            want = {norm_code(k): v for k, v in key[f].items()}
            g = got[f]
            if g != want:
                bad = [k for k in want if k in g and g[k] != want[k]]
                why.append(f"{p} totals: 키 빠짐 {len(want.keys() - g.keys())} · 더 있음 {len(g.keys() - want.keys())} · 값 다름 {len(bad)}/{len(want)}")
        else:
            want = frozenset(norm_code(x) for x in key[f])
            g = got[f]
            if g != want:
                why.append(f"{p} {f}: 빠짐 {len(want - g)} · 더 있음 {len(g - want)} (정답 {len(want)}개)")
        for t in key.get("_traps", []):
            h = t.get("data", {})
            n = lambda xs: {norm_code(c) for c in xs}  # noqa: E731
            if f == "wrong" and (any(c in g and c not in want for c in n(h.get("wrong_extra", [])))
                                 or any(c not in g and c in want for c in n(h.get("wrong_missing", [])))):
                traps.append(t["id"])
            if f == "totals" and any(g.get(norm_code(c)) == v != want.get(norm_code(c)) for c, v in h.get("totals", {}).items()):
                traps.append(t["id"])
            if f == "late" and (any(c in g and c not in want for c in n(h.get("late_extra", [])))
                                or any(c not in g and c in want for c in n(h.get("late_missing", [])))):
                traps.append(t["id"])
    if why:
        why = [f"함정에 걸림: {i}" for i in dict.fromkeys(traps)] + why
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
