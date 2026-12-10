const {chromium}=require('playwright');
(async()=>{const [a,b2]=process.argv.slice(2).map(Number);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/index.html');await p.evaluate(()=>window.ready);await p.waitForTimeout(300);
for(let f=a;f<b2;f++){await p.evaluate(T=>render(warp(T),T),f/30);await p.screenshot({path:`fr/f${String(f).padStart(4,'0')}.png`});}
await b.close()})();
