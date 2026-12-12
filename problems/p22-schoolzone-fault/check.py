# /// script
# requires-python = ">=3.11"
# ///
"""p22 채점기 — exit 0 PASS · 1 FAIL · 2 FORMAT. 제출은 읽기만 하고 원문을 찍지 않는다.

  uv run check.py --answer answer.json --submission sub.json [--part p22|p77|p78] [--verbose]

p22: results 의 case·judgment·outcome
p77: results 의 case·seconds
p78: results 의 case·speed_kmh
--part 가 없으면 세 문항을 모두 본다(run_tc). 순서는 보지 않는다.
표기: C01·c-01, SC-01·sc01, not-guilty·NOT_GUILTY, "0.535초", "32.7km/h"를 받는다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/
from jarvisthon.judge.common import (  # noqa: E402
    FormatError, finish, load_submission, need, norm_code, to_float, trap_reasons,
)

PARTS = ("p22", "p77", "p78")
FIELDS = {"p22": ("judgment", "outcome"), "p77": ("seconds",), "p78": ("speed_kmh",)}
OUTCOMES = {"GUILTY", "NOT_GUILTY", "FAULT_30_70", "FAULT_20_80"}


def canon_case(v) -> str:
    s = norm_code(v)
    m = re.fullmatch(r"C-?(\d{1,2})", s)
    if not m:
        raise FormatError("사례 번호는 C01 모양")
    return f"C{int(m.group(1)):02d}"


def canon_judgment(v) -> str:
    s = norm_code(v)
    m = re.fullmatch(r"SC-?(\d{1,2})", s)
    if not m:
        raise FormatError("판결 번호는 SC-01 모양")
    return f"SC-{int(m.group(1)):02d}"


def canon_outcome(v) -> str:
    s = norm_code(v).replace("-", "_")
    if s not in OUTCOMES:
        raise FormatError("결론 코드가 아님")
    return s


def num(v) -> float:
    if isinstance(v, str):
        s = re.sub(r"(km/h|km|㎞/h|㎞|초)$", "", v.strip()).strip()
        return to_float(s)
    return to_float(v)


def norm_value(part: str, r) -> tuple:
    """제출 기록 하나에서 그 문항이 보는 칸만 꺼내 비교 모양으로 만든다."""
    if not isinstance(r, dict):
        raise FormatError("results 항목이 객체가 아님")
    if part == "p22":
        return (canon_judgment(need(r, "judgment")), canon_outcome(need(r, "outcome")))
    if part == "p77":
        return (num(need(r, "seconds")),)
    return (num(need(r, "speed_kmh")),)


def norm_records(part: str, raw) -> tuple[dict, list[str]]:
    if not isinstance(raw, list):
        raise FormatError("results가 목록이 아님")
    out, dup = {}, []
    for r in raw:
        case = canon_case(need(r, "case"))
        val = norm_value(part, r)
        if case in out:
            dup.append(case)
        else:
            out[case] = val
    return out, dup


def grade_part(part: str, ans: dict, sub: dict) -> list[str]:
    got, dup = norm_records(part, need(sub, "results"))
    want, _ = norm_records(part, need(ans, "results"))
    why = []
    if dup:
        why.append(f"{part}: 같은 사례를 두 번 냄: {sorted(set(dup))}")
    missed = sorted(set(want) - set(got))
    extra = sorted(set(got) - set(want))
    if missed:
        why.append(f"{part}: 빠진 사례 {len(missed)}건: {missed}")
    if extra:
        why.append(f"{part}: 없는 사례를 더함 {len(extra)}건: {extra}")
    wrong = []
    for c in sorted(set(want) & set(got)):
        if want[c] != got[c]:
            fields = [name for name, w, g in zip(FIELDS[part], want[c], got[c]) if w != g]
            wrong.append(f"{c}({', '.join(fields)})")
    if wrong:
        why.append(f"{part}: 내용이 다른 사례 {len(wrong)}건: {wrong}")
    return why


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=PARTS)
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    with open(a.answer, encoding="utf-8") as f:
        ans = json.load(f)
    try:
        sub = load_submission(a.submission)
        parts = [a.part] if a.part else list(PARTS)
        reasons = []
        for part in parts:
            reasons.extend(grade_part(part, ans, sub))
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    if reasons:
        reasons = trap_reasons(ans, sub, a.part) + reasons
    return finish(reasons, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
