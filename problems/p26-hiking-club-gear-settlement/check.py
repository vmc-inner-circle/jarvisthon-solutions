# /// script
# requires-python = ">=3.11"
# ///
"""p26 채점기 — exit 0 PASS · 1 FAIL · 2 FORMAT. 제출은 읽기만 하고, --verbose에 제출 원문을 찍지 않는다.

  uv run check.py --answer answer.json --submission sub.json [--part p26|p86|p87|p88] [--verbose]

회원 표기: 이름(공백·호칭 무시) · 회원번호(M07) · 같은 이름이면 연락처 끝 4자리나 (학)/(학생)·(정)/(정회원)로 가른다.
  → answer.json의 _grading.roster로 회원번호로 바꿔 비교한다. 누구인지 못 정하는 이름은 틀림(FAIL).
금액: 12345 · "12,345원" (jarvisthon.judge.common.to_int). 환급액은 음수로 적어도 크기로 본다.
사이즈: "270" · "270mm" · 270 / "xl" · "XL" · "2XL"=XXL. 품목: 등산화·신발 / 재킷·자켓·방풍재킷·바람막이.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, norm_name, to_int  # noqa: E402

PARTS = {"p26": ["fee_exempt_members", "november_fee_total"], "p86": ["mismatched_members", "correct_sizes"],
         "p87": ["members_owing", "members_refund"], "p88": ["non_member_rows", "net_shortfall_total", "vendor_net_payable"]}
ITEM = {"등산화": "등산화", "신발": "등산화", "등산신발": "등산화", "재킷": "재킷", "자켓": "재킷", "방풍재킷": "재킷",
        "방풍자켓": "재킷", "바람막이": "재킷"}


def fmt(why, verbose):
    if verbose:
        print(f"FORMAT: {why}")
    sys.exit(2)


class Who:
    def __init__(self, roster):
        self.r = roster
        self.by_id = {m["id"].upper(): m["id"] for m in roster}

    def __call__(self, v):
        """제출 표기 → 회원번호. 못 정하면 None."""
        if not isinstance(v, str):
            raise FormatError("회원 표기가 글자가 아님")
        s = v.strip()
        if s.upper() in self.by_id:
            return self.by_id[s.upper()]
        digits = re.findall(r"\d{4}", s)
        tag = " ".join(re.findall(r"\((.*?)\)", s))
        base = norm_name(re.sub(r"\(.*?\)|\d{4}|[/_\-·]", " ", s))
        c = [m for m in self.r if m["name"] == base]
        if len(c) > 1 and digits:
            c = [m for m in c if m["last4"] in digits]
        if len(c) > 1 and tag:
            if "학" in tag:
                c = [m for m in c if m["kind"] == "학생회원"]
            elif "정" in tag:
                c = [m for m in c if m["kind"] == "정회원"]
        return c[0]["id"] if len(c) == 1 else None


def size_norm(item, v):
    s = re.sub(r"\s", "", str(v)).upper()
    if item == "등산화":
        m = re.fullmatch(r"(\d{3})(MM)?", s)
        if not m:
            raise FormatError("등산화 사이즈가 숫자가 아님")
        return m.group(1)
    s = {"2XL": "XXL", "XXXL": "XXXL"}.get(s, s)
    if not re.fullmatch(r"X{0,3}[SML]", s):
        raise FormatError("재킷 사이즈 표기가 아님")
    return s


def norm(field, v, who):
    """칸 값 → 비교용 모양. 형식이 틀리면 FormatError."""
    if field == "fee_exempt_members" or field == "mismatched_members":
        if not isinstance(v, list):
            raise FormatError(f"{field}는 목록")
        ids = [who(x) for x in v]
        return ("set", tuple(sorted(map(str, ids))), len(ids) != len(set(ids)))
    if field in ("november_fee_total", "net_shortfall_total", "vendor_net_payable"):
        return to_int(v)
    if field in ("members_owing", "members_refund"):
        if not isinstance(v, dict):
            raise FormatError(f"{field}는 {{회원: 금액}} 객체")
        out = {}
        for k, x in v.items():
            out[str(who(k))] = abs(to_int(x)) if field == "members_refund" else to_int(x)
        return ("map", tuple(sorted(out.items())), len(out) != len(v))
    if field == "correct_sizes":
        if not isinstance(v, dict):
            raise FormatError("correct_sizes는 {회원: {품목: 사이즈}} 객체")
        out = {}
        for k, x in v.items():
            if not isinstance(x, dict):
                raise FormatError("correct_sizes 값은 {품목: 사이즈}")
            d = {}
            for it, sz in x.items():
                item = ITEM.get(re.sub(r"\s", "", str(it)))
                if not item:
                    raise FormatError("품목 이름을 모름")
                d[item] = size_norm(item, sz)
            out[str(who(k))] = tuple(sorted(d.items()))
        return ("map", tuple(sorted(out.items())), len(out) != len(v))
    if field == "non_member_rows":
        if not isinstance(v, list):
            raise FormatError("non_member_rows는 목록")
        rows = [to_int(x) for x in v]
        return ("set", tuple(sorted(rows)), len(rows) != len(set(rows)))
    raise FormatError(field)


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
    who = Who(answer["_grading"]["roster"])
    parts = [a.part] if a.part else list(PARTS)
    got = {}
    for part in parts:
        for f in PARTS[part]:
            if f not in sub:
                fmt(f"{f} 칸 없음", a.verbose)
            try:
                got[f] = norm(f, sub[f], who)
            except (FormatError, TypeError, ValueError) as e:
                fmt(f"{f}: {e}", a.verbose)
    ok = True
    for part in parts:
        for f in PARTS[part]:
            good = got[f] == norm(f, answer[f], who) and not (isinstance(got[f], tuple) and got[f][2])
            ok &= good
            if a.verbose:
                print(f"{part}.{f}: {'맞음' if good else '틀림'}")
        # 함정 보고 — 「함정에 걸림: id」(운영진 풀이 시뮬이 이 줄로 중급을 판정한다)
        for t in answer.get("_traps", []):
            if t.get("question", part) != part:
                continue
            try:
                hit = all(k in got and got[k] == norm(k, v, who) for k, v in t["answer"].items())
            except FormatError:
                hit = False
            if hit:
                ok = False
                if a.verbose:
                    print(f"함정에 걸림: {t['id']}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
