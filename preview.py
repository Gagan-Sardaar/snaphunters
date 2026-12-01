#!/usr/bin/env python3
"""Preview the website on this computer the way Cloudflare Pages will serve it.

Usage:  python3 preview.py [port]      ("Preview website.command" runs it for you)

Like Cloudflare Pages: pages are reached without ".html" (/about), an old ".html" address is sent
on to the short one, the redirects in site/_redirects are followed, and any address that does not
exist shows the page-not-found page. Nothing is kept in the browser's cache, so a page rebuilt
with build.py shows on the next reload. Only this computer can open it.
"""
import http.server
import sys
import urllib.parse
from pathlib import Path

SITE = (Path(__file__).resolve().parent / 'site').resolve()
TYPES = {'.html': 'text/html; charset=utf-8', '.css': 'text/css', '.webp': 'image/webp', '.jpg': 'image/jpeg',
         '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.xml': 'application/xml',
         '.txt': 'text/plain; charset=utf-8'}


def redirects():
    """The simple rules in site/_redirects: from, to and status, one per line."""
    rules = {}
    f = SITE / '_redirects'
    if f.is_file():
        for line in f.read_text(encoding='utf-8').splitlines():
            bits = line.split()
            if len(bits) >= 2 and not bits[0].startswith('#'):
                rules[bits[0]] = (bits[1], int(bits[2]) if len(bits) > 2 else 302)
    return rules


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.serve()

    def do_HEAD(self):
        self.serve(head=True)

    def serve(self, head=False):
        url = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(url.path)
        rule = redirects().get(path)
        if rule:
            return self.moved(rule[0], rule[1], url.query)
        if path.endswith('/index.html'):
            return self.moved(path[:-len('index.html')], 308, url.query)
        if path.endswith('.html') and self.find(path.lstrip('/')):
            return self.moved(path[:-len('.html')], 308, url.query)
        rel = path.lstrip('/')
        if rel in ('_headers', '_redirects'):
            return self.send(SITE / '404.html', 404, head)   # settings for Cloudflare, never shown
        for name in ([rel + 'index.html'] if path.endswith('/') else [rel, rel + '.html']):
            f = self.find(name)
            if f:
                return self.send(f, 200, head)
        self.send(SITE / '404.html', 404, head)

    def find(self, name):
        f = (SITE / name).resolve()
        return f if f.is_file() and SITE in f.parents else None   # never outside site/

    def moved(self, to, status, query):
        self.send_response(status)
        self.send_header('Location', to + ('?' + query if query else ''))
        self.send_header('Content-Length', '0')
        self.end_headers()

    def send(self, f, status, head):
        data = f.read_bytes()
        self.send_response(status)
        self.send_header('Content-Type', TYPES.get(f.suffix.lower(), 'application/octet-stream'))
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        if not head:
            self.wfile.write(data)

    def log_message(self, *args):
        pass   # keep the Terminal window quiet


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = http.server.ThreadingHTTPServer(('127.0.0.1', port), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
