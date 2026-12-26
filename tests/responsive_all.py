#!/usr/bin/env python3
"""Run with python3 tests/responsive_all.py after installing Playwright."""
import argparse
import json
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright

PAGES = ["index", "solucion", "funcionalidades", "nosotros", "recursos", "contacto", "planes", "legal"] + [p.stem for p in sorted(Path(__file__).resolve().parents[1].glob("funcionalidad-*.html"))]
SIZES = [(375,667),(390,844),(412,915),(768,1024),(1024,768),(1366,768),(1920,1080)]
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:8000")
    parser.add_argument("--output", type=Path, default=Path.home() / "Downloads" / ("CofradiaOne-Responsive-" + datetime.now().strftime("%Y%m%d-%H%M%S")))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    results = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width, height in SIZES:
            context = browser.new_context(viewport={"width":width,"height":height}, device_scale_factor=1, reduced_motion="reduce", is_mobile=width<600, has_touch=width<1100)
            for name in PAGES:
                page = context.new_page()
                result = {"page":name,"width":width,"height":height}
                stem = f"{name}-{width}x{height}"
                try:
                    response = page.goto(args.url.rstrip("/") + "/" + name + ".html", wait_until="load", timeout=30000)
                    if not response or response.status != 200:
                        raise RuntimeError("HTTP navigation failed")
                    page.evaluate("document.fonts.ready")
                    page.screenshot(path=str(args.output / (stem + ".png")), animations="disabled")
                    # Scroll to trigger native lazy loading before full-page capture.
                    page.evaluate("""async () => {
                        for(let y=0;y<document.documentElement.scrollHeight;y+=innerHeight){
                            scrollTo(0,y); await new Promise(r=>setTimeout(r,60));
                        }
                        scrollTo(0,0);
                    }""")
                    page.wait_for_timeout(300)
                    page.screenshot(path=str(args.output / (stem + "-full.png")), full_page=True, animations="disabled")
                    result.update(page.evaluate("""() => {
                        const w=document.documentElement.clientWidth;
                        const overflow=document.documentElement.scrollWidth-w;
                        const offenders=[...document.querySelectorAll('body *')].filter(e=>{
                            const r=e.getBoundingClientRect(),s=getComputedStyle(e);
                            return r.width>0 && r.height>0 && s.visibility==='visible' && !e.closest('.skip,.visually-hidden') && (r.right>w+2 || r.left < -2);
                        }).slice(0,15).map(e=>({tag:e.tagName,id:e.id,cls:e.getAttribute('class')||''}));
                        const menu=document.querySelector('.menu'), links=document.querySelector('#links');
                        return {overflow,offenders,menuVisible:!!menu&&getComputedStyle(menu).display!=='none',navVisible:!!links&&getComputedStyle(links).display!=='none'};
                    }"""))
                    if result["menuVisible"]:
                        page.locator(".menu").click()
                        result["menuOpens"] = page.locator("#links").is_visible()
                        page.screenshot(path=str(args.output / (stem + "-menu.png")), animations="disabled")
                        page.locator(".menu").click()
                        result["menuCloses"] = not page.locator("#links").is_visible()
                    result["status"] = "PASS" if result["overflow"]<=2 and (result["menuVisible"] and result.get("menuOpens") and result.get("menuCloses") or not result["menuVisible"] and result["navVisible"]) else "REVIEW"
                except Exception as exc:
                    result.update(status="ERROR",error=str(exc))
                finally:
                    page.close()
                results.append(result)
                print(stem, result["status"], flush=True)
            context.close()
        browser.close()
    (args.output / "summary.json").write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")
    print("Reports:",args.output)
    return int(any(r["status"]!="PASS" for r in results))
if __name__=="__main__":
    raise SystemExit(main())
