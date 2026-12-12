# /// script
# requires-python = ">=3.11"
# ///
"""p16 채점기. 종료 코드 0 PASS · 1 FAIL · 2 FORMAT.

  uv run check.py --answer answer.json --submission sub.json [--part p16|p68] [--verbose]

a: 위반 목록 {date, meal, child, class} — 순서 없이, 빠지거나 더 있으면 틀림. 같은 줄을 두 번 적어도 하나로 본다.
b: 날짜 목록 — 순서 없이 집합 일치.
날짜는 2027-01-05 · 2027-1-5 · 2027.01.05 · 2027/1/5 를 같게 본다. 끼니·이름·반은 공백·호칭을 무시한다.
--verbose(운영진)는 맞은 개수와 함정 이름만 찍는다 — 정답 값은 찍지 않는다. 함정은 함정 답과 똑같을 때뿐 아니라
함정이 바꾸는 줄(더해지는 줄 · 빠지는 줄)을 제출이 전부 따랐을 때도 찍는다 — 실수 두세 개가 겹친 제출도 어느 함정인지 보이게.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, norm_name, on  # noqa: E402

PARTS = {"p16": "a", "p68": "b"}  # 문항 번호(meta.parts 키) → 제출 칸
MEALS = {"오전간식", "점심", "오후간식"}


def to_date(v) -> str:
    if not isinstance(v, str):
        raise FormatError(f"날짜가 글자가 아님: {v!r}")
    m = re.fullmatch(r"\s*(\d{4})\s*[-./]\s*(\d{1,2})\s*[-./]\s*(\d{1,2})\s*\.?\s*", v)
    if not m:
        raise FormatError(f"날짜 형식이 아님: {v!r}")
    y, mo, d = map(int, m.groups())
    return f"{y:04d}-{mo:02d}-{d:02d}"


def to_meal(v) -> str:
    s = norm_name(v)
    if s not in MEALS:
        raise FormatError(f"끼니는 오전간식·점심·오후간식 중 하나: {v!r}")
    return s


def norm_a(v) -> frozenset:
    if not isinstance(v, list):
        raise FormatError("a는 목록이어야 함")
    out = set()
    for r in v:
        if not isinstance(r, dict):
            raise FormatError("a의 항목은 객체여야 함")
        for k in ("date", "meal", "child", "class"):
            if r.get(k) in (None, ""):
                raise FormatError(f"a 항목에 {k} 없음")
        out.add((to_date(r["date"]), to_meal(r["meal"]), norm_name(r["child"]), norm_name(r["class"])))
    return frozenset(out)


def norm_b(v) -> frozenset:
    if not isinstance(v, list):
        raise FormatError("b는 날짜 목록이어야 함")
    return frozenset(to_date(x) for x in v)


NORM = {"a": norm_a, "b": norm_b}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=list(PARTS), default="all")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    answer = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    try:
        sub = load_submission(a.submission)
        got = {}
        for q, p in PARTS.items():
            if on(a.part, q):
                if p not in sub or sub[p] is None:
                    raise FormatError(f"필수 키 없음: {p}")
                got[p] = NORM[p](sub[p])
    except (FormatError, TypeError, AttributeError) as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")

    why = []
    for p, g in got.items():
        want = NORM[p](answer[p])
        if g != want:
            why.append(f"{p}: 정답 {len(want)}개 중 맞음 {len(want & g)} · 빠짐 {len(want - g)} · 더 있음 {len(g - want)}")
    if why:  # 틀렸을 때만 — 함정 답과 똑같거나, 함정이 바꾸는 줄(더해지는 것·빠지는 것)을 제출이 전부 그대로 따랐으면 걸린 것
        hits = []
        for t in answer.get("_traps", []):
            for p in got:
                if p not in t["answer"] or got[p] == NORM[p](answer[p]):
                    continue
                want, trap = NORM[p](answer[p]), NORM[p](t["answer"][p])
                plus, minus = trap - want, want - trap
                if got[p] == trap or ((plus or minus) and plus <= got[p] and not (minus & got[p])):
                    hits.append(f"함정에 걸림: {t['id']}")
                    break
        why = hits + why
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
