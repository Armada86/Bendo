const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
async function open(){const pg=await b.newPage({viewport:{width:760,height:1300}});pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8599');let f;for(let i=0;i<60;i++){f=pg.frames().find(x=>x.url().includes('bend_finder'));if(f&&await f.$('#out'))break;await pg.waitForTimeout(500)}
 await pg.waitForTimeout(6000);return {pg,f}}
const ok=(n,c,x)=>console.log(c?'PASS':'FAIL',n,x===undefined?'':JSON.stringify(x));
let {pg,f}=await open();
await f.click('#pjNew');await f.fill('#pjBody input[type=text]','K table job');await f.click('#pjBody .pri');await pg.waitForTimeout(2500);
await f.selectOption('#mat','al');await f.fill('#t','3.18');await f.selectOption('#rMode','typ');await f.fill('#reqR','1');await f.selectOption('#kCls','am');await pg.waitForTimeout(900);
ok('suggests 0.38 (aluminium medium, R/t 0.31)',/K = 0\.38 \(aluminium, medium/.test(await f.$eval('#kSugTxt',e=>e.textContent)));
await f.click('#kUse');await pg.waitForTimeout(800);
ok('Use sets K',(await f.$eval('#kShow',e=>e.value))==='0.38');
await f.click('#pjSave');await pg.waitForTimeout(3000);await pg.close();
({pg,f}=await open());
ok('reload keeps the table column and the aluminium K',await f.$eval('#kCls',e=>e.value)==='am'&&(await f.evaluate(()=>document.getElementById('fk_al').value))==='0.38');
await f.click('#pjLoad');await pg.waitForTimeout(2500);
for(const bt of await f.$$('#pjBody button')){if(/^Load$/.test((await bt.textContent()).trim())){await bt.click();break}}
await pg.waitForTimeout(3000);
ok('after Load: column and suggestion are back',await f.$eval('#kCls',e=>e.value)==='am'&&/aluminium, medium/.test(await f.$eval('#kSugTxt',e=>e.textContent)));
console.log('ERRS',errs.filter(e=>!/NaN/.test(e)));await b.close()})();
