"""p102 채점 — SVG 한 장의 제목·흐름 순서·대표 음식·숫자·그림 임베드·색·출처·글자 수를 본다.

- 제출 {"svg": SVG 원문}. viewBox 1920x1080.
- 글자 위치: <text>의 x/y와 조상 <g transform="translate(...)">를 더한다.
- 숫자: 글자 덩어리 하나가 그 값과 같을 때만 인정한다(부분 문자열 통과 방지).
- 그림: <image> href의 data URI를 풀어 제공 그림의 data-dish 이름이 있는지 본다.
- 미감은 보지 않는다.
"""
import base64
import binascii
import re
import sys
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]
from jarvisthon.judge.common import FormatError, need, run_check  # noqa: E402

NUM = re.compile(r"^[0-9]+(?:\.[0-9]+)?$")
TOKEN = re.compile(r"[0-9][0-9,]*(?:\.[0-9]+)?")


def num_tokens(text: str) -> set[str]:
    return {re.sub(r",", "", t) for t in TOKEN.findall(text or "")}


def offset_of(el) -> tuple[float, float]:
    tr = el.get("transform") or ""
    m = re.search(r"translate\(\s*(-?[\d.]+)[\s,]+(-?[\d.]+)\s*\)", tr)
    return (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)


def fnum(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def collect(root):
    texts, images, colors, rects = [], [], set(), []
    root_fam = root.get("font-family") or ""

    def walk(el, ox, oy):
        dx, dy = offset_of(el)
        ox += dx; oy += dy
        for k, v in el.attrib.items():
            if k.split('}')[-1] in ("fill", "stroke") and v.startswith("#"):
                colors.add(v.lower())
        tag = el.tag.split('}')[-1]
        if tag == "rect":
            rects.append(dict(x=fnum(el.get("x")) + ox, y=fnum(el.get("y")) + oy,
                              w=fnum(el.get("width")), h=fnum(el.get("height")),
                              fill=(el.get("fill") or "").lower(), stroke=(el.get("stroke") or "").lower(),
                              rx=fnum(el.get("rx"))))
        if tag == "text":
            x = fnum(el.get("x")) + ox
            y = fnum(el.get("y")) + oy
            texts.append((x, y, "".join(el.itertext()).strip(),
                          el.get("font-family") or root_fam, el.get("font-size") or "", (el.get("fill") or "").lower()))
        if tag == "image":
            href = el.get("href") or el.get("{http://www.w3.org/1999/xlink}href") or ""
            images.append((fnum(el.get("x")) + ox, fnum(el.get("y")) + oy, href))
        for ch in el:
            walk(ch, ox, oy)

    walk(root, 0.0, 0.0)
    return texts, images, colors, rects


def decode_href(href: str) -> str:
    if not href.startswith("data:"):
        return ""
    if ";base64," in href:
        try:
            return base64.b64decode(href.split(",", 1)[1]).decode("utf-8", "ignore")
        except (binascii.Error, ValueError):
            return ""
    return urllib.parse.unquote(href.split(",", 1)[1]) if "," in href else ""


def grade(ans: dict, sub: dict):
    exp = ans["_grading"]
    svg = need(sub, "svg")
    if not isinstance(svg, str):
        raise FormatError("svg가 문자열이 아님")
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as e:
        raise FormatError(f"SVG를 XML로 읽지 못함: {e}") from e
    reasons = []
    vb = (root.get("viewBox") or "").replace(",", " ").split()
    if len(vb) != 4 or [float(x) for x in vb] != [0.0, 0.0, 1920.0, 1080.0]:
        reasons.append(f"viewBox가 1920x1080이 아님: {root.get('viewBox')}")

    texts, images, colors, rects = collect(root)
    all_text = "\n".join(t for _, _, t, *_ in texts)
    tokens = num_tokens(all_text)

    # 제목 — 위쪽 220px 안에 신년+한정식
    if not any("신년" in t and "한정식" in t and y < 220 for _, y, t, *_ in texts):
        reasons.append("제목 영역에 「신년」+「한정식」 제목 없음")
    # 대표 음식·숫자
    if exp["winner"] not in all_text:
        reasons.append(f"대표 음식 {exp['winner']} 없음")
    for key in ("score", "preference", "growth"):
        if exp[key].replace(",", "") not in tokens:
            reasons.append(f"지표 숫자 {exp[key]} 없음")
    # 흐름 네 단계 — 왼쪽에서 오른쪽, 흐름 영역 안
    pos = []
    for step in exp["steps"]:
        hits = [(x, y) for x, y, t, *_ in texts if step in t]
        if not hits:
            reasons.append(f"흐름 단계 없음: {step}")
            continue
        # 단계 글자는 제목과 정확히 같거나 그 말로 시작하고 흐름 영역 안에 있는 것을 고른다(부제의 부분 일치 방지)
        exact = [(x, y) for x, y, t, *_ in texts if t.strip() == step]
        prefixed = [(x, y) for x, y, t, *_ in texts if t.strip().startswith(step) and 250 <= y <= 750]
        in_flow = [(x, y) for x, y in hits if 250 <= y <= 750]
        x, y = min(exact or prefixed or in_flow or hits)
        if not (250 <= y <= 750):
            reasons.append(f"단계 「{step}」이 흐름 영역 밖(y={y:.0f})")
        pos.append((step, x))
    xs = [x for _, x in pos]
    if len(xs) == 4 and xs != sorted(xs):
        reasons.append("흐름 단계가 왼쪽→오른쪽 순서가 아님")
    if "→" not in all_text and "->" not in all_text:
        reasons.append("한상 구성 흐름 화살표 없음")
    # 그림 — 제공 그림 셋 이상, 대표 음식 포함, 그림 영역 안
    dishes = set()
    for x, y, href in images:
        body = decode_href(href)
        m = re.search(r'data-dish="([^"]+)"', body)
        if m:
            dishes.add(m.group(1))
            if not (200 <= y <= 900):
                reasons.append(f"그림 {m.group(1)}이 그림 영역 밖(y={y:.0f})")
    if len(dishes) < exp["min_images"]:
        reasons.append(f"제공 그림이 {len(dishes)}개뿐(최소 {exp['min_images']})")
    if exp["winner"] not in dishes:
        reasons.append(f"대표 음식 그림({exp['winner']})이 임베드되지 않음")
    # 컨셉 — 자비스 배지(오른쪽 위 임베드) + 회사명(제목 영역)
    jarvis, charts, dot_fade = [], [], False
    for x, y, href in images:
        m = re.search(r'data-asset="([^"]+)"', decode_href(href))
        if not m:
            continue
        if m.group(1).startswith("jarvis"):
            jarvis.append((m.group(1), x, y))
        elif m.group(1) == "dot-fade":
            dot_fade = True
        elif m.group(1).startswith("chart-"):
            charts.append((m.group(1), x, y))
    def in_jarvis_zone(x, y):
        return (x >= 1400 and y < 300) or (x >= 1400 and y >= 650) or (x < 320 and y < 300)
    if not jarvis:
        reasons.append("자비스 에셋이 임베드되지 않음")
    else:
        if len({n for n, _, _ in jarvis}) < exp.get("jarvis_min_distinct", 2):
            reasons.append("자비스 패밀리 에셋이 서로 다른 것으로 둘 이상 안 들어감")
        for n, x, y in jarvis:
            if not in_jarvis_zone(x, y):
                reasons.append(f"자비스 에셋({n})이 Layout 템플릿 영역 밖({x:.0f},{y:.0f})")
    if exp.get("dot_fade") and not dot_fade:
        reasons.append("도트 스트립이 임베드되지 않음")
    if len({n for n, _, _ in charts}) < exp.get("chart_min", 1):
        reasons.append("차트 에셋 샘플이 임베드되지 않음")
    for n, x, y in charts:
        if not (200 <= y <= 900):
            reasons.append(f"차트 에셋({n})이 그림 영역 밖(y={y:.0f})")
    if not any(exp.get("company", "바이브컴퍼니") in t and y < 220 for _, y, t, *_ in texts):
        reasons.append(f"제목 영역에 회사명({exp.get('company', '바이브컴퍼니')}) 없음")
    # 디자인시스템 — 표면 배경·카드 컴포넌트·KPI 밴드·글꼴
    if not any(r["w"] >= 1900 and r["h"] >= 1000 and r["fill"] == exp.get("surface", "#FFF7E8").lower() for r in rects):
        reasons.append(f"전체 배경(surface {exp.get('surface', '#FFF7E8')}) 없음")
    cards = [r for r in rects if r["fill"] == exp.get("card_fill", "#16161B").lower() and r["stroke"] == exp.get("card_stroke", "#23232A").lower() and r["rx"] >= 16]
    if len(cards) < 4:
        reasons.append(f"디자인시스템 카드가 {len(cards)}개뿐(최소 4개)")
    bands = [r for r in rects if r["fill"] == exp.get("band_fill", "#FFB020").lower() and r["w"] >= 1200 and r["h"] >= 80 and r["y"] >= 600]
    if not bands:
        reasons.append("KPI 밴드(앰버 띠)가 흐름 아래에 없음")
    score_texts = [(x, y) for x, y, t, *_ in texts if exp["score"] in num_tokens(t)]
    if not any(any(b["y"] - 10 <= y <= b["y"] + b["h"] + 10 for _, y in score_texts) for b in bands):
        reasons.append("KPI 밴드 안에 추천점수 숫자가 없음")
    fams = [fam for *_, fam, size, fill in [(x, y, t, fam, sz, fl) for x, y, t, fam, sz, fl in
             [(a, b, c, d, e, f) for a, b, c, d, e, f in texts]] if "geist" in (fam or "").lower()]
    if texts and len(fams) < len(texts) * 0.5:
        reasons.append("글꼴 Geist를 쓰는 글자가 절반 미만")
    sizes = {re.sub(r"[^0-9.]", "", sz) for *_, sz, fl in texts if sz}
    if len(sizes) < 3:
        reasons.append(f"글자 크기 위계가 {len(sizes)}가지뿐(최소 3가지)")
    # 브랜드 색
    for c in exp["colors"]:
        if c.lower() not in colors:
            reasons.append(f"브랜드 색 {c} 없음")
    # 출처 줄
    if not any("출처" in t and exp["source_file"] in t and y > 950 for _, y, t, *_ in texts):
        reasons.append("아래쪽에 출처 줄(+자료 이름) 없음")
    # 글자 수·위치
    total = sum(len(t) for _, _, t, *_ in texts)
    if total > exp["max_text_chars"]:
        reasons.append(f"글자가 {total}자 — 1분 분량({exp['max_text_chars']}자)을 넘음")
    if total == 0:
        reasons.append("글자가 없음")
    for x, y, t, *_ in texts:
        if not (-10 <= x <= 1930 and -10 <= y <= 1090):
            reasons.append(f"글자가 그림 밖: {t[:20]} ({x:.0f},{y:.0f})")
            break
    return reasons


if __name__ == "__main__":
    sys.exit(run_check(grade))
