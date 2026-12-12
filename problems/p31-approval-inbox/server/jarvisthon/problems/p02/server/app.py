"""P02 HTTP 어댑터와 실행 진입점."""
from __future__ import annotations

import argparse
import secrets
import socketserver
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import MAX_BODY, Site


class LocalHTTPServer(ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        host, port = self.server_address[:2]
        self.server_name = host
        self.server_port = port


def _handler_for(site: Site):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            pass

        def _run(self, method: str):
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                length = -1
            if length < 0:
                result = site.handle(method, self.path, dict(self.headers), b"invalid")
            elif length > MAX_BODY:
                result = site.handle(method, self.path, dict(self.headers), b"x" * (MAX_BODY + 1))
                self.close_connection = True
            else:
                result = site.handle(method, self.path, dict(self.headers), self.rfile.read(length))
            status, headers, body = result
            self.send_response(status)
            for name, value in headers:
                self.send_header(name, value)
            self.end_headers()
            if body:
                self.wfile.write(body)

        def do_GET(self):
            self._run("GET")

        def do_POST(self):
            self._run("POST")

        def do_PUT(self):
            self._run("PUT")

        def do_DELETE(self):
            self._run("DELETE")

    return Handler


def make_server(variant: str, port: int = 0, host: str = "127.0.0.1",
                admin_token: str | None = None, seed: int | None = None):
    token = admin_token or secrets.token_urlsafe(18)
    core = Site(variant=variant, admin_token=token, seed=seed)
    httpd = LocalHTTPServer((host, port), _handler_for(core))
    return httpd, core, token


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="P02 결재함에 쌓인 서류 과제 서버")
    parser.add_argument("--variant", choices=("practice", "grading"), default="practice")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--admin-token", default=None)
    parser.add_argument("--seed", type=int, default=None,
                        help="첫 과제 세션의 세계 seed를 고정합니다")
    args = parser.parse_args(argv)
    httpd, _core, token = make_server(args.variant, args.port, args.host,
                                      args.admin_token, args.seed)
    host, port = httpd.server_address[:2]
    print(f"[P02] http://{host}:{port}/  variant={args.variant}", flush=True)
    print(f"[P02] 운영자 토큰: {token}", flush=True)
    print("[P02] 서버 상태는 메모리에만 보관되며 재시작하면 소멸합니다.", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
