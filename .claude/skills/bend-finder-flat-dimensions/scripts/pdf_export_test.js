const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const url=process.argv[2],out=process.argv[3];
const b=await chromium.launch();const ctx=await b.newContext({acceptDownloads:true,viewport:{width:1000,height:1200}});const pg=await ctx.newPage();
const errs=[];pg.on('pageerror',e=>errs.push('PE '+e.message));pg.on('console',m=>{if(m.type()==='error'&&!/Failed to load resource|NaN/.test(m.text()))errs.push('CE '+m.text())});
await pg.route('**/jspdf.umd.min.js',r=>r.fulfill({path:'jsp/node_modules/jspdf/dist/jspdf.umd.min.js',contentType:'application/javascript'}));
await pg.goto(url);await pg.waitForTimeout(1500);
// channel part
await pg.evaluate(()=>{
 const set=(id,v)=>{const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))};
 set('mat',[...document.getElementById('mat').options].find(o=>/alumin/i.test(o.textContent)).value);
 set('t','3.18');set('L','1405.84');set('reqR','1.016');
});
await pg.waitForTimeout(300);
// type profile via the profile textarea if present
const hasTA=await pg.evaluate(()=>!!document.getElementById('paste')||!!document.getElementById('rowsTA'));
console.log('has textarea',hasTA);
await pg.evaluate(()=>{ rows=[{len:101.6,ang:null,io:'o'},{len:66.04,ang:90,io:'i',crit:true},{len:NaN,ang:90,io:'o'}]; 
 resetManual();renderProfile();calc();});
await pg.fill('#fd_W','206.10');
await pg.waitForTimeout(800);
await pg.waitForTimeout(1500);try{await pg.click('#sugBtn',{timeout:2000});await pg.waitForTimeout(9000)}catch(e){console.log('no sug')}
await pg.evaluate(()=>{const t=document.querySelector('[data-tab="fd"],#tabFD,.tabbtn:nth-child(2)');});
const [dl]=await Promise.all([pg.waitForEvent('download',{timeout:30000}),pg.click('#pjPdf')]);
await dl.saveAs(out);console.log('file',dl.suggestedFilename());
await pg.waitForTimeout(500);console.log('msg:',await pg.evaluate(()=>document.getElementById('sbMsg').textContent));
console.log('ERRS',errs);await b.close()})();
