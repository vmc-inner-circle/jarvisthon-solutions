# /// script
# requires-python = ">=3.11"
# ///
"""p18 채점기 — exit 0 PASS · 1 FAIL · 2 FORMAT. 제출은 JSON으로 읽기만 하고, --verbose에도 제출 원문은 찍지 않는다.

  uv run check.py --answer answer.json --submission sub.json [--part p18|p70|p71] [--verbose]

a card_sales          [{store, card, amount}] — 순서 무관, 8줄 금액 전부 같아야(매장 '점'·공백·쉼표·원 허용)
b vat_supply          {세금계산서, 신용카드, 현금영수증, 배달앱} — 키 네 개, 값 전부 같아야
c unmatched_deposits  [{date, amount}] — 순서 무관, 집합이 정확히 같아야
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, norm_branch, norm_name, to_int, trap_reasons  # noqa: E402

PARTS = {"p18": "card_sales", "p70": "vat_supply", "p71": "unmatched_deposits"}
VAT_KEYS = ("세금계산서", "신용카드", "현금영수증", "배달앱")


def _date(v) -> str:
    s = re.sub(r"\s", "", str(v))
    m = re.fullmatch(r"(\d{4})[-./]?(\d{1,2})[-./]?(\d{1,2})\.?", s)
    if not m:
        raise FormatError(f"날짜가 아님: {v!r}")
    return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"


def _records(v, fields):
    if not isinstance(v, list):
        raise FormatError("목록이 아님")
    out = []
    for r in v:
        if not isinstance(r, dict):
            raise FormatError("목록 안의 값이 객체가 아님")
        out.append(tuple(f(need(r, k)) for k, f in fields))
    return out


def norm(key: str, v):
    if key == "card_sales":
        rows = _records(v, [("store", norm_branch), ("card", norm_name), ("amount", to_int)])
        d = {}
        for s, c, a in rows:
            if (s, c) in d:  # 같은 매장·카드사가 두 줄이면 형식이 아니라 틀린 답
                d[(s, c)] = None
            else:
                d[(s, c)] = a
        return d
    if key == "vat_supply":
        if not isinstance(v, dict):
            raise FormatError("vat_supply가 객체가 아님")
        return {norm_name(k): to_int(x) for k, x in v.items()}
    if key == "unmatched_deposits":
        rows = _records(v, [("date", _date), ("amount", to_int)])
        return sorted(rows)
    raise AssertionError(key)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=list(PARTS))
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    answer = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    try:
        raw = Path(a.submission).read_text(encoding="utf-8-sig")
        sub = json.loads(raw)
        if not isinstance(sub, dict):
            raise FormatError("제출 최상위가 객체가 아님")
        parts = [a.part] if a.part else list(PARTS)
        got = {PARTS[p]: norm(PARTS[p], need(sub, PARTS[p])) for p in parts}
    except FormatError as e:
        return finish([], a.verbose, fmt=f"FORMAT: {e}")
    except (ValueError, TypeError, AttributeError) as e:
        return finish([], a.verbose, fmt=f"FORMAT: 제출을 읽지 못함 ({type(e).__name__})")

    why = []
    for k, g in got.items():
        want = norm(k, answer[k])
        if g != want:
            if isinstance(want, dict):
                bad = sorted(str(x) for x in set(want) | set(g) if want.get(x) != g.get(x))
                why.append(f"{k}: 틀림 — 다른 칸 {len(bad)}개")
            else:
                why.append(f"{k}: 틀림 — 빠짐 {len(set(want) - set(g))} · 더 있음 {len(set(g) - set(want))}")
    if why:
        sub_n = {k: v for k, v in sub.items() if k in got}
        why = trap_reasons(answer, sub_n, a.part,
                           same=lambda k, want, g: norm(k, want) == norm(k, g) if k in got else False) + why
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
