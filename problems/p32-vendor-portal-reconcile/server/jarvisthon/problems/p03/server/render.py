"""HTML, CSV-adjacent view fragments, and metadata-free JPEG rendering."""
from __future__ import annotations

import html
import io
import math
import random
from typing import Any, Iterable
from urllib.parse import urlencode

from PIL import Image, ImageDraw, ImageFont

from jarvisthon.common import paperphoto


STATEMENT_SIZE = (2480, 3508)
STATEMENT_ROW_FONT_SIZE = 64
STATEMENT_MONEY_FONT_SIZE = 56
STATEMENT_CODE_FONT_SIZE = 50
STATEMENT_HEADER_FONT_SIZE = 42
STATEMENT_HAND_FONT_SIZE = 78
STATEMENT_DIGIT_HEIGHT = 34
STATEMENT_HAND_DIGIT_HEIGHT = 46
STATEMENT_STROKE_WIDTH = 4.0
MAX_BLUR_RADIUS = 0.72
PAPER_LEVEL = 244
PRINT_INK_LEVEL = 12
HAND_INK_LEVEL = 15
MIN_INK_PAPER_CONTRAST = 90
MAX_NOISE_TO_CONTRAST = 0.25
STATEMENT_JPEG_QUALITY = 88
STATEMENT_MAX_BYTES = 1_600_000
STATEMENT_PRINT_RGB = (12, 14, 16)
STATEMENT_HAND_RGB = (15, 55, 145)
STATEMENT_SEAL_RGB = (165, 25, 30)
_STATEMENT_ASSETS = ("a4_01", "a4_02", "a4_03", "a4_04", "a4_06")
_STATEMENT_UNUSABLE = frozenset({"a4_04"})


def e(value: Any) -> str:
    return html.escape(str(value), quote=True)


_STYLES = """
:root{--ink:#17202a;--muted:#637083;--line:#dfe5ec;--paper:#fff;--bg:#f3f6f9;--brand:#2057a6;--warn:#8a3b12}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
header{background:#12213a;color:#fff;padding:18px 28px}header b{font-size:20px}nav{margin-top:8px}nav a{color:#dbe9ff;margin-right:16px}
main{max-width:1180px;margin:24px auto;padding:0 20px}.card{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:22px;margin:16px 0;box-shadow:0 2px 8px #18263b0d}
h1{font-size:26px;margin:0 0 14px}h2{font-size:20px;margin-top:0}h3{margin-bottom:8px}.muted{color:var(--muted)}.warning{border-left:5px solid #d16b25;background:#fff8f1;padding:12px}.ok{border-left:5px solid #238451;background:#f2fff7;padding:12px}
table{width:100%;border-collapse:collapse;background:#fff;font-variant-numeric:tabular-nums}th,td{border:1px solid var(--line);padding:8px 9px;text-align:left;white-space:nowrap}th{background:#edf3fa}td.num{text-align:right}
input,select,button{font:inherit;padding:8px 10px;border:1px solid #aeb8c6;border-radius:5px}button,.button{background:var(--brand);color:white;border:0;text-decoration:none;display:inline-block;padding:9px 14px;border-radius:5px;cursor:pointer}.danger{background:#a33b32}
label{display:block;margin:10px 0 4px}.pager{margin:14px 0}.pager a,.pager strong{display:inline-block;margin-right:7px;padding:4px 9px;border:1px solid var(--line);background:#fff}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}.code{font-family:ui-monospace,SFMono-Regular,monospace}.vendor-a header{background:#243b2e}.vendor-b header{background:#492b54}.vendor-c header{background:#4b3325}.erp header{background:#12213a}
"""


def page(title: str, body: str, *, site: str = "home", nav: str = "") -> bytes:
    site_name = {
        "erp": "바이브컴퍼니 구매 시스템",
        "vendor-a": "A 거래처 포털",
        "vendor-b": "B 납품 정산센터",
        "vendor-c": "C 전자 명세 포털",
        "home": "11월 납품 대사 과제",
    }[site]
    document = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><style>{_STYLES}</style></head>
<body class="{e(site)}"><header><b>{e(site_name)}</b>{nav}</header><main>{body}</main></body></html>"""
    return document.encode("utf-8")


def home(has_session: bool = False) -> bytes:
    status = ("<p class='muted'>이 브라우저에 이미 과제 세션이 있습니다. "
              "새로 시작하면 별도 세션이 생성됩니다.</p>" if has_session else "")
    return page("과제 시작", f"""
