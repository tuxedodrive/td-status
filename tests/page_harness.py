"""Serve the published Upptime page on 127.0.0.1 and read its DOM in headless Chrome.

Part of the Upptime adapter: it knows that the page fetches
raw.githubusercontent.com/.../history/summary.json and api.github.com issues,
and answers both locally. Chrome resolves every other host to nothing, so the
render never leaves the machine.
"""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SHIM = """<script>(function(){const f=window.fetch.bind(window);window.fetch=function(u,o){let s=typeof u==='string'?u:u.url;
s=s.replace(/^https:\\/\\/raw\\.githubusercontent\\.com\\/tuxedodrive\\/td-status\\/(master|main)\\//,'/__raw/');
s=s.replace(/^https:\\/\\/api\\.github\\.com\\//,'/__gh/');return f(s,o)};})();</script>"""

PROBE = """<script>setTimeout(()=>{const arts=[...document.querySelectorAll('article.graph')];
const a=[...document.querySelectorAll('a')].find(x=>/^support$/i.test(x.innerText.trim()));const b=a&&a.getBoundingClientRect();
const r={cards:arts.map(x=>({state:x.className.split(' ')[0],name:x.innerText.split('\\n')[0].trim(),text:x.innerText,borderLeft:getComputedStyle(x).borderLeftColor})),
incidents:[...document.querySelectorAll('h2')].filter(h=>/Active Incidents/.test(h.innerText)).length,
viewport:{width:innerWidth,height:innerHeight},
support:a?{href:a.href,left:b.left,right:b.right,top:b.top,bottom:b.bottom,visible:b.width>0&&getComputedStyle(a).visibility!=='hidden'}:null,
text:document.body.innerText};
if(window.parent!==window){window.parent.postMessage(JSON.stringify(r),'*');return;}
const e=document.createElement('script');e.id='proof';e.type='application/json';e.textContent=JSON.stringify(r);document.body.append(e);},4000);</script>"""

# Chrome's headless window cannot be narrower than 500 px on macOS, so a phone
# viewport is an iframe of exactly that size; the page inside reports back.
FRAME = """<!doctype html><html><body style="margin:0"><iframe src="/" width="{w}" height="{h}" style="border:0;display:block"></iframe>
<script>addEventListener('message',m=>{{const e=document.createElement('script');e.id='proof';e.type='application/json';e.textContent=m.data;document.body.append(e);}});</script></body></html>"""

TYPES = {"html": "text/html", "js": "text/javascript", "css": "text/css", "json": "application/json", "png": "image/png"}


def render(chrome, published_bytes, model, open_status_issues, width, height, clock_ms=None) -> dict:
    if not chrome:
        raise RuntimeError("no Chrome found; set TD_STATUS_CHROME")
    summary = json.dumps(model, ensure_ascii=False).encode()
    issues = json.dumps(open_status_issues, ensure_ascii=False).encode()
    clock = "" if clock_ms is None else (
        f"<script>(function(){{const t0=performance.now();Date.now=()=>{int(clock_ms)}+performance.now()-t0;}})();</script>")
    framed = width < 500

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/__raw/history/summary.json":
                return self._send(summary, "application/json")
            if path.startswith("/__raw/"):
                return self._send(b"", "text/plain", 404)
            if path.startswith("/__gh/"):
                body = issues if ("state=open" in self.path and "labels=status" in self.path) else b"[]"
                return self._send(body, "application/json")
            if path == "/__frame":
                return self._send(FRAME.format(w=width, h=height).encode(), "text/html")
            if path == "/service-worker.js":
                return self._send(b"", "text/plain", 404)
            name = "index.html" if path == "/" else path.lstrip("/")
            try:
                body = published_bytes(name)
            except subprocess.CalledProcessError:
                return self._send(b"", "text/plain", 404)
            if name == "index.html":
                text = body.decode("utf-8")
                body = (text.replace("https://status.tuxedodrive.dev/", "/").replace("<head>", "<head>" + clock + SHIM, 1) + PROBE).encode()
            self._send(body, TYPES.get(name.rsplit(".", 1)[-1], "application/octet-stream"))

        def _send(self, body, ctype, code=200):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory(prefix="td-status-page-") as profile:
            result = subprocess.run(
                [chrome, "--headless", f"--user-data-dir={profile}", "--no-first-run",
                 "--disable-background-networking", "--disable-component-update",
                 "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                 (f"--window-size=520,{height + 20}" if framed else f"--window-size={width},{height}"), "--virtual-time-budget=8000", "--dump-dom",
                 f"http://127.0.0.1:{server.server_port}/" + ("__frame" if framed else "")],
                capture_output=True, text=True, timeout=90)
    finally:
        server.shutdown()
        server.server_close()
    match = re.search(r'<script id="proof" type="application/json">(.*?)</script>', result.stdout, re.S)
    if not match:
        raise AssertionError("page produced no DOM proof: " + result.stderr[-400:])
    return json.loads(match.group(1))
