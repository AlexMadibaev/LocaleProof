import base64
import json
import threading
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from localeproof.server import Handler
from test_core import build_font

class Server(unittest.TestCase):
    def setUp(self):
        self.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        self.url=f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
    def tearDown(self): self.server.shutdown();self.server.server_close();self.thread.join()
    def post(self,path,body,headers=None):
        req=Request(self.url+path,data=json.dumps(body).encode(),headers={"Content-Type":"application/json",**(headers or {})})
        return json.load(urlopen(req))
    def test_home(self):
        with urlopen(self.url) as r: self.assertIn(b"LocaleProof",r.read());self.assertIsNotNone(r.headers["Content-Security-Policy"])
    def test_locale(self): self.assertFalse(self.post("/api/locale",{"reference":'{"a":"a"}',"translation":"{}"})["pass"])
    def test_font(self): self.assertTrue(self.post("/api/font",{"data":base64.b64encode(build_font("Aa")).decode(),"sample":"Aa","locales":[]})["pass"])
    def test_uzbek_2027_dashboard(self):
        with urlopen(self.url) as r:
            page=r.read().decode()
            self.assertIn('value="uz-2027"',page)
            self.assertNotIn('value="uz-2027" checked',page)
        old=build_font("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzʻʼ")
        report=self.post("/api/font",{"data":base64.b64encode(old).decode(),"locales":["uz-2027"]})
        self.assertEqual((report["present"],report["required"],report["pass"]),(49,57,False))
    def test_bad_origin(self):
        with self.assertRaises(HTTPError) as e:self.post("/api/locale",{},{"Origin":"https://evil.example"})
        self.assertEqual(e.exception.code,403)
    def test_bad_json(self):
        with self.assertRaises(HTTPError) as e:self.post("/api/locale",{"reference":"broken","translation":"{}"})
        self.assertEqual(e.exception.code,400)
