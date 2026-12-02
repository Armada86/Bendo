const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch();const pg=await b.newPage({viewport:{width:900,height:1400}});
 const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto('http://localhost:8599');
 const fr=async()=>{for(let i=0;i<40;i++){const f=pg.frames().find(f=>f.url().includes('bend_finder'));if(f&&await f.$('#out'))return f;await pg.waitForTimeout(500)}};
 const f=await fr();
 await pg.waitForTimeout(5000);
 const verdict=await f.$eval('#outTop',e=>e.innerText.slice(0,200));
 console.log('VERDICT:',verdict.replace(/\n/g,' | '));
 console.log('KEEPMSG:',await f.$eval('#keepMsg',e=>e.textContent));
 console.log('steps:',await f.$$eval('.bcard',e=>e.length));
 // save a bend
 await f.click('#sbSave');await f.fill('#sbName','Test job 1');await f.click('#sbSaveGo');
 await pg.waitForTimeout(3000);
 console.log('SBMSG:',await f.$eval('#sbMsg',e=>e.textContent));
 await f.click('#sbLoad');await pg.waitForTimeout(3000);
 console.log('LIST:',await f.$eval('#sbList',e=>e.innerText.replace(/\n/g,' | ')));
 await pg.screenshot({path:'shot.png',fullPage:true});
 console.log('ERRS:',errs);
 await b.close();
})();
