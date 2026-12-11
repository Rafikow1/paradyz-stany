import asyncio, re, sys
from scrapers import SCRAPERS
from utils.common import UrlCache, load_config, setup_logging

async def main(key, url):
    cfg = load_config(); setup_logging()
    async with SCRAPERS[key](cfg["general"], cfg["markets"][key], UrlCache()) as s:
        reqs = []
        s.page.on("request", lambda r: reqs.append(r.url) if "sort" in r.url.lower() else None)
        await s.goto(url); await asyncio.sleep(5)
        opts = await s.page.eval_on_selector_all("select option", "els => els.map(e => [e.closest('select')?.name||e.closest('select')?.id, e.value, e.innerText.trim()])")
        print("SELECT:", opts[:40])
        links = await s.page.eval_on_selector_all("a[href*='sort'],a[href*='order'],[data-sort],button", "els => els.map(e => [(e.innerText||'').trim().slice(0,40), e.getAttribute('href')||e.getAttribute('data-sort')||'']).filter(x => /sort|popular|polec|bestsell|najcz|ocen|cen/i.test(x.join(' ')))")
        print("LINKI:", links[:40])
        html = await s.page.content()
        print("W HTML:", sorted(set(re.findall(r'[?&"\']((?:sort|sortBy|order|orderBy)[=:"\' ]+[\w\-.:%"]{1,40})', html)))[:40])
        print("ZAPYTANIA:", reqs[:10])

asyncio.run(main(sys.argv[1], sys.argv[2]))
