#!/usr/bin/env python3
"""Zen Go proxy: แทง x-opencode-session ให้ 9router (ซึ่งส่ง custom header เองไม่ได้)
รับ request ที่ :8091 → ส่งต่อ https://opencode.ai/inference/go/openai/v1/<path>
"""
import http.server, urllib.request, json

UPSTREAM = "https://opencode.ai/inference/go/openai/v1"
SESSION = "rakazo-fleet-01"
HOP = {"connection", "keep-alive", "transfer-encoding", "te", "trailers", "upgrade", "host", "content-length"}

class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _proxy(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        url = UPSTREAM + self.path
        req = urllib.request.Request(url, data=body, method=self.command)
        for k, v in self.headers.items():
            if k.lower() in HOP:
                continue
            req.add_header(k, v)
        req.add_header("x-opencode-session", SESSION)
        try:
            resp = urllib.request.urlopen(req, timeout=600)
            data = resp.read()
            self.send_response(resp.status)
            for k, v in resp.getheaders():
                if k.lower() in ("content-length", "connection", "transfer-encoding"):
                    continue
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            self.send_header("Content-Type", e.headers.get("Content-Type", "application/json"))
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    do_POST = _proxy
    do_GET = _proxy

    def log_message(self, fmt, *args):
        pass

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("0.0.0.0", 8091), H).serve_forever()
