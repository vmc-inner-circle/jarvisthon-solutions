"""Socket-free HTTP core for P03.

``Site.handle`` is deliberately the single application entry point so the
whole challenge can be exercised in a sandbox that forbids socket binding.
"""
from __future__ import annotations

import csv
import hashlib
import hmac
import io
import json
import secrets
import threading
import time
from typing import Any, Callable
from urllib.parse import parse_qs, unquote, urlparse

from . import render, world as world_mod

# ── 자비스톤 운영 수정(12/11): seed를 미리 그려 둔 {POOL}개 판에서만 고르고, 이미지는 미리 그린 파일을 준다 ──
import os as _os
SEED_POOL = int(_os.environ.get("JV_SEED_POOL", "100"))
_IMAGE_DIR = _os.environ.get("JV_IMAGE_DIR", "")
_IMAGE_SALT = "e073f67309467829c6505c27d26c1cd0"


_IMAGE_BASE_URL = _os.environ.get("JV_IMAGE_BASE_URL", "").rstrip("/")  # R2 공개 주소 — 있으면 이미지 요청을 거기로 넘긴다


def _image_name(key: str) -> str:
    return hashlib.sha256(f"{_IMAGE_SALT}|{key}".encode()).hexdigest()[:32] + ".jpg"


def _prerendered(key: str):
    """미리 그린 이미지 바이트 — R2(JV_IMAGE_BASE_URL)에서 받아 그대로 준다(r2.dev는 파이썬 기본 UA를 막아 리다이렉트 대신 서버가 받는다).
    R2가 없거나 실패하면 JV_IMAGE_DIR, 그것도 없으면 None(그때는 원래대로 그린다)."""
    name = _image_name(key)
    if _IMAGE_BASE_URL:
        import urllib.request
        try:
            req = urllib.request.Request(f"{_IMAGE_BASE_URL}/p32/{name}", headers={"User-Agent": "jarvisthon-server"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return r.read()
        except Exception:
            pass
    if not _IMAGE_DIR:
        return None
    try:
        with open(_os.path.join(_IMAGE_DIR, name), "rb") as f:
            return f.read()
    except OSError:
        return None

MAX_BODY = 1024 * 1024
INACTIVITY_SECONDS = 20 * 60

ACCOUNTS: dict[str, tuple[str, str]] = {
    "erp": ("buyer_2026", "inside-erp-26"),
    "a": ("vibe_a", "portal-a-1101"),
    "b": ("vibe_b", "portal-b-box"),
    "c": ("vibe_c", "portal-c-image"),
}

COOKIE_NAMES = {
    "erp": "ERP_AUTH_P03", "a": "VENDORA_AUTH_P03",
    "b": "VENDORB_AUTH_P03", "c": "VENDORC_AUTH_P03",
}


class HTTPProblem(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


def _header_map(headers: dict[str, str]) -> dict[str, str]:
    return {str(key).lower(): str(value) for key, value in headers.items()}


def _cookies(headers: dict[str, str]) -> dict[str, str]:
    raw = _header_map(headers).get("cookie", "")
    result: dict[str, str] = {}
    for part in raw.split(";"):
        if "=" in part:
            key, value = part.strip().split("=", 1)
            result[key] = value
    return result


class Site:
    """In-memory, multi-session challenge site."""

    def __init__(self, variant: str = "practice", seed: int | None = None,
                 admin_token: str | None = None,
                 clock: Callable[[], float] | None = None):
        if variant not in world_mod.VARIANTS:
            raise ValueError("variant must be practice or grading")
        if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int) or seed < 0):
            raise ValueError("seed must be a non-negative integer")
        self.variant = variant
        self.fixed_seed = seed
        self.admin_token = admin_token or secrets.token_hex(16)
        self.clock = clock or time.monotonic
        self.sessions: dict[str, dict[str, Any]] = {}
        self._creation_lock = threading.Lock()
        self._session_index = 0

    # ------------------------------------------------------------------ public
    def handle(self, method: str, path: str, headers: dict[str, str],
               body: bytes) -> tuple[int, list[tuple[str, str]], bytes]:
        """Handle one synthetic HTTP request without opening a socket."""
        try:
            if not isinstance(body, bytes):
                raise HTTPProblem(400, "잘못된 요청입니다.")
            hmap = _header_map(headers)
            try:
                declared = int(hmap.get("content-length", str(len(body))))
            except ValueError as exc:
                raise HTTPProblem(400, "잘못된 본문 크기입니다.") from exc
            if declared < 0 or declared > MAX_BODY or len(body) > MAX_BODY:
                raise HTTPProblem(413, "요청 본문이 너무 큽니다.")
            if declared != len(body):
                raise HTTPProblem(400, "요청 본문 길이가 맞지 않습니다.")
            parsed = urlparse(path)
            decoded_path = unquote(parsed.path)
            parts = decoded_path.split("/")
            if ("\x00" in decoded_path or "\\" in decoded_path or
                    any(part in {".", ".."} for part in parts)):
                raise HTTPProblem(400, "잘못된 경로입니다.")
            if method.upper() not in {"GET", "POST"}:
                raise HTTPProblem(405, "허용되지 않는 방법입니다.")
            return self._dispatch(method.upper(), parsed, decoded_path, headers, body)
        except HTTPProblemWithResponse as exc:
            return self._html_response(exc.status, exc.response_body)
        except HTTPProblem as exc:
            return self._text_response(exc.status, exc.message)
        except (UnicodeError, ValueError):
            return self._text_response(400, "잘못된 입력입니다.")
        except Exception:  # never reveal server internals to a participant
            return self._text_response(500, "요청을 처리할 수 없습니다.")

    # --------------------------------------------------------------- responses
    @staticmethod
    def _response(status: int, body: bytes, content_type: str,
                  extra: list[tuple[str, str]] | None = None) -> tuple[int, list[tuple[str, str]], bytes]:
        headers = [
            ("Content-Type", content_type),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
            ("X-Content-Type-Options", "nosniff"),
            ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; form-action 'self'"),
        ]
        headers.extend(extra or [])
        return status, headers, body

    @classmethod
    def _html_response(cls, status: int, body: bytes,
                       extra: list[tuple[str, str]] | None = None):
        return cls._response(status, body, "text/html; charset=utf-8", extra)

    @classmethod
    def _text_response(cls, status: int, message: str):
        return cls._html_response(status, render.simple_message("home", "알림", message))

    @classmethod
    def _json_response(cls, status: int, obj: Any):
        body = json.dumps(obj, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":")).encode("utf-8")
        return cls._response(status, body, "application/json; charset=utf-8")

    # --------------------------------------------------------------- utilities
    def _mint(self, session: dict[str, Any], purpose: str) -> str:
        session["token_counter"] += 1
        material = f"{session['id']}|{purpose}|{session['token_counter']}".encode("utf-8")
        return hmac.new(session["token_key"], material, hashlib.sha256).hexdigest()

    def _new_session(self) -> dict[str, Any]:
        with self._creation_lock:
            index = self._session_index
            self._session_index += 1
        session_seed = (self.fixed_seed + index if self.fixed_seed is not None
                        else secrets.randbelow(SEED_POOL))
        if self.fixed_seed is not None:
            sid = hashlib.sha256(
                f"p03-session|{self.variant}|{session_seed}|{index}".encode("ascii")
            ).hexdigest()[:24]
        else:
            sid = secrets.token_urlsafe(18)
        token_key = hashlib.sha256(
            f"p03-token|{self.variant}|{session_seed}|{sid}".encode("ascii")
        ).digest()
        session: dict[str, Any] = {
            "id": sid,
            "seed": session_seed,
            "world": world_mod.build(self.variant, session_seed),
            "lock": threading.Lock(),
            "token_key": token_key,
            "token_counter": 0,
            "csrf": {},
            "login_csrf": {},
            "auth": {key: {"token": None, "last_active": None} for key in ACCOUNTS},
            "pending": {},
            "disputes": {key: {} for key in "abc"},
            "finalized": {key: False for key in "abc"},
            "report_used": False,
            "reported_total": None,
            "ended": False,
            "completed": False,
        }
        for key in ACCOUNTS:
            session["csrf"][key] = self._mint(session, f"csrf-{key}")
            session["login_csrf"][key] = self._mint(session, f"login-csrf-{key}")
        self.sessions[sid] = session
        return session

    @staticmethod
    def _form(body: bytes) -> dict[str, str]:
        parsed = parse_qs(body.decode("utf-8"), keep_blank_values=True)
        if any(len(values) != 1 for values in parsed.values()):
            raise HTTPProblem(400, "같은 항목을 여러 번 보낼 수 없습니다.")
        return {key: values[0] for key, values in parsed.items()}

    def _session_from_cookie(self, headers: dict[str, str]) -> dict[str, Any] | None:
        sid = _cookies(headers).get("JVT_P03_TASK", "")
        return self.sessions.get(sid)

    def _require_session(self, headers: dict[str, str]) -> dict[str, Any]:
        session = self._session_from_cookie(headers)
        if session is None:
            raise HTTPProblem(401, "먼저 새 과제 세션을 시작하세요.")
        return session

    def _is_authenticated(self, session: dict[str, Any], site: str,
                          headers: dict[str, str]) -> tuple[bool, bool]:
        state = session["auth"][site]
        supplied = _cookies(headers).get(COOKIE_NAMES[site], "")
        expired = False
        now = self.clock()
        if state["token"] and supplied == state["token"]:
            last = state["last_active"]
            if last is not None and now - last > INACTIVITY_SECONDS:
                state["token"] = None
                state["last_active"] = None
                expired = True
            else:
                state["last_active"] = now
                return True, False
        return False, expired

    def _require_auth(self, session: dict[str, Any], site: str,
                      headers: dict[str, str]):
        ok, expired = self._is_authenticated(session, site, headers)
        if not ok:
            site_class = "erp" if site == "erp" else f"vendor-{site}"
            message = "20분 무활동으로 로그아웃되었습니다. 진행 상태는 보존됩니다." if expired else ""
            raise HTTPProblemWithResponse(401, render.login(
                site_class, self._login_path(site), session["login_csrf"][site], message))

    @staticmethod
    def _login_path(site: str) -> str:
        return "/erp/login" if site == "erp" else f"/vendor/{site}/login"

    @staticmethod
    def _csrf(session: dict[str, Any], site: str, form: dict[str, str]) -> None:
        supplied = form.get("csrf", "")
        if not supplied or not secrets.compare_digest(supplied, session["csrf"][site]):
            raise HTTPProblem(403, "CSRF 토큰이 없거나 올바르지 않습니다.")

    @staticmethod
    def _optional_int(value: str, label: str) -> int | None:
        value = value.strip().replace(",", "")
        if value == "":
            return None
        if not value.isdigit():
            raise HTTPProblem(400, f"{label}은 0 이상의 정수여야 합니다.")
        number = int(value)
        if number < 0:
            raise HTTPProblem(400, f"{label}은 0 이상이어야 합니다.")
        return number

    def _pending(self, session: dict[str, Any], kind: str, site: str,
                 payload: dict[str, Any]) -> str:
        token = self._mint(session, f"confirm-{kind}-{site}")
        session["pending"][token] = {"kind": kind, "site": site, "payload": payload}
        return token

    def _take_pending(self, session: dict[str, Any], form: dict[str, str],
                      kind: str, site: str) -> dict[str, Any]:
        self._csrf(session, site, form)
        token = form.get("confirm_token", "")
        pending = session["pending"].get(token)
        if not token or pending is None or pending["kind"] != kind or pending["site"] != site:
            raise HTTPProblem(409, "확인 토큰이 없거나 이미 사용되었습니다.")
        # A valid confirmation token is consumed before its irreversible action.
        del session["pending"][token]
        return pending["payload"]

    # --------------------------------------------------------------- dispatcher
    def _dispatch(self, method: str, parsed, path: str, headers: dict[str, str], body: bytes):
        if path == "/health" and method == "GET":
            return self._json_response(200, {"ok": True, "variant": self.variant,
                                             "문제": "p03"})
        if path == "/admin/score" and method == "GET":
            return self._admin(parsed.query)
        if path == "/" and method == "GET":
            session = self._session_from_cookie(headers)
            page = render.session_home(session["id"], ACCOUNTS) if session else render.home(False)
            return self._html_response(200, page)
        if path == "/session/start" and method == "POST":
            if body:
                raise HTTPProblem(400, "세션 시작 요청에는 본문이 필요하지 않습니다.")
            session = self._new_session()
            cookie = f"JVT_P03_TASK={session['id']}; Path=/; HttpOnly; SameSite=Lax"
            return self._html_response(200, render.session_home(session["id"], ACCOUNTS),
                                       [("Set-Cookie", cookie)])

        session = self._require_session(headers)
        site = self._site_for_path(path)
        if site is None:
            raise HTTPProblem(404, "없는 경로입니다.")
        with session["lock"]:
            login_path = self._login_path(site)
            if path == login_path:
                return self._login(method, session, site, body)
            self._require_auth(session, site, headers)
            if site == "erp":
                return self._erp(method, parsed, path, session, body)
            return self._vendor(method, parsed, path, session, site, body)

    @staticmethod
    def _site_for_path(path: str) -> str | None:
        if path == "/erp" or path.startswith("/erp/"):
            return "erp"
        for site in "abc":
            prefix = f"/vendor/{site}"
            if path == prefix or path.startswith(prefix + "/"):
                return site
        return None

    def _login(self, method: str, session: dict[str, Any], site: str, body: bytes):
        site_class = "erp" if site == "erp" else f"vendor-{site}"
        if method == "GET":
            return self._html_response(200, render.login(
                site_class, self._login_path(site), session["login_csrf"][site]))
        form = self._form(body)
        supplied = form.get("csrf", "")
        if not supplied or not secrets.compare_digest(supplied, session["login_csrf"][site]):
            raise HTTPProblem(403, "CSRF 토큰이 없거나 올바르지 않습니다.")
        if (form.get("username"), form.get("password")) != ACCOUNTS[site]:
            return self._html_response(401, render.login(
                site_class, self._login_path(site), session["login_csrf"][site],
                "아이디 또는 비밀번호가 맞지 않습니다."))
        token = self._mint(session, f"auth-{site}")
        session["auth"][site] = {"token": token, "last_active": self.clock()}
        cookie_path = "/erp/" if site == "erp" else f"/vendor/{site}/"
        cookie = (f"{COOKIE_NAMES[site]}={token}; Path={cookie_path}; "
                  "HttpOnly; SameSite=Lax")
        location = "/erp/" if site == "erp" else f"/vendor/{site}/"
        return self._html_response(303, render.simple_message(
            site_class, "로그인 완료", "로그인되었습니다.", ok=True),
            [("Set-Cookie", cookie), ("Location", location)])

    # --------------------------------------------------------------------- ERP
    def _erp(self, method: str, parsed, path: str, session: dict[str, Any], body: bytes):
        w = session["world"]
        if path in {"/erp", "/erp/"} and method == "GET":
            return self._html_response(200, render.erp_dashboard(w["vendors"]))
        if path == "/erp/guidelines" and method == "GET":
            return self._html_response(200, render.guidelines())
        if path in {"/erp/notices", "/erp/notices/"} and method == "GET":
            try:
                notice_page = int((parse_qs(parsed.query).get("page") or ["1"])[0])
            except ValueError as exc:
                raise HTTPProblem(400, "페이지 번호가 올바르지 않습니다.") from exc
            if notice_page not in {1, 2}:
                raise HTTPProblem(404, "없는 공지 목록 페이지입니다.")
            return self._html_response(200, render.notice_list(notice_page))
        if path in {"/erp/notices/inspection", "/erp/notices/2026-11"} and method == "GET":
            return self._html_response(200, render.notice_inspection())
        if path == "/erp/notices/return-extension" and method == "GET":
            return self._html_response(200, render.notice_extension())
        if path == "/erp/notices/return-extension-withdrawal" and method == "GET":
            return self._html_response(200, render.notice_withdrawal())
        if path == "/erp/report":
            if method == "GET":
                ready = all(session["finalized"].values())
                return self._html_response(200, render.report_form(
                    session["csrf"]["erp"], ready, session["report_used"]))
            return self._report_prepare(session, body)
        if path == "/erp/report/confirm" and method == "POST":
            return self._report_confirm(session, body)

        table_name = None
        is_csv = False
        for candidate in ("orders", "receipts", "returns", "items", "contracts"):
            if path == f"/erp/{candidate}":
                table_name = candidate
            elif path == f"/erp/{candidate}.csv":
                table_name, is_csv = candidate, True
        if table_name is not None and method == "GET":
            return self._erp_table(parsed, session, table_name, is_csv)
        raise HTTPProblem(404, "없는 구매 시스템 경로입니다.")

    def _erp_rows(self, w: dict[str, Any], table: str) -> tuple[list[tuple[str, str]], list[dict[str, Any]], str]:
        vendor_codes = {row["id"]: row["code"] for row in w["vendors"]}
        if table == "orders":
            rows = [{**row, "vendor_code": vendor_codes[row["vendor"]]} for row in w["orders"]]
            return ([
                ("po_number", "발주번호"), ("vendor_code", "거래처코드"),
                ("item_code", "품목코드"), ("item_name", "품명"),
                ("ordered_date", "발주일"), ("quantity", "발주수량(낱개)"),
            ], rows, "발주 조회")
        if table == "receipts":
            return ([
                ("receipt_id", "입고ID"), ("po_number", "발주번호"),
                ("item_code", "품목코드"), ("received_date", "입고일"),
                ("quantity", "입고수량(낱개)"), ("inspection_result", "검수결과"),
            ], w["receipts"], "입고 조회")
        if table == "returns":
            return ([
                ("return_id", "반품ID"), ("po_number", "발주번호"),
                ("item_code", "품목코드"), ("processed_date", "반품 처리일"),
                ("quantity", "반품수량(낱개)"),
            ], w["returns"], "반품 조회")
        if table == "items":
            return ([
                ("item_code", "품목코드"), ("item_name", "품명"),
                ("effective_from", "적용 시작일"),
                ("units_per_box", "박스당 낱개 수"),
            ], w["items"], "품목 마스터")
        return ([
            ("vendor", "포털"), ("item_code", "품목코드"),
            ("effective_from", "적용 시작일"),
            ("pricing_type", "단가 방식"),
            ("minimum_quantity", "구간 시작(낱개)"),
            ("maximum_quantity", "구간 끝(낱개)"),
            ("unit_price", "낱개 단가(부가세 별도)"),
        ], w["contracts"], "계약 단가표")

    def _erp_table(self, parsed, session: dict[str, Any], table: str, is_csv: bool):
        columns, rows, title = self._erp_rows(session["world"], table)
        query = parse_qs(parsed.query)
        if is_csv or (query.get("format") or [""])[0] == "csv":
            output = io.StringIO(newline="")
            writer = csv.writer(output, lineterminator="\r\n")
            writer.writerow([label for _, label in columns])
            for row in rows:
                writer.writerow([row.get(key, "") for key, _ in columns])
            data = ("\ufeff" + output.getvalue()).encode("utf-8")
            return self._response(200, data, "text/csv; charset=utf-8",
                                  [("Content-Disposition", f'attachment; filename="{table}.csv"')])
        try:
            page_number = int((query.get("page") or ["1"])[0])
        except ValueError as exc:
            raise HTTPProblem(400, "페이지 번호가 올바르지 않습니다.") from exc
        intro = ""
        if table == "receipts":
            intro = "<p class='warning'>검수결과가 합격인 수량만 인정합니다. 불합격·검수중만 있는 날짜는 합격 입고가 없는 것으로 봅니다. 관련 개정 공지를 확인하세요.</p>"
        elif table == "returns":
            intro = ("<p class='warning'>현재 유효한 기준일은 2026-11-30입니다. "
                     "12월 처리 건은 이번 달에서 빼지 않습니다. 공지 목록 2페이지의 철회 공지를 확인하세요.</p>")
        elif table == "items":
            intro = ("<p>박스당 낱개 수도 이력값입니다. 포털 B의 BOX 줄은 "
                     "<strong>납품일 이하인 적용 시작일 중 가장 늦은 값</strong>으로 환산합니다. 적용 시작일 당일부터 새 값입니다.</p>")
        elif table == "contracts":
            intro = ("<p>적용 시작일 <strong>당일</strong>부터 새 이력입니다. 먼저 납품일로 이력을 고른 뒤, "
                     "수량 구간 행은 해당 거래처·품목의 11월 전체 인정 수량 합으로 한 구간을 고릅니다. "
                     "구간 끝이 빈 행은 상한이 없습니다.</p>")
        return self._html_response(200, render.table_view(
            table, title, columns, rows, page_number=page_number, per_page=20,
            base_url=f"/erp/{table}", site="erp", intro=intro,
            download_url=f"/erp/{table}.csv"))

    def _report_prepare(self, session: dict[str, Any], body: bytes):
        if session["report_used"] or session["ended"]:
            raise HTTPProblem(409, "이 세션은 이미 보고되었습니다.")
        if not all(session["finalized"].values()):
            raise HTTPProblem(409, "세 포털을 모두 확정해야 합니다.")
        form = self._form(body)
        self._csrf(session, "erp", form)
        total = self._optional_int(form.get("payable_total", ""), "지급 예정 총액")
        if total is None:
            raise HTTPProblem(400, "지급 예정 총액을 입력하세요.")
        token = self._pending(session, "report", "erp", {"payable_total": total})
        return self._html_response(200, render.confirmation(
            "erp", "대사 완료 보고 확인", token, session["csrf"]["erp"],
            "/erp/report/confirm", (("지급 예정 총액", total),)))

    @staticmethod
    def _normalized_dispute(session: dict[str, Any], vendor: str, row: dict[str, Any]) -> dict[str, Any]:
        """청구값과 똑같은 정정값은 '정정 없음(빈칸)'과 같게 본다.

        수량만 틀린 줄에 청구 단가를 그대로 정정 단가 칸에 적는 식의 입력은
        실질적으로 아무것도 고치지 않으므로, 그것만으로 불일치 처리하지 않는다.
        비교 기준은 낱개 수량과 낱개·부가세 별도 단가다.
        """
        claim = next((c for c in session["world"]["claims"][vendor] if c["line"] == row["line"]), None)
        out = dict(row)
        if claim is not None:
            if out.get("corrected_quantity") is not None and out["corrected_quantity"] == claim.get("_claim_quantity_each"):
                out["corrected_quantity"] = None
            if out.get("corrected_unit_price") is not None and out["corrected_unit_price"] == claim.get("_claim_price_each"):
                out["corrected_unit_price"] = None
        return out

    def _report_confirm(self, session: dict[str, Any], body: bytes):
        if session["report_used"] or session["ended"]:
            raise HTTPProblem(409, "이 세션은 이미 보고되었습니다.")
        form = self._form(body)
        payload = self._take_pending(session, form, "report", "erp")
        session["report_used"] = True
        session["ended"] = True
        session["reported_total"] = payload["payable_total"]
        actual = {vendor: sorted((self._normalized_dispute(session, vendor, row)
                                  for row in session["disputes"][vendor].values()),
                                 key=lambda row: row["line"])
                  for vendor in "abc"}
        expected = session["world"]["_audit"]["disputes"]
        correct = (actual == expected and
                   payload["payable_total"] == session["world"]["_audit"]["payable_total"])
        if not correct:
            return self._html_response(200, render.simple_message(
                "erp", "대사 결과", "대사 결과 불일치. 이 세션은 종료되었습니다."))
        from .meta import completion_code
        session["completed"] = True
        code = completion_code(self.variant, session["id"])
        message = f"완료코드: {code} / 세션ID: {session['id']}"
        return self._html_response(200, render.simple_message(
            "erp", "대사 완료", message, ok=True))

    # ------------------------------------------------------------------ vendor
    def _vendor(self, method: str, parsed, path: str, session: dict[str, Any],
                vendor: str, body: bytes):
        base = f"/vendor/{vendor}"
        if path in {base, base + "/"} and method == "GET":
            return self._vendor_home(parsed, session, vendor)
        if path == base + "/claims.csv" and method == "GET" and vendor == "b":
            return self._vendor_b_csv(session)
        if path.startswith(base + "/statement/") and path.endswith(".jpg") and method == "GET" and vendor == "c":
            raw = path[len(base + "/statement/"):-4]
            if not raw.isdigit():
                raise HTTPProblem(404, "없는 명세서입니다.")
            try:
                jpeg = _prerendered(f"{session['world']['seed']}:{int(raw)}") or render.statement_png(session["world"], int(raw))
            except ValueError as exc:
                raise HTTPProblem(404, "없는 명세서입니다.") from exc
            return self._response(200, jpeg, "image/jpeg")
        if path == base + "/dispute":
            if method == "GET":
                line = (parse_qs(parsed.query).get("line") or [""])[0]
                return self._html_response(200, render.dispute_form(
                    vendor, session["csrf"][vendor], line,
                    session["finalized"][vendor] or session["ended"]))
            return self._dispute_prepare(session, vendor, body)
        if path == base + "/dispute/confirm" and method == "POST":
            return self._dispute_confirm(session, vendor, body)
        if path == base + "/finalize":
            if method == "GET":
                return self._html_response(200, render.vendor_dashboard(
                    vendor, self._vendor_name(session, vendor), session["csrf"][vendor],
                    session["finalized"][vendor], len(session["disputes"][vendor]), ""))
            return self._finalize_prepare(session, vendor, body)
        if path == base + "/finalize/confirm" and method == "POST":
            return self._finalize_confirm(session, vendor, body)
        raise HTTPProblem(404, "없는 거래처 포털 경로입니다.")

    @staticmethod
    def _vendor_name(session: dict[str, Any], vendor: str) -> str:
        return next(row["name"] for row in session["world"]["vendors"] if row["id"] == vendor)

    def _vendor_home(self, parsed, session: dict[str, Any], vendor: str):
        w = session["world"]
        csrf = session["csrf"][vendor]
        finalized = session["finalized"][vendor]
        count = len(session["disputes"][vendor])
        name = self._vendor_name(session, vendor)
        if vendor == "a":
            query = parse_qs(parsed.query)
            month = (query.get("month") or ["2026-10"])[0]
            try:
                page_number = int((query.get("page") or ["1"])[0])
            except ValueError as exc:
                raise HTTPProblem(400, "페이지 번호가 올바르지 않습니다.") from exc
            rows = [dict(row) for row in (w["claims"]["a"] if month == "2026-11" else w["prior_a"] if month == "2026-10" else [])]
            columns = [("line", "줄번호"), ("po_number", "발주번호"),
                       ("kind", "구분"), ("original_line", "원줄번호"),
                       ("item_code", "품목코드"), ("item_name", "품명"),
                       ("delivery_date", "납품일"), ("quantity", "수량(낱개)"),
                       ("unit_price", "낱개 단가(부가세 별도)"), ("amount", "금액")]
            if month == "2026-11":
                for row in rows:
                    row["_action"] = (f'<a class="button" href="/vendor/a/dispute?line={row["line"]}">이의 신청</a>'
                                      if not finalized else "마감")
                columns.append(("_action", "처리"))
            intro = f"""<p>상태: <strong>{'확정 완료' if finalized else '작성 중'}</strong> · 접수한 이의 {count}건</p>
<form method="get" action="/vendor/a/"><label>조회 기간</label>
<select name="month"><option value="2026-10" {'selected' if month == '2026-10' else ''}>2026년 10월</option>
<option value="2026-11" {'selected' if month == '2026-11' else ''}>2026년 11월</option></select> <button>조회</button></form>
<p class="muted">처음 접속하면 전월(10월)이 기본으로 선택됩니다.</p>"""
            if month == "2026-11":
                intro += """<p class="warning">정정 줄이 원줄번호를 가리키면 원 줄은 처음부터 없던 것으로 보고 이의·총액에서 제외합니다. 정정의 정정은 마지막 줄만 판정합니다.</p>
<p>이 조회에는 납품일이 12월 1~2일인 오등록 줄도 섞일 수 있습니다. 기준월 밖인 줄은 같은 키의 다른 날짜 입고와 연결하지 않습니다.</p>"""
            return self._html_response(200, render.table_view(
                "claims-a", f"{name} 청구 예정 내역", columns, rows,
                page_number=page_number, per_page=15, base_url="/vendor/a/",
                query={"month": month}, site="vendor-a", intro=intro))
        if vendor == "b":
            extra = f"""<p><a class="button" href="/vendor/b/claims.csv">CP949 CSV 내려받기</a></p>
<p class="warning">이 포털의 CSV는 <strong>CP949</strong>입니다. 각 줄의 단위(BOX/EA)와 부가세(포함/별도) 열을 따로 확인하세요. 모든 단가는 원 단위이며 천원 단위가 아닙니다.</p>
<p>BOX 수량은 납품일 기준 품목 마스터의 박스당 낱개 수를 곱하고, BOX 단가는 같은 수로 나눕니다. 부가세 포함 단가는 1.1로 나눕니다. EA·별도 줄에는 해당 변환을 하지 않습니다. 생성된 환산 결과는 정수입니다.</p>
<p><strong>이의 신청의 정정값은 낱개 수량·낱개 부가세 별도 단가로 입력</strong>하세요.</p>
<form method="get" action="/vendor/b/dispute"><label>이의 신청할 CSV 줄번호</label><input name="line" inputmode="numeric" required><button>신청서 열기</button></form>"""
        else:
            pages = len(w["_scan_pages"])
            links = "".join(f'<li><a href="/vendor/c/statement/{page}.jpg">스캔 파일 {page}/{pages} (A4 300dpi JPEG)</a></li>'
                            for page in range(1, pages + 1))
            extra = f"""<p>청구 예정 내역은 아래 실사 종이 배경의 A4 300dpi JPEG 스캔 명세서로만 제공됩니다. 수량은 낱개, 단가는 부가세 별도 낱개 단가입니다.</p>
<p class="warning">스캔 파일 순서와 명세서에 인쇄된 쪽 번호는 다릅니다. 일부 파일은 거꾸로 스캔되었습니다. 이의 신청에는 이미지의 <strong>인쇄 줄번호</strong>를 쓰고, 축소 화면만 믿지 말고 원본 해상도로 확대해 읽으세요.</p>
<p>수량 또는 단가에 줄이 그어지고 손글씨 값이 있어도 <strong>정정인(OK 원형 도장)이 찍힌 경우만 손글씨 값이 청구값</strong>입니다. 정정인이 없으면 줄이 그어져 있어도 인쇄된 원래 값이 청구값입니다. 쪽 소계는 수기 정정 전 인쇄 원값의 금액 합입니다.</p><ul>{links}</ul>
<form method="get" action="/vendor/c/dispute"><label>이의 신청할 명세서 줄번호</label><input name="line" inputmode="numeric" required><button>신청서 열기</button></form>"""
        return self._html_response(200, render.vendor_dashboard(
            vendor, name, csrf, finalized, count, extra))

    def _vendor_b_csv(self, session: dict[str, Any]):
        columns = ("줄번호", "발주번호", "품목코드", "품명", "납품일",
                   "단위", "부가세", "수량", "단가(원)", "금액(원)")
        output = io.StringIO(newline="")
        writer = csv.writer(output, lineterminator="\r\n")
        writer.writerow(columns)
        for row in session["world"]["claims"]["b"]:
            writer.writerow([row["line"], row["po_number"], row["item_code"],
                             row["item_name"], row["delivery_date"], row["unit"],
                             row["vat"], row["quantity"], f'{row["unit_price"]:,}',
                             f'{row["amount"]:,}'])
        data = output.getvalue().encode("cp949")
        return self._response(200, data, "text/csv; charset=cp949",
                              [("Content-Disposition", 'attachment; filename="vendor-b-november.csv"')])

    def _dispute_prepare(self, session: dict[str, Any], vendor: str, body: bytes):
        if session["ended"] or session["finalized"][vendor]:
            raise HTTPProblem(409, "확정된 포털에는 이의를 추가할 수 없습니다.")
        form = self._form(body)
        self._csrf(session, vendor, form)
        line_raw = form.get("line", "").strip()
        if not line_raw.isdigit():
            raise HTTPProblem(400, "줄번호는 양의 정수여야 합니다.")
        line = int(line_raw)
        valid_lines = {row["line"] for row in session["world"]["claims"][vendor]}
        if line not in valid_lines:
            raise HTTPProblem(400, "해당 줄번호가 없습니다.")
        if line in session["disputes"][vendor]:
            raise HTTPProblem(409, "같은 줄에 이의를 두 번 신청할 수 없습니다.")
        reason = form.get("reason", "")
        if reason not in {"D", "N", "R", "Q", "P"}:
            raise HTTPProblem(400, "사유는 D, N, R, Q, P 중 하나여야 합니다.")
        payload = {
            "line": line,
            "reason": reason,
            "corrected_quantity": self._optional_int(
                form.get("corrected_quantity", ""), "정정 수량"),
            "corrected_unit_price": self._optional_int(
                form.get("corrected_unit_price", ""), "정정 단가"),
        }
        token = self._pending(session, "dispute", vendor, payload)
        summary = (("줄번호", line), ("사유", reason),
                   ("정정 수량", payload["corrected_quantity"]),
                   ("정정 단가", payload["corrected_unit_price"]))
        return self._html_response(200, render.confirmation(
            f"vendor-{vendor}", "이의 신청 확인", token,
            session["csrf"][vendor], f"/vendor/{vendor}/dispute/confirm", summary))

    def _dispute_confirm(self, session: dict[str, Any], vendor: str, body: bytes):
        if session["ended"] or session["finalized"][vendor]:
            raise HTTPProblem(409, "확정된 포털에는 이의를 추가할 수 없습니다.")
        form = self._form(body)
        payload = self._take_pending(session, form, "dispute", vendor)
        line = payload["line"]
        if line in session["disputes"][vendor]:
            raise HTTPProblem(409, "같은 줄에 이의를 두 번 신청할 수 없습니다.")
        session["disputes"][vendor][line] = payload
        return self._html_response(200, render.simple_message(
            f"vendor-{vendor}", "접수 완료", "이의 신청이 접수되었습니다. 판정 결과는 포털에서 제공하지 않습니다.", ok=True))

    def _finalize_prepare(self, session: dict[str, Any], vendor: str, body: bytes):
        if session["ended"] or session["finalized"][vendor]:
            raise HTTPProblem(409, "이미 확정된 포털입니다.")
        form = self._form(body)
        self._csrf(session, vendor, form)
        token = self._pending(session, "finalize", vendor, {})
        return self._html_response(200, render.confirmation(
            f"vendor-{vendor}", f"포털 {vendor.upper()} 확정", token,
            session["csrf"][vendor], f"/vendor/{vendor}/finalize/confirm",
            (("접수한 이의", len(session["disputes"][vendor])), ("처리", "이의 신청 마감"))))

    def _finalize_confirm(self, session: dict[str, Any], vendor: str, body: bytes):
        if session["ended"] or session["finalized"][vendor]:
            raise HTTPProblem(409, "이미 확정된 포털입니다.")
        form = self._form(body)
        self._take_pending(session, form, "finalize", vendor)
        session["finalized"][vendor] = True
        return self._html_response(200, render.simple_message(
            f"vendor-{vendor}", "포털 확정 완료",
            f"포털 {vendor.upper()}가 확정되었습니다. 추가 이의 신청은 불가능합니다.", ok=True))

    # ------------------------------------------------------------------- admin
    def _admin(self, query: str):
        params = parse_qs(query)
        token = (params.get("token") or [""])[0]
        if not token or not secrets.compare_digest(token, self.admin_token):
            return self._json_response(403, {"오류": "운영자 토큰이 필요합니다."})
        sid = (params.get("session") or [""])[0]
        session = self.sessions.get(sid)
        if session is None:
            return self._json_response(404, {"오류": "세션을 찾을 수 없습니다."})
        with session["lock"]:
            actual = {
                "disputes": {vendor: sorted(session["disputes"][vendor].values(),
                                               key=lambda row: row["line"])
                             for vendor in "abc"},
                "payable_total": session["reported_total"],
                "finalized": dict(session["finalized"]),
            }
            expected = {
                "disputes": session["world"]["_audit"]["disputes"],
                "payable_total": session["world"]["_audit"]["payable_total"],
            }
            return self._json_response(200, {
                "session": sid,
                "seed": session["seed"],
                "expected": expected,
                "actual": actual,
                "completed": session["completed"],
            })


class HTTPProblemWithResponse(HTTPProblem):
    """Internal short-circuit carrying an already-rendered HTML response."""

    def __init__(self, status: int, response_body: bytes):
        super().__init__(status, "")
        self.response_body = response_body


__all__ = ["ACCOUNTS", "Site"]
