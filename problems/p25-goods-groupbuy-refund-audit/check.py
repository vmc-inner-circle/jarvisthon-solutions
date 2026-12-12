# /// script
# requires-python = ">=3.11"
# ///
"""p25 채점기 — exit 0 PASS · 1 FAIL · 2 FORMAT. 제출은 읽기만 하고, --verbose에 제출 원문을 찍지 않는다.

  uv run check.py --answer answer.json --submission sub.json [--part p25|p83|p84|p85] [--verbose]

칸 비교
- 신청번호: 대소문자·공백·하이픈 관대("lum 187" · "LUM0187" · "0187" → "LUM-0187")
- 운송장 번호: 대소문자·공백·하이픈 관대
- 목록은 순서 없이 집합으로 — 빠지거나 더 있으면 틀림. 같은 항목 두 번도 틀림
- 금액: "12,345원" · "-1,300" 같은 글자 숫자 허용, 1원까지 같아야 함
- 번호→금액 객체는 키 집합과 값이 모두 같아야 함
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, on, to_int, trap_reasons  # noqa: E402

APP, WAYBILL, INT = "app", "waybill", "int"
PARTS = {
    "p25": {"split_application_ids": ("list", APP), "split_deposit_totals": ("map", APP)},
    "p83": {"mismatch_tracking_nos": ("list", WAYBILL), "mismatch_diffs_krw": ("map", WAYBILL)},
    "p84": {"fraud_application_ids": ("list", APP), "fraud_duplicate_amounts": ("map", APP), "fraud_total_krw": ("int", None)},
    "p85": {"underpaid_application_ids": ("list", APP), "underpaid_amounts_krw": ("map", APP), "underpaid_total_krw": ("int", None)},
}


def norm_key(v, kind):
    if not isinstance(v, (str, int)) or isinstance(v, bool):
        raise FormatError(f"번호가 글자가 아님: {type(v).__name__}")
    s = re.sub(r"[\s\-_]", "", str(v)).upper()
    if kind == APP:
        m = re.fullmatch(r"(?:LUM)?0*(\d{1,4})", s)
        if not m:
            raise FormatError("신청번호 모양이 아님")
        return f"LUM-{int(m.group(1)):04d}"
    if not re.fullmatch(r"[A-Z]{0,3}\d{4,}", s):
        raise FormatError("운송장 번호 모양이 아님")
    return s


def norm(v, spec):
    shape, kind = spec
    if shape == "int":
        return to_int(v)
    if shape == "list":
        if not isinstance(v, list):
            raise FormatError("목록이 아님")
        keys = [norm_key(x, kind) for x in v]
        return ("dup",) if len(set(keys)) != len(keys) else frozenset(keys)
    if not isinstance(v, dict):
        raise FormatError("객체({번호: 금액})가 아님")
    out = {}
    for k, x in v.items():
        nk = norm_key(k, kind)
        if nk in out:
            return ("dup",)
        out[nk] = to_int(x)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", choices=list(PARTS))
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    part = a.part or "all"
    answer = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    why = []
    try:
        sub = load_submission(a.submission)
        got = {}
        for p, fields in PARTS.items():
            if on(part, p):
                for f, spec in fields.items():
                    got[f] = norm(need(sub, f), spec)
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    specs = {f: s for fields in PARTS.values() for f, s in fields.items()}
    for f, g in got.items():
        w = norm(answer[f], specs[f])
        if g == w:
            continue
        if isinstance(w, frozenset) and isinstance(g, frozenset):
            why.append(f"{f}: 빠짐 {len(w - g)}개 · 더 넣음 {len(g - w)}개")
        elif isinstance(w, dict) and isinstance(g, dict):
            bad = sum(1 for k in w if k in g and g[k] != w[k])
            why.append(f"{f}: 빠짐 {len(w.keys() - g.keys())}개 · 더 넣음 {len(g.keys() - w.keys())}개 · 금액 다름 {bad}개")
        else:
            why.append(f"{f}: 틀림")
    if why:
        def same(k, want, val):
            return k in specs and norm(want, specs[k]) == norm(val, specs[k])
        why = trap_reasons(answer, sub, part, same=same) + why
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
