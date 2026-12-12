"""문제 생성/채점 공통 유틸. 모든 데이터는 합성(가상)이다."""
from __future__ import annotations

import csv
import io
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # jarvisthon/
PROJECT = ROOT.parent                                   # 리포 루트
COMPANY = "바이브컴퍼니"

VARIANTS = ("practice", "grading")

# ---------------------------------------------------------------- 가상 데이터 풀
SURNAMES = ["김", "이", "박", "최", "정", "강", "조", "윤", "장", "임", "한", "오", "신", "서", "권"]
GIVEN = ["민준", "서연", "도윤", "지우", "하준", "서윤", "예준", "지유", "주원", "수아",
         "건우", "다은", "현우", "유진", "지호", "소민", "준서", "채원", "시우", "나윤"]
BIZ_WORDS = ["가온", "나루", "다온", "라온", "마루", "바름", "사름", "아람", "자람", "차오름",
             "하람", "온새미", "미르", "해솔", "별찬", "두레", "슬기", "참길", "포근", "새벽"]
BIZ_TAILS = ["상사", "물산", "유통", "테크", "엔지니어링", "푸드", "리빙", "스튜디오", "로지스", "파트너스"]
CITIES = ["서울시 가온구", "서울시 나루구", "경기도 다온시", "부산시 라온구", "대전시 마루구"]


def seeded(seed: int) -> random.Random:
    return random.Random(seed)


def korean_name(rng: random.Random) -> str:
    return rng.choice(SURNAMES) + rng.choice(GIVEN)


def company_name(rng: random.Random) -> str:
    return rng.choice(BIZ_WORDS) + rng.choice(BIZ_TAILS)


def biz_number(rng: random.Random) -> str:
    """과제용 **가상** 사업자번호. 체크섬 규칙도 가상이다.

    규칙: 앞 9자리 숫자 합을 10으로 나눈 나머지가 마지막(10번째) 자리.
    형식: NNN-NN-NNNNN
    """
    digits = [rng.randint(0, 9) for _ in range(9)]
    digits.append(sum(digits) % 10)
    s = "".join(str(d) for d in digits)
    return f"{s[0:3]}-{s[3:5]}-{s[5:10]}"


def biz_number_valid(num: str) -> bool:
    s = num.replace("-", "")
    if len(s) != 10 or not s.isdigit():
        return False
    return sum(int(c) for c in s[:9]) % 10 == int(s[9])


def unique_pool(rng: random.Random, maker, n: int) -> list:
    out, seen = [], set()
    while len(out) < n:
        v = maker(rng)
        if v not in seen:
            seen.add(v)
            out.append(v)
    return out


