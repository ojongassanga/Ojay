// build the new edit: scene order, old output ranges, new starts (with overlap X)
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+__dirname+'/index.html');
const r=await p.evaluate(()=>{
 const inv=a=>{let lo=0,hi=28.5;for(let k=0;k<50;k++){const m=(lo+hi)/2;if(warp(m)<a)lo=m;else hi=m}return lo};
 const order=[['s1',0,1.2],['s5',6.3,8.0],['s4',5.05,6.3],['s2',1.2,3.0],['s3',3.0,5.05],['s6',8.0,9.8],['s7',9.8,11.5],['s8',11.5,12.8],['s9',12.8,15.0]];
 const X=0.4;let ns=0;return order.map(([id,a,bb],k)=>{const oa=inv(a),ob=bb>=15?28:inv(bb);const d=ob-oa;const o={id,a,b:bb,oa,ob,dur:d,ns};ns+=d-X;return o})});
require('fs').writeFileSync('plan.json',JSON.stringify(r,null,1));console.log(r.map(o=>`${o.id} anim ${o.a}-${o.b} old ${o.oa.toFixed(2)}-${o.ob.toFixed(2)} dur ${o.dur.toFixed(2)} new@${o.ns.toFixed(2)}`).join('\n'));await b.close()})();