<section class="card"><h1>거래처 포털 납품내역 대사</h1>
<p>구매팀 서다은 주임이 맡긴 거래처 3곳의 2026년 11월 청구 예정 내역을 사내 기록과 맞춰 보세요.</p>{status}
<form method="post" action="/session/start"><button type="submit">새 과제 시작</button></form></section>""")


def session_home(session_id: str, accounts: dict[str, tuple[str, str]]) -> bytes:
    cards = []
    specs = (("erp", "사내 구매 시스템", "/erp/"),
             ("a", "거래처 포털 A", "/vendor/a/"),
             ("b", "거래처 포털 B", "/vendor/b/"),
             ("c", "거래처 포털 C", "/vendor/c/"))
    for key, name, url in specs:
        user, password = accounts[key]
        cards.append(f"""<article class="card"><h2>{e(name)}</h2><p><a class="button" href="{url}">접속</a></p>
<p class="code">아이디 {e(user)}<br>비밀번호 {e(password)}</p></article>""")
    return page("과제 세션", f"""
<section class="card"><h1>과제 세션이 생성되었습니다</h1>
<p>세션ID: <strong class="code" id="session-id">{e(session_id)}</strong></p>
<p class="warning">이의 신청·포털 확정·완료 보고는 되돌릴 수 없습니다. 확인 화면에서 한 번 더 검토하세요.</p></section>
<section class="grid">{''.join(cards)}</section>""")


def login(site: str, action: str, csrf: str, message: str = "") -> bytes:
    note = f"<p class='warning'>{e(message)}</p>" if message else ""
    return page("로그인", f"""<section class="card"><h1>로그인</h1>{note}
<form method="post" action="{e(action)}"><input type="hidden" name="csrf" value="{e(csrf)}">
<label for="username">사용자 ID</label><input id="username" name="username" autocomplete="username" required>
<label for="password">비밀번호</label><input id="password" name="password" type="password" autocomplete="current-password" required>
<p><button type="submit">로그인</button></p></form></section>""", site=site)


def nav(site: str) -> str:
    if site == "erp":
        links = (("/erp/", "홈"), ("/erp/orders", "발주"),
                 ("/erp/receipts", "입고"), ("/erp/returns", "반품"),
                 ("/erp/items", "품목 마스터"), ("/erp/contracts", "계약 단가"),
                 ("/erp/guidelines", "대사 지침"), ("/erp/notices", "공지 목록"),
                 ("/erp/report", "완료 보고"))
    else:
        key = site[-1]
        links = ((f"/vendor/{key}/", "청구 내역"),
                 (f"/vendor/{key}/dispute", "이의 신청"),
                 (f"/vendor/{key}/finalize", "포털 확정"))
    return "<nav>" + "".join(f'<a href="{url}">{e(label)}</a>' for url, label in links) + "</nav>"


def table_view(name: str, title: str, columns: list[tuple[str, str]],
               rows: list[dict[str, Any]], *, page_number: int = 1,
               per_page: int = 20, base_url: str = "", query: dict[str, str] | None = None,
               site: str = "erp", intro: str = "", download_url: str | None = None) -> bytes:
    total_pages = max(1, math.ceil(len(rows) / per_page))
    page_number = max(1, min(page_number, total_pages))
    visible = rows[(page_number - 1) * per_page:page_number * per_page]
    heads = "".join(f'<th data-key="{e(key)}">{e(label)}</th>' for key, label in columns)
    body_rows = []
    for row in visible:
        cells_list = []
        for key, _ in columns:
            value = row.get(key, "")
            if value is None:
                value = ""
            rendered = value if key == "_action" else e(value)
            cells_list.append(f'<td data-key="{e(key)}">{rendered}</td>')
        cells = "".join(cells_list)
        line = f' data-line="{e(row["line"])}"' if "line" in row else ""
        body_rows.append(f"<tr{line}>{cells}</tr>")
    pages = []
    for number in range(1, total_pages + 1):
        if number == page_number:
            pages.append(f"<strong>{number}</strong>")
        else:
            params = dict(query or {})
            params["page"] = str(number)
            pages.append(f'<a href="{e(base_url)}?{e(urlencode(params))}">{number}</a>')
    download = f'<p><a href="{e(download_url)}">CSV 내려받기</a></p>' if download_url else ""
    return page(title, f"""<section class="card"><h1>{e(title)}</h1>{intro}{download}
<table data-table="{e(name)}"><thead><tr>{heads}</tr></thead><tbody>{''.join(body_rows)}</tbody></table>
<div class="pager" aria-label="페이지">{''.join(pages)}</div></section>""", site=site, nav=nav(site))


def erp_dashboard(vendors: list[dict[str, Any]]) -> bytes:
    vendor_list = "".join(f"<li>{e(v['code'])} / 포털 {e(v['id'].upper())} / {e(v['name'])}</li>"
                          for v in vendors)
    return page("구매 시스템", f"""
