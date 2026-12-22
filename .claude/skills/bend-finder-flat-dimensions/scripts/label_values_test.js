const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:900,height:1300}});
const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto(process.argv[2]);await pg.waitForTimeout(1500);
const r=await pg.evaluate(()=>['OZU-035','OZU-805','OZU-806','OZU-321','OZU-322','OZU-352','OZU-353','OZU-822','OZU-827'].map(n=>{const d=BUILTIN.die.find(x=>x.name===n);return [n,d.V,d.angle,d.height,d.maxLoad,d.R].join(' ')}));
console.log(r.join('\n'));
const o=await pg.evaluate(()=>BUILTIN.die.find(x=>x.name==='OZU-822').outline);console.log('822 outline:',o.replace(/\n/g,' ; ').slice(0,200));
console.log('ERRS',errs);await b.close()})();
