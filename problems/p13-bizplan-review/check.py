# /// script
# requires-python = ">=3.11"
# ///
"""p13 채점기 — exit 0 PASS · 1 FAIL · 2 FORMAT. 제출은 읽기만 하고, --verbose에 제출 원문을 찍지 않는다.

  uv run check.py --answer answer.json --submission sub.json [--part p13|p57|p58] [--verbose]

질문마다 레코드 목록을 순서 없이 정확히 비교한다(빠지거나 더 있으면 FAIL).
숫자는 1500000000 · "1,500,000,000원" · "15억" · "11억 8,340만 원" · "-3.2억" · "△3.2억"을 같은 값으로 읽는다.
코드(company_id·item·reason_code)는 앞뒤 빈칸·대소문자를 가리지 않는다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

REC = {"company_id": "code", "page": "int", "item": "code", "doc_value": "int", "correct_value": "int"}
PARTS = {
    "p13": ("text_mismatches", REC),
    "p57": ("chart_mismatches", REC),
    "p58": ("ineligible", {"company_id": "code", "reason_code": "code"}),
}
MULT = {"백만": 10**6, "억": 10**8, "만": 10**4, "천": 10**3, "B": 10**9, "b": 10**9, "": 1}
TOKEN = re.compile(r"(\d+(?:\.\d+)?)\s*(백만|억|만|천|B|b)?")


class FormatError(Exception):
    pass


def to_int(v) -> int:
    if isinstance(v, bool):
        raise FormatError("숫자가 아님")
    if isinstance(v, int):
        return v
    if isinstance(v, float):
        if v != int(v):
            raise FormatError("정수가 아님")
        return int(v)
    if not isinstance(v, str):
        raise FormatError("숫자가 아님")
    s = v.strip()
    neg = s.startswith(("-", "−", "△", "▲")) or (s.startswith("(") and s.endswith(")"))
    s = re.sub(r"[\s,()\-−△▲+]|원|명|곳|%|₩|KRW", "", s)
    if not s:
        raise FormatError("숫자가 아님")
    total, pos = Decimal(0), 0
    for m in TOKEN.finditer(s):
        if m.start() != pos:
            raise FormatError("숫자가 아님")
        try:
            total += Decimal(m.group(1)) * MULT[m.group(2) or ""]
        except InvalidOperation:
            raise FormatError("숫자가 아님")
        pos = m.end()
    if pos != len(s) or total != int(total):
        raise FormatError("숫자가 아님")
    return -int(total) if neg else int(total)


def to_code(v) -> str:
    if isinstance(v, (dict, list, bool)) or v is None:
        raise FormatError("코드가 아님")
    return str(v).strip().upper()


def records(v, spec) -> frozenset:
    if not isinstance(v, list):
        raise FormatError("목록이 아님")
    out = []
    for r in v:
        if not isinstance(r, dict):
            raise FormatError("레코드가 객체가 아님")
        row = []
        for k, kind in spec.items():
            if k not in r:
                raise FormatError(f"레코드에 {k} 칸 없음")
            row.append(to_int(r[k]) if kind == "int" else to_code(r[k]))
        out.append(tuple(row))
    return frozenset(out)


def fmt(why: str, verbose: bool):
    if verbose:
        print(f"FORMAT: {why}")
    sys.exit(2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=list(PARTS))
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    answer = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    try:
        sub = json.loads(Path(a.submission).read_text(encoding="utf-8-sig"))
    except Exception:
        fmt("JSON이 아님", a.verbose)
    if not isinstance(sub, dict):
        fmt("JSON 객체가 아님", a.verbose)

    parts = [a.part] if a.part else list(PARTS)
    got = {}
    for p in parts:
        field, spec = PARTS[p]
        if field not in sub:
            fmt(f"{field} 칸 없음", a.verbose)
        try:
            got[field] = records(sub[field], spec)
        except FormatError as e:
            fmt(f"{field}: {e}", a.verbose)

    ok = True
    for p in parts:
        field, spec = PARTS[p]
        want = records(answer[field], spec)
        good = want == got[field]
        ok &= good
        if a.verbose:
            print(f"{p}.{field}: {'맞음' if good else f'틀림 — 빠짐 {len(want - got[field])}건 · 더 있음 {len(got[field] - want)}건'}")
    # 함정 보고 — 「함정에 걸림: id」(운영진 풀이 시뮬이 이 줄로 판정한다). 함정 답의 칸이 모두 채점 대상일 때만 본다.
    fields = {PARTS[p][0]: PARTS[p][1] for p in parts}
    for t in answer.get("_traps", []):
        ans = t["answer"]
        if ans and all(k in fields for k in ans) and all(records(v, fields[k]) == got[k] for k, v in ans.items()):
            ok = False
            if a.verbose:
                print(f"함정에 걸림: {t['id']}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
