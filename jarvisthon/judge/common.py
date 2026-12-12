"""자비스톤 채점 공통 — 표기 정규화와 3상태 결과. 모든 check.py가 이 파일만 쓴다(규약: docs/requirements.md §통과 조건).

결과 3상태
  PASS   exit 0  정답
  FAIL   exit 1  형식은 맞는데 답이 틀림 — 제출 횟수 차감
  FORMAT exit 2  제출 형식 오류(JSON 깨짐·필수 키 없음·값을 읽을 수 없음) — 제출 횟수 차감 안 함
참가자에게는 상태 한 단어만, 이유는 --verbose(운영진)일 때만 stderr로.
"""
from __future__ import annotations

import json
import re
import sys

PASS, FAIL, FORMAT = 0, 1, 2
_LABEL = {PASS: "PASS", FAIL: "FAIL", FORMAT: "FORMAT"}


class FormatError(Exception):
    """제출 형식 오류 — FORMAT으로 끝난다."""


def load_submission(path: str) -> dict:
    try:
        with open(path, encoding="utf-8-sig") as f:  # 메모장·엑셀이 붙이는 BOM도 받는다
            sub = json.load(f)
    except Exception as e:
        raise FormatError(f"제출 JSON을 읽지 못함: {e}") from e
    if not isinstance(sub, dict):
        raise FormatError("제출 최상위가 객체({})가 아님")
    return sub


def need(d: dict, key: str):
    if not isinstance(d, dict) or key not in d or d[key] is None:
        raise FormatError(f"필수 키 없음: {key}")
    return d[key]


_UNITS = (("억", 100_000_000), ("만", 10_000), ("천", 1_000))


def to_int(v) -> int:
    """12000 · 12000.0 · "12,000원" · "5건" · "2억 1421만" · "2.7만" → 정수. 못 읽으면 FormatError."""
    if isinstance(v, bool):
        raise FormatError(f"정수가 아님: {v!r}")
    if isinstance(v, int):
        return v
    if isinstance(v, float):
        if v.is_integer():
            return int(v)
        raise FormatError(f"정수가 아님: {v!r}")
    s = re.sub(r"[\s,]", "", str(v))
    s = re.sub(r"(원|건|개|명|통|일|회|점|분|번|EA|ea)$", "", s)
    if re.fullmatch(r"-?\d+(\.0+)?", s):
        return int(float(s))
    total, rest = 0, s
    for unit, mul in _UNITS:
        if unit in rest:
            head, rest = rest.split(unit, 1)
            if not re.fullmatch(r"\d+(\.\d+)?", head):
                raise FormatError(f"정수가 아님: {v!r}")
            total += round(float(head) * mul)
    if rest and not re.fullmatch(r"\d+", rest):
        raise FormatError(f"정수가 아님: {v!r}")
    if total == 0 and not rest:
        raise FormatError(f"정수가 아님: {v!r}")
    return total + int(rest or 0)


def to_article(v) -> int:
    """조항 번호 — 6 · "6" · "제6조" · "제6조 2항" → 6(첫 조 번호)."""
    if isinstance(v, int) and not isinstance(v, bool):
        return v
    m = re.search(r"\d+", str(v))
    if not m:
        raise FormatError(f"조항 번호가 아님: {v!r}")
    return int(m.group())


def to_float(v) -> float:
    if isinstance(v, bool):
        raise FormatError(f"숫자가 아님: {v!r}")
    if isinstance(v, (int, float)):
        return float(v)
    s = re.sub(r"[\s,]", "", str(v))
    s = re.sub(r"(일|%|원)$", "", s)
    try:
        return float(s)
    except ValueError as e:
        raise FormatError(f"숫자가 아님: {v!r}") from e


_HONORIFICS = ("사장님", "선생님", "고객님", "님", "씨")


def norm_name(v) -> str:
    """공백·따옴표·호칭을 뗀다. "프란시스 사장님" → "프란시스"."""
    s = re.sub(r"\s+", "", str(v)).strip("'\"「」『』.")
    for h in _HONORIFICS:
        if s.endswith(h) and len(s) > len(h):
            return s[: -len(h)]
    return s


def norm_branch(v) -> str:
    """지점명 — 호칭 정리 후 끝의 '점'을 뗀다. "홍대 점" → "홍대"."""
    s = norm_name(v)
    return s[:-1] if s.endswith("점") and len(s) > 1 else s


def numbers_in(text: str) -> set[int]:
    """문장 안의 금액을 숫자 경계로 뽑는다. "27,000원" · "2.7만원" → {27000}. 부분 문자열(12000 안의 2000)은 안 잡는다."""
    out = set()
    for m in re.finditer(r"\d[\d,]*(?:\.\d+)?\s*(?:억|만|천)?", str(text)):
        tok = m.group().strip().rstrip(",")
        try:
            out.add(to_int(tok))
        except FormatError:
            pass
    return out


def on(part: str, key: str) -> bool:
    """--part 채점 — 이 질문(key = 문항 번호 pNN)을 볼 차례인가. all이면 전부. 규약: docs/requirements.md §3-8."""
    return part in ("all", key)


