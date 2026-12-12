# /// script
# requires-python = ">=3.11"
# dependencies = ["python-pptx==1.0.2"]
# ///
"""p100 채점 — 20장 발표자료(PPTX) + 차트 SVG 검증.

- 제출 {"deck": base64 PPTX, "assets": {"매출추이.svg": 원문, "채널별.svg": 원문}}
- PPTX: python-pptx로 20장·16:9·슬라이드 제목·KPI 값·출처·제안/실행 확인
- SVG: XML로 <text> 글자·값·라벨 확인. 미감은 보지 않는다.
"""
import base64
import binascii
import io
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]
from jarvisthon.judge.common import FormatError, need, run_check

IN = 914400
W16_9, H16_9 = 13.333 * IN, 7.5 * IN


def norm(s: str) -> str:
    return re.sub(r"[\s,]", "", s or "")


def has(text: str, want: str) -> bool:
    w = norm(want)
    if re.match(r"^[0-9]+(?:\.[0-9]+)?$", w):
        return any(norm(tok) == w for tok in re.findall(r"[0-9][0-9,]*(?:\.[0-9]+)?", text or ""))
    return w in norm(text)


def texts_svg(svg: str) -> tuple[str, set[str]]:
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as e:
        raise FormatError(f"SVG를 XML로 읽지 못함: {e}") from e
    text = " ".join(t for t in root.itertext() if t.strip())
    colors = {v.lower() for el in root.iter() for k, v in el.attrib.items() if k in ("fill", "stroke")}
    return text, colors


def slide_text(slide) -> str:
    return " ".join(sh.text_frame.text for sh in slide.shapes if sh.has_text_frame)


