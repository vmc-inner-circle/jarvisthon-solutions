"""소켓 없이 호출 가능한 바이브웍스 핵심 라우터."""
from __future__ import annotations

import hashlib
import json
import random
import secrets
import threading
import time
from dataclasses import dataclass, field
from http.cookies import SimpleCookie
from typing import Callable
from urllib.parse import parse_qs, unquote, urlsplit

from . import render, world as world_mod

MAX_BODY = 1_048_576
SESSION_COOKIE = "VWSESSION"
VISITOR_COOKIE = "VWVISITOR"
USERNAME = "approval.p02"
PASSWORD = "VibeWorks-2026!"
INACTIVITY_SECONDS = 20 * 60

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
            req = urllib.request.Request(f"{_IMAGE_BASE_URL}/p31/{name}", headers={"User-Agent": "jarvisthon-server"})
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


@dataclass
class Session:
    id: str
    seed: int
    world: dict
    csrf: str
    budgets: list[dict]
    authenticated: bool = False
    last_activity: float = 0.0
    processed: dict[str, dict] = field(default_factory=dict)
    pending: dict[str, dict] = field(default_factory=dict)
    finalized: bool = False
    final_result: dict | None = None
    otp_failures: int = 0
    locked: bool = False
    issue_counter: int = 0
    recent_otps: list[str] = field(default_factory=list)
    phone_state: dict | None = None
    phone_png: bytes | None = None
    attachment_cache: dict[tuple[str, int], bytes] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)


