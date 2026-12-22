const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:760,height:1000}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto('http://localhost:8599');let f;for(let i=0;i<60;i++){f=pg.frames().find(x=>x.url().includes('bend_finder'));if(f&&await f.$('#out'))break;await pg.waitForTimeout(500)}
await pg.waitForTimeout(5000);
const ok=(n,c,x)=>console.log(c?'PASS':'FAIL',n,x===undefined?'':JSON.stringify(x));
const fh=async()=>pg.$eval('iframe',e=>e.getBoundingClientRect().height);
const h0=await fh();
await f.click('#eqBtn');await pg.waitForTimeout(2500);
const h1=await fh();
ok('equations page opens, frame grows to fit it',await f.$eval('#eqPage',e=>!e.hidden)&&h1>3000,[h0,h1]);
await f.click('#eqBtn');await pg.waitForTimeout(2500);
const h2=await fh();
ok('back: frame shrinks again',h2<h1/2,[h2]);
console.log('ERRS',errs.filter(e=>!/NaN/.test(e)));await b.close()})();