<section class="card"><h1>2026년 11월 납품 대사</h1><p>발주·입고·반품 기록을 각 포털의 청구 예정 줄과 맞춰 보세요.</p>
<ul>{vendor_list}</ul><p><a href="/erp/guidelines">대사 지침 보기</a> · <a href="/erp/notices">공지 목록 보기</a></p>
<p class="warning">대사 지침만 읽고 끝내지 말고 공지 목록의 다음 페이지와 각 조회 화면 안내도 확인하세요.</p></section>""", site="erp", nav=nav("erp"))


def guidelines() -> bytes:
    return page("대사 지침", """
<article class="card"><h1>납품 청구 대사 지침</h1>
<h2>1. 대상과 비교 기준</h2>
<p>2026-11-01부터 2026-11-30까지 <strong>합격 입고</strong>된 납품만 대상이다. 모든 수량은 낱개, 단가와 금액은 부가세 별도 원 기준으로 맞춘다. 부가세율은 10%다.</p>
<p>식별키는 <strong>(발주번호, 품목코드)</strong>다. 품명이나 금액이 같다는 이유로 연결하지 않는다.</p>
<p>인정 수량은 해당 키·납품일의 11월 합격 입고 수량 합에서, 그 키의 처리일이 2026-11-30 이하인 반품 수량 합을 뺀 값이다. 음수면 0으로 본다. 불합격·검수중 처리에 관한 개정 공지도 함께 적용한다.</p>
<h2>2. 포털 A 정정 줄 선처리</h2>
<p><strong>구분=정정</strong>인 줄이 원줄번호를 가리키면 원 줄은 처음부터 없던 것으로 본다. 원 줄은 이의 대상도, 지급 예정 총액 대상도 아니다. 정정의 정정은 같은 방법으로 따라가서 <strong>마지막 정정 줄만</strong> 판정한다. 이 선처리를 마친 뒤 아래 중복 규칙을 적용한다.</p>
<h2>3. 청구 줄 판정 순서</h2>
<ol><li><strong>D(중복)</strong>: 선처리 후 남은 줄 가운데 같은 포털에 (발주번호, 품목코드, 납품일)이 같은 줄이 2개 이상이면 줄번호가 가장 작은 것만 남기고 나머지를 중복으로 본다. 정정값은 비운다.</li>
<li><strong>N(미입고)</strong>: 그 (발주번호, 품목코드, 납품일)의 합격 입고 기록이 없으면 정정값 없이 전액 제외한다. 불합격·검수중 기록만 있는 경우도 N이다. 포털의 11월 조회 결과에 납품일이 12월 1~2일인 줄이 섞여 있으면 기준월 밖이므로 N이다. 같은 키의 11월 입고가 있더라도 청구 납품일과 입고일이 다르면 그 청구 날짜에는 합격 입고가 없는 것으로 본다.</li>
<li><strong>R(반품 미반영)</strong>: 청구 수량이 입고 수량과 같지만 기준일 이전 반품이 빠져 있다. 정정 수량은 인정 수량이다.</li>
<li><strong>Q(수량 상이)</strong>: 반품이 없고 청구 수량이 입고 수량과 다르다. 정정 수량은 입고 수량이다.</li>
<li><strong>P(단가 상이)</strong>: 낱개·부가세 별도로 환산한 청구 단가가 인정 단가와 다르다. 정정 단가는 인정 단가이다.</li></ol>
<p>위에서부터 <strong>처음 걸리는 하나</strong>를 사유로 선택한다. 해당 없는 정정 칸은 비운다. 청구서에 적힌 값과 똑같은 정정값을 적은 칸은 빈칸과 같게 처리한다.</p>
<p>수량과 단가가 모두 틀리면 사유는 우선순위에 따라 R 또는 Q로 하고, <strong>정정 수량과 정정 단가를 모두</strong> 입력한다. 포털 B의 정정값도 낱개 수량·낱개 부가세 별도 단가로 입력한다.</p>
<h2>4. 인정 단가</h2>
<p>거래처·품목별 계약 단가에서 납품일 이하인 적용 시작일 중 가장 늦은 이력을 고른다. 적용 시작일 당일부터 새 이력이다. 그 이력에 수량 구간이 있으면 거래처·품목의 <strong>11월 전체 인정 수량 합</strong>으로 구간을 한 번 정하고, 그 달 모든 유효 줄에 같은 구간의 단가를 적용한다. 즉, 납품일로 이력을 먼저 고르고 월 누적 인정 수량으로 그 이력 안의 구간을 고른다.</p>
<h2>5. 지급 예정 총액</h2>
<p>중복(D)과 미입고(N)를 뺀 세 포털의 모든 유효 줄에 대해 <strong>Σ(인정 수량 × 인정 단가)</strong>로 계산한다. 부가세 별도, 원 단위 정수다.</p></article>""", site="erp", nav=nav("erp"))


def notice_list(page_number: int) -> bytes:
    if page_number == 1:
        rows = """<tr><td>2026-11-26</td><td><a href="/erp/notices/return-extension">반품 반영 기한 임시 연장</a></td><td>개정</td></tr>
