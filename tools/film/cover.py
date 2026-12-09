import os
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--no-sandbox','--allow-file-access-from-files','--disable-gpu'])
        pg=await br.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file://'+os.environ['KBASE']+'/web/film.html'); await pg.wait_for_function('window.READY===true',timeout=60000); await pg.wait_for_timeout(1500)
        await pg.evaluate("render(4.0);document.getElementById('ui').style.display='none'")
        await pg.screenshot(path=os.environ['KBASE']+'/cover.jpg',type='jpeg',quality=90)
        await br.close()
asyncio.run(main())
