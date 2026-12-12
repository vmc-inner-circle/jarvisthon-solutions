"""바이브웍스 서버 렌더링.

이 모듈은 공개 필드만 받아 HTML을 만든다. 운영자 정답이나 판정 역할은 인자로
받지 않으며, 모든 동적 문자열은 HTML 이스케이프한다.
"""
from __future__ import annotations

from html import escape
from math import ceil

ACTION_LABELS = {"A": "승인", "R": "반려", "S": "보완요청", "U": "상신"}
REASON_LABELS = {
    "R1": "R1 기안자 자격", "R2": "R2 거래중지", "R3": "R3 중복",
    "R4": "R4 예산 부족", "R5": "R5 사업자번호 불일치",
    "S1": "S1 견적서 부족", "S2": "S2 금액 불일치",
    "S3": "S3 최저가 아님", "S4": "S4 사전합의 누락",
}


def _a(value: object) -> str:
    return escape(str(value), quote=True)


def _money(value: int) -> str:
    return f"{value:,}원"


def _page(title: str, body: str, *, nav: bool = False, message: str = "",
          layout: str = "table") -> bytes:
    navigation = ""
    if nav:
        navigation = """
        <nav aria-label="주 메뉴">
          <a href="/inbox">결재함</a><a href="/notices">공지사항</a>
          <a href="/budgets">예산 현황</a><a href="/employees">인사 조회</a>
          <a href="/vendors">거래처 조회</a><a href="/phone">업무폰</a>
          <a href="/finalize">결재 마감</a>
        </nav>"""
    alert = f'<div class="message" role="status">{escape(message)}</div>' if message else ""
    html = f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · 바이브웍스</title>