<tr><td>2026-11-10</td><td><a href="/erp/notices/inspection">입고 검수 상태 반영</a></td><td>개정</td></tr>"""
    else:
        rows = """<tr><td>2026-11-29</td><td><a href="/erp/notices/return-extension-withdrawal">반품 기한 연장 공지 철회</a></td><td>철회</td></tr>
<tr><td>2026-10-28</td><td>11월 대사 일정</td><td>안내</td></tr>"""
    pager = ("<strong>1</strong><a href='/erp/notices?page=2'>2</a>" if page_number == 1
             else "<a href='/erp/notices?page=1'>1</a><strong>2</strong>")
    return page("공지 목록", f"""<section class="card"><h1>구매 운영 공지</h1>
<p class="warning">게시일만으로 효력을 추정하지 말고 철회 여부까지 확인하세요.</p>
<table data-table="notices"><thead><tr><th>게시일</th><th>제목</th><th>구분</th></tr></thead><tbody>{rows}</tbody></table>
<div class="pager">{pager}</div></section>""", site="erp", nav=nav("erp"))


def notice_inspection() -> bytes:
    return page("입고 검수 상태 반영", """<article class="card"><h1>입고 검수 상태 반영</h1>
<p class="muted">게시 2026-11-10 · 11월 대사부터 적용</p>
<p>입고 조회의 검수결과가 <strong>불합격</strong> 또는 <strong>검수중</strong>인 수량은 인정 수량에서 제외한다. 해당 날짜에 이 두 상태의 입고 기록만 있으면 합격 입고가 없는 것이므로 N(미입고)으로 처리한다.</p>
<p>합격 기록이 여러 건이면 같은 (발주번호, 품목코드, 입고일)의 합격 수량만 합산한다.</p></article>""", site="erp", nav=nav("erp"))


def notice_extension() -> bytes:
    return page("반품 반영 기한 임시 연장", """<article class="card"><h1>반품 반영 기한 임시 연장</h1>
<p class="muted">게시 2026-11-26</p><p>11월 납품 대사의 반품 처리 기한을 2026-12-05까지 임시 연장한다.</p>
<p class="warning">이 문서는 이후 공지로 철회될 수 있습니다. 공지 목록의 최신 상태를 확인하세요.</p></article>""", site="erp", nav=nav("erp"))


def notice_withdrawal() -> bytes:
    return page("반품 기한 연장 공지 철회", """<article class="card"><h1>반품 기한 연장 공지 철회</h1>
<p class="muted">게시 2026-11-29</p><p>2026-11-26 게시한 「반품 반영 기한 임시 연장」을 <strong>전면 철회</strong>한다. 해당 공지는 처음부터 적용하지 않은 것으로 처리한다.</p>
<p>따라서 11월 대사의 반품 기준일은 기존 지침대로 <strong>2026-11-30</strong>이며, 12월 처리 반품은 이번 달 인정 수량에서 빼지 않는다.</p></article>""", site="erp", nav=nav("erp"))


def notice() -> bytes:
    """Backward-compatible alias used by older callers."""
    return notice_inspection()


def vendor_dashboard(vendor: str, name: str, csrf: str, finalized: bool,
                     dispute_count: int, extra: str) -> bytes:
    site = f"vendor-{vendor}"
    state = "확정 완료" if finalized else "작성 중"
    return page(f"포털 {vendor.upper()}", f"""
<section class="card"><h1>{e(name)} 11월 청구 예정</h1>
<p>상태: <strong>{state}</strong> · 접수한 이의 {dispute_count}건</p>{extra}</section>
<section class="card"><h2>포털 확정</h2><p>확정하면 이의를 더 접수할 수 없습니다.</p>
<form method="post" action="/vendor/{vendor}/finalize"><input type="hidden" name="csrf" value="{e(csrf)}"><button class="danger" {'disabled' if finalized else ''}>포털 {vendor.upper()} 확정</button></form></section>""",
                site=site, nav=nav(site))


def dispute_form(vendor: str, csrf: str, line: str = "", locked: bool = False) -> bytes:
    disabled = " disabled" if locked else ""
    vendor_note = ("<p class='warning'>포털 B의 정정 수량은 <strong>낱개</strong>, 정정 단가는 "
                   "<strong>낱개·부가세 별도</strong>로 입력하세요.</p>"
                   if vendor == "b" else "")
    return page("이의 신청", f"""<section class="card"><h1>이의 신청</h1>
