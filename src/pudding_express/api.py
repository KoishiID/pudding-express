"""Serve only pre-rendered public images. A request never runs a renderer or loads a URL."""

import argparse
import hashlib
import json
import os
import re
import ssl
import threading
import time
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import copyfileobj
from urllib.parse import parse_qsl

from .options import MODES, THEME_NAMES, check_login, variant

ROUTE = re.compile(r"/v1/calendar/([a-zA-Z0-9-]{1,39})[.](gif|png)")
HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Cross-Origin-Resource-Policy": "cross-origin",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
}


def resolve_image(root: Path, request_path: str):
    route, _, query = request_path.partition("?")
    match = ROUTE.fullmatch(route)
    if not match:
        raise FileNotFoundError
    login = check_login(match[1])
    options = {}
    for k, v in parse_qsl(query, keep_blank_values=True, strict_parsing=True, max_num_fields=3):
        if k not in ("theme", "mode", "show_tools") or k in options:
            raise ValueError("Unknown or duplicate option")
        options[k] = v
    tools = options.get("show_tools", "false")
    if tools not in ("true", "false"):
        raise ValueError("Expected true or false")
    key = variant(
        options.get("theme", "strawberry"), options.get("mode", "auto"), tools == "true"
    )
    path = root / login / key / ("pudding." + match[2])
    if (
        path.is_symlink()
        or path.parent.is_symlink()
        or path.parent.parent.is_symlink()
        or not path.resolve().is_relative_to(root)
    ):
        raise FileNotFoundError
    return path, "image/" + match[2]


class WindowLimit:
    def __init__(self, limit):
        self.limit = limit
        self.clients = OrderedDict()
        self.lock = threading.Lock()

    def allow(self, address):
        with self.lock:
            now = time.monotonic()
            start, count = self.clients.pop(address, (now, 0))
            if now - start >= 60:
                start, count = now, 0
            self.clients[address] = start, count + 1
            if len(self.clients) > 4096:
                self.clients.popitem(last=False)
            return count < self.limit


class Handler(BaseHTTPRequestHandler):
    server_version = "PuddingExpress"
    sys_version = ""

    def log_message(self, *_):
        # Do not record logins, raw query strings or visitor addresses.
        pass

    def reply(self, status, kind, size, etag=None):
        self.send_response(status)
        for name, value in HEADERS.items():
            self.send_header(name, value)
        self.send_header("Content-Type", kind)
        if status != 304:
            self.send_header("Content-Length", str(size))
        if status == 429:
            self.send_header("Retry-After", "60")
        if status == 405:
            self.send_header("Allow", "GET, HEAD")
        if etag:
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", "public, max-age=300, stale-if-error=86400")
        else:
            self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def json_body(self, status, data):
        body = json.dumps(data, separators=(",", ":")).encode("utf-8")
        self.reply(status, "application/json; charset=utf-8", len(body))
        if self.command != "HEAD":
            self.wfile.write(body)

    def parse_request(self):
        if not super().parse_request():
            return False
        if not self.server.rate.allow(self.client_address[0]):
            self.json_body(429, {"error": "try again later"})
            return False
        return True

    def do_GET(self):
        if self.path == "/v1/health":
            return self.json_body(200, {"status": "ok"})
        if self.path == "/v1/themes":
            return self.json_body(
                200,
                {
                    "themes": THEME_NAMES,
                    "modes": MODES,
                    "defaults": {"theme": "strawberry", "mode": "auto", "show_tools": False},
                    "pre_generated": True,
                },
            )
        if len(self.path) > 512:
            return self.json_body(414, {"error": "URL too long"})
        try:
            path, kind = resolve_image(self.server.root, self.path)
            if not path.is_file():
                raise FileNotFoundError
            stream = path.open("rb")
        except ValueError:
            return self.json_body(400, {"error": "invalid parameter"})
        except (OSError, RuntimeError):
            return self.json_body(404, {"error": "image not generated"})
        with stream:
            size = os.fstat(stream.fileno()).st_size
            sig = stream.read(8)
            valid = (
                sig.startswith((b"GIF89a", b"GIF87a"))
                if kind == "image/gif"
                else sig == b"\x89PNG\r\n\x1a\n"
            )
            if not valid:
                return self.json_body(503, {"error": "invalid image"})
            stream.seek(0)
            etag = self.server.etag(path, stream)
            tags = [
                item.strip().removeprefix("W/")
                for item in self.headers.get("If-None-Match", "").split(",")
            ]
            if etag in tags or "*" in tags:
                return self.reply(304, kind, size, etag)
            self.reply(200, kind, size, etag)
            if self.command != "HEAD":
                stream.seek(0)
                copyfileobj(stream, self.wfile, 65536)

    do_HEAD = do_GET

    def unsupported(self):
        self.json_body(405, {"error": "read only"})

    do_POST = do_DELETE = do_PUT = do_PATCH = do_OPTIONS = do_TRACE = do_CONNECT = unsupported


class ImageServer(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 32

    def __init__(self, address, root, context, rpm=120):
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir() or rpm < 1:
            raise ValueError("Use a catalog directory and a positive request limit")
        self.context = context
        self.slots = threading.BoundedSemaphore(24)
        self.tags = OrderedDict()
        self.lock = threading.Lock()
        self.rate = WindowLimit(rpm)
        super().__init__(address, Handler)

    def etag(self, path, stream):
        # The generator replaces a finished file, never edits an in-flight response.
        meta = os.fstat(stream.fileno())
        key = (path, meta.st_ino, meta.st_mtime_ns, meta.st_size)
        with self.lock:
            if key in self.tags:
                return self.tags[key]
        value = '"' + hashlib.file_digest(stream, "sha256").hexdigest() + '"'
        with self.lock:
            self.tags[key] = value
            if len(self.tags) > 1024:
                self.tags.popitem(last=False)
        return value

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            request.settimeout(10)
            with self.context.wrap_socket(request, server_side=True) as tls:
                self.finish_request(tls, client_address)
        except (ssl.SSLError, ConnectionError, TimeoutError):
            pass
        finally:
            request.close()
            self.slots.release()


def server_context(cert, key):
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(cert, key)
    ctx.set_alpn_protocols(["http/1.1"])
    return ctx


def main():
    args = argparse.ArgumentParser(
        description="Read-only HTTPS catalog for pre-rendered calendars"
    )
    args.add_argument("--root", type=Path, required=True)
    args.add_argument("--cert", type=Path, required=True, help="PEM certificate chain")
    args.add_argument(
        "--key", type=Path, required=True, help="PEM key outside the public catalog"
    )
    args.add_argument("--host", default="127.0.0.1")
    args.add_argument("--port", type=int, default=8443)
    args.add_argument("--rpm", type=int, default=120, help="Requests per peer IP in 60 seconds")
    opt = args.parse_args()
    try:
        if opt.key.resolve().is_relative_to(opt.root.resolve()):
            args.error("Keep private keys outside the public catalog")
        with ImageServer(
            (opt.host, opt.port), opt.root, server_context(opt.cert, opt.key), opt.rpm
        ) as server:
            print(f"Listening on https://{opt.host}:{server.server_port}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (ValueError, OSError) as error:
        args.error(str(error))


if __name__ == "__main__":
    main()
