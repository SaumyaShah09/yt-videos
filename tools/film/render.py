import os
import sys, asyncio, json
from playwright.async_api import async_playwright
# usage: render.py out_dir start_frame end_frame step fps
async def main():
    out=sys.argv[1]; a=int(sys.argv[2]); b=int(sys.argv[3]); step=int(sys.argv[4]); fps=24
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--allow-file-access-from-files','--disable-gpu'])
        pg=await br.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file://'+os.environ['KBASE']+'/web/film.html')
        await pg.wait_for_function('window.READY===true',timeout=60000)
        await pg.wait_for_timeout(1500)
        for f in range(a,b,step):
            await pg.evaluate(f'render({f/fps})')
            await pg.screenshot(path=f'{out}/f{f:05d}.jpg',type='jpeg',quality=90)
        await br.close()
asyncio.run(main())
