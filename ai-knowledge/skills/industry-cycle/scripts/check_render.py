"""Render-check a dashboard page with the chart library stubbed (sandbox cannot reach cdnjs).
usage: python check_render.py /abs/path/page.html  -> prints tab visibility, chart count, page errors."""
import asyncio, sys
from playwright.async_api import async_playwright
STUB = """
window.Chart = class { constructor(el,cfg){ this.cfg=cfg; window.__charts=(window.__charts||0)+1;
  for (const d of (cfg.data.datasets||[])) if(!Array.isArray(d.data)) throw new Error('bad data '+d.label); }
  destroy(){} };
window.Chart.defaults = {font:{}, color:'', borderColor:''};
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width":1280,"height":900})
        errs=[]
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.route("**/*", lambda r: r.fulfill(body=STUB, content_type="application/javascript") if "chart.umd" in r.request.url
                       else (r.abort() if r.request.url.startswith("http") else r.continue_()))
        await pg.goto("file://" + sys.argv[1])
        await pg.wait_for_timeout(500)
        await pg.screenshot(path=sys.argv[1] + ".position.png", full_page=False)
        for h in ["cycles","turns","capital","valuation","consensus","notes"]:
            await pg.evaluate(f"location.hash='#{h}'"); await pg.wait_for_timeout(200)
            vis = await pg.evaluate(f"getComputedStyle(document.getElementById('s-{h}')).display")
            print(h, vis)
        # exercise controls
        for sel in ["#cy-view button[data-v=DRAM]","#cy-freq button[data-v=Q]"]:
            await pg.evaluate("location.hash='#cycles'"); await pg.click(sel)
        await pg.evaluate("location.hash='#valuation'")
        for sel in ["#va-ind button[data-v=HDD]","#va-metric button[data-v=pb]","#va-ind button[data-v=NAND]"]:
            await pg.click(sel)
        await pg.evaluate("location.hash='#turns'"); await pg.wait_for_timeout(200)
        await pg.screenshot(path=sys.argv[1] + ".turns.png", full_page=False)
        print("charts", await pg.evaluate("window.__charts"), "errors", errs)
        await b.close()
asyncio.run(main())
