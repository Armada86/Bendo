const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
async function open(){const pg=await b.newPage({viewport:{width:760,height:1300}});pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8599');let f;for(let i=0;i<60;i++){f=pg.frames().find(x=>x.url().includes('bend_finder'));if(f&&await f.$('#out'))break;await pg.waitForTimeout(500)}
 await pg.waitForTimeout(6000);return {pg,f}}
const ok=(n,c)=>console.log(c?'PASS':'FAIL',n);
let {pg,f}=await open();
for(const n of ['Job A','Job B','Job C']){
 await f.click('#pjNew');await f.fill('#pjBody input[type=text]',n);await f.click('#pjBody .pri');await pg.waitForTimeout(3000);
 await f.fill('#t',n==='Job A'?'3':'2');await f.evaluate(()=>{rows=[{len:100,ang:null},{len:50,ang:90}];resetManual();renderProfile();calc()});
 await f.click('#pjSave');await pg.waitForTimeout(3000);}
await pg.close();({pg,f}=await open());
let t0=Date.now();await f.click('#pjLoad');await f.waitForSelector('#pjBody .pjrow',{timeout:3000});const t1=Date.now()-t0;
const names=await f.$$eval('#pjBody .pjrow .nm',e=>e.map(x=>x.firstChild.textContent));
ok('list shows at once ('+t1+' ms): '+names,names.length===3);
await f.click('#pjBody button:not(.sm)');
await f.click('#pjLoad');await f.waitForSelector('#pjBody .pjrow');
const idx=(await f.$$eval('#pjBody .pjrow .nm',e=>e.map(x=>x.firstChild.textContent))).indexOf('Job A');
await (await f.$$('#pjBody .pjrow button'))[idx].click();await pg.waitForTimeout(5000);
ok('Job A loaded with t=3 (content fetched on demand)',(await f.$eval('#pjName',e=>e.innerText))==='Job A'&&(await f.$eval('#t',e=>e.value))==='3');
await f.click('#pjRename');await f.fill('#pjBody input[type=text]','Job A2');await f.click('#pjBody .pri');await pg.waitForTimeout(4500);
ok('renamed',(await f.$eval('#pjName',e=>e.innerText))==='Job A2');
await f.click('#pjLoad');await f.waitForSelector('#pjBody .pjrow');await pg.waitForTimeout(3500);
const n2=await f.$$eval('#pjBody .pjrow .nm',e=>e.map(x=>x.firstChild.textContent));ok('list after rename '+n2,n2.includes('Job A2')&&!n2.includes('Job A'));
await f.click('#pjBody button:not(.sm)');
await f.click('#pjNew');await f.fill('#pjBody input[type=text]','job c');await f.click('#pjBody .pri');await pg.waitForTimeout(3000);
ok('duplicate refused',/already exists/.test(await f.$eval('#pjBody',e=>e.innerText)));
console.log('ERRS',errs);await b.close()})();
