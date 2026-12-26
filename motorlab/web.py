"""Local-only interactive control experiment server."""
import json
import math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from .model import Controller, simulate, metrics
from .experiments import tune

PAGE = Path(__file__).with_name("dashboard.html")


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if urlparse(self.path).path != "/":
            self.respond(404, b"Not found", "text/plain")
            return
        self.respond(200, PAGE.read_bytes(), "text/html; charset=utf-8")

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 <= length <= 4096:
                raise ValueError("Request too large")
            data = json.loads(self.rfile.read(length) or b"{}")
            if self.path == "/tune":
                result = tune()
            elif self.path == "/simulate":
                def number(key, default, low, high):
                    value = float(data.get(key, default))
                    if not math.isfinite(value) or not low <= value <= high:
                        raise ValueError("Invalid " + key)
                    return value
                controller = Controller(kp=number("kp", 0.8, 0, 5),
                                        ki=number("ki", 8, 0, 50),
                                        voltage_limit=number("voltage", 24, 1, 48),
                                        anti_windup=data.get("anti_windup", True) is True)
                rows = simulate(controller=controller, target=number("target", 100, 1, 200),
                                load=number("load", 0.3, 0, 1), dt=0.001)
                result = {"metrics": metrics(rows), "rows": rows[::5] + [rows[-1]]}
            else:
                self.respond(404, b"Not found", "text/plain")
                return
            self.respond(200, json.dumps(result, allow_nan=False).encode(), "application/json")
        except (ValueError, TypeError, AttributeError) as exc:
            self.respond(400, json.dumps({"error": str(exc)}).encode(), "application/json")


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("Open http://127.0.0.1:8765 (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
