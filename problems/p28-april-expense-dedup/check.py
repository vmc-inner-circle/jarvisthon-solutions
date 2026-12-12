# /// script
# requires-python = ">=3.11"
# ///
"""p28 채점기 — exit 0 PASS · 1 FAIL · 2 FORMAT. 제출은 읽기만 하고, --verbose에 제출 원문을 찍지 않는다.

  uv run check.py --answer answer.json --submission sub.json [--part p28|p93|p94|p95] [--verbose]

신청ID: 대소문자·공백 무시("e-123"·"E - 123"). 목록은 순서 없이, 같은 ID를 두 번 쓰면 틀림.
금액: 12345 · "12,345원" (jarvisthon.judge.common.to_int).
직원 이름: 공백·'님'·직함(대리·과장 등) 무시.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, norm_name, to_int  # noqa: E402

PARTS = {"p28": ["canceled_claim_ids", "canceled_claim_total"], "p93": ["duplicate_by_employee", "duplicate_total"],
         "p94": ["over_limit_items", "over_limit_total"], "p95": ["orchid_claim_ids", "orchid_total"]}
TITLES = ("대리님", "과장님", "팀장님", "주임님", "사원님", "대리", "과장", "팀장", "주임", "사원", "매니저")


def fmt(why, verbose):
    if verbose:
        print(f"FORMAT: {why}")
    sys.exit(2)


def cid(v):
    if not isinstance(v, (str, int)) or isinstance(v, bool):
        raise FormatError("신청ID가 글자가 아님")
    s = re.sub(r"\s", "", str(v)).upper()
    if not re.fullmatch(r"[ET]-?\d+", s):
        raise FormatError("신청ID 모양이 아님")
    return s if "-" in s else s[0] + "-" + s[1:]


def person(v):
    s = norm_name(v)
    for t in TITLES:
        if s.endswith(t) and len(s) > len(t):
            s = s[: -len(t)]
            break
    return norm_name(s)


def norm(field, v):
    """칸 값 → 비교용 모양. 형식이 틀리면 FormatError. ("set"|"map", 값, 중복 여부)"""
    if field in ("canceled_claim_ids", "orchid_claim_ids"):
        if not isinstance(v, list):
            raise FormatError(f"{field}는 목록")
        ids = [cid(x) for x in v]
        return ("set", tuple(sorted(ids)), len(ids) != len(set(ids)))
    if field in ("duplicate_by_employee", "over_limit_items"):
        if not isinstance(v, dict):
            raise FormatError(f"{field}는 {{키: 금액}} 객체")
        key = person if field == "duplicate_by_employee" else cid
        out = {}
        for k, x in v.items():
            out[key(k)] = to_int(x)
        return ("map", tuple(sorted(out.items())), len(out) != len(v))
    return to_int(v)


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
    for part in parts:
        for f in PARTS[part]:
            if f not in sub:
                fmt(f"{f} 칸 없음", a.verbose)
            try:
                got[f] = norm(f, sub[f])
            except (FormatError, TypeError, ValueError) as e:
                fmt(f"{f}: {e}", a.verbose)
    ok = True
    for part in parts:
        for f in PARTS[part]:
            good = got[f] == norm(f, answer[f]) and not (isinstance(got[f], tuple) and got[f][2])
            ok &= good
            if a.verbose:
                print(f"{part}.{f}: {'맞음' if good else '틀림'}")
        # 함정 보고 — 「함정에 걸림: id」(운영진 풀이 시뮬이 이 줄로 중급을 판정한다)
        for t in answer.get("_traps", []):
            if t.get("question", part) != part:
                continue
            try:
                hit = all(k in got and got[k] == norm(k, v) for k, v in t["answer"].items())
            except FormatError:
                hit = False
            if hit:
                ok = False
                if a.verbose:
                    print(f"함정에 걸림: {t['id']}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
