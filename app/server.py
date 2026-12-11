"""Loopback lab fixture. Returns only synthetic data."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/api/parcel":
            code, payload = 200, {"status": "ready", "parcel_id": "SAMPLE-01"}
        elif url.path == "/api/health":
            code, payload = 200, {"status": "ok"}
        else:
            code, payload = 404, {"error": "not found"}
        payload.update(
            path=url.path,
            query=url.query,
            forwarded_host=self.headers.get("X-Forwarded-Host"),
            forwarded_proto=self.headers.get("X-Forwarded-Proto"),
        )
        data = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