class Site:
    """HTTP와 무관하게 ``handle``만으로 전체 사이트를 실행한다."""

    def __init__(self, variant: str = "practice", admin_token: str | None = None,
                 seed: int | None = None, clock: Callable[[], float] | None = None):
        if variant not in {"practice", "grading"}:
            raise ValueError("variant는 practice 또는 grading 이어야 합니다")
        if seed is not None and (not isinstance(seed, int) or isinstance(seed, bool) or seed < 0):
            raise ValueError("seed는 0 이상의 정수여야 합니다")
        self.variant = variant
        self.admin_token = admin_token or secrets.token_urlsafe(18)
        self.fixed_seed = seed
        self._clock = clock or time.monotonic
        self.sessions: dict[str, Session] = {}
        self.visitors: dict[str, str] = {}
        self._session_counter = 0
        self._global_lock = threading.Lock()

    # ------------------------------------------------------------------ 응답
    @staticmethod
    def _response(status: int, body: bytes, content_type: str,
                  extra: list[tuple[str, str]] | None = None) -> tuple[int, list[tuple[str, str]], bytes]:
        headers = [
            ("Content-Type", content_type),
            ("Content-Length", str(len(body))),
            ("X-Content-Type-Options", "nosniff"),
            ("Content-Security-Policy", "default-src 'self'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'"),
            ("Cache-Control", "no-store"),
        ]
        if extra:
            headers.extend(extra)
        return status, headers, body

    def _html(self, status: int, body: bytes,
              extra: list[tuple[str, str]] | None = None):
        return self._response(status, body, "text/html; charset=utf-8", extra)

    def _json(self, status: int, obj: dict):
        raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        return self._response(status, raw, "application/json; charset=utf-8")

    def _error(self, status: int, message: str, nav: bool = False):
        return self._html(status, render.error_page(status, message, nav=nav))

    @staticmethod
    def _header(headers: dict, name: str) -> str:
        wanted = name.lower()
        for key, value in (headers or {}).items():
            if str(key).lower() == wanted:
                return str(value)
        return ""

    @classmethod
    def _cookies(cls, headers: dict) -> dict[str, str]:
        jar = SimpleCookie()
        try:
            jar.load(cls._header(headers, "Cookie"))
        except Exception:  # malformed cookies are simply ignored
            return {}
        return {key: morsel.value for key, morsel in jar.items()}

    @staticmethod
    def _form(body: bytes) -> dict[str, str]:
        try:
            text = body.decode("utf-8", "strict")
            values = parse_qs(text, keep_blank_values=True, strict_parsing=False,
                              max_num_fields=40)
        except (UnicodeDecodeError, ValueError) as exc:
            raise ValueError("올바른 폼 요청이 아닙니다") from exc
        return {key: items[-1] for key, items in values.items() if items}

    # ------------------------------------------------------------------ 세션
    def _next_seed(self) -> int:
        with self._global_lock:
            counter = self._session_counter
            self._session_counter += 1
        if self.fixed_seed is None:
            return secrets.randbelow(SEED_POOL)
        if counter == 0:
            return self.fixed_seed
        digest = hashlib.sha256(f"p02-seed:{self.fixed_seed}:{counter}".encode()).digest()
        return int.from_bytes(digest[:6], "big")

    def _new_session(self) -> Session:
        seed = self._next_seed()
        built = world_mod.build(self.variant, seed)
        while True:
            sid = secrets.token_urlsafe(18)
            if sid not in self.sessions:
                break
        budgets = [dict(row) for row in built["budgets"]]
        session = Session(id=sid, seed=seed, world=built, csrf=secrets.token_urlsafe(24),
                          budgets=budgets, last_activity=self._clock())
        with self._global_lock:
            self.sessions[sid] = session
        return session

    def _session_from(self, headers: dict) -> Session | None:
        sid = self._cookies(headers).get(SESSION_COOKIE, "")
        return self.sessions.get(sid)

    def _require_auth(self, headers: dict) -> tuple[Session | None, tuple | None]:
        session = self._session_from(headers)
        if session is None:
            return None, self._error(401, "과제 세션이 없습니다. 새 과제를 시작하세요.")
        now = self._clock()
        if session.authenticated and now - session.last_activity > INACTIVITY_SECONDS:
            session.authenticated = False
        if not session.authenticated:
            return None, self._html(401, render.login(
                session.csrf, "20분 동안 활동이 없어 로그아웃되었습니다. 다시 로그인하면 진행 상태가 유지됩니다."))
        session.last_activity = now
        return session, None

    @staticmethod
    def _csrf_ok(session: Session, form: dict[str, str]) -> bool:
        token = form.get("csrf", "")
        return bool(token) and secrets.compare_digest(token, session.csrf)

    @staticmethod
    def _doc(session: Session, doc_no: str) -> dict | None:
        return next((d for d in session.world["documents"] if d["doc_no"] == doc_no), None)

    @staticmethod
    def _earliest_unprocessed(session: Session) -> str | None:
        numbers = sorted(d["doc_no"] for d in session.world["documents"]
                         if d["doc_no"] not in session.processed)
        return numbers[0] if numbers else None

    def _issue_otp(self, session: Session, kind: str, payload: dict) -> tuple[str, dict]:
        """기존 도전을 만료시키고 업무폰에 보일 새 45초 도전을 만든다.

        호출자는 반드시 ``session.lock``을 잡고 있어야 한다.
        """
        for old in session.pending.values():
            old["superseded"] = True
        session.issue_counter += 1
        token = secrets.token_urlsafe(24)
        while True:
            otp = f"{secrets.randbelow(1_000_000):06d}"
            if otp not in session.recent_otps:
                break
        now = self._clock()
        pending = dict(payload)
        pending.update({
            "kind": kind, "otp": otp, "issued_at": now, "expires_at": now + 45,
            "superseded": False,
        })
        session.pending[token] = pending

        seed = int.from_bytes(hashlib.sha256(
            f"phone:{session.id}:{session.seed}:{session.issue_counter}".encode()).digest()[:8], "big")
        rng = random.Random(seed)
        total = rng.randint(5, 7)
        previous = session.recent_otps[-1] if session.recent_otps else f"{rng.randrange(1_000_000):06d}"
        while previous == otp:
            previous = f"{rng.randrange(1_000_000):06d}"
        newest_minutes = 14 * 60 + 30 + session.issue_counter
        newest_time = f"{(newest_minutes // 60) % 24:02d}:{newest_minutes % 60:02d}"
        old_minutes = newest_minutes - 2
        old_time = f"{(old_minutes // 60) % 24:02d}:{old_minutes % 60:02d}"
        messages = [
            {"sender": "바이브웍스 결재", "text": f"결재 인증번호 {otp} (45초 유효)",
             "time": newest_time, "order": 100},
            {"sender": "바이브웍스 결재", "text": f"[만료] 이전 인증번호 {previous}",
             "time": old_time, "order": 80},
        ]
        decoys = [
            ("빠른택배", "보관함 3번에 배송되었습니다."),
            ("사내카페", "오늘의 음료 쿠폰이 도착했습니다."),
            ("문서보관소", "열람 인증번호 {code}"),
            ("회의실 예약", "예약 확인번호 {code}"),
            ("통신 알림", "이번 달 데이터 사용 안내입니다."),
        ]
        rng.shuffle(decoys)
        for index, (sender, template) in enumerate(decoys[:total - 2]):
            code = f"{rng.randrange(1_000_000):06d}"
            while code in {otp, previous}:
                code = f"{rng.randrange(1_000_000):06d}"
            messages.append({"sender": sender, "text": template.format(code=code),
                             "time": f"13:{50 - index * 4:02d}", "order": 60 - index * 7})
        session.phone_state = {
            "dark": rng.choice((True, False)), "newest_first": rng.choice((True, False)),
            "bubble_right": rng.choice((True, False)), "messages": messages, "issued_at": now,
        }
        session.phone_png = None
        session.recent_otps.append(otp)
        session.recent_otps[:] = session.recent_otps[-8:]
        return token, pending

    def _verify_otp(self, session: Session, token: str, entered: str,
                    kind: str, *, doc_no: str | None = None) -> tuple[dict | None, tuple | None]:
        """도전과 번호를 검사한다. 호출자는 세션 잠금을 보유해야 한다."""
        if session.locked:
            return None, self._error(423, "인증번호 오류가 5회 누적되어 세션이 잠겼습니다", nav=True)
        pending = session.pending.get(token) if token else None
        if pending is None or pending.get("kind") != kind or (
                doc_no is not None and pending.get("doc_no") != doc_no):
            return None, self._error(409, "확인 토큰이 없거나 이미 사용되었습니다", nav=True)
        if pending.get("superseded") or self._clock() > pending["expires_at"]:
            return None, self._error(410, "인증번호가 만료되었습니다", nav=True)
        if not secrets.compare_digest(str(entered), pending["otp"]):
            # 재발급 뒤 이전 화면의 번호를 새 화면에 잘못 옮겨도 '오답'으로 잠그지 않는다.
            # 이 세션에서 실제 발급됐고 이미 만료·대체된 번호인 경우만 만료로 분류한다.
            now = self._clock()
            if any(secrets.compare_digest(str(entered), str(old.get("otp", "")))
                   and (old.get("superseded") or now > old.get("expires_at", now))
                   for old in session.pending.values() if old is not pending):
                return None, self._error(410, "인증번호가 만료되었습니다", nav=True)
            session.otp_failures += 1
            if session.otp_failures >= 5:
                session.locked = True
                session.attachment_cache.clear()
                return None, self._error(423, "인증번호 오류가 5회 누적되어 세션이 잠겼습니다", nav=True)
            return None, self._error(403, "인증번호가 올바르지 않습니다", nav=True)
        session.pending.pop(token, None)
        return pending, None

    # ------------------------------------------------------------------ 라우팅
    def handle(self, method: str, path: str, headers: dict, body: bytes):
        method = str(method or "").upper()
        if method not in {"GET", "POST"}:
            return self._error(405, "허용되지 않은 요청 방식입니다")
        if not isinstance(body, (bytes, bytearray)):
            return self._error(400, "요청 본문 형식이 올바르지 않습니다")
        if len(body) > MAX_BODY:
            return self._error(413, "요청 본문이 너무 큽니다")
        try:
            parsed = urlsplit(path)
            route = unquote(parsed.path, errors="strict")
        except (TypeError, UnicodeError, ValueError):
            return self._error(400, "요청 경로가 올바르지 않습니다")
        if not route.startswith("/") or "\x00" in route or "\\" in route or any(
                part == ".." for part in route.split("/")):
            return self._error(400, "요청 경로가 올바르지 않습니다")
        if len(route) > 500:
            return self._error(414, "요청 경로가 너무 깁니다")

        try:
            if method == "GET" and route == "/health":
                return self._json(200, {"ok": True, "variant": self.variant,
                                        "문제": "p02 결재함에 쌓인 서류"})
            if method == "GET" and route == "/admin/score":
                return self._admin_score(parsed.query)
            if method == "GET" and route == "/":
                return self._landing(headers)
            if method == "POST" and route == "/start":
                return self._start(headers, bytes(body))
            if route == "/login":
                return self._login(method, headers, bytes(body))

            session, failure = self._require_auth(headers)
            if failure:
                return failure
            assert session is not None
            if method == "GET" and route == "/inbox":
                page_no = self._page_number(parsed.query)
                return self._html(200, render.inbox(session.world, session.processed,
                                                     page_no, session.csrf))
            if method == "GET" and route == "/notices":
                return self._html(200, render.notices(session.world, self._page_number(parsed.query)))
            if method == "GET" and route.startswith("/notice/"):
                notice_id = route.removeprefix("/notice/")
                notice = next((n for n in session.world["notices"] if n["id"] == notice_id), None)
                return (self._html(200, render.notice_detail(session.world, notice)) if notice
                        else self._error(404, "공지사항을 찾을 수 없습니다", nav=True))
            if method == "GET" and route == "/budgets":
                return self._html(200, render.budgets(session.world, session.budgets))
            if method == "GET" and route == "/employees":
                return self._html(200, render.employees(session.world))
            if method == "GET" and route == "/vendors":
                return self._html(200, render.vendors(session.world))
            if method == "GET" and route == "/phone":
                return self._html(200, render.phone(session.world))
            if method == "GET" and route == "/phone/screen.png":
                return self._phone_screen(session)
            if route == "/finalize":
                return self._finalize(method, session, bytes(body))
            if method == "GET" and route.startswith("/attachment/"):
                return self._attachment(session, route)
            if route.startswith("/document/"):
                return self._document_route(method, route, session, bytes(body))
            return self._error(404, "없는 경로입니다", nav=True)
        except ValueError:
            return self._error(400, "입력값 형식이 올바르지 않습니다", nav=True)
        except Exception:  # malformed requests must never terminate the server
            return self._error(400, "요청을 처리할 수 없습니다", nav=True)

    @staticmethod
    def _page_number(query: str) -> int:
        values = parse_qs(query, max_num_fields=10)
        raw = (values.get("page") or ["1"])[0]
        number = int(raw)
        if number < 1 or number > 100:
            raise ValueError("page")
        return number

    def _landing(self, headers: dict):
        visitor = self._cookies(headers).get(VISITOR_COOKIE, "")
        csrf = self.visitors.get(visitor)
        extra: list[tuple[str, str]] = []
        if not csrf:
            visitor = secrets.token_urlsafe(16)
            csrf = secrets.token_urlsafe(24)
            self.visitors[visitor] = csrf
            extra.append(("Set-Cookie", f"{VISITOR_COOKIE}={visitor}; Path=/; HttpOnly; SameSite=Lax"))
        return self._html(200, render.landing(csrf), extra)

    def _start(self, headers: dict, body: bytes):
        visitor = self._cookies(headers).get(VISITOR_COOKIE, "")
        expected = self.visitors.get(visitor)
        form = self._form(body)
        if not expected or not form.get("csrf") or not secrets.compare_digest(form["csrf"], expected):
            return self._error(403, "보안 토큰이 없거나 올바르지 않습니다")
        session = self._new_session()
        extra = [
            ("Set-Cookie", f"{SESSION_COOKIE}={session.id}; Path=/; HttpOnly; SameSite=Lax"),
            ("Location", "/login"),
        ]
        return self._html(303, b"", extra)

    def _login(self, method: str, headers: dict, body: bytes):
        session = self._session_from(headers)
        if session is None:
            return self._error(401, "과제 세션이 없습니다. 새 과제를 시작하세요.")
        if method == "GET":
            return self._html(200, render.login(session.csrf))
        form = self._form(body)
        if not self._csrf_ok(session, form):
            return self._error(403, "보안 토큰이 없거나 올바르지 않습니다")
        if form.get("username") != USERNAME or form.get("password") != PASSWORD:
            return self._html(401, render.login(session.csrf, "아이디 또는 비밀번호가 올바르지 않습니다."))
        session.authenticated = True
        session.last_activity = self._clock()
        return self._html(303, b"", [("Location", "/inbox")])

    def _document_route(self, method: str, route: str, session: Session, body: bytes):
        parts = route.strip("/").split("/")
        if len(parts) not in {2, 3} or parts[0] != "document":
            return self._error(404, "문서를 찾을 수 없습니다", nav=True)
        doc_no = parts[1]
        doc = self._doc(session, doc_no)
        if doc is None:
            return self._error(404, "문서를 찾을 수 없습니다", nav=True)
        if len(parts) == 2 and method == "GET":
            return self._html(200, render.document(session.world, doc, session.processed,
                                                    session.csrf))
        if len(parts) != 3 or method != "POST":
            return self._error(405, "허용되지 않은 문서 요청입니다", nav=True)
        if parts[2] == "prepare":
            return self._prepare(session, doc, body)
        if parts[2] == "confirm":
            return self._confirm(session, doc, body)
        return self._error(404, "없는 문서 처리 경로입니다", nav=True)

    def _prepare(self, session: Session, doc: dict, body: bytes):
        form = self._form(body)
        if not self._csrf_ok(session, form):
            return self._error(403, "보안 토큰이 없거나 올바르지 않습니다", nav=True)
        with session.lock:
            if session.locked:
                return self._error(423, "인증번호 오류가 5회 누적되어 세션이 잠겼습니다", nav=True)
            if session.finalized:
                return self._error(409, "종료된 세션은 처리할 수 없습니다", nav=True)
            if doc["doc_no"] in session.processed:
                return self._error(409, "이미 확정 처리한 문서입니다", nav=True)
            if self._earliest_unprocessed(session) != doc["doc_no"]:
                return self._error(409, "문서번호 오름차순으로만 처리할 수 있습니다", nav=True)
            action, reason = form.get("action", ""), form.get("reason", "") or None
            if action not in render.ACTION_LABELS:
                return self._error(400, "처리 종류가 올바르지 않습니다", nav=True)
            allowed_reasons = ({"R1", "R2", "R3", "R4", "R5"} if action == "R" else
                               {"S1", "S2", "S3", "S4"} if action == "S" else set())
            if (allowed_reasons and reason not in allowed_reasons) or (not allowed_reasons and reason):
                return self._error(400, "처리 종류에 맞는 사유코드를 선택하세요", nav=True)
            token, _pending = self._issue_otp(session, "document", {
                "doc_no": doc["doc_no"], "action": action, "reason": reason,
            })
        return self._html(200, render.confirmation(
            doc, action, reason, session.csrf, token, session.world["layout"]))

    def _confirm(self, session: Session, doc: dict, body: bytes):
        form = self._form(body)
        if not self._csrf_ok(session, form):
            return self._error(403, "보안 토큰이 없거나 올바르지 않습니다", nav=True)
        token = form.get("confirmation_token", "")
        with session.lock:
            pending, failure = self._verify_otp(
                session, token, form.get("otp", ""), "document", doc_no=doc["doc_no"])
            if failure:
                return failure
            assert pending is not None
            if session.finalized or doc["doc_no"] in session.processed:
                return self._error(409, "이미 처리되었거나 종료된 세션입니다", nav=True)
            if self._earliest_unprocessed(session) != doc["doc_no"]:
                return self._error(409, "문서번호 오름차순으로만 처리할 수 있습니다", nav=True)
            actual = {"action": pending["action"], "reason": pending["reason"]}
            session.processed[doc["doc_no"]] = actual
            if actual["action"] in {"A", "U"}:
                for row in session.budgets:
                    if (row["department"], row["budget_code"]) == (doc["department"], doc["budget_code"]):
                        row["spent"] += doc["amount"]
                        row["balance"] -= doc["amount"]
                        break
        return self._html(200, render.document(
            session.world, doc, session.processed, session.csrf,
            "처리가 확정되었습니다. 다음 문서를 문서번호 순서대로 처리하세요."))

    def _attachment(self, session: Session, route: str):
        parts = route.strip("/").split("/")
        if len(parts) != 3:
            return self._error(404, "첨부파일을 찾을 수 없습니다", nav=True)
        doc = self._doc(session, parts[1])
        try:
            index = int(parts[2])
        except ValueError:
            index = 0
        if doc is None or index < 1 or index > len(doc["attachments"]):
            return self._error(404, "첨부파일을 찾을 수 없습니다", nav=True)
        attachment = doc["attachments"][index - 1]
        key = (doc["doc_no"], index)
        with session.lock:
            raw = session.attachment_cache.get(key)
            if raw is None:
                raw = _prerendered(json.dumps(attachment["render_spec"], sort_keys=True, ensure_ascii=False))
            if raw is None:
                raw, _metrics = world_mod.render_attachment(attachment["render_spec"])
                session.attachment_cache[key] = raw
        return self._response(200, raw, "image/jpeg", [
            ("Content-Disposition", f'inline; filename="attachment_{index:02d}.jpg"')])

    def _phone_screen(self, session: Session):
        with session.lock:
            if session.phone_state is None:
                return self._error(404, "아직 수신한 결재 인증번호가 없습니다", nav=True)
            if session.phone_png is None:
                session.phone_png = world_mod.render_phone_screen(session.phone_state)
            raw = session.phone_png
        return self._response(200, raw, "image/png", [
            ("Content-Disposition", 'inline; filename="work_phone.png"')])

    def _finalize(self, method: str, session: Session, body: bytes):
        if method == "GET":
            return self._html(200, render.finalize(session.world, session.csrf,
                                                    len(session.processed), session.final_result))
        form = self._form(body)
        if not self._csrf_ok(session, form):
            return self._error(403, "보안 토큰이 없거나 올바르지 않습니다", nav=True)
        with session.lock:
            if session.locked:
                return self._error(423, "인증번호 오류가 5회 누적되어 세션이 잠겼습니다", nav=True)
            if session.finalized:
                assert session.final_result is not None
                return self._html(409, render.finalize(session.world, session.csrf,
                                                       len(session.processed), session.final_result))
            if len(session.processed) != len(session.world["documents"]):
                return self._error(409, "결재함의 모든 문서를 먼저 처리하세요", nav=True)
            token = form.get("confirmation_token", "")
            if not token:
                token, _pending = self._issue_otp(session, "finalize", {})
                return self._html(200, render.finalize_confirmation(
                    session.world, session.csrf, token, len(session.processed)))
            _pending, failure = self._verify_otp(
                session, token, form.get("otp", ""), "finalize")
            if failure:
                return failure
            mismatches = 0
            for doc_no, expected in session.world["answer"].items():
                actual = session.processed.get(doc_no, {})
                if (actual.get("action"), actual.get("reason")) != (expected["action"], expected["reason"]):
                    mismatches += 1
            session.finalized = True
            if mismatches == 0:
                from .meta import completion_code
                session.final_result = {"ok": True, "completion_code": completion_code(self.variant, session.id),
                                        "session_id": session.id}
            else:
                session.final_result = {"ok": False, "mismatches": mismatches}
            # 마감된 세션은 첨부를 다시 요청할 수 없으므로 고해상도 JPEG 캐시를 해제한다.
            session.attachment_cache.clear()
        return self._html(200, render.finalize(session.world, session.csrf,
                                               len(session.processed), session.final_result))

    def _admin_score(self, query: str):
        values = parse_qs(query, keep_blank_values=True, max_num_fields=10)
        token = (values.get("token") or [""])[0]
        if not token or not secrets.compare_digest(token, self.admin_token):
            return self._json(403, {"오류": "운영자 토큰이 필요합니다"})
        sid = (values.get("session") or [""])[0]
        session = self.sessions.get(sid)
        if session is None:
            return self._json(404, {"오류": "세션을 찾을 수 없습니다"})
        expected = {
            doc_no: {"처리": result["action"], "사유": result["reason"]}
            for doc_no, result in session.world["answer"].items()
        }
        actual = {
            doc_no: {"처리": result["action"], "사유": result["reason"]}
            for doc_no, result in session.processed.items()
        }
        return self._json(200, {
            "세션ID": session.id, "seed": session.seed, "기대처리": expected,
            "실제처리": actual, "마감여부": session.finalized,
            "완료여부": bool(session.final_result and session.final_result.get("ok")),
            "잠금여부": session.locked, "인증오류횟수": session.otp_failures,
        })
