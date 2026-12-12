# /// script
# requires-python = ">=3.11"
# ///
"""p99 채점 — 제출 {"file": 채운 HWPX의 base64}를 풀어 서식 칸 값을 정답과 비교한다.

- 파일이 HWPX(zip · mimetype application/hwp+zip · Contents/section0.xml)가 아니면 형식 오류.
- 칸은 라벨로 찾는다: 신고인 표는 라벨 칸 오른쪽 칸, 실적 표는 품목 행 × 머리글 열(hp:cellAddr).
  라벨·머리글·품목 이름이 사라졌거나 표가 바뀌었으면 FAIL(「서식이 바뀜」) — 빈칸만 채워야 한다.
- 글자 칸은 공백을 빼고 비교, 사업자등록번호는 000-00-00000 그대로, 전화번호는 숫자만, 보고 기간은 날짜 두 개,
  무게는 「톤」·쉼표를 떼고 0.05 안. 빈칸은 틀림(작성 방법: 0.0으로 적는다).
"""
import base64
import binascii
import io
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]
from jarvisthon.judge.common import FormatError, need, run_check  # noqa: E402

HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"
INFO_KEYS = ["상호", "사업자등록번호", "대표자", "전화번호", "사업장 소재지", "보고 기간"]
ITEMS = ["폐지", "고철", "폐플라스틱", "폐유리병", "합계"]
COLS = ["전월말 보관량(톤)", "반입량(톤)", "반출량(톤)", "월말 보관량(톤)"]


def squash(s: str) -> str:
    return re.sub(r"\s+", "", s or "")


def tables_of(blob: bytes) -> list[dict]:
    """HWPX → 표 목록. 표 = {(행, 열): (글자, 열 병합 수)}."""
    try:
        z = zipfile.ZipFile(io.BytesIO(blob))
    except zipfile.BadZipFile as e:
        raise FormatError("file이 HWPX(zip)가 아님") from e
    names = z.namelist()
    if "mimetype" not in names or z.read("mimetype").strip() != b"application/hwp+zip":
        raise FormatError("HWPX mimetype(application/hwp+zip)이 없음 — .hwp·.docx 등 다른 형식")
    secs = sorted(n for n in names if re.fullmatch(r"Contents/section\d+\.xml", n))
    if not secs:
        raise FormatError("Contents/section0.xml 없음")
    out = []
    for s in secs:
        try:
            root = ET.fromstring(z.read(s))
        except ET.ParseError as e:
            raise FormatError(f"{s} XML이 깨짐: {e}") from e
        for tbl in root.iter(f"{HP}tbl"):
            cells = {}
            for tc in tbl.iter(f"{HP}tc"):
                addr, span = tc.find(f"{HP}cellAddr"), tc.find(f"{HP}cellSpan")
                if addr is None:
                    continue
                txt = "".join(t.text or "" for t in tc.iter(f"{HP}t"))
                cs = int(span.get("colSpan", 1)) if span is not None else 1
                cells[(int(addr.get("rowAddr")), int(addr.get("colAddr")))] = (txt, cs)
            out.append(cells)
    return out


def ton(v: str):
    s = re.sub(r"[\s,]|톤|t$", "", v or "")
    try:
        return float(s)
    except ValueError:
        return None


def dates(v: str):
    return [tuple(int(x) for x in m) for m in re.findall(r"(\d{4})\D{1,3}(\d{1,2})\D{1,3}(\d{1,2})", v or "")]


def same_info(key: str, want: str, got: str) -> bool:
    if key == "사업자등록번호":
        return squash(got) == want
    if key == "전화번호":
        return re.sub(r"\D", "", got or "") == re.sub(r"\D", "", want)
    if key == "보고 기간":
        return dates(got) == dates(want)
    return squash(got).replace("㈜", "(주)") == squash(want)


def read(blob: bytes) -> tuple[dict, dict, list[str]]:
    """제출 파일 → (신고인 칸, 실적 칸, 서식 문제)."""
    info, table, broken = {}, {}, []
    tbls = tables_of(blob)
    lab = {}  # 라벨 → (표, 행, 열, 병합)
    for i, t in enumerate(tbls):
        for (r, c), (txt, cs) in t.items():
            lab.setdefault(squash(txt), (i, r, c, cs))
    for k in INFO_KEYS:
        hit = lab.get(squash(k))
        if not hit:
            broken.append(f"서식이 바뀜: 라벨 「{k}」 칸이 없음")
            continue
        i, r, c, cs = hit
        info[k] = tbls[i].get((r, c + cs), ("", 1))[0]
    hdr = lab.get("품목")
    t = tbls[hdr[0]] if hdr else None
    if t is None:
        return info, table, broken + ["서식이 바뀜: 실적 표(「품목」 머리글)가 없음"]
    _, hr, _, _ = hdr
    col = {squash(txt): c for (r, c), (txt, _) in t.items() if r == hr}
    row = {squash(txt): r for (r, c), (txt, _) in t.items() if c == 0}
    for c in COLS:
        if squash(c) not in col:
            broken.append(f"서식이 바뀜: 실적 표 머리글 「{c}」이 없음")
    for it in ITEMS:
        if it not in row:
            broken.append(f"서식이 바뀜: 실적 표 「{it}」 행이 없음")
            continue
        table[it] = {c: t.get((row[it], col[squash(c)]), ("", 1))[0] for c in COLS if squash(c) in col}
    return info, table, broken


def grade(ans: dict, sub: dict) -> list[str]:
    raw = need(sub, "file")
    if not isinstance(raw, str):
        raise FormatError("file은 base64 글자여야 함")
    raw = re.sub(r"^data:[^,]*,", "", raw.strip())
    try:
        blob = base64.b64decode(re.sub(r"\s+", "", raw), validate=True)
    except (binascii.Error, ValueError) as e:
        raise FormatError("file을 base64로 풀지 못함") from e
    info, table, reasons = read(blob)
    exp = ans["_grading"]["expect"]
    for k, want in exp["info"].items():
        if k in info and not same_info(k, want, info[k]):
            reasons.append(f"{k}: {info[k]!r} != {want!r}")
    for it, cols in exp["table"].items():
        for c, want in cols.items():
            if it not in table or c not in table[it]:
                continue
            got = table[it][c]
            g = ton(got)
            if g is None or abs(g - float(want)) > 0.05:
                reasons.append(f"{it}·{c}: {got!r} != {want}" + (" (빈칸)" if not squash(got) else ""))
    for trap in ans.get("_traps", []):  # 함정 카드 {id, question, data} — data.info·data.table 칸이 제출과 같으면 걸린 것
        d = trap.get("data", {})
        hit = all(same_info(k, v, info.get(k, "")) for k, v in d.get("info", {}).items()) and \
            all(ton(table.get(it, {}).get(c, "")) is not None and abs(ton(table[it][c]) - float(v)) < 0.05
                for it, cols in d.get("table", {}).items() for c, v in cols.items())
        if hit and reasons:
            reasons.append(f"함정에 걸림: {trap['id']}")
    return reasons


if __name__ == "__main__":
    sys.exit(run_check(grade))
