# /// script
# requires-python = ">=3.11"
# ///
"""p23 채점기. 종료 코드 0 PASS · 1 FAIL · 2 FORMAT.

  uv run check.py --answer answer.json --submission sub.json [--part p23|p79|p80|p81] [--verbose]

a mismatch(시공사 코드 집합) · b recognized(내역 순번 → 원) · c payment(원) · d overclaim(내역 순번 집합).
표기: 코드 대소문자·공백, 순번 `4.2.1`·`4-2-1`·` 4.2.1 `, 금액 `1,234,000원`은 같은 답. d는 시공사 코드로 내도 순번으로 바꿔 본다.
함정 카드: answer.json `_traps[]`(question·data)의 흔적이 제출에 있으면 FAIL 이유 맨 앞에 「함정에 걸림: <id>」(운영진만 본다).
  values — b에서 그 실수를 하면 나오는 공종별 금액 · keys_extra — b에 넣으면 안 되는 순번 ·
  value — c에서 그 실수를 하면 나오는 지급액 · missing/extra — a·d에서 그 실수로 빠지거나 더해지는 원소
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, norm_code, to_int  # noqa: E402

PARTS = {"p23": "mismatch", "p79": "recognized", "p80": "payment", "p81": "overclaim"}


def norm_seq(v, alias: dict) -> str:
    if isinstance(v, (dict, list)) or v is None:
        raise FormatError("내역 순번이 글자가 아님")
    s = re.sub(r"\s+", "", str(v))
    c = norm_code(s)
    if c in alias:
        return alias[c]
    s = s.replace("-", ".").strip(".")
    if not re.fullmatch(r"\d+(\.\d+){2}", s):
        raise FormatError(f"내역 순번이 아님: {v!r}")
    return ".".join(str(int(x)) for x in s.split("."))


def as_codes(v) -> frozenset:
    if not isinstance(v, list):
        raise FormatError(f"목록이 아님: {type(v).__name__}")
    if any(isinstance(x, (dict, list)) or x is None for x in v):
        raise FormatError("코드가 글자가 아님")
    return frozenset(norm_code(x) for x in v)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=list(PARTS))
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    key = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    alias = {norm_code(k): v for k, v in key.get("_grading", {}).get("alias", {}).items()}
    parts = [a.part] if a.part else list(PARTS)

    try:
        sub = load_submission(a.submission)
        got = {}
        for p in parts:
            f = PARTS[p]
            if f not in sub or sub[f] is None:
                raise FormatError(f"필수 키 없음: {f}")
            v = sub[f]
            if p == "p23":
                got[p] = as_codes(v)
            elif p == "p79":
                if not isinstance(v, dict) or not v:
                    raise FormatError("recognized가 객체가 아니거나 비어 있음")
                m = {}
                for k, x in v.items():
                    m[norm_seq(k, {})] = to_int(x)
                got[p] = m
            elif p == "p80":
                got[p] = to_int(v)
            else:
                if not isinstance(v, list):
                    raise FormatError("overclaim이 목록이 아님")
                got[p] = frozenset(norm_seq(x, alias) for x in v)
    except (FormatError, TypeError, AttributeError) as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")

    why, traps = [], []
    for p in parts:
        f, g = PARTS[p], got[p]
        if p == "p23":
            want = frozenset(norm_code(x) for x in key[f])
        elif p == "p79":
            want = dict(key[f])
        elif p == "p80":
            want = key[f]
        else:
            want = frozenset(key[f])
        if g != want:
            if p == "p79":
                bad = [k for k in want if k in g and g[k] != want[k]]
                why.append(f"p79 recognized: 순번 빠짐 {len(want.keys() - g.keys())} · 더 있음 {len(g.keys() - want.keys())} · 금액 다름 {len(bad)}/{len(want)}")
            elif p == "p80":
                why.append(f"p80 payment: {g:,} != 정답(차이 {g - want:+,})")
            else:
                why.append(f"{p} {f}: 빠짐 {len(want - g)} · 더 있음 {len(g - want)} (정답 {len(want)}개)")
        for t in key.get("_traps", []):
            if t.get("question") != p:
                continue
            h = t["data"]
            hit = False
            if p == "p79":
                hit = any(g.get(s) == v != want.get(s) for s, v in h.get("values", {}).items())
                hit |= any(s in g for s in h.get("keys_extra", []))
            elif p == "p80":
                hit = g == h["value"] != want
            else:
                norm = norm_code if p == "p23" else str
                hit = any(norm(x) in want and norm(x) not in g for x in h.get("missing", []))
                hit |= any(norm(x) in g and norm(x) not in want for x in h.get("extra", []))
            if hit:
                traps.append(t["id"])
    if why:
        why = [f"함정에 걸림: {i}" for i in dict.fromkeys(traps)] + why
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
