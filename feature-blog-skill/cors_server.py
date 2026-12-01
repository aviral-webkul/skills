# Usage: python3 cors_server.py [serve-dir] [port]   (default: current directory, port 8765)
# Local file server used to feed images to the wp-admin page during publish.
# The Access-Control-Allow-Private-Network header is required — Chrome's Private
# Network Access blocks fetches from https pages to 127.0.0.1 without it.
import http.server
import os
import sys

os.chdir(os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.getcwd()))
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8765

class CORSHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

print(f"serving {os.getcwd()} on 127.0.0.1:{PORT}")
http.server.HTTPServer(("127.0.0.1", PORT), CORSHandler).serve_forever()
