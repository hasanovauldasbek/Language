"""Open the LINGUA STUDIO website on the local computer."""

import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import socket
import webbrowser


DEFAULT_PORT = 8766


class LocalSite(ThreadingHTTPServer):
    # With the Windows default SO_REUSEADDR, a second launcher may bind the same port.
    allow_reuse_address = not hasattr(socket, 'SO_EXCLUSIVEADDRUSE')

    def server_bind(self):
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=DEFAULT_PORT, help=f'Local port (default: {DEFAULT_PORT}).')
    parser.add_argument('--no-open', action='store_true', help='Print the address without opening the default browser.')
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error('Expected a port between 0 and 65535.')
    root = Path(__file__).resolve().parent.parent
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(root))
    try:
        server = LocalSite(('127.0.0.1', args.port), handler)
    except OSError as error:
        parser.exit(1, f'Не удалось открыть http://127.0.0.1:{args.port}/ ({error}). '
                    'Если LINGUA STUDIO уже запущена, откройте этот адрес в браузере.\n')
    with server:
        url = f'http://127.0.0.1:{server.server_port}/'
        print(url, flush=True)
        if not args.no_open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