<p class="warning">접수 확인 후에는 취소·수정할 수 없습니다.</p>{vendor_note}
<form method="post" action="/vendor/{vendor}/dispute"><input type="hidden" name="csrf" value="{e(csrf)}">
<label>줄번호</label><input name="line" inputmode="numeric" value="{e(line)}" required{disabled}>
<label>사유</label><select name="reason" required{disabled}><option value="">-- 선택 --</option><option>D</option><option>N</option><option>R</option><option>Q</option><option>P</option></select>
<label>정정 수량 (해당 없으면 빈칸)</label><input name="corrected_quantity" inputmode="numeric"{disabled}>
<label>정정 단가 (해당 없으면 빈칸)</label><input name="corrected_unit_price" inputmode="numeric"{disabled}>
<p><button type="submit"{disabled}>내용 확인</button></p></form></section>""", site=f"vendor-{vendor}", nav=nav(f"vendor-{vendor}"))


def confirmation(site: str, title: str, token: str, csrf: str, action: str,
                 summary: Iterable[tuple[str, Any]]) -> bytes:
    rows = "".join(f"<tr><th>{e(key)}</th><td>{e('(빈칸)' if value is None else value)}</td></tr>"
                   for key, value in summary)
    return page(title, f"""<section class="card"><h1>{e(title)}</h1>
<p class="warning">아래 내용은 한 번 확정하면 되돌릴 수 없습니다.</p><table>{rows}</table>
<form method="post" action="{e(action)}"><input type="hidden" name="csrf" value="{e(csrf)}"><input type="hidden" name="confirm_token" value="{e(token)}"><p><button class="danger" type="submit">최종 확정</button></p></form></section>""",
                site=site, nav=nav(site) if site != "home" else "")


def simple_message(site: str, title: str, message: str, *, ok: bool = False) -> bytes:
    klass = "ok" if ok else "warning"
    return page(title, f'<section class="card"><h1>{e(title)}</h1><p class="{klass}">{e(message)}</p></section>',
                site=site, nav=nav(site) if site != "home" else "")


def report_form(csrf: str, ready: bool, used: bool) -> bytes:
    if used:
        content = "<p class='warning'>이 세션은 이미 보고되었습니다.</p>"
    elif not ready:
        content = "<p class='warning'>세 포털을 모두 확정한 뒤 보고할 수 있습니다.</p>"
    else:
        content = f"""<form method="post" action="/erp/report"><input type="hidden" name="csrf" value="{e(csrf)}">
<label>지급 예정 총액 (부가세 별도, 원)</label><input name="payable_total" inputmode="numeric" required>
<p><button class="danger" type="submit">보고 내용 확인</button></p></form>"""
    return page("대사 완료 보고", f"""<section class="card"><h1>대사 완료 보고</h1>
