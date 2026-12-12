# /// script
# requires-python = ">=3.11"
# ///
"""p19 채점 — 질문 p19·p72·p73·p74(제출 칸 a·b·c·d)를 따로 판정한다. 종료 코드 0 PASS · 1 FAIL · 2 FORMAT. 규약: docs/requirements.md §3.

  uv run check.py --answer answer.json --submission sub.json [--part p19|p72|p73|p74] [--verbose]

a  직원별 12월 출근일수            {"VB0000": 21, ...}                      사번 → 정수, 키가 빠지거나 더 있으면 틀림
b  결재 없는 연장근무 (사번, 날짜)  [{"emp": "VB0000", "date": "2026-12-03"}]  순서 없는 집합
c  직원별 연장·야간·휴일 분         [{"emp", "overtime_min", "night_min", "holiday_min"}]  셋 다 0인 줄은 없는 것으로 본다
d  직원별 실지급액(원)             {"VB0000": 3123450, ...}                  사번 → 정수
표기: 사번 대소문자·공백, "21일"·"3,123,450원"·"180분", 날짜 2026-12-03 · 2026.12.03 · 2026/12/3 · 20261203 · 12/3 을 같게 본다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, norm_code, to_int  # noqa: E402

PARTS = {"p19": "a", "p72": "b", "p73": "c", "p74": "d"}  # 문항 번호(meta.parts 키) → 제출 칸
C_KEYS = ("overtime_min", "night_min", "holiday_min")


def to_min(v) -> int:
    if isinstance(v, str):
        v = re.sub(r"\s*분$", "", v.strip())
    return to_int(v)


def norm_date(v) -> str:
    s = str(v).strip()
    m = re.fullmatch(r"(\d{4})\s*[-./년]?\s*(\d{1,2})\s*[-./월]?\s*(\d{1,2})\s*일?", s)
    if not m:
        m2 = re.fullmatch(r"(\d{1,2})\s*[-./월]\s*(\d{1,2})\s*일?", s)
        if not m2:
            raise FormatError(f"날짜가 아님: {v!r}")
        y, mo, d = 2026, int(m2[1]), int(m2[2])
    else:
        y, mo, d = int(m[1]), int(m[2]), int(m[3])
    if not (1 <= mo <= 12 and 1 <= d <= 31):
        raise FormatError(f"날짜가 아님: {v!r}")
    return f"{y:04d}-{mo:02d}-{d:02d}"


def norm_part(p: str, v):
    if p in ("a", "d"):
        if not isinstance(v, dict) or not v:
            raise FormatError(f"{p}: 사번 → 값 객체가 아님")
        out = {}
        for k, x in v.items():
            out[norm_code(k)] = to_int(x)
        return out
    if not isinstance(v, list):
        raise FormatError(f"{p}: 목록이 아님")
    if p == "b":
        out = set()
        for r in v:
            if not isinstance(r, dict):
                raise FormatError("b: 줄이 객체가 아님")
            out.add((norm_code(need(r, "emp")), norm_date(need(r, "date"))))
        return out
    out = {}
    for r in v:
        if not isinstance(r, dict):
            raise FormatError("c: 줄이 객체가 아님")
        vals = tuple(to_min(need(r, k)) for k in C_KEYS)
        if any(vals):
            out[norm_code(need(r, "emp"))] = vals
    return out


def trace(want, trap, got) -> bool:
    """함정 답이 정답과 다른 곳이 제출에서 모두 함정 쪽인가."""
    if isinstance(want, set):
        add, rem = trap - want, want - trap
        return bool(add or rem) and add <= got and not (rem & got)
    keys = {k for k in want.keys() | trap.keys() if want.get(k) != trap.get(k)}
    return bool(keys) and all(got.get(k) == trap.get(k) for k in keys)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=list(PARTS))
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    parts = [PARTS[a.part]] if a.part else list(PARTS.values())
    try:
        sub = load_submission(a.submission)
        got = {p: norm_part(p, need(sub, p)) for p in parts}
    except (FormatError, TypeError, AttributeError) as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    why = []
    for p in parts:
        want = norm_part(p, ans[p])
        g = got[p]
        if g == want:
            continue
        for t in ans.get("_traps", []):
            if p not in t["answer"]:
                continue
            tv = norm_part(p, t["answer"][p])
            if tv == g:
                why.append(f"함정에 걸림: {t['id']} ({p})")
            elif trace(want, tv, g):  # 다른 실수와 섞였어도 이 함정이 바꾸는 칸이 모두 함정 값이면
                why.append(f"함정에 걸림: {t['id']} ({p}, 다른 차이와 섞임)")
        if p == "b":
            # 제출 쪽에만 있는 줄은 원문을 남기지 않고 건수만(운영 기록 인젝션 차단)
            why.append(f"b: 빠짐 {sorted(want - g)[:5]} / 더 있음 {len(g - want)}건")
        else:
            miss, extra = sorted(want.keys() - g.keys()), sorted(g.keys() - want.keys())
            wrong = sorted(k for k in want.keys() & g.keys() if want[k] != g[k])
            why.append(f"{p}: 키 빠짐 {miss[:5]} / 더 있음 {len(extra)}건 / 값 다름 {len(wrong)}명 {wrong[:5]}")
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
