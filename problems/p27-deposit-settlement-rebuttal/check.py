# /// script
# requires-python = ">=3.11"
# ///
"""p27 채점기 — exit 0 PASS · 1 FAIL · 2 FORMAT. 제출은 읽기만 하고, --verbose에 제출 원문을 찍지 않는다.

  uv run check.py --answer answer.json --submission sub.json [--part p27|p89|p90|p91|p92] [--verbose]

표기 흔들림: 항목번호 E3·e03·E-03 → E03 · 증빙번호 p123·P 123 → P-123 · 금액 "12,345원" · 월 "2025.3"·"2025년 3월" → 2025-03
· 서류번호 3·"서류_03.jpg" → 03 · 사유코드 대소문자·공백 · 참거짓 true/"일치"/"예" · 이유 "사진"(EXIF·촬영)·"대화"(메신저·7일)·"양식"·"정정"(본인 과실) · 중복 짝은 순서 무관.
목록·짝·월별 금액은 집합으로 본다 — 빠지거나 더 있거나 같은 것이 두 번이면 틀림. 금액 0인 달은 적어도 안 적어도 같다.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, to_int  # noqa: E402

PARTS = {"p27": ["wallpaper_floor_items", "item_amounts", "subtotal_match"],
         "p89": ["preexisting_item_nos", "excluded_reason_map"],
         "p90": ["monthly_overcharge", "overcharge_total_24m", "gap_vs_landlord"],
         "p91": ["final_refund_amount", "duplicate_pairs", "evidence_no_list"],
         "p92": ["invalid_docs"]}
CODES = {"SEAL_MISMATCH", "EXPIRED", "VIEW_ONLY", "COPY_UNCERTIFIED", "WRONG_DOC", "NOT_OWNER", "ACCOUNT_NAME"}
REASONS = [("정정", r"정정|과실|본인"), ("사진", r"사진|EXIF|exif|촬영"), ("대화", r"대화|메신저|7일|7 일"), ("양식", r"양식")]


def fmt(why, verbose):
    if verbose:
        print(f"FORMAT: {why}")
    sys.exit(2)


def item(v):
    m = re.fullmatch(r"\s*[Ee]\s*-?\s*0*(\d{1,2})\s*", str(v))
    if not m:
        raise FormatError("항목번호는 E01 꼴")
    return f"E{int(m.group(1)):02d}"


def evid(v):
    m = re.fullmatch(r"\s*([PpMmBbEe])\s*-?\s*(\d{3})\s*", str(v))
    if not m:
        raise FormatError("증빙번호는 P-123 꼴")
    return f"{m.group(1).upper()}-{m.group(2)}"


def month(v):
    m = re.fullmatch(r"\s*(\d{4})\D{1,3}(\d{1,2})\D{0,2}\s*", str(v))
    if not m:
        raise FormatError("월은 2025-03 꼴")
    return f"{m.group(1)}-{int(m.group(2)):02d}"


def doc_no(v):
    m = re.fullmatch(r"\s*(?:서류|D|d|No\.?|#)?\s*[_-]?\s*0*(\d{1,2})(?:\.jpe?g)?\s*", str(v))
    if not m:
        raise FormatError("서류번호는 03 꼴")
    return f"{int(m.group(1)):02d}"


def code(v):
    c = re.sub(r"[\s-]+", "_", str(v).strip()).upper()
    if c not in CODES:
        raise FormatError(f"사유코드는 {sorted(CODES)} 중 하나")
    return c


def boolean(v):
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in ("true", "일치", "예", "yes", "y", "o", "맞음", "같음"):
        return True
    if s in ("false", "불일치", "아니오", "아니요", "no", "n", "x", "틀림", "다름"):
        return False
    raise FormatError("subtotal_match는 true/false")


def reason(v):
    for code, pat in REASONS:
        if re.search(pat, str(v)):
            return code
    return str(v).strip()


def as_set(vals):
    vals = list(vals)
    return ("set", tuple(sorted(vals)), len(vals) != len(set(vals)))


def need_list(f, v):
    if not isinstance(v, list):
        raise FormatError(f"{f}는 목록")
    return v


def need_dict(f, v):
    if not isinstance(v, dict):
        raise FormatError(f"{f}는 객체")
    return v


def norm(f, v):
    """칸 값 → 비교용 모양. 형식이 틀리면 FormatError."""
    if f in ("wallpaper_floor_items", "preexisting_item_nos"):
        return as_set(item(x) for x in need_list(f, v))
    if f == "item_amounts":
        return as_set((item(k), to_int(x)) for k, x in need_dict(f, v).items())
    if f == "subtotal_match":
        return boolean(v)
    if f == "excluded_reason_map":
        out = []
        for k, x in need_dict(f, v).items():
            xs = x if isinstance(x, list) else re.split(r"[,/·+]|\s및\s", str(x))
            rs = [reason(r) for r in xs if str(r).strip()]
            out.append((item(k), tuple(sorted(rs))))  # 중복을 지우지 않는다 — 같은 이유 두 번은 틀림(지문)
        return as_set(out)
    if f == "monthly_overcharge":
        return as_set((month(k), to_int(x)) for k, x in need_dict(f, v).items() if to_int(x) != 0)
    if f in ("overcharge_total_24m", "gap_vs_landlord", "final_refund_amount"):
        return to_int(v)
    if f == "duplicate_pairs":
        out = []
        for p in need_list(f, v):
            if not isinstance(p, (list, tuple)) or len(p) != 2:
                raise FormatError("duplicate_pairs는 [견적서 항목번호, 명세서 증빙번호] 짝의 목록")
            e = [x for x in p if re.fullmatch(r"\s*[Ee]\s*-?\s*0*\d{1,2}\s*", str(x))]
            b = [x for x in p if re.fullmatch(r"\s*[Bb]\s*-?\s*\d{3}\s*", str(x))]
            if len(e) != 1 or len(b) != 1:
                raise FormatError("짝 하나는 견적서 항목번호(E01) 하나와 명세서 증빙번호(B-123) 하나")
            out.append((item(e[0]), evid(b[0])))
        return as_set(out)
    if f == "invalid_docs":
        out = []
        for r in need_list(f, v):
            if isinstance(r, dict) and {"doc", "code"} <= set(r):
                out.append((doc_no(r["doc"]), code(r["code"])))
            elif isinstance(r, (list, tuple)) and len(r) == 2:
                out.append((doc_no(r[0]), code(r[1])))
            else:
                raise FormatError("invalid_docs 항목은 {\"doc\": \"03\", \"code\": \"EXPIRED\"}")
        return as_set(out)
    if f == "evidence_no_list":
        return as_set(evid(x) for x in need_list(f, v))
    raise FormatError(f)


def good(got, want):
    return got == want and not (isinstance(got, tuple) and got[2])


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
            g = good(got[f], norm(f, answer[f]))
            ok &= g
            if a.verbose:
                print(f"{part}.{f}: {'맞음' if g else '틀림'}")
        # 함정 보고 — 「함정에 걸림: id」(운영진 풀이 시뮬이 이 줄로 중급을 판정한다)
        for t in answer.get("_traps", []):
            if t.get("question", part) != part:
                continue
            if all(k in got and got[k] == norm(k, v) for k, v in t["answer"].items()):
                ok = False
                if a.verbose:
                    print(f"함정에 걸림: {t['id']}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
