"""HTTP adapter for the socket-free P03 :class:`Site` core."""
from __future__ import annotations

import argparse
import secrets
import socketserver
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .core import MAX_BODY, Site


class _Server(ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self):
        socketserver.TCPServer.server_bind(self)
        host, port = self.server_address[:2]
        self.server_name = str(host)
        self.server_port = int(port)


class _Handler(BaseHTTPRequestHandler):
    site: Site
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):  # noqa: A003 - stdlib signature
        return

    def _run(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if length < 0:
            status, headers, body = self.site.handle(
                self.command, self.path, {key: value for key, value in self.headers.items()}, b"")
        elif length > MAX_BODY:
            status, headers, body = self.site.handle(
                self.command, self.path,
                {**{key: value for key, value in self.headers.items()}, "Content-Length": str(length)},
                b"")
        else:
            request_body = self.rfile.read(length) if length else b""
            request_headers = {key: value for key, value in self.headers.items()}
            request_headers["Content-Length"] = str(len(request_body))
            status, headers, body = self.site.handle(
                self.command, self.path, request_headers, request_body)
        self.send_response(status)
        for key, value in headers:
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    do_GET = _run
    do_POST = _run


def make_server(variant: str, port: int = 0, host: str = "127.0.0.1",
                admin_token: str | None = None, seed: int | None = None):
    token = admin_token or secrets.token_hex(16)
    core = Site(variant=variant, seed=seed, admin_token=token)
    handler = type("P03Handler", (_Handler,), {"site": core})
    httpd = _Server((host, port), handler)
    return httpd, core, token


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="P03 거래처 포털 납품내역 대사 서버")
    parser.add_argument("--variant", choices=("practice", "grading"), default="practice")
    parser.add_argument("--port", type=int, default=8763)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--admin-token", default=None)
    parser.add_argument("--seed", type=lambda value: int(value, 0), default=None,
                        help="재현용 고정 seed(생략 시 세션마다 무작위)")
    args = parser.parse_args(argv)
    httpd, core, token = make_server(
        args.variant, port=args.port, host=args.host,
        admin_token=args.admin_token, seed=args.seed)
    host, port = httpd.server_address[:2]
    print(f"[P03] http://{host}:{port}/ variant={core.variant}", flush=True)
    print(f"[P03] admin-token={token}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

