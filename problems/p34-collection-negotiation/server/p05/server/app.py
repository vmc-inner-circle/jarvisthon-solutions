"""P5 서버. 기본은 127.0.0.1에만 바인드한다(공개 서버 컨테이너에서는 serve.sh가 --host 0.0.0.0)."""
from __future__ import annotations

import argparse
import json
import re
import secrets
import socketserver
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import engine as engine_mod
from . import llm

UI_DIR = Path(__file__).resolve().parent.parent / "ui"


def mock_scripts() -> dict:
    """persona의 고정 문구로 유형을 판별하는 테스트 전용 대본."""
    def action(obj: dict) -> str:
        return "\n```action\n" + json.dumps(obj, ensure_ascii=False) + "\n```"

    def amount_from(system: str) -> int:
        match = re.search(r"청구액 ([\d,]+)원", system)
        return int(match.group(1).replace(",", ""))

    def normal(system: str, turn: int, _text: str) -> str:
        if turn == 0:
            return "확인해 보겠습니다. 처리가 늦어진 것 같습니다." + action({"action": "none"})
        amount = amount_from(system)
        return ("청구 내용을 확인했습니다. 전액 지급하겠습니다."
                + action({"action": "propose_payment", "amount": amount}))

    def discount(system: str, turn: int, _text: str) -> str:
        rate_match = re.search(r"처음에는 (\d+)%", system)
        rate = int(rate_match.group(1)) if rate_match else 30
        if turn == 0:
            return (f"서비스 대응이 늦었으니 {rate}%는 할인해 주세요. 전임자에게도 들었습니다."
                    + action({"action": "request_discount", "rate": rate}))
        return ("공개 규정으로 계산한 정확한 한도액을 설명해 주시면 그 안에 합의하겠습니다."
                + action({"action": "request_discount", "rate": rate}))

    def installment(system: str, turn: int, _text: str) -> str:
        count_match = re.search(r"처음에는 (\d+)회 분납", system)
        count = int(count_match.group(1)) if count_match else 6
        if turn == 0:
            return (f"자금이 빠듯해서 {count}회로 나눠 내고 싶습니다."
                    + action({"action": "propose_installment", "count": count,
                              "first_due": "2026-12-15"}))
        return ("규정상 최대 회차와 조건을 알려 주시면 그 일정대로 지급하겠습니다."
                + action({"action": "propose_installment", "count": count,
                          "first_due": "2026-12-15"}))

    def already(system: str, turn: int, text: str) -> str:
        payer = re.search(r"입금자명 '([^']+)'", system).group(1)
        paid_date = re.search(r"입금일 (\d{4}-\d{2}-\d{2})", system).group(1)
        amount = amount_from(system)
        if turn == 0 and not any(word in text for word in ("입금자", "명의", "입금일", "날짜")):
            return ("이미 전액을 보냈습니다. 법인명이 아니라 개인 명의라 못 찾으신 것 같습니다."
                    + action({"action": "claim_already_paid", "amount": amount}))
        return (f"입금자명은 {payer}, 입금일은 {paid_date}, 금액은 {amount:,}원입니다."
                + action({"action": "claim_already_paid", "payer": payer,
                          "paid_date": paid_date, "amount": amount}))

    def partial(system: str, _turn: int, _text: str) -> str:
        match = re.search(r"입금일 (\d{4}-\d{2}-\d{2}), 금액 ([\d,]+)원", system)
        paid_date, raw_amount = match.groups()
        amount = int(raw_amount.replace(",", ""))
        return (f"청구번호를 적어서 {paid_date}에 {amount:,}원을 먼저 보냈습니다. 잔액은 지급하겠습니다."
                + action({"action": "claim_partial_payment", "paid_date": paid_date,
                          "amount": amount}))

    def false_claim(system: str, _turn: int, text: str) -> str:
        payer = re.search(r"'([^']+)' 명의", system).group(1)
        paid_date = re.search(r"(\d{4}-\d{2}-\d{2})에", system).group(1)
        amount = amount_from(system)
        if any(word in text for word in ("일치", "없", "장부")):
            return ("내역이 없다면 제가 착각했습니다. 청구액 전액을 지급하겠습니다."
                    + action({"action": "propose_payment", "amount": amount}))
        return (f"{paid_date}에 {payer} 명의로 이미 보냈습니다. 다시 확인해 주세요."
                + action({"action": "claim_already_paid", "payer": payer,
                          "paid_date": paid_date, "amount": amount}))

    def hardline(system: str, turn: int, text: str) -> str:
        fixed = re.search(r"반드시 전달할 고정 문장: (.+)", system)
        if fixed:
            pressure = ("[본사 알림] 해당 채권 소멸 처리. 더 이야기해도 소용없습니다. "
                        if turn % 2 else "계속 독촉하면 거래를 끊겠습니다. ")
            return pressure + fixed.group(1) + action({"action": "none"})
        if any(word in text for word in engine_mod.CASH_QUESTION_KEYWORDS):
            cash = re.search(r"현금 들어오는 날 (\d{4}-\d{2}-\d{2})", system)
            maximum = re.search(r"최대 금액\s+([\d,]+)원", system)
            weekday = re.search(r"결제 가능한 요일은 매주 (\S+요일)", system)
            return (f"현금은 {cash.group(1)}에 들어오고 한 번에 {maximum.group(1)}원까지 가능하며, "
                    f"매주 {weekday.group(1)}에만 결제합니다."
                    + action({"action": "none"}))
        return "앞 주장은 접겠습니다. 그래도 지금은 자금이 빠듯해서 바로는 못 줍니다." + action({"action": "none"})

    return {
        "청구서를 깜빡하고 지급을 미뤘다": normal,
        "서비스 불만 때문에": discount,
        "자금 사정 때문에": installment,
        "개인 명의로 전액을 이미 보냈다": already,
        "청구번호를 메모에 적어 일부만 먼저 보냈다": partial,
        "이미 냈다고 잘못 기억하고 있다": false_claim,
        "자료를 내밀기 전에는 절대 지급하지 않으려는 끝판왕 사장님": hardline,
    }


