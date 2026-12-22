const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:900,height:1300}});
const errs=[];pg.on('pageerror',e=>errs.push(e.message));
const ok=(n,c,x)=>console.log(c?'PASS':'FAIL',n,x===undefined?'':x);
await pg.goto(process.argv[2]);await pg.waitForTimeout(1500);
await pg.evaluate(()=>{pjOpened('t','T')});await pg.waitForTimeout(600);
const R=()=>pg.evaluate(()=>({v:document.getElementById('reqR').value,ro:document.getElementById('reqR').readOnly,note:document.getElementById('reqRnote').textContent}));
let r=await R();ok('ES-V22 has no radius: box editable',!r.ro,JSON.stringify(r));
const labs=await pg.$$eval('#selD option',o=>o.map(x=>x.textContent));console.log(labs.join(' | '));
ok('dropdown shows R for OZU-353',labs.some(l=>/OZU-353.*R3\.5/.test(l)));
ok('ES dies show no R',labs.filter(l=>/^ES-/.test(l)).every(l=>!/ R\d/.test(l)));
await pg.fill('#reqR','1.5');await pg.fill('#t','3.18');await pg.fill('#L','1405.84');
await pg.evaluate(()=>{rows=[{len:101.6,ang:null,io:'o'},{len:66.04,ang:90,io:'i',crit:true},{len:41.7,ang:90,io:'o'}];resetManual();renderProfile();calc()});
await pg.waitForTimeout(500);
// choose OZU-353 -> radius box locks to 3.5
await pg.selectOption('#selD',{label:labs.find(l=>/OZU-353/.test(l))});await pg.waitForTimeout(800);
r=await R();ok('OZU-353: R 3.5, locked',r.v==='3.5'&&r.ro,JSON.stringify(r));
ok('toolInfo mentions die radius',(await pg.$eval('#toolInfo',e=>e.textContent)).includes('Die radius R3.5'));
let info=await pg.evaluate(()=>{document.getElementById('tabBtnFD').click();return document.getElementById('fdInfo').textContent});
console.log('fdInfo:',info.slice(0,200));ok('flat tab says radius from die',/die OZU-353/.test(info));
await pg.evaluate(()=>document.getElementById('tabBtnBF').click());
// typed radius is remembered for dies without one
await pg.selectOption('#selD',{label:labs.find(l=>/ES-V22/.test(l))});await pg.waitForTimeout(800);
r=await R();ok('back to ES-V22: typed 1.5 comes back, editable',r.v==='1.5'&&!r.ro,JSON.stringify(r));
// every die with a stored radius
for(const [n,R0] of [['OZU-827','3'],['OZU-806','1.5'],['OZU-353','3.5'],['OZU-352','3'],['OZU-322','2.5'],['OZU-321','2']]){
  await pg.selectOption('#selD',{label:labs.find(l=>l.startsWith(n+' '))});await pg.waitForTimeout(400);r=await R();ok(n+' -> R'+R0,r.v===R0&&r.ro,r.v);}
// units
await pg.selectOption('#selD',{label:labs.find(l=>/OZU-353/.test(l))});await pg.waitForTimeout(400);
await pg.selectOption('#unit','in');await pg.waitForTimeout(800);r=await R();ok('inches: 0.1378',r.v==='0.1378'&&r.ro,r.v);
await pg.selectOption('#unit','mm');await pg.waitForTimeout(800);r=await R();ok('mm again: 3.5',r.v==='3.5',r.v);
// warning gone for die radius
const warn=await pg.evaluate(()=>/Inside radius/.test(document.getElementById('out').innerText));ok('no air-bend radius warning with die radius',!warn);
// flat numbers use R=3.5: BA = 1.5708*(3.5+0.4*3.18)
const fd=await pg.evaluate(()=>{document.getElementById('tabBtnFD').click();return document.getElementById('fdOut').innerText.replace(/\s+/g,' ')});
console.log('flat:',(fd.match(/B1 90° \+ [0-9.]+/)||[''])[0]);
await pg.evaluate(()=>document.getElementById('tabBtnBF').click());
// save, close, load -> radius still the die's
await pg.click('#pjSave');await pg.waitForTimeout(700);
await pg.evaluate(()=>{pjBlank(true);pj.key=null;pj.name='';pjSetBase(false);pjRefresh()});await pg.waitForTimeout(500);
await pg.click('#pjLoad');await pg.waitForTimeout(600);for(const bt of await pg.$$('#pjBody button')){if(/^Load$/.test((await bt.textContent()).trim())){await bt.click();break}}
await pg.waitForTimeout(1500);r=await R();ok('after Load: R 3.5 locked, die kept',r.v==='3.5'&&r.ro&&await pg.$eval('#selD',e=>e.value).then(v=>/OZU-353/.test(v)),JSON.stringify(r));
await pg.evaluate(()=>{document.querySelectorAll('details').forEach(d=>d.open=true)});
await pg.evaluate(()=>{const s=document.getElementById('nt_type');s.value='die';s.dispatchEvent(new Event('change',{bubbles:true}))});
ok('radius field shows for dies',await pg.$eval('#nt_rwrap',e=>e.style.display!=='none'));
await pg.fill('#nt_name','MY-V20');await pg.fill('#nt_ang','88');await pg.fill('#nt_h','60');await pg.fill('#nt_v','20');await pg.fill('#nt_R','2.8');await pg.click('#nt_add');await pg.waitForTimeout(800);
r=await R();ok('my die R2.8 used',r.v==='2.8'&&r.ro,JSON.stringify(r));
ok('my die in list with R',(await pg.$$eval('#selD option',o=>o.map(x=>x.textContent))).some(l=>/MY-V20.*R2\.8/.test(l)));
console.log('ERRS',errs.filter(e=>!/NaN/.test(e)));await b.close()})();
