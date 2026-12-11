import asyncio, re, sys, json
from scrapers import SCRAPERS
from utils.common import UrlCache, load_config, setup_logging
from utils.katalog import read_page

async def main(key, url, *cands):
    cfg = load_config(); setup_logging()
    async with SCRAPERS[key](cfg["general"], cfg["markets"][key], UrlCache()) as s:
        await s.goto(url); items, _ = await read_page(s)
        base = [i["id"] for i in items[:8]]
        print("DOMYŚLNIE:", [i["n"][:40] for i in items[:5]])
        if key == "castorama":
            try:
                await s.page.select_option("select[name=sorting]", "product.best_seller", timeout=10000)
                await asyncio.sleep(6); print("URL PO WYBORZE:", s.page.url)
            except Exception as e:
                print("select błąd", e)
        for c in cands:
            u = url + ("&" if "?" in url else "?") + c
            await s.goto(u); await asyncio.sleep(2); it, _ = await read_page(s)
            ids = [i["id"] for i in it[:8]]
            print("TEST", c, "-> inna kolejność" if ids != base else "-> bez zmian", [i["n"][:40] for i in it[:3]])

asyncio.run(main(*sys.argv[1:]))