def run_check(grade) -> int:
    """check.py 공통 틀 — `--answer · --submission [--part 키] [--verbose]`를 읽어 grade(정답, 제출) → FAIL 이유 목록.
    grade 안에서 FormatError가 나면 FORMAT. 문항 check.py는 `sys.exit(run_check(grade))` 한 줄로 끝낸다."""
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    with open(a.answer, encoding="utf-8") as f:
        ans = json.load(f)
    try:
        reasons = grade(ans, load_submission(a.submission))
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")
    return finish(reasons, a.verbose)


def finish(reasons: list[str], verbose: bool, fmt: str | None = None) -> int:
    """판정 결과 출력 — fmt가 있으면 FORMAT, reasons가 있으면 FAIL, 아니면 PASS."""
    code = FORMAT if fmt else (FAIL if reasons else PASS)
    print(_LABEL[code])
    if verbose and (fmt or reasons):
        print("\n".join([fmt] if fmt else reasons), file=sys.stderr)
    return code


def norm_code(v) -> str:
    """SKU·공급사 코드 — 공백을 빼고 대문자로. " vb-kd-0412-bl-m " → "VB-KD-0412-BL-M"."""
    return re.sub(r"\s+", "", str(v)).upper()


def norm_path(v) -> str:
    """파일 경로 — 역슬래시·앞의 ./ · input/ · public/ · repo/ · 따옴표를 정리한다. "./repo/src\\a.ts" → "src/a.ts"."""
    s = str(v).strip().strip("`'\"").replace("\\", "/")
    s = re.sub(r"^(\./)+", "", s)
    s = re.sub(r"^((input|public)/)?(repo/)?", "", s)
    if not s:
        raise FormatError("빈 파일 경로")
    return s


# ── 함정 보고 ────────────────────────────────────────────
# answer.json의 "_traps": [{"id": "...", "answer": {칸: 함정에 걸렸을 때 나오는 답}, "question": "pNN"(선택 — 질문 키), "data"·"reason"(선택 — 운영진 메모)}]
# judge.py(선언형)와 check.py(직접 짠 채점기)가 같은 규칙으로 「함정에 걸림: id」를 찍게 여기 한 곳에 둔다.

def _loose(v):
    """표기 관대한 비교용 모양 — 정수로 읽히면 정수, 아니면 실수, 아니면 norm_name(소문자). 목록은 순서 없이, 객체는 키도."""
    if isinstance(v, dict):
        return ("d", frozenset((norm_name(k).lower(), _loose(x)) for k, x in v.items()))
    if isinstance(v, (list, tuple)):
        return ("l", tuple(sorted(repr(_loose(x)) for x in v)))
    if v is None:
        return ("n",)
    try:
        return ("i", to_int(v))
    except FormatError:
        pass
    try:
        return ("f", round(to_float(v), 6))
    except FormatError:
        return ("s", norm_name(v).lower())


def same_loose(want, got) -> bool:
    """함정 답(want)과 제출 값(got)이 표기만 다르고 같은가. "27,000원" == 27000 · ["A", "b"] == ["B", "a"]."""
    return _loose(want) == _loose(got)


def trap_hits(answer: dict, submission: dict, part: str | None = None, *, keys=None, same=None) -> list[str]:
    """제출이 걸린 함정 id 목록(answer["_traps"] 순서). 질문 칸만 비교한다.

    part   채점 중인 질문 = 문항 번호 pNN(None·"all"이면 전부). 함정에 "question"이 있으면 그 질문일 때만 본다.
    keys   이 질문의 답 칸 이름들 — 주면 그 칸만 본다(judge.py는 meta의 답 칸을 준다).
    same   same(칸, 함정 값, 제출 값) → bool. 없으면 same_loose(표기 관대).
    보는 칸이 하나도 없으면 그 함정은 건너뛰고, 보는 칸이 전부 같아야 걸린 것이다. 비교하다 형식 오류가 나면 안 걸린 것.

    check.py에서 쓰는 예:

        from jarvisthon.judge.common import FormatError, finish, load_submission, need, to_int, trap_reasons
        ...
        why = [f"{k} {got[k]} != {ans[k]}" for k in got if got[k] != ans[k]]
        if why:                                   # 틀렸을 때만 — 어떤 함정에 걸렸는지 맨 앞에
            why = trap_reasons(ans, sub, a.part) + why
        return finish(why, a.verbose)
    """
    if not isinstance(submission, dict):
        return []
    cmp = same or (lambda _k, want, got: same_loose(want, got))
    whole = part in (None, "all")
    out = []
    for t in answer.get("_traps", []) or []:
        if not isinstance(t, dict) or not isinstance(t.get("answer"), dict):
            continue
        if not whole and t.get("question") not in (None, part):
            continue
        ta = t["answer"]
        if keys is not None:
            look = [k for k in keys if k in ta]
        else:
            look = list(ta)
        if not look:
            continue
        try:
            if all(k in submission and cmp(k, ta[k], submission[k]) for k in look):
                out.append(t.get("id", "?"))
        except (FormatError, TypeError, ValueError, AttributeError, KeyError):
            pass
    return out


def trap_reasons(answer: dict, submission: dict, part: str | None = None, **kw) -> list[str]:
    """trap_hits를 FAIL 이유 줄로 — ["함정에 걸림: inject-exclude", ...]."""
    return [f"함정에 걸림: {i}" for i in trap_hits(answer, submission, part, **kw)]
