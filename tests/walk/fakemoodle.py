import http.server,json
class H(http.server.BaseHTTPRequestHandler):
    def _s(self,c,b): self.send_response(c); self.end_headers(); self.wfile.write(b)
    def do_GET(self): self._s(200,b"file for "+self.path.encode()) if self.headers["X-LIL-Key"]=="k" else self._s(404,b"")
    def do_POST(self):
        d=json.loads(self.rfile.read(int(self.headers["Content-Length"]))); print(self.headers["Host"],d,flush=True)
        self._s(*((409,b'{"ok":false,"error":"The learner has started a newer attempt. Mark that one."}') if d["submission"]==902 else (200,b'{"ok":true}')))
http.server.HTTPServer(("127.0.0.1",8103),H).serve_forever()
