const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
async function open(url){const pg=await b.newPage({viewport:{width:760,height:1300}});pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(url);let f;for(let i=0;i<60;i++){f=pg.frames().find(x=>x.url().includes('bend_finder'));if(f&&await f.$('#out'))break;await pg.waitForTimeout(500)}
 await pg.waitForTimeout(6500);return {pg,f}}
const ok=(n,c)=>console.log(c?'PASS':'FAIL',n);
let {pg,f}=await open('http://localhost:8599');
ok('menu present',await f.$('#pjBar')!==null&&await f.$('#sbNew')===null);
await f.click('#pjNew');await f.fill('#pjBody input[type=text]','Neon job');await f.click('#pjBody .pri');await pg.waitForTimeout(3500);
ok('opened',(await f.$eval('#pjName',e=>e.innerText))==='Neon job');
await f.fill('#t','3.18');await f.fill('#fd_W','206.1');await pg.waitForTimeout(1500);
await f.click('#pjSave');await pg.waitForTimeout(3500);
ok('saved',/Saved/.test(await f.$eval('#sbMsg',e=>e.innerText)));
console.log('url:',pg.url());
ok('url has project',/project=neon-job/.test(pg.url()));
await pg.close();
// reload on address with ?project=
({pg,f}=await open('http://localhost:8599/?project=neon-job'));
await pg.waitForTimeout(2500);
console.log('reopened name:',await f.$eval('#pjName',e=>e.innerText),'t=',await f.$eval('#t',e=>e.value),'W=',await f.$eval('#fd_W',e=>e.value));
ok('reopened from address',(await f.$eval('#pjName',e=>e.innerText))==='Neon job'&&(await f.$eval('#t',e=>e.value))==='3.18');
// rename then delete
await f.click('#pjRename');await f.fill('#pjBody input[type=text]','Neon job 2');await f.click('#pjBody .pri');await pg.waitForTimeout(3500);
ok('renamed',(await f.$eval('#pjName',e=>e.innerText))==='Neon job 2');
console.log('url:',pg.url());
await f.click('#pjDelete');await f.click('#pjBody .pri');await pg.waitForTimeout(3500);
ok('deleted',(await f.$eval('#pjName',e=>e.innerText))==='No project open');
ok('url cleared',!/project=/.test(pg.url()));
console.log('heights',await pg.$$eval('iframe',e=>e.map(x=>x.getAttribute('height'))));
await pg.screenshot({path:process.argv[2]+'/pj_st.png'});
// stale address
await pg.close();({pg,f}=await open('http://localhost:8599/?project=does-not-exist'));
ok('stale project -> none',(await f.$eval('#pjName',e=>e.innerText))==='No project open');
console.log('ERRS',errs);await b.close()})();
