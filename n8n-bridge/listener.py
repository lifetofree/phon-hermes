#!/usr/bin/env python3
"""n8n bridge listener — รับคำสั่งจาก n8n แล้วรัน dispatch script บน host (whitelist เท่านั้น)"""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json, subprocess, os
TOKEN = open(os.path.expanduser('~/n8n-bridge/token')).read().strip()
SCRIPTS = {
  'dispatch-chief-pick': '/home/lifetofree/hermes-agent/scripts/check-research-picked.sh',
  'dispatch-watchdog': '/home/lifetofree/hermes-agent/scripts/dispatch-watchdog.sh',
  'loop-stall-check': '/home/lifetofree/hermes-agent/scripts/check-loop-stall.sh',
}
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        if self.path != '/run': self.send_error(404); return
        n = int(self.headers.get('Content-Length', 0))
        try: body = json.loads(self.rfile.read(n))
        except Exception: self.send_error(400); return
        if body.get('token') != TOKEN: self.send_error(403); return
        script = SCRIPTS.get(body.get('job'))
        if not script: self.send_error(400); return
        r = subprocess.run(['bash', script], capture_output=True, text=True, timeout=120)
        out = (r.stdout + r.stderr)[-800:]
        self.send_response(200); self.send_header('Content-Type','application/json'); self.end_headers()
        self.wfile.write(json.dumps({"ok": True, "exit": r.returncode, "output": out}, ensure_ascii=False).encode())
HTTPServer(('172.17.0.1', 7788), H).serve_forever()
