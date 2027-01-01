"""Loopback-only dashboard. This is not a public multi-tenant server."""
from __future__ import annotations
import base64
import binascii
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from .core import font_report, locale_report, parse_json

MAX_BODY = 29 * 1024 * 1024
ASSETS = {"/":("index.html","text/html; charset=utf-8"),"/style.css":("style.css","text/css"),"/app.js":("app.js","text/javascript")}
class Handler(BaseHTTPRequestHandler):
    def _headers(self,code,ctype,length):
        self.send_response(code); self.send_header("Content-Type",ctype);self.send_header("Content-Length",str(length))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; font-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
    def _json(self,code,obj):
        data=json.dumps(obj,ensure_ascii=False).encode();self._headers(code,"application/json; charset=utf-8",len(data));self.wfile.write(data)
    def _trusted(self):
        port=self.server.server_address[1]
        hosts={f"127.0.0.1:{port}", f"localhost:{port}"}
        origin=self.headers.get("Origin")
        return self.headers.get("Host") in hosts and (origin is None or origin in {"http://"+host for host in hosts})
    def do_GET(self):
        if not self._trusted(): self._json(403,{"error":"Local origin required"});return
        if self.path not in ASSETS: self._json(404,{"error":"Not found"});return
        file,ctype=ASSETS[self.path];data=files("localeproof").joinpath("web",file).read_bytes()
        self._headers(200,ctype,len(data));self.wfile.write(data)
    def do_POST(self):
        if not self._trusted(): self._json(403,{"error":"Local origin required"});return
        if self.path not in {"/api/font","/api/locale"}: self._json(404,{"error":"Not found"});return
        try:
            if self.headers.get("Content-Type","").split(";")[0]!="application/json": raise ValueError("Content-Type must be application/json")
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=MAX_BODY: raise ValueError("Invalid request size")
            payload=parse_json(self.rfile.read(size).decode("utf-8"))
            if not isinstance(payload,dict): raise ValueError("Expected a JSON object")
            if self.path=="/api/font":
                locales=payload.get("locales",[])
                if not isinstance(locales,list) or not all(isinstance(x,str) for x in locales): raise ValueError("locales must be a list of strings")
                sample=payload.get("sample","")
                if not isinstance(sample,str) or len(sample)>50000: raise ValueError("Sample too large or invalid")
                report=font_report(base64.b64decode(payload["data"],validate=True),filename=str(payload.get("filename","font")),locales=locales,sample=sample)
            else:
                a,b=payload["reference"],payload["translation"]
                if not isinstance(a,str) or not isinstance(b,str): raise ValueError("Provide two JSON strings")
                report=locale_report(parse_json(a),parse_json(b))
            self._json(200,report)
        except (KeyError,TypeError,UnicodeError,ValueError,binascii.Error,RecursionError) as exc: self._json(400,{"error":str(exc)})
        except Exception: self._json(422,{"error":"Could not analyze the input file"})
    def log_message(self,format,*args): pass

def serve(port: int=8765):
    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    print(f"LocaleProof running at http://127.0.0.1:{server.server_address[1]} (Ctrl+C to stop)",flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