# ---------------------------------------------------------------- 파일 입출력
def write_csv(path: Path, header: list[str], rows: list[list]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow(r)


def read_csv(path: Path) -> list[dict]:
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        return [dict(r) for r in csv.DictReader(f)]


def csv_text(header: list[str], rows: list[list]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def money(n: int) -> str:
    return f"{n:,}"


# ---------------------------------------------------------------- 채점 공통
class GradeError(Exception):
    pass


def as_int(value, field: str) -> int:
    """정수 정규화. bool은 거부(bool-as-int 방지), 숫자형 문자열은 허용."""
    if isinstance(value, bool):
        raise GradeError(f"{field}: 불린은 정수가 아닙니다")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if value != int(value):
            raise GradeError(f"{field}: 정수가 아닌 소수 {value}")
        return int(value)
    if isinstance(value, str):
        s = value.strip().replace(",", "").replace("원", "").strip()
        if s.startswith("+"):
            s = s[1:]
        try:
            return int(s)
        except ValueError:
            raise GradeError(f"{field}: 정수로 해석할 수 없음 ({value!r})")
    raise GradeError(f"{field}: 정수 자리에 {type(value).__name__}")


def as_str_list(value, field: str) -> list[str]:
    """문자열 목록 정규화. 리스트 또는 쉼표구분 문자열 허용. 순서는 보존."""
    if value is None:
        raise GradeError(f"{field}: 값이 null")
    if isinstance(value, str):
        items = [x.strip() for x in value.split(",")]
    elif isinstance(value, list):
        items = []
        for x in value:
            if isinstance(x, bool) or x is None:
                raise GradeError(f"{field}: 목록에 허용되지 않는 값 {x!r}")
            if isinstance(x, (int, float)):
                x = str(int(x))
            if not isinstance(x, str):
                raise GradeError(f"{field}: 목록 항목 타입 오류 {type(x).__name__}")
            items.append(x.strip())
    else:
        raise GradeError(f"{field}: 목록 자리에 {type(value).__name__}")
    return [x for x in items if x != ""]


def normalize_period(value: str) -> str:
    """`2026Q3`, `2026년 3분기`, `2026-3Q` 표기를 `2026Q3`로 맞춘다."""
    if not isinstance(value, str):
        raise GradeError(f"대상기간: 문자열이 아님 ({type(value).__name__})")
    s = value.strip().replace(" ", "")
    patterns = (
        r"^(\d{4})Q([1-4])$",
        r"^(\d{4})년([1-4])분기$",
        r"^(\d{4})-([1-4])Q$",
    )
    for pattern in patterns:
        m = re.fullmatch(pattern, s, flags=re.IGNORECASE)
        if m:
            return f"{m.group(1)}Q{m.group(2)}"
    return s


def as_table_str(value, field: str) -> dict[str, str]:
    """문자열 키·값 표를 공백 제거 후 정규화한다."""
    if not isinstance(value, dict):
        raise GradeError(f"{field}: 객체(표)가 아님")
    out = {}
    for key, item in value.items():
        if not isinstance(key, str) or not isinstance(item, str):
            raise GradeError(f"{field}: 키와 값은 문자열이어야 함")
        out[key.strip()] = item.strip()
    return out


def as_mail_list(value, field: str) -> dict[str, tuple[str, str, tuple[str, ...]]]:
    """메일 초안 목록을 문체를 제외한 채점 필드로 정규화한다."""
    if not isinstance(value, list):
        raise GradeError(f"{field}: 목록이 아님")
    required = {"업체ID", "수신주소", "대상기간", "요청자료", "본문"}
    out = {}
    for index, item in enumerate(value):
        if not isinstance(item, dict):
            raise GradeError(f"{field}[{index}]: 객체가 아님")
        missing = required - set(item)
        if missing:
            raise GradeError(f"{field}[{index}]: 필수 키 누락 {sorted(missing)}")
        company = item["업체ID"]
        address = item["수신주소"]
        period = item["대상기간"]
        body = item["본문"]
        materials = item["요청자료"]
        if not isinstance(company, str) or not company.strip():
            raise GradeError(f"{field}[{index}].업체ID: 빈 문자열 또는 타입 오류")
        company = company.strip()
        if company in out:
            raise GradeError(f"{field}: 업체ID 중복 {company}")
        if not isinstance(address, str):
            raise GradeError(f"{field}[{index}].수신주소: 문자열이 아님")
        if not isinstance(body, str) or not body.strip():
            raise GradeError(f"{field}[{index}].본문: 비어 있음")
        if not isinstance(materials, list) or any(not isinstance(x, str) for x in materials):
            raise GradeError(f"{field}[{index}].요청자료: 문자열 목록이 아님")
        normalized_materials = tuple(sorted(x.strip() for x in materials))
        out[company] = (address.strip(), normalize_period(period), normalized_materials)
    return out


def grade_fields(submission, answer: dict, fields: list[dict]) -> dict:
    """fields: [{key, type: int|list|list_sorted|table_int|table_str|mail_list, points}]

    반환: {"score", "max_score", "passed", "details":[...]}
    """
    details = []
    score = 0
    max_score = sum(f["points"] for f in fields)

    if not isinstance(submission, dict):
        return {"score": 0, "max_score": max_score, "passed": False,
                "details": [{"key": "(전체)", "ok": False,
                             "reason": "제출물 최상위가 JSON 객체가 아님"}]}

    for f in fields:
        key, typ, pts = f["key"], f["type"], f["points"]
        exp = answer[key]
        if key not in submission:
            details.append({"key": key, "ok": False, "reason": "키 누락"})
            continue
        got = submission[key]
        try:
            if typ == "int":
                g = as_int(got, key)
                ok = (g == as_int(exp, key))
                shown = g
            elif typ == "list":
                g = as_str_list(got, key)
                ok = (g == list(exp))
                shown = g
            elif typ == "list_sorted":
                g = as_str_list(got, key)
                ok = (sorted(g) == sorted(list(exp)))
                shown = g
            elif typ == "table_int":
                if not isinstance(got, dict):
                    raise GradeError(f"{key}: 객체(표)가 아님")
                g = {str(k).strip(): as_int(v, f"{key}.{k}") for k, v in got.items()}
                e = {str(k): int(v) for k, v in exp.items()}
                ok = (g == e)
                shown = g
            elif typ == "table_str":
                g = as_table_str(got, key)
                ok = (g == as_table_str(exp, key))
                shown = g
            elif typ == "mail_list":
                g = as_mail_list(got, key)
                ok = (g == as_mail_list(exp, key))
                shown = g
            else:
                raise GradeError(f"{key}: 알 수 없는 채점 타입 {typ}")
        except GradeError as e:
            details.append({"key": key, "ok": False, "reason": str(e)})
            continue
        if ok:
            score += pts
        details.append({"key": key, "ok": ok, "points": pts if ok else 0,
                        "max_points": pts, "submitted": shown})

    return {"score": score, "max_score": max_score,
            "passed": score == max_score, "details": details}
