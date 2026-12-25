import argparse
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from weather import forecast, CITIES

ROOT = Path(__file__).resolve().parent / "web"
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml", ".ttf": "font/ttf"}
FILES = {"/" + p.relative_to(ROOT).as_posix(): p for p in ROOT.rglob("*") if p.suffix in TYPES}
FILES["/"] = ROOT / "index.html"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        req = urlsplit(self.path)
        if req.path == "/api/forecast":
            args = parse_qs(req.query)
            city = args.get("city", ["hcm"])[0]
            if city not in CITIES:
                return self.send_error(400)
            data = forecast(city, args.get("online") == ["1"])
            body, mime = json.dumps(data, allow_nan=False).encode(), "application/json"
        elif req.path in FILES:
            file = FILES[req.path]
            body, mime = file.read_bytes(), TYPES[file.suffix]
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description="SmartHome")
    parser.add_argument("--no-browser", action="store_true", help="Không tự mở trình duyệt")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    with server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"SmartHome  {url}   |   Ctrl+C để dừng", flush=True)
        if not args.no_browser:
            threading.Timer(0.3, webbrowser.open, args=(url,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Đã dừng SmartHome.")


if __name__ == "__main__":
    main()
