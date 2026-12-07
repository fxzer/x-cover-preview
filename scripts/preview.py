#!/usr/bin/env python3
"""X 长文封面多端预览 & 安全区标注下载本地工作台"""

import argparse
import functools
import http.server
import json
import mimetypes
import os
import socket
import subprocess
import sys
import urllib.parse
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
HTML_PATH = SKILL_DIR / "assets" / "preview.html"


def find_free_port(start: int = 18740) -> int:
    for port in range(start, start + 100):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class PreviewHandler(http.server.BaseHTTPRequestHandler):
    def __init__(self, *args, image_path: Path | None, title: str, **kwargs):
        self.image_path = image_path
        self.article_title = title
        super().__init__(*args, **kwargs)

    def log_message(self, format, *args):
        pass

    def _send(self, status: int, body: bytes, ctype: str):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            self._send(200, HTML_PATH.read_bytes(), "text/html; charset=utf-8")
            return

        if parsed.path == "/api/init":
            payload = {
                "hasImage": bool(self.image_path and self.image_path.is_file()),
                "filename": self.image_path.name if self.image_path else None,
                "title": self.article_title,
            }
            self._send(200, json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
            return

        if parsed.path == "/api/image":
            if not self.image_path or not self.image_path.is_file():
                self._send(404, b"Not Found", "text/plain")
                return
            ctype, _ = mimetypes.guess_type(str(self.image_path))
            self._send(200, self.image_path.read_bytes(), ctype or "image/png")
            return

        self._send(404, b"Not Found", "text/plain")


def main():
    parser = argparse.ArgumentParser(description="启动 X 长文封面多端预览与安全区标注工作台")
    parser.add_argument("image", nargs="?", help="本地封面图片路径（可选，不传也可在页面拖拽上传）")
    parser.add_argument("--title", default="X 长文封面在手机端被切边挡字？看懂这个安全区", help="模拟显示的文章标题")
    parser.add_argument("--port", type=int, default=0, help="指定监听端口（默认自动分配）")
    parser.add_argument("--no-open", action="store_true", help="仅启动服务，不自动调用系统浏览器打开")
    args = parser.parse_args()

    img_path = Path(args.image).expanduser().resolve() if args.image else None
    if args.image and (not img_path or not img_path.is_file()):
        print(f"❌ 找不到图片文件: {args.image}", file=sys.stderr)
        sys.exit(1)

    port = args.port or find_free_port()
    url = f"http://127.0.0.1:{port}/"

    handler = functools.partial(PreviewHandler, image_path=img_path, title=args.title)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)

    print(json.dumps({
        "status": "ready",
        "url": url,
        "image": str(img_path) if img_path else None,
        "title": args.title,
    }, ensure_ascii=False), flush=True)

    if not args.no_open:
        if sys.platform == "darwin":
            subprocess.Popen(["open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif sys.platform.startswith("linux"):
            subprocess.Popen(["xdg-open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
