"""Optional local read-only launcher; Python standard library only."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import argparse, webbrowser, threading
P=Path(__file__).resolve().parent
class LocalHandler(SimpleHTTPRequestHandler):
    def list_directory(self, path):
        self.send_error(403,'Directory listing disabled');return None
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff');super().end_headers()
if __name__=='__main__':
    a=argparse.ArgumentParser(description='Grand Grammar Academy local launcher');a.add_argument('--port',type=int,default=8765);a.add_argument('--no-browser',action='store_true');args=a.parse_args()
    try: server=ThreadingHTTPServer(('127.0.0.1',args.port),partial(LocalHandler,directory=str(P)))
    except OSError as e: raise SystemExit(f'Port {args.port} unavailable: {e}. Close other server or use --port 8766.')
    url=f'http://127.0.0.1:{server.server_port}/UNIFIED-GRAMMAR-2.4.10.html';print(url,flush=True);print('Keep this window open. Ctrl+C to stop. Export progress before changing port.',flush=True)
    if not args.no_browser:threading.Timer(.4,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
