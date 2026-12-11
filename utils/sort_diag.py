import asyncio, re, sys
from scrapers import SCRAPERS
from utils.common import UrlCache, load_config, setup_logging

async def main(key, url):
    cfg = load_config(); setup_logging()
    async with SCRAPERS[key](cfg["general"], cfg["markets"][key], UrlCache()) as s:
        await s.goto(url); await asyncio.sleep(5)
        html = await s.page.content()
        for m in list(re.finditer(r'sort', html, re.I))[:12]:
            print("HTML:", re.sub(r"\s+", " ", html[max(0, m.start()-150): m.end()+200]))
        txt = re.sub(r"\s+", " ", await s.page.locator("body").inner_text())
        for m in list(re.finditer(r"Sortuj", txt))[:3]:
            print("TEKST:", txt[m.start(): m.end()+250])
        if key == "castorama":
            await s.page.select_option("select[name=sorting]", "product.best_seller")
            await asyncio.sleep(5); print("URL PO WYBORZE:", s.page.url)
        else:
            try:
                el = s.page.get_by_text(re.compile("Sortuj")).first
                await el.click(); await asyncio.sleep(2)
                txt2 = re.sub(r"\s+", " ", await s.page.locator("body").inner_text())
                for m in list(re.finditer(r"Sortuj", txt2))[:3]:
                    print("PO KLIKNIĘCIU:", txt2[m.start(): m.end()+300])
                for opt in ["Najpopularniejsze", "Bestseller", "Popularno", "Najczęściej"]:
                    loc = s.page.get_by_text(re.compile(opt, re.I)).first
                    if await loc.count():
                        await loc.click(); await asyncio.sleep(5); print("URL PO", opt, ":", s.page.url); break
            except Exception as e:
                print("BŁĄD KLIK", e)

asyncio.run(main(sys.argv[1], sys.argv[2]))
