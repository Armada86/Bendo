const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:760,height:1200},deviceScaleFactor:1.5});
const errs=[];pg.on('pageerror',e=>errs.push(e.message));pg.on('console',m=>{if(m.type()==='error'&&!/ERR_TUNNEL|metrics/.test(m.text()))errs.push('console:'+m.text().slice(0,150))});
await pg.goto(process.argv[2]);await pg.waitForTimeout(6000);const f=pg;await f.evaluate(()=>pjOpened('t','T'));await pg.waitForTimeout(800);
console.log('default verdict:',(await f.$eval('#outTop',e=>e.innerText.slice(0,40))).replace(/\n/g,' | '));
await f.fill('#t','3.18');await f.selectOption('#rMode','typ');await f.fill('#reqR','1.016');await f.fill('#L','1405.84');
await f.evaluate(()=>{rows=[{len:101.6,ang:null,io:'o'},{len:66.04,ang:90,io:'i',crit:true},{len:NaN,ang:90,io:'o'}];resetManual();renderProfile();calc()});
await pg.waitForTimeout(800);
await f.fill('#fd_W','206.10');await pg.waitForTimeout(1500);
const leg=()=>f.$$eval('.plen',e=>e.map(x=>x.value+(x.classList.contains('auto')?'*':'')).join(' , '));
console.log('legs after width 206.10:',await leg());
console.log('verdict:',(await f.$eval('#outTop',e=>e.innerText.slice(0,60))).replace(/\n/g,' | '));
await f.click('#tabBtnFD');await pg.waitForTimeout(500);await f.evaluate(()=>{const e=document.getElementById('reqR');e.value='1.016';e.dispatchEvent(new Event('input',{bubbles:true}))});await pg.waitForTimeout(800);
console.log('flat:',(await f.$eval('#fdOut .l-ok',e=>e.innerText)).replace(/\n/g,' '));
const tb=await f.$$eval('#fdOut .fdtbl',ts=>ts.map(t=>[...t.querySelectorAll('tr')].map(r=>r.innerText.replace(/\s+/g,' ').trim()).join(' || ')));tb.forEach((t,i)=>console.log('T',i,t));
await f.click('#tabBtnBF');await pg.waitForTimeout(300);
// toggle Out/In on the auto leg -> recompute
await f.click('.tgIO[data-i="2"]');await pg.waitForTimeout(1200);console.log('after In on leg3:',await leg());
await f.click('.tgIO[data-i="2"]');await pg.waitForTimeout(1200);console.log('back to Out:',await leg());
await pg.screenshot({path:process.argv[3],fullPage:true});
// two blanks
await f.evaluate(()=>{const e=document.querySelector('.plen[data-i="0"]');e.value='';e.dispatchEvent(new Event('input',{bubbles:true}))});await pg.waitForTimeout(1200);
console.log('two blanks legs:',await leg());await f.click('#tabBtnFD');await pg.waitForTimeout(300);console.log('msg:',(await f.$eval('#fdOut',e=>e.innerText)).slice(0,160));await f.click('#tabBtnBF');
await f.fill('.plen[data-i="0"]','101.6');await pg.waitForTimeout(1200);console.log('restored:',await leg());
// type over auto leg -> becomes manual, width becomes check
await f.fill('.plen[data-i="2"]','30');await pg.waitForTimeout(1200);console.log('typed 30:',await leg());await f.click('#tabBtnFD');await pg.waitForTimeout(300);console.log('check:',(await f.$eval('#fdOut',e=>e.innerText)).slice(0,200).replace(/\n/g,' | '));await f.click('#tabBtnBF');
// clear width -> blank again? (leg 3 is manual now, so stays) ; clear leg 3 and width
await f.fill('.plen[data-i="2"]','');await f.fill('#fd_W','');await pg.waitForTimeout(1200);
await f.fill('#fd_W','206.10');await pg.waitForTimeout(1200);console.log('auto again:',await leg());
await f.fill('#fd_W','');await pg.waitForTimeout(1200);console.log('width cleared:',await leg());
console.log('ERRS:',errs);await b.close()})();
