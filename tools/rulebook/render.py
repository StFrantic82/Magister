import asyncio,sys
from playwright.async_api import async_playwright
src,out=sys.argv[1],sys.argv[2]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':794,'height':1123},device_scale_factor=1.6)
    await pg.goto('file://'+src); await pg.wait_for_selector('body[data-ready]',timeout=20000) if await pg.evaluate("!!document.getElementById('src')||!!document.body.dataset.ready") else None; await pg.wait_for_timeout(500)
    await pg.pdf(path=out+'.pdf',format='A4',print_background=True,prefer_css_page_size=True)
    n=await pg.evaluate("document.querySelectorAll('.page').length")
    for i in range(n):
      el=(await pg.query_selector_all('.page'))[i]; await el.screenshot(path=f'{out}_p{i+1}.png')
    # overflow check
    print(await pg.evaluate("[...document.querySelectorAll('.inner')].map(e=>e.scrollHeight>e.clientHeight+2?'OVERFLOW '+(e.scrollHeight-e.clientHeight):'ok')"))
    await b.close()
asyncio.run(main())
