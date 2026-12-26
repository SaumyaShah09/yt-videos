import sys,asyncio
from playwright.async_api import async_playwright
X='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'
# shoot.py stills OUT t,t,..  |  shoot.py frames OUT a b
async def main():
    mode,out=sys.argv[1:3]
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path=X,args=['--no-sandbox','--allow-file-access-from-files','--force-color-profile=srgb'])
        pg=await br.new_page(viewport={'width':1080,'height':1920}); pg.on('pageerror',lambda e:print('ERR',e))
        await pg.goto('file:///tmp/w/web/film.html'); await pg.wait_for_function('window.READY===true',timeout=60000); await pg.wait_for_timeout(500)
        if mode=='stills':
            for t in map(float,sys.argv[3].split(',')):
                await pg.evaluate(f'render({t})'); await pg.screenshot(path=f'{out}/s_{t:06.2f}.jpg',type='jpeg',quality=88)
        elif mode=='mids':
            ts=await pg.evaluate("scenes.map((s,i)=>[s.t0+0.15,(s.t0+(scenes[i+1]?scenes[i+1].t0:T.dur))/2+0.3])")
            a,b=int(sys.argv[3]),int(sys.argv[4])
            for i,(e,m) in list(enumerate(ts))[a:b]:
                await pg.evaluate(f'render({m})'); await pg.screenshot(path=f'{out}/m{i:02d}_{m:05.1f}.jpg',type='jpeg',quality=88)
        else:
            for f in range(int(sys.argv[3]),int(sys.argv[4])):
                await pg.evaluate(f'render({f/24})'); await pg.screenshot(path=f'{out}/f{f:05d}.jpg',type='jpeg',quality=90)
        await br.close()
asyncio.run(main())