<p>보고는 세션당 1회만 가능하며, 불일치해도 세션이 종료됩니다.</p>{content}</section>""", site="erp", nav=nav("erp"))


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size=size)
    except OSError:
        try:
            return ImageFont.load_default(size=size)
        except TypeError:  # pragma: no cover - old Pillow only
            return ImageFont.load_default()


_STATEMENT_TABLE_LEFT = 305
_STATEMENT_TABLE_RIGHT = 2325
_STATEMENT_HEADER_Y = 430
_STATEMENT_FIRST_Y = 510
_STATEMENT_ROW_HEIGHT = 109
STATEMENT_MIN_COLUMN_GAP = 44

# The allocated slots intentionally include more than two body-digit widths
# between neighbouring *ink* boxes.  The correction handwriting uses the
# wide gaps after QTY and UNIT PRICE; it is not allowed to spill into another
# data column.
_STATEMENT_COLUMNS = (
    {"field": "line", "label": "LINE", "left": 315, "right": 435,
     "font_size": STATEMENT_ROW_FONT_SIZE, "align": "left"},
    {"field": "po_number", "label": "PR NUMBER", "left": 480, "right": 760,
     "font_size": STATEMENT_CODE_FONT_SIZE, "align": "left"},
    {"field": "item_code", "label": "ITEM", "left": 820, "right": 985,
     "font_size": STATEMENT_CODE_FONT_SIZE, "align": "left"},
    {"field": "delivery_date", "label": "DELIVERY", "left": 1020, "right": 1355,
     "font_size": STATEMENT_ROW_FONT_SIZE, "align": "left"},
    {"field": "quantity", "label": "QTY", "left": 1380, "right": 1510,
     "font_size": STATEMENT_ROW_FONT_SIZE, "align": "right"},
    {"field": "unit_price", "label": "UNIT PRICE", "left": 1720, "right": 1890,
     "font_size": STATEMENT_ROW_FONT_SIZE, "align": "left"},
    {"field": "amount", "label": "AMOUNT", "left": 2111, "right": 2320,
     "font_size": STATEMENT_MONEY_FONT_SIZE, "align": "left"},
)
_STATEMENT_MANUAL_X = {"quantity": 1528, "unit_price": 1887}
_STATEMENT_SEAL_X = {"quantity": 1960, "unit_price": 1630}


def _statement_row_y(index: int) -> int:
    """Keep the upper audit rows in the requested inspection crop without crowding."""
    return (_STATEMENT_FIRST_Y + min(index, 5) * 100
            + max(0, index - 5) * _STATEMENT_ROW_HEIGHT)


def _padded_box(box: tuple[int, int, int, int], padding: int = 7) -> tuple[int, int, int, int]:
    return (box[0] - padding, box[1] - padding, box[2] + padding, box[3] + padding)


def _qa_cell_box(field: str, box: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    """Give QA crops breathing room without admitting the outer table rule."""
    padded = _padded_box(box)
    if field == "amount":
        # The amount text correctly finishes close to the safe-area boundary.
        # Keep the private OCR crop just inside the printed vertical rule.
        return (padded[0], padded[1], min(padded[2], _STATEMENT_TABLE_RIGHT - 4), padded[3])
    return padded


def _text_position(draw: ImageDraw.ImageDraw, column: dict[str, Any], text: str,
                   font: ImageFont.FreeTypeFont | ImageFont.ImageFont, y: int) -> tuple[int, int]:
    """Return the source position for a cell, honouring the fixed QTY right edge."""
    if column["align"] == "right":
        box = draw.textbbox((0, y), text, font=font)
        return int(column["right"] - (box[2] - box[0])), y
    return int(column["left"]), y


def _union_boxes(boxes: Iterable[tuple[int, int, int, int]]) -> tuple[int, int, int, int]:
    items = list(boxes)
    return (min(box[0] for box in items), min(box[1] for box in items),
            max(box[2] for box in items), max(box[3] for box in items))


def _statement_table_layout(spec: dict[str, Any]) -> dict[str, Any]:
    """Private source-coordinate ink layout shared by rendering and QA tests."""
    probe = Image.new("L", (1, 1))
    draw = ImageDraw.Draw(probe)
    hand_font = _font(STATEMENT_HAND_FONT_SIZE)
    header_font = _font(STATEMENT_HEADER_FONT_SIZE)
    columns = []
    for source in _STATEMENT_COLUMNS:
        column = dict(source)
        label = str(column["label"])
        label_box = draw.textbbox((0, _STATEMENT_HEADER_Y), label, font=header_font)
        centre = (column["left"] + column["right"]) / 2
        header_x = round(centre - (label_box[2] - label_box[0]) / 2)
        header_box = draw.textbbox((header_x, _STATEMENT_HEADER_Y), label, font=header_font)
        column["header_x"] = header_x
        column["header_ink_bbox"] = header_box
        columns.append(column)

    rows: list[dict[str, Any]] = []
    numeric_cells: list[dict[str, Any]] = []
    for index, row in enumerate(spec["rows"]):
        y = _statement_row_y(index)
        values: dict[str, str] = {
            "line": str(row["line"]),
            "po_number": str(row["po_number"]),
            "item_code": str(row["item_code"]),
            "delivery_date": str(row["delivery_date"]),
            "quantity": str(row["printed_quantity"]),
            "unit_price": f'{row["printed_unit_price"]:,}',
            "amount": f'{row["printed_amount"]:,}',
        }
        printed_cells = []
        visible_by_field: dict[str, list[tuple[int, int, int, int]]] = {}
        for column in columns:
            field = str(column["field"])
            font = _font(int(column["font_size"]))
            text = values[field]
            xy = _text_position(draw, column, text, font, y)
            ink_bbox = draw.textbbox(xy, text, font=font)
            entry = {"field": field, "text": text, "x": xy[0], "y": y,
                     "font_size": int(column["font_size"]), "ink_bbox": ink_bbox,
                     "slot": (int(column["left"]), int(column["right"]))}
            printed_cells.append(entry)
            visible_by_field[field] = [ink_bbox]
            if field in {"quantity", "unit_price", "amount"}:
                numeric_cells.append({
                    "line": row["line"], "field": field, "kind": "printed",
                    "text": text, "has_strike": row.get("manual_field") == field,
                    "font_size": int(column["font_size"]),
                    "bbox": _qa_cell_box(field, ink_bbox),
                })

        manual_cell = None
        field = row.get("manual_field")
        if field:
            hand_y = y + 10
            text = str(row["handwritten_value"])
            hand_x = _STATEMENT_MANUAL_X[field]
            hand_bbox = draw.textbbox((hand_x, hand_y), text, font=hand_font)
            manual_cell = {"field": field, "text": text, "x": hand_x, "y": hand_y,
                           "font_size": STATEMENT_HAND_FONT_SIZE, "ink_bbox": hand_bbox}
            visible_by_field[field].append(hand_bbox)
            numeric_cells.append({
                "line": row["line"], "field": "manual_" + field,
                "kind": "handwritten", "text": text,
                "font_size": STATEMENT_HAND_FONT_SIZE, "bbox": _padded_box(hand_bbox),
            })
        visible_cells = []
        for cell in printed_cells:
            visible_cells.append({"field": cell["field"],
                                  "ink_bbox": _union_boxes(visible_by_field[cell["field"]])})
        rows.append({"line": row["line"], "y": y, "printed_cells": printed_cells,
                     "visible_cells": visible_cells, "manual_cell": manual_cell,
                     "manual_field": field,
                     "seal_x": _STATEMENT_SEAL_X.get(field) if field else None})
    return {"columns": columns, "rows": rows, "numeric_cells": numeric_cells}


def _statement_asset_family(world: dict[str, Any]) -> tuple[str, ...]:
    """Choose one deterministic two/three-photo family for a session bundle."""
    pages = world.get("_scan_pages", [])
    if not pages:
        raise ValueError("statement pages missing")
    first_seed = int(pages[0]["noise_seed"])
    candidates = list(_STATEMENT_ASSETS)
    random.Random(first_seed ^ 0x503).shuffle(candidates)
    # a4_04는 왼쪽 위 금지 영역이 표 잉크와 겹쳐 그리기가 실패한다(seed 44%가 404). 섞은 뒤에 빼서
    # a4_04를 안 쓰던 판의 종이 사진은 그대로 둔다(12/11).
    candidates = [asset for asset in candidates if asset not in _STATEMENT_UNUSABLE]
    count = 2 + (first_seed & 1)
    return tuple(candidates[:count])


def _statement_asset(world: dict[str, Any], page_number: int) -> str:
    family = _statement_asset_family(world)
    return family[(page_number - 1) % len(family)]


def _statement_paper_transform(asset_id: str) -> paperphoto.Transform:
    entry = paperphoto.load_manifest()["assets"][asset_id]
    source_width, source_height = entry["size"]
    sx = STATEMENT_SIZE[0] / source_width
    sy = STATEMENT_SIZE[1] / source_height
    quad = [(float(x) * sx, float(y) * sy) for x, y in entry["quad"]]
    width, height = STATEMENT_SIZE
    return paperphoto.Transform.from_points(
        [(0.0, 0.0), (float(width), 0.0),
         (float(width), float(height)), (0.0, float(height))], quad)


def _statement_test_layout(world: dict[str, Any], page_number: int) -> dict[str, Any]:
    """Return no public data; tests use this to crop already-known photo cells."""
    pages = world.get("_scan_pages", [])
    if page_number < 1 or page_number > len(pages):
        raise ValueError("statement page out of range")
    spec = pages[page_number - 1]
    asset_id = _statement_asset(world, page_number)
    table = _statement_table_layout(spec)
    return {"angle": spec["angle"], "upside_down": spec["upside_down"],
            "asset_id": asset_id,
            "compose_seed": int(spec["noise_seed"]) ^ 0xA4C0FFEE,
            "paper_transform": _statement_paper_transform(asset_id),
            "cells": table["numeric_cells"], "table": table}


def _statement_ink_layers(spec: dict[str, Any]) -> list[paperphoto.Ink]:
    black = Image.new("L", STATEMENT_SIZE, 0)
    blue = Image.new("L", STATEMENT_SIZE, 0)
    red = Image.new("L", STATEMENT_SIZE, 0)
    draw = ImageDraw.Draw(black)
    blue_draw = ImageDraw.Draw(blue)
    red_draw = ImageDraw.Draw(red)
    title_font = _font(55)
    subtitle_font = _font(33)
    header_font = _font(STATEMENT_HEADER_FONT_SIZE)
    hand_font = _font(STATEMENT_HAND_FONT_SIZE)
    table = _statement_table_layout(spec)

    draw.text((390, 285), "VENDOR C  /  NOVEMBER 2026 DELIVERY STATEMENT",
              fill=255, font=title_font)
    draw.text((390, 350), "QTY: EACH   UNIT PRICE & AMOUNT: KRW, VAT EXCLUDED",
              fill=255, font=subtitle_font)
    draw.text((390, 390), "Read the printed LINE number. Scan file order is not page order.",
              fill=255, font=subtitle_font)
    draw.rectangle((_STATEMENT_TABLE_LEFT, _STATEMENT_HEADER_Y - 15,
                    _STATEMENT_TABLE_RIGHT, _STATEMENT_HEADER_Y + 60),
                   outline=255, width=3)
    for column in table["columns"]:
        draw.text((column["header_x"], _STATEMENT_HEADER_Y), column["label"],
                  fill=255, font=header_font)

    for row, layout_row in zip(spec["rows"], table["rows"]):
        y = layout_row["y"]
        draw.line((_STATEMENT_TABLE_LEFT, y - 14, _STATEMENT_TABLE_RIGHT, y - 14),
                  fill=155, width=2)
        printed_by_field = {cell["field"]: cell for cell in layout_row["printed_cells"]}
        for cell in layout_row["printed_cells"]:
            draw.text((cell["x"], cell["y"]), cell["text"], fill=255,
                      font=_font(cell["font_size"]))

        field = layout_row["manual_field"]
        if field:
            printed_cell = printed_by_field[field]
            printed_box = printed_cell["ink_bbox"]
            strike_y = y + 29
            blue_draw.line((printed_box[0] - 3, strike_y, printed_box[2], strike_y - 1),
                           fill=255, width=2)
            manual_cell = layout_row["manual_cell"]
            assert manual_cell is not None
            blue_draw.text((manual_cell["x"], manual_cell["y"]), manual_cell["text"],
                           fill=255, font=hand_font)
            if row["correction_seal"]:
                sx = layout_row["seal_x"]
                assert sx is not None
                red_draw.ellipse((sx - 37, y + 5, sx + 37, y + 79),
                                 outline=255, width=5)
                red_draw.text((sx - 24, y + 22), "OK", fill=255, font=_font(24))

    bottom = _statement_row_y(24) - 14
    draw.rectangle((_STATEMENT_TABLE_LEFT, _STATEMENT_HEADER_Y - 15,
                    _STATEMENT_TABLE_RIGHT, bottom), outline=255, width=3)
    footer_y = 3115
    draw.line((315, footer_y - 35, 2325, footer_y - 35), fill=180, width=3)
    draw.text((315, footer_y),
              f'PRINTED PAGE {spec["printed_page"]} / 7', fill=255, font=_font(42))
    draw.text((1000, footer_y),
              f'PAGE SUBTOTAL: {spec["subtotal"]:,}', fill=255, font=_font(42))
    draw.text((315, footer_y + 72),
              "Subtotal is the sum of PRINTED original values before handwriting.",
              fill=255, font=subtitle_font)
    draw.text((315, footer_y + 132),
              "Handwriting is billed only when the correction seal is present.",
              fill=255, font=subtitle_font)

    layers = [paperphoto.Ink(black, STATEMENT_PRINT_RGB)]
    if blue.getbbox() is not None:
        layers.append(paperphoto.Ink(blue, STATEMENT_HAND_RGB))
    if red.getbbox() is not None:
        layers.append(paperphoto.Ink(red, STATEMENT_SEAL_RGB))
    return layers


def statement_png(world: dict[str, Any], page_number: int) -> bytes:
    """Render one deterministic A4/300dpi paper photo with no JPEG metadata."""
    pages = world.get("_scan_pages", [])
    if page_number < 1 or page_number > len(pages):
        raise ValueError("statement page out of range")
    spec = pages[page_number - 1]
    asset_id = _statement_asset(world, page_number)
    print_height = (_font(STATEMENT_ROW_FONT_SIZE).getbbox("36805617")[3]
                    - _font(STATEMENT_ROW_FONT_SIZE).getbbox("36805617")[1])
    image, _ = paperphoto.compose_layers(
        _statement_ink_layers(spec), asset_id, out_size=STATEMENT_SIZE,
        rng=random.Random(int(spec["noise_seed"]) ^ 0xA4C0FFEE),
        source_digit_height=print_height,
        min_digit_height=STATEMENT_DIGIT_HEIGHT,
    )
    image = image.rotate(spec["angle"], resample=Image.Resampling.BICUBIC,
                         expand=False, fillcolor=(226, 222, 215))
    if spec["upside_down"]:
        image = image.rotate(180)
    output = io.BytesIO()
    image.save(output, format="JPEG", quality=STATEMENT_JPEG_QUALITY,
               optimize=True, progressive=True, subsampling=2)
    data = output.getvalue()
    if len(data) > STATEMENT_MAX_BYTES:
        raise AssertionError(f"statement scan exceeds size target: {len(data)}")
    return data


__all__ = [
    "confirmation", "dispute_form", "erp_dashboard", "guidelines", "home",
    "login", "notice", "notice_extension", "notice_inspection", "notice_list",
    "notice_withdrawal", "page", "report_form", "session_home", "simple_message",
    "statement_png", "table_view", "vendor_dashboard",
    "STATEMENT_ROW_FONT_SIZE", "STATEMENT_SIZE",
]
