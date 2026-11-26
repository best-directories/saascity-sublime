import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from mcp_client import call_mcp_tool, format_readiness_report


class _MockHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "result": {
                "content": [{"type": "text", "text": "Score 92/100"}],
                "structuredContent": {
                    "url": "https://saascity.io",
                    "score": 92,
                    "verdict": "ready",
                    "httpStatus": 200,
                    "responseMs": 140,
                    "checks": [{"label": "HTTPS", "status": "pass", "detail": "OK"}],
                },
            },
        }
        self.wfile.write(json.dumps(payload).encode("utf-8"))

    def log_message(self, fmt, *args):
        return


class TestMCPClient(unittest.TestCase):
    def test_call_and_format(self):
        srv = HTTPServer(("127.0.0.1", 0), _MockHandler)
        port = srv.server_address[1]
        thread = threading.Thread(target=srv.handle_request, daemon=True)
        thread.start()
        try:
            res = call_mcp_tool("http://127.0.0.1:{}".format(port), "check_launch_readiness", {"url": "https://saascity.io"})
            md = format_readiness_report(res["structured"], res["text"])
            self.assertIn("92/100", md)
            self.assertIn("[PASS] HTTPS", md)
        finally:
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
