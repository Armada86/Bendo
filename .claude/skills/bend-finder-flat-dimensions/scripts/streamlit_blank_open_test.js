const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const errs=[];
async function open(u){const pg=await b.newPage({viewport:{width:760,height:1300}});pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(u);let f;for(let i=0;i<60;i++){f=pg.frames().find(x=>x.url().includes('bend_finder'));if(f&&await f.$('#out'))break;await pg.waitForTimeout(500)}
 await pg.waitForTimeout(6500);return {pg,f}}
const ok=(n,c)=>console.log(c?'PASS':'FAIL',n);
let {pg,f}=await open('http://localhost:8599');
await f.click('#pjNew');await f.fill('#pjBody input[type=text]','Some file');await f.click('#pjBody .pri');await pg.waitForTimeout(3000);
await f.fill('#t','3');await f.selectOption('#mat','al');await f.fill('#kShow','0.37');
await f.evaluate(()=>{rows=[{len:100,ang:null},{len:50,ang:90}];resetManual();renderProfile();calc()});
await f.click('#pjSave');await pg.waitForTimeout(3500);await pg.close();
for(const u of ['http://localhost:8599','http://localhost:8599/?project=some-file']){
 ({pg,f}=await open(u));
 const rows=await f.$$eval('.plen',e=>e.map(x=>x.value)),name=await f.$eval('#pjName',e=>e.innerText),t=await f.$eval('#t',e=>e.value);
 ok(u+' -> blank page, no project (rows '+JSON.stringify(rows)+', t "'+t+'", '+name+')',rows.every(v=>v==='')&&t===''&&name==='No project open');
 ok('material/K kept: '+await f.$eval('#mat',e=>e.value)+' '+await f.$eval('#kShow',e=>e.value),(await f.$eval('#mat',e=>e.value))==='al'&&(await f.$eval('#kShow',e=>e.value))==='0.37');
 ok('saved file still in Load list',(await (async()=>{await f.click('#pjLoad');await pg.waitForTimeout(3000);const x=await f.$eval('#pjBody',e=>e.innerText);await f.click('#pjBody button:not(.sm)');return /Some file/.test(x)})()));
 await pg.close();}
console.log('ERRS',errs);await b.close()})();
