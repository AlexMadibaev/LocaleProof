"""Optional actual Chromium UI smoke test. Run with localeproof[browser]."""
import json
import os
import tempfile
import threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial
from playwright.sync_api import sync_playwright
from localeproof.server import Handler
from localeproof.website import audit
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

def synth_font(out):
    fb=FontBuilder(1000,isTTF=True);order=[".notdef","a","A"];fb.setupGlyphOrder(order);fb.setupCharacterMap({65:"A",97:"a"})
    gs={}
    for g in order:
        p=TTGlyphPen(None);p.moveTo((0,0));p.lineTo((200,0));p.lineTo((200,200));p.closePath();gs[g]=p.glyph()
    fb.setupGlyf(gs);fb.setupHorizontalMetrics({g:(500,0) for g in order});fb.setupHorizontalHeader(ascent=800,descent=-200)
    fb.setupNameTable({"familyName":"Smoke Test","styleName":"Regular","uniqueFontIdentifier":"SmokeTest","fullName":"Smoke Test","psName":"SmokeTest"})
    fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200);fb.setupPost();fb.setupMaxp();fb.save(out)

def main():
    binpath=os.environ.get("LOCALEPROOF_CHROMIUM")
    opts={"headless":True}
    if binpath:opts["executable_path"]=binpath
    server=ThreadingHTTPServer(("127.0.0.1",0),Handler);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    url=f"http://127.0.0.1:{server.server_address[1]}"
    try:
        with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
            font=Path(td)/"fixture.ttf";synth_font(font)
            browser=p.chromium.launch(**opts); page=browser.new_page(viewport={"width":1440,"height":1050},accept_downloads=True)
            errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(url); page.locator("#font-file").set_input_files(str(font));page.locator("#sample").fill("AaӢ");page.locator("#font-run").click()
            page.get_by_text("MISSING GLYPHS",exact=True).wait_for()
            assert page.locator("#font-result .glyph").count()>0
            with page.expect_download() as download:page.get_by_role("button",name="Download JSON report").click()
            data=json.load(open(download.value.path(),encoding="utf-8"));assert any(x["char"]=="Ӣ" for x in data["missing"])
            if os.environ.get("LOCALEPROOF_SCREENSHOT"):page.screenshot(path=os.environ["LOCALEPROOF_SCREENSHOT"],full_page=True)
            page.get_by_role("button",name="Translations").click();page.get_by_role("button",name="Try example").click()
            page.get_by_text("ISSUES FOUND",exact=True).wait_for();assert page.locator("#locale-result .issue").count()==3
            page.set_viewport_size({"width":390,"height":844});assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
            page.get_by_role("button",name="Font coverage").click();assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
            assert not errors,errors
            browser.close()
        report=audit(url,[390,1440],executable=binpath)
        assert report["pass"],report
        with tempfile.TemporaryDirectory() as td:
            Path(td,"index.html").write_text('<html><body><div style="width:1200px">Overflow</div><div style="width:80px;height:12px;overflow:hidden">This text deliberately clips</div></body></html>')
            s=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=td));t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
            try:
                fail=audit(f"http://127.0.0.1:{s.server_address[1]}",[390],executable=binpath)
                assert not fail["pass"] and fail["viewports"][0]["horizontal_overflow"] and fail["viewports"][0]["clipped"]
            finally:s.shutdown();s.server_close();t.join()
        print("Browser smoke: font upload, coverage, JSON download, locale diff, 390px layout, and positive/negative site audit passed.")
    finally:server.shutdown();server.server_close();thread.join()
if __name__=="__main__":main()
