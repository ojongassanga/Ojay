const {chromium}=require('playwright');const fs=require('fs');
const plan=JSON.parse(fs.readFileSync(__dirname+'/plan.json'));
(async()=>{const ks=process.argv.slice(2).map(Number);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/index.html');await p.evaluate(()=>window.ready);await p.waitForTimeout(300);
for(const k of ks){const s=plan[k];const dir=`${__dirname}/seg/${k}`;fs.mkdirSync(dir,{recursive:true});const f=s.st||1;const n=Math.round(s.dur*f*30);
 for(let j=0;j<n;j++){await p.evaluate(([s,j])=>{window.SOLO=s.id;window.SEG0=s.ns;const t=Math.min(warp(s.oa+j/30/(s.st||1)),s.b>=15?15:s.b-1e-3);render(t,s.ns+j/30)},[s,j]);
  await p.screenshot({path:`${dir}/f${String(j).padStart(4,'0')}.png`});}}
await b.close()})();
