const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:900,height:1300}});
const errs=[];pg.on('pageerror',e=>errs.push(e.message));
const ok=(n,c,x)=>console.log(c?'PASS':'FAIL',n,x===undefined?'':JSON.stringify(x));
await pg.goto(process.argv[2]);await pg.waitForTimeout(1500);
await pg.evaluate(()=>{pjOpened('t','T')});await pg.waitForTimeout(500);
const R=()=>pg.evaluate(()=>[document.getElementById('reqR').value,document.getElementById('reqR').readOnly,document.getElementById('reqRnote').textContent]);
const labs=await pg.$$eval('#selD option',o=>o.map(x=>x.textContent));
const plabs=await pg.$$eval('#selP option',o=>o.map(x=>x.textContent));
console.log(plabs.join(' | '));
ok('default is air bend',await pg.$eval('#rMode',e=>e.value)==='air');
let r=await R();ok('ES-V22 air: 0.16 x 22 = 3.52 locked',r[0]==='3.52'&&r[1],r);
await pg.selectOption('#selD',{label:labs.find(l=>l.startsWith('ES-V35'))});await pg.waitForTimeout(500);
r=await R();ok('ES-V35 air: 5.6',r[0]==='5.6'&&r[1],r);
await pg.fill('#rFac','0.15');await pg.waitForTimeout(500);r=await R();ok('factor 0.15 -> 5.25',r[0]==='5.25',r);
await pg.selectOption('#mat','al');await pg.waitForTimeout(500);
ok('aluminium keeps its own factor (0.16 default)',await pg.$eval('#rFac',e=>e.value)==='0.16',await pg.$eval('#rFac',e=>e.value));
await pg.fill('#rFac','0.13');await pg.waitForTimeout(400);r=await R();ok('aluminium 0.13 -> 4.55',r[0]==='4.55',r);
await pg.selectOption('#mat','ss');await pg.waitForTimeout(500);ok('stainless factor back to 0.15',await pg.$eval('#rFac',e=>e.value)==='0.15');
// bottomed
await pg.selectOption('#rMode','bot');await pg.waitForTimeout(500);
r=await R();ok('bottomed, BIU-023: R1 locked',r[0]==='1'&&r[1]&&!await pg.$eval('#rFacLbl',e=>!e.hidden),r);
await pg.selectOption('#selP',{label:plabs.find(l=>l.startsWith('BIU-004'))});await pg.waitForTimeout(500);r=await R();ok('BIU-004 R3',r[0]==='3',r);
await pg.selectOption('#selP',{label:plabs.find(l=>l.startsWith('BIU-021'))});await pg.waitForTimeout(500);r=await R();ok('BIU-021 R1',r[0]==='1',r);
await pg.selectOption('#selP',{label:plabs.find(l=>l.startsWith('9.75in'))});await pg.waitForTimeout(500);r=await R();ok('9.75in GooseNeck has no R: editable',r[1]===false,r);
await pg.selectOption('#selP',{label:plabs.find(l=>l.startsWith('BIU-023'))});await pg.waitForTimeout(500);
const tbl=await pg.$$eval('#toolTbl tr',x=>x.map(t=>[...t.children].map(c=>c.textContent).join('|')));
ok('table shows punch R and label loads',tbl.some(t=>/^Punch\|BIU-023\|86\|163\|–\|1\|650/.test(t)),tbl);
// typed
await pg.selectOption('#rMode','typ');await pg.waitForTimeout(500);
ok('typed: editable',(await R())[1]===false);
await pg.fill('#t','3.18');await pg.fill('#L','1405.84');await pg.selectOption('#rMode','typ');await pg.fill('#reqR','1.016');
await pg.evaluate(()=>{rows=[{len:101.6,ang:null,io:'o'},{len:66.04,ang:90,io:'i',crit:true},{len:41.7,ang:90,io:'o'}];resetManual();renderProfile();calc()});await pg.waitForTimeout(600);
const fd=await pg.evaluate(()=>{document.getElementById('tabBtnFD').click();return document.getElementById('fdInfo').textContent+' || '+document.getElementById('fdOut').innerText.replace(/\s+/g,' ')});
console.log(fd.slice(0,150));ok('flat tab uses the typed 1.016',/inside radius 1\.016/.test(fd));
ok('channel bend 1 gauge 99.20',/99\.20/.test(fd));
await pg.evaluate(()=>document.getElementById('tabBtnBF').click());
// air-bend: flat numbers use 0.16 x V of the picked die
await pg.selectOption('#rMode','air');await pg.waitForTimeout(500);
const inf=await pg.evaluate(()=>{document.getElementById('tabBtnFD').click();const t=document.getElementById('fdInfo').textContent;document.getElementById('tabBtnBF').click();return t});
ok('flat info names the air-bend source',/air bend: 0\.15 × V35/.test(inf),inf);
// save / reload roundtrip
await pg.selectOption('#rMode','bot');await pg.waitForTimeout(400);
const snap=await pg.evaluate(()=>JSON.stringify(sbSnapshot()));
await pg.selectOption('#rMode','typ');await pg.waitForTimeout(300);
await pg.evaluate(s=>sbApply(JSON.parse(s)),snap);await pg.waitForTimeout(600);
ok('project restores Bottomed mode',await pg.$eval('#rMode',e=>e.value)==='bot'&&(await R())[0]==='1',await R());
// an old project (no rMode saved) keeps its typed radius
const old=JSON.parse(snap);delete old.f.rMode;old.f.reqR='1.5';
await pg.selectOption('#rMode','air');await pg.waitForTimeout(300);
await pg.evaluate(s=>sbApply(JSON.parse(s)),JSON.stringify(old));await pg.waitForTimeout(600);
r=await R();ok('old project: typed mode, R 1.5 kept',await pg.$eval('#rMode',e=>e.value)==='typ'&&r[0]==='1.5'&&!r[1],r);
// auto calculate in air mode
await pg.selectOption('#rMode','air');await pg.waitForTimeout(300);
await pg.evaluate(()=>{rows=[{len:20,ang:null},{len:50,ang:90},{len:150,ang:90},{len:50,ang:90},{len:20,ang:90}];resetManual();renderProfile();calc()});await pg.waitForTimeout(500);
await pg.fill('#t','2');await pg.fill('#L','500');await pg.waitForTimeout(300);
await pg.click('#useBestBtn');await pg.waitForFunction(()=>!document.getElementById('useBestBtn').disabled,{timeout:150000});
r=await R();const die=await pg.evaluate(()=>sel.die);const V=await pg.evaluate(()=>BUILTIN.die.find(d=>d.name===sel.die).V);
ok('auto calculate: radius = factor x V of the picked die ('+die+')',Math.abs(parseFloat(r[0])-0.15*V)<0.01,r);
console.log('ERRS',errs.filter(e=>!/NaN/.test(e)));await b.close()})();