def grade(ans: dict, sub: dict):
    exp = ans["_grading"]
    deck_b64 = need(sub, "deck")
    assets = need(sub, "assets")
    if not isinstance(assets, dict):
        raise FormatError("assets가 객체가 아님")
    reasons: list[str] = []

    # --- SVG 두 장
    for name in ("매출추이.svg", "채널별.svg"):
        if name not in assets or not isinstance(assets[name], str):
            reasons.append(f"assets에 {name} 없음")
    svg = {}
    for name in ("매출추이.svg", "채널별.svg"):
        if name in assets and isinstance(assets[name], str):
            text, colors = texts_svg(assets[name])
            svg[name] = text
            for c in exp["colors"]:
                if c.lower() not in colors:
                    reasons.append(f"{name}: 브랜드 색 {c} 없음")
    if "매출추이.svg" in svg:
        for m, v in exp["monthly"].items():
            if m not in svg["매출추이.svg"] or not has(svg["매출추이.svg"], v):
                reasons.append(f"매출추이.svg: {m} {v} 없음")
    if "채널별.svg" in svg:
        if not has(svg["채널별.svg"], exp["kpi"]["q3매출"]):
            reasons.append(f"채널별.svg: 3분기 총매출 {exp['kpi']['q3매출']} 없음")
        for c, v in exp["channels"].items():
            if c not in svg["채널별.svg"]:
                reasons.append(f"채널별.svg: {c} 없음")
            if not has(svg["채널별.svg"], v):
                reasons.append(f"채널별.svg: {c} {v} 없음")

    # --- PPTX
    raw = re.sub(r"^data:[^,]*,", "", str(deck_b64).strip())
    try:
        blob = base64.b64decode(re.sub(r"\s+", "", raw), validate=True)
    except (binascii.Error, ValueError) as e:
        raise FormatError("deck을 base64로 풀지 못함") from e
    try:
        from pptx import Presentation
        prs = Presentation(io.BytesIO(blob))
    except Exception as e:
        raise FormatError(f"PPTX를 열지 못함: {e}") from e
    slides = list(prs.slides)
    if len(slides) != 20:
        reasons.append(f"슬라이드가 20장이 아님: {len(slides)}")
    if abs(prs.slide_width - W16_9) > 0.05 * IN or abs(prs.slide_height - H16_9) > 0.05 * IN:
        reasons.append(f"슬라이드 크기가 16:9가 아님: {prs.slide_width/IN:.2f}×{prs.slide_height/IN:.2f}in")
    if len(slides) != 20:
        return reasons

    # 슬라이드 제목 (20장)
    for i, slide in enumerate(slides):
        want = exp["slide_titles"][i]
        ok = any(has(slide_text(slide), want) for sh in slide.shapes if sh.has_text_frame)
        if not ok:
            reasons.append(f"{i+1}장: 제목 「{want}」 없음")

    # 1장 표지: 회사명·날짜
    if not has(slide_text(slides[0]), "바이브컴퍼니"):
        reasons.append("1장: 회사명 없음")
    if not has(slide_text(slides[0]), "2026"):
        reasons.append("1장: 2026년 표기 없음")

    # 2장 실행 요약: KPI 네 값
    k2 = exp["kpi"]
    for k, v in [("3분기 총매출", k2["q3매출"]), ("목표 달성률", k2["달성률"]), ("전분기 대비", k2["qoq"]), ("온라인 비중", k2["온라인비중"])]:
        if not has(slide_text(slides[1]), v):
            reasons.append(f"2장: KPI {k}({v}) 없음")

    # 3장 사업 개요
    if not has(slide_text(slides[2]), "바이브컴퍼니"):
        reasons.append("3장: 회사명 없음")
    if not has(slide_text(slides[2]), "마테크"):
        reasons.append("3장: 마테크 언급 없음")

    # 4장 3분기 실적 한눈에
    for k, v in [("3분기 총매출", k2["q3매출"]), ("상반기 대비", k2["상반기대비"]), ("목표 달성률", k2["달성률"])]:
        if not has(slide_text(slides[3]), v):
            reasons.append(f"4장: {k}({v}) 없음")

    # 5장 채널별 매출 구성
    for ch, v in exp["channels"].items():
        if not has(slide_text(slides[4]), v):
            reasons.append(f"5장: {ch} 매출 {v} 없음")

    # 6장 월별 매출 추이: 출처 표기
    if "출처" not in slide_text(slides[5]):
        reasons.append("6장: 출처 표기 없음")

    # 7~10장 채널별: 각 채널명 + 매출값
    channel_slides = [6, 7, 8, 9]
    channel_names = ["온라인", "백화점", "가맹점", "도매"]
    for idx, (slide_idx, ch) in enumerate(zip(channel_slides, channel_names)):
        if not has(slide_text(slides[slide_idx]), ch):
            reasons.append(f"{slide_idx+1}장: 채널명 {ch} 없음")
        if not has(slide_text(slides[slide_idx]), exp["channels"][ch]):
            reasons.append(f"{slide_idx+1}장: {ch} 매출 {exp['channels'][ch]} 없음")

    # 11장 목표 대비 실적
    for ch, v in exp["channel_rates"].items():
        if not has(slide_text(slides[10]), v):
            reasons.append(f"11장: {ch} 달성률 {v} 없음")

    # 12장 전분기 대비: QoQ 값
    if not has(slide_text(slides[11]), k2["qoq"]):
        reasons.append(f"12장: 전분기 대비 {k2['qoq']} 없음")
    if not has(slide_text(slides[11]), k2["q2매출"]):
        reasons.append(f"12장: 2분기 매출 {k2['q2매출']} 없음")

    # 13장 정정 이슈: 정정 전/후 값 + 출처
    for c in exp["corrections"]:
        for v in (c["before"], c["after"]):
            if not has(slide_text(slides[12]), v):
                reasons.append(f"13장: 정정 {c['item']} 값 {v} 없음")
    if "출처" not in slide_text(slides[12]):
        reasons.append("13장: 출처 표기 없음")

    # 14장 업계현황: 출처
    if "출처" not in slide_text(slides[13]):
        reasons.append("14장: 출처 표기 없음")
    if not has(slide_text(slides[13]), "마테크"):
        reasons.append("14장: 마테크 언급 없음")

    # 15장 경쟁사 분석: 출처
    if "출처" not in slide_text(slides[14]):
        reasons.append("15장: 출처 표기 없음")

    # 16장 경쟁사 대비: 비교 내용
    if not has(slide_text(slides[15]), "성장률"):
        reasons.append("16장: 성장률 비교 없음")

    # 17장 강점·위험
    if not has(slide_text(slides[16]), "강점"):
        reasons.append("17장: 강점 항목 없음")
    if not has(slide_text(slides[16]), "위험"):
        reasons.append("17장: 위험 항목 없음")

    # 18장 4분기 전망: 출처 + 전망값
    if "출처" not in slide_text(slides[17]):
        reasons.append("18장: 출처 표기 없음")
    if not has(slide_text(slides[17]), k2["4분기전망"]):
        reasons.append(f"18장: 4분기 전망 {k2['4분기전망']} 없음")

    # 19장 제안·전략 방향: 제안 항목
    for prop in exp["proposal"]:
        if not has(slide_text(slides[18]), prop):
            reasons.append(f"19장: 제안 {prop} 없음")

    # 20장 액션 플랜: 담당자
    for dept in exp["schedule"]:
        if not has(slide_text(slides[19]), dept):
            reasons.append(f"20장: 담당자 {dept} 없음")

    return reasons


if __name__ == "__main__":
    sys.exit(run_check(grade))
