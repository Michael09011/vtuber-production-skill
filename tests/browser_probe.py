"""Optional integration test. Only opens a synthetic local HTML page."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from network import run


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Security-Policy", "connect-src 'self'")
        self.end_headers()
        self.wfile.write(b"<button onclick=\"fetch('https://example.invalid/').catch(()=>{})\">probe</button>")

    def log_message(self,*args):
        pass


with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        result = run(server.server_port, sys.argv[1] if len(sys.argv)>1 else None,
                     1, ["button"])
        print(result)
        assert result["control_blocked_by_csp"] and result["csp_blocks"] == 1
        assert not result.get("http_guard")
    finally:
        server.shutdown()
