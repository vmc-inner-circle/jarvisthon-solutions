# /// script
# requires-python = ">=3.11"
# ///
"""p11 채점기. 종료 코드 0 PASS · 1 FAIL · 2 FORMAT.

  uv run check.py --answer answer.json --submission sub.json [--part p11|p53|p54] [--verbose]

제출은 JSON으로 읽기만 한다. --verbose는 운영 기록용 — 제출 원문은 찍지 않고 개수만 찍는다.
"""
from __future__ import annotations

import argparse
import json
import sys

PARTS = {"p11": "a", "p53": "b", "p54": "c"}  # 문항 번호(meta.parts 키) → 제출 칸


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

    answer = json.load(open(a.answer, encoding="utf-8"))
    try:
        sub = json.load(open(a.submission, encoding="utf-8-sig"))  # 윈도우 메모장·PowerShell의 BOM 허용
    except Exception:  # 깨진 JSON·너무 깊은 중첩·인코딩 — 전부 FORMAT
        fmt("JSON이 아님", a.verbose)
    if not isinstance(sub, dict):
        fmt("JSON 객체가 아님", a.verbose)

    ok = True
    for p in [PARTS[a.part]] if a.part else PARTS.values():
        if p not in sub:
            fmt(f"{p} 칸 없음", a.verbose)
        got, want = sub[p], answer[p]
        if p == "c":
            if not isinstance(got, int) or isinstance(got, bool):
                fmt("c는 정수", a.verbose)
            good = got == want
            note = f"차이 {got - want:+d}"
        else:
            if not isinstance(got, list) or not all(isinstance(x, str) for x in got):
                fmt(f"{p}는 문자열 목록", a.verbose)
            g = {x.strip().upper() for x in got}
            w = set(want)
            good = g == w
            note = f"빠짐 {len(w - g)} · 남음 {len(g - w)}"
        if a.verbose:
            print(f"{p}: {'맞음' if good else '틀림'} ({note})")
        ok &= good
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
