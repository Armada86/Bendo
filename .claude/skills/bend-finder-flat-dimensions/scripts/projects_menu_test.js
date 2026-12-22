const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:1000,height:900}});
const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto(process.argv[2]);await pg.waitForTimeout(3500);
const txt=async s=>(await pg.$eval(s,e=>e.innerText.trim()));
const ok=(n,c)=>console.log(c?'PASS':'FAIL',n);
ok('fresh page shows only the menu',await pg.evaluate(()=>[...document.body.children].filter(e=>e.tagName!=='SCRIPT'&&getComputedStyle(e).display!=='none').map(e=>e.id||e.tagName).join(',')==='' +['H1','pjBar'].map(x=>x==='H1'?'H1':x).join(',')));
ok('save and PDF off without a project',await pg.$eval('#pjSave',e=>e.disabled)&&await pg.$eval('#pjPdf',e=>e.disabled));
await pg.evaluate(()=>{pjOpened('t','T')});await pg.waitForTimeout(300);
// bar above tabs
const y=await pg.evaluate(()=>[document.getElementById('pjBar').getBoundingClientRect().top,document.querySelector('.tabbar').getBoundingClientRect().top]);
ok('menu above tabs '+y,y[0]<y[1]);
await pg.evaluate(()=>{pj.key=null;pj.name='';pjRefresh()});await pg.waitForTimeout(300);
ok('old buttons gone',await pg.$('#sbNew')===null);
ok('no project',(await txt('#pjName'))==='No project open');
ok('rename/delete disabled',await pg.$eval('#pjRename',e=>e.disabled)&&await pg.$eval('#pjDelete',e=>e.disabled));
// Load with none
await pg.click('#pjLoad');ok('empty list',/no projects yet/.test(await txt('#pjBody')));await pg.click('#pjBody button');
// New: empty name
await pg.click('#pjNew');await pg.click('#pjBody .pri');ok('empty name error',/Type a name/.test(await txt('#pjBody')));
await pg.fill('#pjBody input[type=text]','Job A');await pg.click('#pjBody .pri');await pg.waitForTimeout(500);
ok('opened Job A',(await txt('#pjName'))==='Job A');
// fill part, then dirty
await pg.fill('#t','3.18');await pg.selectOption('#rMode','typ');await pg.fill('#reqR','1.016');await pg.waitForTimeout(1500);
ok('dirty shown',!(await pg.$eval('#pjDirty',e=>e.hidden)));
await pg.click('#pjSave');await pg.waitForTimeout(800);ok('saved flash',/Saved “Job A”/.test(await txt('#sbMsg')));
await pg.waitForTimeout(1400);ok('dirty cleared',await pg.$eval('#pjDirty',e=>e.hidden));
// duplicate (different case)
await pg.click('#pjNew');await pg.fill('#pjBody input[type=text]','job a');await pg.click('#pjBody .pri');ok('duplicate error',/already exists/.test(await txt('#pjBody')));
await pg.click('#pjBody button:not(.pri)');
// New B
await pg.click('#pjNew');await pg.fill('#pjBody input[type=text]','Job B');await pg.click('#pjBody .pri');await pg.waitForTimeout(500);
ok('opened Job B, blank t',(await txt('#pjName'))==='Job B'&&(await pg.$eval('#t',e=>e.value))==='');
await pg.fill('#t','2');await pg.waitForTimeout(1500);
// New with dirty -> discard box
await pg.click('#pjNew');ok('discard checkbox',await pg.$('#pjBody input[type=checkbox]')!==null&&await pg.$eval('#pjBody .pri',e=>e.disabled));
await pg.click('#pjBody button:not(.pri)');
// Load Job A (dirty -> tick)
await pg.click('#pjLoad');const rows=await pg.$$('#pjBody .pjrow');ok('2 projects listed',rows.length===2);
await pg.click('#pjBody input[type=checkbox]');
const li=await pg.$$eval('#pjBody .pjrow .nm',e=>e.map(x=>x.firstChild.textContent));
const idx=li.indexOf('Job A');await (await pg.$$('#pjBody .pjrow button'))[idx].click();await pg.waitForTimeout(600);
ok('loaded Job A t=3.18',(await txt('#pjName'))==='Job A'&&(await pg.$eval('#t',e=>e.value))==='3.18');
// Rename
await pg.click('#pjRename');await pg.fill('#pjBody input[type=text]','Job A');await pg.click('#pjBody .pri');ok('same name msg',/already the name/.test(await txt('#pjBody')));
await pg.fill('#pjBody input[type=text]','Job B');await pg.click('#pjBody .pri');ok('other project msg',/Another project/.test(await txt('#pjBody')));
await pg.fill('#pjBody input[type=text]','Job A2');await pg.click('#pjBody .pri');await pg.waitForTimeout(600);
ok('renamed',(await txt('#pjName'))==='Job A2'&&/Renamed “Job A” to “Job A2”/.test(await txt('#sbMsg')));
await pg.click('#pjLoad');const li2=await pg.$$eval('#pjBody .pjrow .nm',e=>e.map(x=>x.firstChild.textContent));ok('list '+li2,li2.length===2&&li2.includes('Job A2')&&!li2.includes('Job A'));await pg.click('#pjBody button:not(.sm)');
// Delete
await pg.click('#pjDelete');ok('delete warn',/cannot be undone/.test(await txt('#pjBody')));await pg.click('#pjBody .pri');await pg.waitForTimeout(600);
ok('closed after delete',(await txt('#pjName'))==='No project open'&&/Deleted/.test(await txt('#sbMsg')));
// both tabs still work & verdict
await pg.click('#pjNew');await pg.fill('#pjBody input[type=text]','x');await pg.click('#pjBody .pri');
await pg.screenshot({path:process.argv[3]});
console.log('ERRS',errs);await b.close()})();
