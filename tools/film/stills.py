import os
import sys, asyncio
from playwright.async_api import async_playwright
ts=[float(x) for x in sys.argv[2].split(',')]; out=sys.argv[1]
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--allow-file-access-from-files','--disable-gpu'])
        pg=await br.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file://'+os.environ['KBASE']+'/web/film.html'); await pg.wait_for_function('window.READY===true',timeout=60000); await pg.wait_for_timeout(1500)
        for t in ts:
            await pg.evaluate(f'render({t})'); await pg.screenshot(path=f'{out}/s_{t:06.2f}.jpg',type='jpeg',quality=88)
        await br.close()
asyncio.run(main())
