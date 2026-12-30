const {chromium}=require('playwright');
(async()=>{const [mode,out,a,b]=process.argv.slice(2);const br=await chromium.launch({args:['--allow-file-access-from-files','--force-color-profile=srgb']});
const pg=await br.newPage({viewport:{width:1080,height:1920}});pg.on('pageerror',e=>console.log('ERR',e.message));
await pg.goto('file:///tmp/claude-0/-home-user-yt-videos/c05472f7-2d98-5cb0-b2db-36576fdfbb94/scratchpad/work/web/film.html');await pg.waitForFunction('window.READY===true',null,{timeout:15000});await pg.waitForTimeout(500);
const shot=async(t,p,q)=>{await pg.evaluate(t=>{render(t)},t);await pg.screenshot({path:p,type:'jpeg',quality:q})};
if(mode=='mids'){const ts=await pg.evaluate(()=>scenes.map((s,i)=>(s.t0+(scenes[i+1]?scenes[i+1].t0:T.dur))/2+0.3));
 for(let i=+a;i<Math.min(+b,ts.length);i++)await shot(ts[i],`${out}/m${String(i).padStart(2,'0')}.jpg`,88)}
else if(mode=='stills'){for(const t of a.split(','))await shot(+t,`${out}/s_${t}.jpg`,90)}
else if(mode=='cover'){await pg.evaluate(t=>{render(t);document.getElementById('ui').style.display='none'},+a);await pg.screenshot({path:out,type:'jpeg',quality:90})}
else for(let f=+a;f<+b;f++)await shot(f/24,`${out}/f${String(f).padStart(5,'0')}.jpg`,90);
await br.close()})()
