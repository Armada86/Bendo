const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
async function open(){const pg=await b.newPage({viewport:{width:760,height:1300}});pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8599');let f;for(let i=0;i<60;i++){f=pg.frames().find(x=>x.url().includes('bend_finder'));if(f&&await f.$('#out'))break;await pg.waitForTimeout(500)}
 await pg.waitForTimeout(6000);return {pg,f}}
const ok=(n,c)=>console.log(c?'PASS':'FAIL',n);
let {pg,f}=await open();await f.evaluate(()=>{pjOpened('t','T')});await pg.waitForTimeout(400);
await f.fill('#t','2');await f.selectOption('#rMode','typ');await f.fill('#reqR','5');await f.fill('#L','1000');
await f.evaluate(()=>{rows=[{len:300,ang:null},{len:300,ang:90}];resetManual();renderProfile();calc()});
await f.selectOption('#fdMethod','bd');await f.fill('#bdShow','4.89');await pg.waitForTimeout(2500);
await f.click('#pjNew');await f.fill('#pjBody input[type=text]','BD job');if(await f.$('#pjBody input[type=checkbox]'))await f.click('#pjBody input[type=checkbox]');await f.click('#pjBody .pri');await pg.waitForTimeout(3000);
await f.fill('#t','2');await f.selectOption('#rMode','typ');await f.fill('#reqR','5');await f.fill('#L','1000');
await f.evaluate(()=>{rows=[{len:300,ang:null},{len:300,ang:90}];resetManual();renderProfile();calc()});
await f.click('#pjSave');await pg.waitForTimeout(3500);await pg.close();
({pg,f}=await open());
console.log('hidden reads:',await f.$eval('#fdMethod',e=>e.value),await f.$eval('#bdShow',e=>e.value));ok('method remembered after reload (settings)',(await f.$eval('#fdMethod',e=>e.value))==='bd'&&(await f.$eval('#bdShow',e=>e.value))==='4.89');
await f.evaluate(()=>{pjOpened('t','T')});console.log('after open:',await f.$eval('#fdMethod',e=>e.value),await f.$eval('#bdShow',e=>e.value));await f.click('#pjLoad');await pg.waitForTimeout(3000);await f.click('#pjBody .pjrow button');await pg.waitForTimeout(4500);
ok('project loads radius 5, thickness 2',(await f.$eval('#reqR',e=>e.value))==='5'&&(await f.$eval('#t',e=>e.value))==='2');
await f.click('#tabBtnFD');await pg.waitForTimeout(800);
const t=await f.$eval('#fdOut',e=>e.innerText.replace(/\s+/g,' '));console.log(t.match(/Flat blank [^B]{0,70}/)?.[0]);
ok('flat width 595.1x from bend deduction',/595\.1[01]/.test(t));
console.log('ERRS',errs.filter(e=>!/NaN/.test(e)));await b.close()})();
