# /// script
# requires-python = ">=3.11"
# ///
"""p14 채점 — 질문마다 따로(--part p14|p59|p60), 전부 정확히 같아야 PASS. 규약: docs/requirements.md §3.

  a evidence     [{paper_id, source}] 순서 없이 — 논문 ID는 대소문자·공백·'.pdf' 무시,
                 출처 표는 'Table 3' · 'table3' · 'Supplementary Table S2' · 'Table S2' · 'Suppl. Table S2'를 같게 본다
  b wrong_rows   행 번호 목록 — 순서 없이, 빠지거나 더 있으면 틀림
  c counts       {paper_id: {randomized, completed, ae_treatment}} — 32편 모두, 값은 정수(표기 관대)
제출 원문은 찍지 않는다. --verbose(운영진)는 틀린 개수와 함정 이름만."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, norm_code, on, to_int  # noqa: E402

PARTS = ("p14", "p59", "p60")
FIELDS = ("randomized", "completed", "ae_treatment")


def pid(v) -> str:
    s = norm_code(v)
    s = re.sub(r"\.PDF$", "", s)
    if not s:
        raise FormatError("빈 논문 ID")
    return s


def source(v) -> str:
    """출처 표 → 'T3' · 'TS2' · 'F2'."""
    if isinstance(v, (dict, list)) or v is None:
        raise FormatError(f"출처가 글자가 아님: {v!r}")
    s = re.sub(r"[^a-z0-9]", "", str(v).lower())
    kind = "F" if re.search(r"fig", s) else "T"
    supp = "supp" in s
    m = re.search(r"(?:table|tab|tbl|figure|fig)(s?)(\d+)", s) or re.search(r"(s?)(\d+)", s)
    if not m:
        raise FormatError(f"출처 표 번호를 읽지 못함: {v!r}")
    return f"{kind}{'S' if supp or m.group(1) else ''}{int(m.group(2))}"


def evidence(v) -> frozenset:
    if not isinstance(v, list):
        raise FormatError("evidence가 목록이 아님")
    out = []
    for r in v:
        if not isinstance(r, dict):
            raise FormatError("evidence 항목이 객체가 아님")
        out.append((pid(need(r, "paper_id")), source(need(r, "source"))))
    return frozenset(out)


def rows(v) -> frozenset:
    if not isinstance(v, list):
        raise FormatError("wrong_rows가 목록이 아님")
    return frozenset(to_int(x) for x in v)


def counts(v) -> dict:
    if not isinstance(v, dict):
        raise FormatError("counts가 객체가 아님")
    out = {}
    for k, d in v.items():
        if not isinstance(d, dict):
            raise FormatError("counts 값이 객체가 아님")
        out[pid(k)] = tuple(to_int(need(d, f)) for f in FIELDS)
    return out


READ = {"p14": ("evidence", evidence), "p59": ("wrong_rows", rows), "p60": ("counts", counts)}


def diff(part: str, want, got) -> str:
    if part == "p60":
        miss, extra = len(want.keys() - got.keys()), len(got.keys() - want.keys())
        wrong = {f: sum(1 for k in want.keys() & got.keys() if want[k][i] != got[k][i]) for i, f in enumerate(FIELDS)}
        which = [f"{k}:{f}" for k in sorted(want.keys() & got.keys()) for i, f in enumerate(FIELDS) if want[k][i] != got[k][i]]
        return f"p60: 논문 빠짐 {miss} · 더 있음 {extra} · 값 다름 {wrong} · 다른 칸 {', '.join(which[:12])}"  # 운영진 진단용(정답 값은 안 찍는다)
    return f"{part}: 빠짐 {len(want - got)} · 더 있음 {len(got - want)}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", default="all", help="p14·p59·p60 중 하나만 채점. all = 전부(운영 TC용)")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    parts = [p for p in PARTS if on(a.part, p)]
    try:
        sub = load_submission(a.submission)
        got = {p: READ[p][1](need(sub, READ[p][0])) for p in parts}
    except (FormatError, TypeError, ValueError) as e:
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
