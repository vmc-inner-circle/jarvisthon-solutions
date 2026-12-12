# /// script
# requires-python = ">=3.11"
# ///
"""p12 채점기. 종료 코드 0 PASS · 1 FAIL · 2 FORMAT.

  uv run check.py --answer answer.json --submission sub.json [--part p12] [--verbose]

제출은 JSON으로 읽기만 한다. --verbose는 운영 기록용 — 제출 원문은 찍지 않고 맞은 날·틀린 날 개수만 찍는다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

PARTS = {"p12": "a"}  # 문항 번호(meta.parts 키) → 제출 칸
PGS = ("가나페이", "다라PG", "마바결제")
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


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
        sub = json.load(open(a.submission, encoding="utf-8-sig"))  # 윈도우 BOM 허용
    except Exception:  # 깨진 JSON·너무 깊은 중첩·인코딩 — 전부 FORMAT
        fmt("JSON이 아님", a.verbose)
    if not isinstance(sub, dict):
        fmt("JSON 객체가 아님", a.verbose)

    ok = True
    for p in [PARTS[a.part]] if a.part else PARTS.values():
        got = sub.get(p)
        if not isinstance(got, dict) or not got:
            fmt(f"{p} 칸이 없거나 빈 객체", a.verbose)
        for pg, book in got.items():
            if not isinstance(book, dict) or not book:
                fmt(f"{p}/{pg}: 날짜별 객체가 아니거나 비어 있음", a.verbose)
            for k, v in book.items():
                if not DAY.match(k) or not isinstance(v, int) or isinstance(v, bool):
                    fmt(f"{p}/{pg}: 날짜 'YYYY-MM-DD' → 정수 아님", a.verbose)
        want = answer[p]
        if set(got) != set(PGS):
            # PG 이름이 틀리거나 빠지거나 더 있으면 틀린 답이다(한 PG만 낸 제출 포함).
            if a.verbose:
                print(f"{p}: 틀림 (낸 PG {sorted(got)} · 정답 PG {list(PGS)})")
            ok = False
            continue
        good = got == want
        if a.verbose:
            for pg in PGS:
                right = sum(1 for k, v in got[pg].items() if want[pg].get(k) == v)
                print(f"{p}/{pg}: {'맞음' if got[pg] == want[pg] else '틀림'} (맞은 날 {right}/{len(want[pg])} · 낸 날 {len(got[pg])})")
        ok &= good
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
