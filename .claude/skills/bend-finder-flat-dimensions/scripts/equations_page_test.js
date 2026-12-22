const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
const ok=(n,c,x)=>console.log(c?'PASS':'FAIL',n,x===undefined?'':JSON.stringify(x));
for(const w of [900,390]){
const pg=await b.newPage({viewport:{width:w,height:900}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto(process.argv[2]);await pg.waitForTimeout(1500);
const vis=sel=>pg.$eval(sel,e=>!!(e.offsetWidth||e.offsetHeight));
// 1. no project open: button visible, page closed
ok(w+' button visible with no project',await vis('#eqBtn'));
ok(w+' equations page closed at first',!(await vis('#eqPage')));
await pg.click('#eqBtn');await pg.waitForTimeout(400);
ok(w+' opens with no project open',await vis('#eqPage')&&!(await vis('#pjBar'))&&!(await vis('.tabbar')));
ok(w+' button now says back',(await pg.$eval('#eqBtn',e=>e.textContent))==='Back to the app');
ok(w+' nothing editable on the page',await pg.$eval('#eqPage',e=>e.querySelectorAll('input,select,textarea').length===0));
const sec=await pg.$$eval('#eqPage h2',h=>h.map(x=>x.textContent));console.log(sec.join(' | '));
if(w===900){await pg.screenshot({path:process.argv[3]+'_top.png'});await pg.evaluate(()=>window.scrollTo(0,1500));await pg.screenshot({path:process.argv[3]+'_mid.png'})}
else{ok('390: no horizontal overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1),await pg.evaluate(()=>[document.documentElement.scrollWidth,window.innerWidth]));await pg.evaluate(()=>window.scrollTo(0,0));await pg.screenshot({path:process.argv[3]+'_390.png'})}
await pg.click('#eqBack');await pg.waitForTimeout(300);
ok(w+' back closes it',!(await vis('#eqPage'))&&(await vis('#pjBar')));
// 2. with a project open
await pg.evaluate(()=>{pjOpened('t','T')});await pg.waitForTimeout(500);
ok(w+' project open: tabs visible',await vis('.tabbar'));
await pg.click('#eqBtn');await pg.waitForTimeout(300);
ok(w+' project open: equations hide the app',await vis('#eqPage')&&!(await vis('.tabbar'))&&!(await vis('#tabBF')));
await pg.click('#eqBtn');await pg.waitForTimeout(300);
ok(w+' project open: button toggles back, app returns',!(await vis('#eqPage'))&&(await vis('.tabbar'))&&(await vis('#tabBF')));
console.log('ERRS',errs.filter(e=>!/NaN/.test(e)));await pg.close()}
await b.close()})();
