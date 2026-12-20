import json
import os
import urllib.parse
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(BASE_DIR, "public")
SKINS_PATH = os.path.join(BASE_DIR, "data", "skins.json")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def _send_json(self, status: int, payload: object) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/skins":
            with open(SKINS_PATH, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        if parsed.path == "/api/nickname":
            qs = urllib.parse.parse_qs(parsed.query)
            uid = (qs.get("id") or [""])[0].strip()
            zone = (qs.get("zone") or [""])[0].strip()
            if not uid or not zone:
                self._send_json(400, {"error": "id and zone are required"})
                return
            url = f"https://api.isan.eu.org/nickname/ml?id={urllib.parse.quote(uid)}&zone={urllib.parse.quote(zone)}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    self._send_json(200, json.loads(resp.read().decode("utf-8")))
            except Exception as exc:
                self._send_json(502, {"error": str(exc)})
            return

        if parsed.path.startswith("/i/"):
            rel = parsed.path.lstrip("/")
            local_path = os.path.join(PUBLIC_DIR, rel)
            if not os.path.exists(local_path):
                os.makedirs(os.path.dirname(local_path), exist_ok=True)
                try:
                    req = urllib.request.Request(
                        f"https://skin.stokmole.com{parsed.path}",
                        headers={"User-Agent": "Mozilla/5.0"},
                    )
                    with urllib.request.urlopen(req, timeout=10) as resp:
                        with open(local_path, "wb") as f:
                            f.write(resp.read())
                except Exception:
                    self.send_error(404)
                    return
            super().do_GET()
            return

        super().do_GET()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"MLBB Skin Checker running at http://127.0.0.1:{port}")
    server.serve_forever()
