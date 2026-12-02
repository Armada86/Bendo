const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:420,height:900}});
await pg.goto('http://localhost:8599');let f;for(let i=0;i<60;i++){f=pg.frames().find(x=>x.url().includes('bend_finder'));if(f&&await f.$('#out'))break;await pg.waitForTimeout(500)}
const hs=async()=>(await pg.$$eval('iframe',e=>e.map(x=>x.getAttribute('height'))))[0];
const r=[];for(let i=0;i<4;i++){await pg.waitForTimeout(2500);r.push(await hs())}
await f.fill('#t','4');await pg.waitForTimeout(5000);r.push(await hs());await pg.waitForTimeout(4000);r.push(await hs());
console.log('phone-width heights over time:',r.join(', '));await b.close()})();
