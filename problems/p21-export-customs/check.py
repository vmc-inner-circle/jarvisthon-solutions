# /// script
# requires-python = ">=3.11"
# ///
"""p21 채점 — 질문마다 따로(--part p21|p75|p76), 전부 정확히 같아야 PASS. 규약: docs/requirements.md §3.

  a mismatches    [{invoice_no, check}] 순서 없이 — check는 QTY·CARTONS·NET_WEIGHT·GROSS_WEIGHT
  b declared_krw  {invoice_no: 원} — 20건 모두, 값은 정수(쉼표·'원' 관대)
  c missing_docs  [{invoice_no, doc}] 순서 없이 — doc은 ING·SPF·MSDS·CPNP·JPQ·USREG·VNH·CO
송장 번호는 대소문자·공백·하이픈을 무시하고 끝 세 자리 번호로 맞춘다('VC-2611-105' · 'vc2611105' · '2611-105').
제출 원문은 찍지 않는다. --verbose(운영진)는 틀린 개수와 함정 이름만."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, norm_code, on, to_int  # noqa: E402

PARTS = ("p21", "p75", "p76")
ALIAS = {"QTY": "QTY", "QUANTITY": "QTY",
         "CARTONS": "CARTONS", "CARTON": "CARTONS", "CTN": "CARTONS", "CTNS": "CARTONS",
         "NETWEIGHT": "NET_WEIGHT", "NW": "NET_WEIGHT", "GROSSWEIGHT": "GROSS_WEIGHT", "GW": "GROSS_WEIGHT"}
DOCS = {"ING", "SPF", "MSDS", "CPNP", "JPQ", "USREG", "VNH", "CO"}


def inv(v) -> str:
    if isinstance(v, (dict, list)) or v is None:
        raise FormatError(f"송장 번호가 글자가 아님: {v!r}")
    s = re.sub(r"[^0-9A-Z]", "", norm_code(v))
    m = re.fullmatch(r"(?:VC)?(?:2611)?(\d{3})", s)
    if not m:
        raise FormatError(f"송장 번호를 읽지 못함: {v!r}")
    return m.group(1)


def check_kind(v) -> str:
    """'NET_WEIGHT' · 'net weight' · 'N.W.' · 'nw' → NET_WEIGHT."""
    if isinstance(v, (dict, list)) or v is None:
        raise FormatError(f"항목이 글자가 아님: {v!r}")
    s = re.sub(r"[^A-Z]", "", str(v).upper())
    if s not in ALIAS:
        raise FormatError(f"알 수 없는 항목: {v!r}")
    return ALIAS[s]


def doc(v) -> str:
    s = norm_code(v).replace("-", "").replace("_", "")
    if s not in DOCS:
        raise FormatError(f"알 수 없는 서류 코드: {v!r}")
    return s


def records(v, key, fn) -> frozenset:
    if not isinstance(v, list):
        raise FormatError("목록이 아님")
    out = []
    for r in v:
        if not isinstance(r, dict):
            raise FormatError("항목이 객체가 아님")
        out.append((inv(need(r, "invoice_no")), fn(need(r, key))))
    return frozenset(out)


def amounts(v) -> dict:
    if not isinstance(v, dict):
        raise FormatError("declared_krw가 객체가 아님")
    out = {}
    for k, x in v.items():
        out[inv(k)] = to_int(x)
    return out


READ = {
    "p21": ("mismatches", lambda v: records(v, "check", check_kind)),
    "p75": ("declared_krw", amounts),
    "p76": ("missing_docs", lambda v: records(v, "doc", doc)),
}


def diff(part: str, want, got) -> str:
    if part == "p75":
        miss, extra = len(want.keys() - got.keys()), len(got.keys() - want.keys())
        wrong = sum(1 for k in want.keys() & got.keys() if want[k] != got[k])
        return f"p75: 송장 빠짐 {miss} · 더 있음 {extra} · 금액 다름 {wrong}"
    return f"{part}: 빠짐 {len(want - got)} · 더 있음 {len(got - want)}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", default="all", help="p21·p75·p76 중 하나만 채점. all = 전부(운영 TC용)")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    parts = [p for p in PARTS if on(a.part, p)]
    try:
        sub = load_submission(a.submission)
        got = {p: READ[p][1](need(sub, READ[p][0])) for p in parts}
    except (FormatError, TypeError, ValueError, AttributeError) as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    why = []
    for p in parts:
        want = READ[p][1](ans[READ[p][0]])
        if want != got[p]:
            why.append(diff(p, want, got[p]))
    for t in ans.get("_traps", []):
        for p in parts:
            key, fn = READ[p]
            if key in t["answer"] and fn(t["answer"][key]) == got[p]:
                why.insert(0, f"함정에 걸림: {t['id']}")
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
