const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true});const pg=await ctx.newPage();
const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto('http://localhost:8599');await pg.waitForSelector('iframe',{timeout:30000});await pg.waitForTimeout(5000);
const fr=pg.frameLocator('iframe').first();const frame=pg.frames().filter(x=>x!==pg.mainFrame()).pop();
// save two projects so the list is long
for(const n of ['Job A','Job B','Job C']){await frame.evaluate(()=>{pj.key=null;pj.name='';pjRefresh()});await fr.locator('#pjNew').click();await fr.locator('#pjBody input[type=text]').fill(n);await fr.locator('#pjBody .pri').click();await pg.waitForTimeout(700);await fr.locator('#t').fill('2');await fr.locator('#reqR').fill('2');await fr.locator('#pjSave').click();await pg.waitForTimeout(1500)}
await frame.evaluate(()=>{pjBlank(true);pj.key=null;pj.name='';pjSetBase(false);pjRefresh()});await pg.waitForTimeout(1500);
const h0=await pg.evaluate(()=>document.querySelector('iframe').getBoundingClientRect().height);
await fr.locator('#pjLoad').click();await pg.waitForTimeout(1500);
const h1=await pg.evaluate(()=>document.querySelector('iframe').getBoundingClientRect().height);
const box=await frame.evaluate(()=>{const r=document.querySelector('.pjbox').getBoundingClientRect();return {top:r.top,bottom:r.bottom,innerH:innerHeight,scroll:document.getElementById('pjModal').scrollHeight}});
console.log('iframe height closed/open:',Math.round(h0),Math.round(h1),JSON.stringify(box));
await pg.screenshot({path:'modal_phone.png'});
await fr.locator('#pjBody button:has-text("Cancel")').click();await pg.waitForTimeout(1500);
console.log('after close iframe:',Math.round(await pg.evaluate(()=>document.querySelector('iframe').getBoundingClientRect().height)));
console.log('ERRS',errs);await b.close()})();