<style>
:root{{--ink:#172033;--muted:#627086;--line:#d9e0ea;--brand:#3157c8;--bg:#f4f6fa;--warn:#8b3f23}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo",sans-serif}}
header{{background:#172033;color:white;padding:18px 28px;display:flex;align-items:center;gap:18px}}header strong{{font-size:21px}}header span{{color:#bfc8db}}
nav{{display:flex;gap:5px;flex-wrap:wrap;background:white;border-bottom:1px solid var(--line);padding:10px 24px}}nav a{{padding:8px 12px;color:#263552;text-decoration:none;border-radius:8px}}nav a:hover{{background:#edf1fb}}
main{{max-width:1080px;margin:26px auto;padding:0 18px 50px}}.panel{{background:white;border:1px solid var(--line);border-radius:14px;padding:24px;box-shadow:0 4px 18px #24314a0c}}
h1{{font-size:26px;margin:0 0 18px}}h2{{font-size:19px;margin-top:24px}}a{{color:var(--brand)}}
table{{border-collapse:collapse;width:100%;background:white}}th,td{{border-bottom:1px solid var(--line);padding:11px 9px;text-align:left;vertical-align:top}}th{{color:#46546b;background:#f8f9fc}}
.cards{{display:grid;gap:13px}}.card{{border:1px solid var(--line);border-radius:12px;padding:16px;background:white}}.card h2{{margin:0 0 8px}}.meta{{color:var(--muted)}}
.message{{border-left:4px solid var(--brand);background:#edf2ff;padding:12px 16px;margin:0 0 18px}}.warning{{color:var(--warn);font-weight:650}}
label{{display:block;margin:11px 0 5px}}input,select{{font:inherit;padding:9px;border:1px solid #aeb8c8;border-radius:7px;min-width:240px}}
button,.role-button{{font:inherit;border:0;border-radius:8px;background:var(--brand);color:white;padding:10px 15px;cursor:pointer;margin:5px 4px 5px 0;display:inline-block}}.role-button:focus{{outline:3px solid #aabdf5}}
.secondary{{background:#5d6a80}}.danger{{background:#9c452f}}dl{{display:grid;grid-template-columns:150px 1fr;gap:0}}dt,dd{{padding:9px;border-bottom:1px solid var(--line);margin:0}}dt{{font-weight:650;color:#4a5870}}
.pagination{{display:flex;gap:8px;margin-top:18px}}.pagination a{{background:white;border:1px solid var(--line);padding:6px 10px;border-radius:6px;text-decoration:none}}pre.rule{{white-space:pre-wrap;font:15px/1.75 inherit}}
</style></head><body data-layout="{_a(layout)}"><header><strong>바이브웍스</strong><span>바이브컴퍼니 업무 포털</span></header>{navigation}
<main>{alert}{body}</main></body></html>"""
    return html.encode("utf-8")


def landing(csrf: str) -> bytes:
    body = f"""<section class="panel"><h1>결재 실무 과제</h1>
<p>신사업본부 권혁수 본부장이 출장 중 맡긴 결재함 1차 검토입니다. 새로운 합성 데이터로 과제 세션을 시작합니다. 이미 진행 중인 세션과는 별개입니다.</p>
<form method="post" action="/start"><input type="hidden" name="csrf" value="{_a(csrf)}">
<button type="submit">새 과제 시작</button></form></section>"""
    return _page("시작", body)


def login(csrf: str, message: str = "") -> bytes:
    body = f"""<section class="panel"><h1>로그인</h1><p>참가자 안내문에 적힌 가상 테스트 계정으로 로그인하세요.</p>
<form method="post" action="/login"><input type="hidden" name="csrf" value="{_a(csrf)}">
<label for="username">아이디</label><input id="username" name="username" autocomplete="username" required>
<label for="password">비밀번호</label><input id="password" name="password" type="password" autocomplete="current-password" required>
<div><button type="submit">로그인</button></div></form></section>"""
    return _page("로그인", body, message=message)


def inbox(world: dict, processed: dict[str, dict], page_no: int, csrf: str,
          message: str = "") -> bytes:
    documents = sorted(world["documents"], key=lambda d: (d["draft_date"], d["doc_no"]), reverse=True)
    total_pages = ceil(len(documents) / 5)
    page_no = min(max(page_no, 1), total_pages)
    shown = documents[(page_no - 1) * 5:page_no * 5]
    if world["layout"] == "card":
        items = []
        for doc in shown:
            state = processed.get(doc["doc_no"])
            label = ACTION_LABELS[state["action"]] if state else "미처리"
            items.append(f"""<article class="card doc-card" data-doc-no="{_a(doc['doc_no'])}" data-draft-date="{_a(doc['draft_date'])}">
<h2><a href="/document/{_a(doc['doc_no'])}">{_a(doc['doc_no'])}</a></h2>
<div>{_a(doc['content'])}</div><div class="meta">기안일 {_a(doc['draft_date'])} · {_a(doc['creator'])} · {_money(doc['amount'])} · {label}</div></article>""")
        listing = '<div class="cards">' + "".join(items) + "</div>"
    else:
        rows = []
        for doc in shown:
            state = processed.get(doc["doc_no"])
            label = ACTION_LABELS[state["action"]] if state else "미처리"
            rows.append(f"""<tr class="doc-row" data-doc-no="{_a(doc['doc_no'])}" data-draft-date="{_a(doc['draft_date'])}">
<td><a href="/document/{_a(doc['doc_no'])}">{_a(doc['doc_no'])}</a></td><td>{_a(doc['draft_date'])}</td>
<td>{_a(doc['creator'])}</td><td>{_a(doc['content'])}</td><td>{_money(doc['amount'])}</td><td>{label}</td></tr>""")
        listing = "<table><thead><tr><th>문서번호</th><th>기안일</th><th>기안자</th><th>내용</th><th>금액</th><th>상태</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table>"
    pages = "".join(f'<a href="/inbox?page={i}">{i}</a>' for i in range(1, total_pages + 1))
    body = f"""<section class="panel"><h1>결재함</h1><p class="meta">기안일 최신순 · 페이지당 5건 · 총 {len(documents)}건</p>
{listing}<div class="pagination" aria-label="페이지">{pages}</div></section>"""
    return _page("결재함", body, nav=True, message=message, layout=world["layout"])


def document(world: dict, doc: dict, processed: dict[str, dict], csrf: str,
             message: str = "") -> bytes:
    attrs = " ".join(
        f'data-{key.replace("_", "-")}="{_a(doc[key])}"'
        for key in ("doc_no", "draft_date", "creator", "department", "budget_code", "vendor", "amount", "spend_date")
    )
    files = "".join(
        f'<li><a class="attachment" data-attachment-index="{i}" href="/attachment/{_a(doc["doc_no"])}/{i}">{_a(att["filename"])}</a></li>'
        for i, att in enumerate(doc["attachments"], start=1)) or "<li>첨부 없음</li>"
    detail = f"""<dl id="doc-record" {attrs}>
<dt>문서번호</dt><dd>{_a(doc['doc_no'])}</dd><dt>기안일</dt><dd>{_a(doc['draft_date'])}</dd>
<dt>기안자</dt><dd>{_a(doc['creator'])}</dd><dt>부서</dt><dd>{_a(doc['department'])}</dd>
<dt>예산코드</dt><dd>{_a(doc['budget_code'])}</dd><dt>거래처</dt><dd>{_a(doc['vendor'])}</dd>
<dt>금액</dt><dd>{_money(doc['amount'])}</dd><dt>지출(예정)일</dt><dd>{_a(doc['spend_date'])}</dd>
<dt>내용</dt><dd>{_a(doc['content'])}</dd><dt>첨부파일</dt><dd><ul>{files}</ul></dd></dl>"""
    state = processed.get(doc["doc_no"])
    if state:
        suffix = f" · {state['reason']}" if state.get("reason") else ""
        controls = f'<p class="warning">확정 처리됨: {ACTION_LABELS[state["action"]]}{suffix} — 되돌릴 수 없습니다.</p>'
    else:
        options = "".join(f'<option value="{code}">{escape(label)}</option>' for code, label in REASON_LABELS.items())
        if world["layout"] == "card":
            buttons = "".join(
                f'<div class="role-button" role="button" tabindex="0" data-action="{code}">{label}</div>'
                for code, label in ACTION_LABELS.items())
            controls = f"""<form id="decision-form" method="post" action="/document/{_a(doc['doc_no'])}/prepare">
<input type="hidden" name="csrf" value="{_a(csrf)}"><input id="decision-action" type="hidden" name="action" value="">
<label for="reason">사유코드(반려·보완요청일 때)</label><select id="reason" name="reason"><option value="">선택 안 함</option>{options}</select>
<div>{buttons}</div></form>
<script>(function(){{const f=document.getElementById('decision-form'),a=document.getElementById('decision-action');
document.querySelectorAll('[data-action]').forEach(function(b){{function go(){{a.value=b.dataset.action;f.submit()}}b.addEventListener('click',go);b.addEventListener('keydown',function(e){{if(e.key==='Enter'||e.key===' '){{e.preventDefault();go()}}}})}})}})();</script>"""
        else:
            buttons = "".join(f'<button type="submit" name="action" value="{code}">{label}</button>' for code, label in ACTION_LABELS.items())
            controls = f"""<form method="post" action="/document/{_a(doc['doc_no'])}/prepare">
<input type="hidden" name="csrf" value="{_a(csrf)}"><label for="reason">사유코드(반려·보완요청일 때)</label>
<select id="reason" name="reason"><option value="">선택 안 함</option>{options}</select><div>{buttons}</div></form>"""
    body = f'<section class="panel"><h1>결재 문서 상세</h1>{detail}<h2>처리</h2>{controls}</section>'
    return _page(f"{doc['doc_no']} 상세", body, nav=True, message=message, layout=world["layout"])


def confirmation(doc: dict, action: str, reason: str | None, csrf: str, token: str,
                 layout: str) -> bytes:
    suffix = f" ({escape(reason)})" if reason else ""
    body = f"""<section class="panel"><h1>처리 확인</h1>
<p><strong>{_a(doc['doc_no'])}</strong> 문서를 <strong>{ACTION_LABELS[action]}{suffix}</strong> 처리합니다.</p>
<p class="warning">확정하면 되돌릴 수 없습니다. 사이트는 규정에 맞는 선택인지 알려 주지 않습니다.</p>
<p>업무폰에 새 6자리 번호를 보냈습니다. <a href="/phone" target="_blank">업무폰 열기</a> — 발급 후 45초 동안 한 번만 유효합니다.</p>
<form method="post" action="/document/{_a(doc['doc_no'])}/confirm">
<input type="hidden" name="csrf" value="{_a(csrf)}"><input type="hidden" name="confirmation_token" value="{_a(token)}">
<label for="otp">결재 인증번호</label><input id="otp" name="otp" inputmode="numeric" pattern="[0-9]{{6}}" maxlength="6" autocomplete="one-time-code" required>
<div><button class="danger" type="submit">확정 처리</button></div></form>
<p><a href="/document/{_a(doc['doc_no'])}">취소하고 돌아가기</a></p></section>"""
    return _page("처리 확인", body, nav=True, layout=layout)


def notices(world: dict, page_no: int) -> bytes:
    rows = sorted(world["notices"], key=lambda n: (n["date"], n["id"]), reverse=True)
    pages = ceil(len(rows) / 5)
    page_no = min(max(page_no, 1), pages)
    shown = rows[(page_no - 1) * 5:page_no * 5]
    items = "".join(
        f'<tr class="notice-row" data-notice-id="{_a(n["id"])}"><td>{_a(n["date"])}</td><td><a href="/notice/{_a(n["id"])}">{_a(n["title"])}</a></td></tr>'
        for n in shown)
    links = "".join(f'<a href="/notices?page={i}">{i}</a>' for i in range(1, pages + 1))
    body = f"""<section class="panel"><h1>공지사항</h1><p class="meta">게시일 최신순 · 페이지당 5건</p>
<table><thead><tr><th>게시일</th><th>제목</th></tr></thead><tbody>{items}</tbody></table>
<div class="pagination">{links}</div></section>"""
    return _page("공지사항", body, nav=True, layout=world["layout"])


def notice_detail(world: dict, notice: dict) -> bytes:
    body = f"""<article class="panel notice-detail" data-notice-id="{_a(notice['id'])}" data-notice-title="{_a(notice['title'])}">
<h1>{_a(notice['title'])}</h1><p class="meta">게시일 {_a(notice['date'])}</p><pre class="rule">{escape(notice['body'])}</pre></article>"""
    return _page(notice["title"], body, nav=True, layout=world["layout"])


def budgets(world: dict, rows: list[dict]) -> bytes:
    items = "".join(
        f'<tr class="budget-row" data-department="{_a(r["department"])}" data-budget-code="{_a(r["budget_code"])}" data-allocated="{r["allocated"]}" data-spent="{r["spent"]}" data-balance="{r["balance"]}"><td>{_a(r["department"])}</td><td>{_a(r["budget_code"])}</td><td>{_money(r["allocated"])}</td><td>{_money(r["spent"])}</td><td>{_money(r["balance"])}</td></tr>'
        for r in rows)
    body = f'<section class="panel"><h1>예산 현황</h1><table><thead><tr><th>부서</th><th>예산코드</th><th>배정액</th><th>집행액</th><th>잔액</th></tr></thead><tbody>{items}</tbody></table></section>'
    return _page("예산 현황", body, nav=True, layout=world["layout"])


def employees(world: dict) -> bytes:
    items = "".join(
        f'<tr class="employee-row" data-name="{_a(r["name"])}" data-status="{_a(r["status"])}" data-termination-date="{_a(r["termination_date"] or "")}" data-leave-start="{_a(r["leave_start"] or "")}" data-leave-end="{_a(r["leave_end"] or "")}"><td>{_a(r["name"])}</td><td>{_a(r["status"])}</td><td>{_a(r["termination_date"] or "-")}</td><td>{_a(r["leave_start"] or "-")} ~ {_a(r["leave_end"] or "-")}</td></tr>'
        for r in world["employees"])
    body = f'<section class="panel"><h1>인사 조회</h1><table><thead><tr><th>직원</th><th>현재 상태</th><th>퇴사일</th><th>휴직기간(과거 포함)</th></tr></thead><tbody>{items}</tbody></table></section>'
    return _page("인사 조회", body, nav=True, layout=world["layout"])


def vendors(world: dict) -> bytes:
    items = "".join(
        f'<tr class="vendor-row" data-name="{_a(r["name"])}" data-business-number="{_a(r["business_number"])}" data-status="{_a(r["status"])}" data-stop-date="{_a(r["stop_date"] or "")}"><td>{_a(r["name"])}</td><td>{_a(r["business_number"])}</td><td>{_a(r["status"])}</td><td>{_a(r["stop_date"] or "-")}</td></tr>'
        for r in world["vendors"])
    body = f'<section class="panel"><h1>거래처 조회</h1><table><thead><tr><th>등록 거래처</th><th>등록 사업자번호</th><th>상태</th><th>거래중지일</th></tr></thead><tbody>{items}</tbody></table></section>'
    return _page("거래처 조회", body, nav=True, layout=world["layout"])


def phone(world: dict) -> bytes:
    body = """<section class="panel"><h1>업무폰</h1>
<p>문자 메시지 목록은 아래 업무폰 화면 이미지에만 표시됩니다. 수신 시각을 보고
<strong>바이브웍스 결재</strong>가 보낸 가장 최근 번호를 확인하세요.</p>
<p><a href="/phone/screen.png" target="_blank">원본 크기로 열기</a></p>
<img src="/phone/screen.png" alt="업무폰 문자 메시지 화면" style="display:block;width:min(100%,540px);height:auto;border:1px solid #ccd3df;border-radius:22px">
</section>"""
    return _page("업무폰", body, nav=True, layout=world["layout"])


def finalize(world: dict, csrf: str, processed_count: int, result: dict | None = None) -> bytes:
    if result is None:
        total = len(world["documents"])
        disabled = " disabled" if processed_count != total else ""
        body = f"""<section class="panel"><h1>결재 마감</h1><p>처리 현황: {processed_count} / {total}건</p>
<p class="warning">마감하면 감사 결과가 확정되며, 불일치가 있는 세션은 종료됩니다.</p>
<form method="post" action="/finalize"><input type="hidden" name="csrf" value="{_a(csrf)}">
<button class="danger" type="submit"{disabled}>인증번호 발급 후 결재 마감</button></form></section>"""
    elif result["ok"]:
        body = f"""<section class="panel"><h1>결재 마감 완료</h1><p>모든 처리가 규정과 일치합니다.</p>
<dl><dt>완료코드</dt><dd id="completion-code">{_a(result['completion_code'])}</dd>
<dt>세션ID</dt><dd id="session-id">{_a(result['session_id'])}</dd></dl></section>"""
    else:
        body = f"""<section class="panel"><h1>감사 불일치</h1>
<p id="audit-result">감사 불일치 {int(result['mismatches'])}건. 이 세션은 종료되었습니다. 새 과제를 시작하세요.</p>
<p><a href="/">새 과제 시작</a></p></section>"""
    return _page("결재 마감", body, nav=True, layout=world["layout"])


def finalize_confirmation(world: dict, csrf: str, token: str, processed_count: int) -> bytes:
    total = len(world["documents"])
    body = f"""<section class="panel"><h1>결재 마감 확인</h1>
<p>처리 현황: {processed_count} / {total}건</p>
<p class="warning">인증 후 즉시 감사가 확정됩니다. 불일치가 있으면 이 세션은 종료됩니다.</p>
<p>업무폰에 새 6자리 번호를 보냈습니다. <a href="/phone" target="_blank">업무폰 열기</a> — 45초 동안 한 번만 유효합니다.</p>
<form method="post" action="/finalize"><input type="hidden" name="csrf" value="{_a(csrf)}">
<input type="hidden" name="confirmation_token" value="{_a(token)}">
<label for="otp">결재 인증번호</label><input id="otp" name="otp" inputmode="numeric" pattern="[0-9]{{6}}" maxlength="6" autocomplete="one-time-code" required>
<div><button class="danger" type="submit">인증하고 결재 마감</button></div></form>
<p><a href="/finalize">취소하고 돌아가기</a></p></section>"""
    return _page("결재 마감 확인", body, nav=True, layout=world["layout"])


def error_page(status: int, message: str, *, nav: bool = False) -> bytes:
    body = f'<section class="panel"><h1>요청을 처리할 수 없습니다</h1><p>{escape(message)}</p><p class="meta">오류 코드 {status}</p></section>'
    return _page(f"오류 {status}", body, nav=nav)
