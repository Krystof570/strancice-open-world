"""Only the in-memory HTML is served on loopback. Reject all nonlocal requests."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import threading
def load_page(page,body):
    if isinstance(body,str):body=body.encode()
    class Document(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!='/':
                self.send_response(204)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def log_message(self,*args):pass
    with ThreadingHTTPServer(('127.0.0.1',0),Document) as server:
        url='http://127.0.0.1:%s/'%server.server_port
        page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(url) else route.abort())
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:page.goto(url)
        finally:server.shutdown()
    page.context.set_offline(True)
