const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
async function open(){const pg=await b.newPage({viewport:{width:760,height:1300}});pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8599');let f;for(let i=0;i<60;i++){f=pg.frames().find(x=>x.url().includes('bend_finder'));if(f&&await f.$('#out'))break;await pg.waitForTimeout(500)}
 await pg.waitForTimeout(6000);return {pg,f}}
const ok=(n,c,x)=>console.log(c?'PASS':'FAIL',n,x||'');
let {pg,f}=await open();
await f.click('#pjNew');await f.fill('#pjBody input[type=text]','Die R job');await f.click('#pjBody .pri');await pg.waitForTimeout(2500);
await f.fill('#t','3.18');await f.fill('#L','1000');
await f.evaluate(()=>{rows=[{len:101.6,ang:null},{len:70,ang:90},{len:42,ang:90}];resetManual();renderProfile()});
const lab=await f.$$eval('#selD option',o=>o.map(x=>x.textContent).find(x=>/OZU-353/.test(x)));
await f.selectOption('#selD',{label:lab});await pg.waitForTimeout(1500);
let v=await f.$eval('#reqR',e=>[e.value,e.readOnly]);ok('streamlit: OZU-353 locks R 3.5',v[0]==='3.5'&&v[1],v.join());
await f.click('#pjSave');await pg.waitForTimeout(3000);await pg.close();
({pg,f}=await open());await f.click('#pjLoad');await pg.waitForTimeout(2500);
for(const bt of await f.$$('#pjBody button')){if(/^Load$/.test((await bt.textContent()).trim())){await bt.click();break}}
await pg.waitForTimeout(3000);
v=await f.$eval('#reqR',e=>[e.value,e.readOnly]);ok('after reload+Load: R 3.5 locked',v[0]==='3.5'&&v[1],v.join());
ok('die still OZU-353',/OZU-353/.test(await f.$eval('#selD',e=>e.value)));
console.log('ERRS',errs.filter(e=>!/NaN/.test(e)));await b.close()})();
