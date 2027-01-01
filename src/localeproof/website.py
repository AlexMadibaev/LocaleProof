"""Optional browser audit, intended for locally run, explicitly supplied sites."""
from urllib.parse import urlsplit

def audit(url: str, widths: list[int], timeout_ms: int=15000, executable: str|None=None) -> dict:
    if urlsplit(url).scheme not in ("http","https") or not urlsplit(url).hostname:
        raise ValueError("Only http/https URLs are supported")
    if not widths or any(w<280 or w>3840 for w in widths): raise ValueError("Viewport widths must be 280–3840 px")
    try:
        from playwright.sync_api import sync_playwright, Error as PlaywrightError
    except ImportError as exc:
        raise ValueError("Install localeproof[browser] and run playwright install chromium") from exc
    results=[]
    with sync_playwright() as p:
        opts={"headless":True}
        if executable: opts["executable_path"]=executable
        try:
            browser=p.chromium.launch(**opts)
        except PlaywrightError as exc:
            raise ValueError("Chromium could not start; run playwright install chromium or supply --executable.") from exc
        try:
            for width in widths:
                ctx=browser.new_context(viewport={"width":width,"height":900},accept_downloads=False)
                page=ctx.new_page()
                try:
                    response=page.goto(url,wait_until="domcontentloaded",timeout=timeout_ms)
                    page.evaluate("() => Promise.race([document.fonts.ready, new Promise(resolve => setTimeout(resolve, 3000))])")
                    if response and response.status>=400: raise ValueError(f"HTTP {response.status}")
                    rows=page.evaluate("""() => {
                        const root=document.documentElement, viewport=root.clientWidth;
                        const elements=[...document.querySelectorAll('body *')];
                        const visible=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility!=='hidden'};
                        const clean=e => ({tag:e.tagName.toLowerCase(),id:e.id||null,text:(e.innerText||'').trim().slice(0,100)});
                        const clipped=[];
                        for (const e of elements) {
                          if (clipped.length>=100 || !visible(e) || !e.clientWidth || !e.clientHeight || !e.innerText?.trim()) continue;
                          const s=getComputedStyle(e); if (e.children.length && !['hidden','clip'].includes(s.overflowX) && !['hidden','clip'].includes(s.overflowY)) continue;
                          const x=['hidden','clip'].includes(s.overflowX)&&e.scrollWidth>e.clientWidth+2;
                          const y=['hidden','clip'].includes(s.overflowY)&&e.scrollHeight>e.clientHeight+2;
                          if(x||y) clipped.push({...clean(e),horizontal:x,vertical:y});
                        }
                        return {page_width:root.scrollWidth,viewport,horizontal_overflow:root.scrollWidth>viewport+2,clipped};
                    }""")
                    results.append({"width":width,"url":page.url,**rows})
                except PlaywrightError as exc:
                    raise ValueError(f"Website audit failed at {width}px: {exc}") from exc
                finally: ctx.close()
        finally: browser.close()
    return {"kind":"website","viewports":results,"pass":not any(v["horizontal_overflow"] or v["clipped"] for v in results),
            "limitations":"Heuristic, initial viewport only; intentional truncation/carousels can be flagged. No login, forms, or scrolling."}
