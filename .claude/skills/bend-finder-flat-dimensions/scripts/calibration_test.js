const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:760,height:1200},deviceScaleFactor:1.5});
const errs=[];pg.on('pageerror',e=>errs.push(e.message));pg.on('console',m=>{if(m.type()==='error'&&!/ERR_TUNNEL|metrics|NaN/.test(m.text()))errs.push('console:'+m.text().slice(0,120))});
await pg.goto(process.argv[2]);await pg.waitForTimeout(6000);const f=pg;
console.log('default verdict:',(await f.$eval('#outTop',e=>e.innerText.slice(0,28))).replace(/\n/g,' '));
await f.selectOption('#mat','al');await f.fill('#t','3.18');await f.selectOption('#rMode','typ');await f.fill('#reqR','1.016');await f.fill('#L','2286');
await f.evaluate(()=>{rows=[{len:101.6,ang:null,io:'o'},{len:66.04,ang:90,io:'i',crit:true},{len:NaN,ang:90,io:'o'}];resetManual();renderProfile();calc()});
await pg.waitForTimeout(800);await f.fill('#fd_W','206.10');await pg.waitForTimeout(1500);
await f.click('#tabBtnFD');await pg.waitForTimeout(600);
const txt=()=>f.$eval('#fdOut',e=>e.innerText);
let t=await txt();console.log('1) auto-radius warning shown:',/radius is a guess/.test(t),'|',(t.match(/0\.16 × V\d+ = [\d.]+ mm/)||[''])[0]);
await f.evaluate(()=>{const e=document.getElementById('reqR');e.value='1.016';e.dispatchEvent(new Event('input',{bubbles:true}))});await pg.waitForTimeout(700);t=await txt();
console.log('2) warning after typing radius:',/radius is a guess/.test(t));
console.log('   gauges (R1.016):',(await f.$$eval('#fdOut .fdtbl:nth-of-type(1) tr',e=>e.slice(1).map(r=>r.innerText.replace(/\s+/g,' ')))).join(' || '));
// calibration
await f.click('#calBox summary');await pg.waitForTimeout(300);
console.log('3) rows built:',await f.$$eval('.calm',e=>e.length),await f.$$eval('.calg',e=>e.length));
const ms=['101.74','64.16','43.5'];for(let i=0;i<3;i++)await f.fill('.calm[data-i="'+i+'"]',ms[i]);
await f.fill('#cal_W','206');await pg.waitForTimeout(500);
const co=()=>f.$eval('#calOut',e=>e.innerText.replace(/\n+/g,' | '));
console.log('4) calibration:',(await co()).slice(0,420));
await f.fill('.calg[data-j="0"]','98.22');await f.fill('.calg[data-j="1"]','163.85');await pg.waitForTimeout(500);
console.log('5) gauges both from edge 1:',(await co()).slice(300,900));
await f.selectOption('.cale[data-j="1"]','2');await f.fill('.calg[data-j="1"]','42.25');await pg.waitForTimeout(500);
console.log('6) B2 from edge 2:',(await co()).slice(300,900));
// back to edge 1 and apply
await f.selectOption('.cale[data-j="1"]','1');await f.fill('.calg[data-j="1"]','163.85');await pg.waitForTimeout(500);
await f.click('#calApplyK');await pg.waitForTimeout(700);console.log('7) K stored:',await f.$eval('#fk_al',e=>e.value),'| calibration now says:',(await co()).slice(0,110));

console.log('   gauges now:',(await f.$$eval('#fdOut .fdtbl:nth-of-type(1) tr',e=>e.slice(1).map(r=>r.innerText.replace(/\s+/g,' ')))).join(' || '));
console.log('   note:',(await txt()).match(/Gauge offset[^\n]*/)?.[0]);
console.log('   inputs still filled:',await f.$$eval('.calm',e=>e.map(x=>x.value).join(',')));
await pg.screenshot({path:process.argv[3],fullPage:true});
console.log('ERRS:',errs);await b.close()})();
