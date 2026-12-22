const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:900,height:1300}});
const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto(process.argv[2]);await pg.waitForTimeout(1500);
await pg.evaluate(()=>{pjOpened('t','T')});await pg.waitForTimeout(500);
const labs=await pg.$$eval('#selD option',o=>o.map(x=>x.textContent));
const R=()=>pg.evaluate(()=>[document.getElementById('reqR').value,document.getElementById('reqR').readOnly]);
console.log('default die',await R());
for(const [n,r] of [['ES-V16','2'],['ES-V22','2.5'],['ES-V35','3'],['ES-V50','4']]){await pg.selectOption('#selD',{label:labs.find(l=>l.startsWith(n+' '))});await pg.waitForTimeout(400);const v=await R();console.log(v[0]===r&&v[1]?'PASS':'FAIL',n,v)}
await pg.selectOption('#selD',{label:labs.find(l=>l.startsWith('OZU-805'))});await pg.waitForTimeout(400);console.log('OZU-805:',await R());for(const [n,r] of [['OZU-035','5'],['OZU-805','0.99'],['OZU-822','8']]){await pg.selectOption('#selD',{label:labs.find(l=>l.startsWith(n+' '))});await pg.waitForTimeout(400);const v=await R();console.log(v[0]===r&&v[1]?'PASS':'FAIL',n,v)}
console.log('ERRS',errs.filter(e=>!/NaN/.test(e)));await b.close()})();