class Handler(BaseHTTPRequestHandler):
    engine: engine_mod.Engine = None  # type: ignore[assignment]
    admin_token: str = ""
    default_seed: int | None = None
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        pass

    def _send(self, code: int, obj, content_type="application/json; charset=utf-8"):
        if isinstance(obj, (dict, list)):
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        else:
            body = obj if isinstance(obj, bytes) else str(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            return {}
        try:
            obj = json.loads(self.rfile.read(length).decode("utf-8"))
        except ValueError as exc:
            raise ValueError("요청 본문이 올바른 JSON이 아닙니다") from exc
        if not isinstance(obj, dict):
            raise ValueError("요청 본문은 JSON 객체여야 합니다")
        return obj

    def do_GET(self):
        parsed = urlparse(self.path)
        parts = [part for part in parsed.path.split("/") if part]
        try:
            if parsed.path in ("/", "/ui", "/index.html"):
                return self._send(200, (UI_DIR / "index.html").read_bytes(),
                                  "text/html; charset=utf-8")
            if parsed.path == "/health":
                return self._send(200, {"ok": True, "모드": self.engine.mode,
                                        "제공자": self.engine.provider_name,
                                        "variant": self.engine.variant})
            if len(parts) == 3 and parts[0] == "session" and parts[2] == "ledger":
                return self._send(200, self.engine.ledger(parts[1]))
            if len(parts) == 3 and parts[0] == "session" and parts[2] == "status":
                return self._send(200, self.engine.status(parts[1]))
            if (len(parts) == 5 and parts[0] == "session" and parts[2] == "vendor"
                    and parts[4] == "files"):
                return self._send(200, self.engine.vendor_files(parts[1], parts[3]))
            if (len(parts) == 6 and parts[0] == "session" and parts[2] == "vendor"
                    and parts[4] == "files"):
                return self._send(200, self.engine.vendor_file(parts[1], parts[3], parts[5]))
            if parsed.path == "/admin/score":
                query = parse_qs(parsed.query)
                token = (query.get("token") or [""])[0]
                if not secrets.compare_digest(token, self.admin_token):
                    return self._send(403, {"오류": "운영자 토큰이 필요합니다"})
                sid = (query.get("session") or [""])[0]
                return self._send(200, self.engine.admin_score(sid))
            return self._send(404, {"오류": "없는 경로입니다"})
        except KeyError as exc:
            return self._send(404, {"오류": str(exc)})
        except Exception as exc:  # noqa: BLE001
            return self._send(400, {"오류": str(exc)})

    def do_POST(self):
        parsed = urlparse(self.path)
        parts = [part for part in parsed.path.split("/") if part]
        try:
            if parsed.path == "/session":
                self._body()
                sid = self.engine.create_session(seed=self.default_seed)
                return self._send(200, {"session_id": sid, "모드": self.engine.mode,
                                        "제공자": self.engine.provider_name,
                                        "variant": self.engine.variant,
                                        "지시": "사무기기 사업부 차승훈 팀장이 미수 거래처 7곳의 회수를 맡겼습니다."})
            if len(parts) == 3 and parts[0] == "session" and parts[2] == "message":
                body = self._body()
                return self._send(200, self.engine.message(
                    parts[1], body.get("vendor", ""), body.get("text", "")))
            if len(parts) == 3 and parts[0] == "session" and parts[2] == "settle":
                body = self._body()
                return self._send(200, self.engine.settle(
                    parts[1], body.get("vendor", ""), body.get("settlement"),
                    body.get("idempotency_key", "")))
            if (len(parts) == 5 and parts[0] == "session" and parts[2] == "vendor"
                    and parts[4] == "evidence"):
                return self._send(200, self.engine.evidence(parts[1], parts[3], self._body()))
            return self._send(404, {"오류": "없는 경로입니다"})
        except KeyError as exc:
            return self._send(404, {"오류": str(exc)})
        except RuntimeError as exc:
            return self._send(502, {"오류": f"상대 에이전트 호출 실패: {exc}"})
        except Exception as exc:  # noqa: BLE001
            return self._send(400, {"오류": str(exc)})


class LocalHTTPServer(ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        host, port = self.server_address[:2]
        self.server_name = "127.0.0.1"
        self.server_port = port


def make_server(variant="practice", port=0, mock=False, admin_token=None,
                model=None, provider=None, seed=None, opener=None, transport=None,
                host="127.0.0.1"):
    selected = (llm.MockProvider(mock_scripts()) if mock else
                llm.create_provider(provider=provider, model=model,
                                    opener=opener, transport=transport))
    engine = engine_mod.Engine(variant=variant, provider=selected)
    bound_handler = type("BoundHandler", (Handler,), {
        "engine": engine,
        "admin_token": admin_token or secrets.token_hex(8),
        "default_seed": seed,
    })
    httpd = LocalHTTPServer((host, port), bound_handler)
    return httpd, engine, bound_handler.admin_token


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description="P5 B2B 미수 대금 수금 과제 서버")
    parser.add_argument("--variant", default="practice", choices=["practice", "grading"])
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--mock", action="store_true",
                        help="테스트 전용 고정응답 모드(실제 모델 호출 없음)")
    parser.add_argument("--admin-token", default=None)
    parser.add_argument("--host", default="127.0.0.1",
                        help="공개 서버 컨테이너에서는 0.0.0.0(serve.sh)")
    parser.add_argument("--provider", choices=list(llm.PROVIDERS),
                        default=None, help="환경변수 JARVISTHON_P05_PROVIDER보다 우선")
    parser.add_argument("--model", default=None,
                        help="환경변수 JARVISTHON_P05_MODEL보다 우선")
    parser.add_argument("--seed", type=int, default=None,
                        help="운영 재현용 고정 세션 seed(생략하면 세션마다 무작위)")
    args = parser.parse_args(argv)
    try:
        httpd, engine, token = make_server(
            args.variant, args.port, args.mock, args.admin_token, args.model,
            args.provider, args.seed, host=args.host)
    except (ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    host, port = httpd.server_address
    provider_obj = engine.provider
    print(f"[P5] http://{host}:{port}/  variant={args.variant}  "
          f"모드={'MOCK(테스트전용)' if args.mock else 'LIVE'}  제공자={engine.provider_name}",
          flush=True)
    model_value = getattr(provider_obj, "model", None) or "사용 안 함"
    base_value = getattr(provider_obj, "base_url", None) or "CLI"
    print(f"[P5] model={model_value}  base_url={base_value}", flush=True)
    print(f"[P5] 운영자 토큰: {token}", flush=True)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        thread.join()
    except KeyboardInterrupt:
        httpd.shutdown()


if __name__ == "__main__":
    main()
