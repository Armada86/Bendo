const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();
async function visit(n,act){const pg=await b.newPage({viewport:{width:900,height:1200}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));pg.on('console',m=>{if(m.type()==='error')errs.push('console:'+m.text().slice(0,150))});
 let renders=0;
 await pg.goto('http://localhost:8599');let f;for(let i=0;i<60;i++){f=pg.frames().find(x=>x.url().includes('bend_finder'));if(f&&await f.$('#out'))break;await pg.waitForTimeout(500)}
 await pg.waitForTimeout(6000);
 const h=await pg.$$eval('iframe',e=>e.map(x=>x.getAttribute('height')+'/'+x.style.height));
 const body=await pg.evaluate(()=>document.body.innerText.length);
 console.log('visit',n,'iframes',h,'bodyText',body,'verdict:',f?(await f.$eval('#outTop',e=>e.innerText.slice(0,25))):'NO FRAME',errs);
 if(act)await act(f,pg);
 await pg.close()}
await visit(1,async(f,pg)=>{await f.fill('#t','3');await pg.waitForTimeout(4000)});
await visit(2);await visit(3);
await b.close()})();
