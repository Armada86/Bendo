const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
const errs=[];
async function open(){const pg=await b.newPage({viewport:{width:760,height:1300},deviceScaleFactor:1.5});pg.on('pageerror',e=>errs.push(e.message));pg.on('console',m=>{if(m.type()==='error'&&!/ERR_TUNNEL|metrics/.test(m.text()))errs.push('console:'+m.text().slice(0,150))});
 await pg.goto('http://localhost:8599');let f;for(let i=0;i<60;i++){f=pg.frames().find(x=>x.url().includes('bend_finder'));if(f&&await f.$('#out'))break;await pg.waitForTimeout(500)}
 await pg.waitForTimeout(6500);return {pg,f}}
let {pg,f}=await open();
console.log('1) default verdict:',(await f.$eval('#outTop',e=>e.innerText.slice(0,30))).replace(/\n/g,' '));
await f.fill('#t','3.18');await f.fill('#L','1405.84');
await f.evaluate(()=>{rows=[{len:101.6,ang:null},{len:66.04,ang:90},{len:NaN,ang:90}];resetManual();renderProfile();calc()});
await pg.waitForTimeout(1200);
await f.click('#ptable .tgIO[data-i="1"]');await f.click('#ptable .tgCrit[data-i="1"]');
await f.fill('#fd_W','206.10');await pg.waitForTimeout(800);
await f.click('#tabBtnFD');await f.fill('#fd_R','1.016');await pg.waitForTimeout(800);
console.log('3) calculated leg:',(await f.$eval('#fdOut .l-ok',e=>e.innerText)).slice(0,90).replace(/\n/g,' '));
await f.click('#tabBtnBF');await pg.waitForTimeout(500);
console.log('4) leg 3 in table:',await f.$eval('.plen[data-i="2"]',e=>e.value+(e.classList.contains('auto')?' (auto)':'')),'| verdict:',(await f.$eval('#outTop',e=>e.innerText.slice(0,28))).replace(/\n/g,' '));
await pg.screenshot({path:process.argv[2]+'/bf_width.png',clip:{x:0,y:250,width:760,height:900}});
await f.click('#tabBtnBF');await f.click('#sbSave');await f.fill('#sbName','Channel test');await f.click('#sbSaveGo');await pg.waitForTimeout(3500);
console.log('5) save msg:',await f.$eval('#sbMsg',e=>e.textContent));
await pg.waitForTimeout(1500);await pg.close();
// new visit: K should come back from storage; load the saved bend
({pg,f}=await open());
console.log('6) width after reload:',await f.$eval('#fd_W',e=>e.value));
await f.click('#sbLoad');await pg.waitForTimeout(3000);await f.click('#sbList .sbrow button.pri');await pg.waitForTimeout(2000);
console.log('7) loaded legs:',await f.$$eval('.plen',e=>e.map(x=>x.value+(x.classList.contains('auto')?'*':'')).join(' , ')),'toggles:',await f.$$eval('#ptable .tgb',e=>e.map(x=>x.textContent+(x.classList.contains('in')||x.classList.contains('on')?'*':'')).join(' ')));
await f.click('#tabBtnFD');await pg.waitForTimeout(1000);
console.log('8) after load:',await f.$eval('#fd_W',e=>e.value),await f.$eval('#fd_R',e=>e.value),(await f.$eval('#fdOut .verdict',e=>e.innerText.split('\n')[0])));
console.log('   iframe heights:',await pg.$$eval('iframe',e=>e.map(x=>x.getAttribute('height'))));
console.log('ERRS:',errs);
await b.close()})();
