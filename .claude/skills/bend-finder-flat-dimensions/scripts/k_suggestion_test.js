const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const pg=await b.newPage({viewport:{width:900,height:1000}});const errs=[];pg.on('pageerror',e=>errs.push(e.message));
await pg.goto(process.argv[2]);await pg.waitForTimeout(1500);
await pg.evaluate(()=>pjOpened('t','T'));await pg.waitForTimeout(500);
const ok=(n,c,x)=>console.log(c?'PASS':'FAIL',n,x===undefined?'':JSON.stringify(x));
const txt=()=>pg.$eval('#kSugTxt',e=>e.textContent);
const vis=sel=>pg.$eval(sel,e=>!!(e.offsetWidth||e.offsetHeight));
async function setup(mat,t,mode,R){await pg.selectOption('#mat',mat);await pg.fill('#t',t);await pg.selectOption('#rMode',mode);if(mode==='typ'){await pg.fill('#reqR',R)}await pg.waitForTimeout(700)}
// 1. aluminium, typed R 1.016 on t 3.18 => R/t .32 => row 0, air => 0.33
await setup('al','3.18','typ','1.016');
let s=await txt();ok('aluminium soft, air, R/t 0.32 -> 0.33',/K = 0\.33 \(aluminium, soft, air bending assumed/.test(s)&&/R\/t = 0\.32/.test(s),s);
ok('use button shown',await vis('#kUse')&&(await pg.$eval('#kUse',e=>e.textContent))==='Use K = 0.33');
await pg.click('#kUse');await pg.waitForTimeout(600);
ok('Use puts 0.33 in the K box and the material',(await pg.$eval('#kShow',e=>e.value))==='0.33'&&(await pg.evaluate(()=>document.getElementById('fk_al').value))==='0.33');
s=await txt();ok('then says it is the K in the box, no button',/This is the K in the box/.test(s)&&!(await vis('#kUse')),s);
// 2. R/t between 1 and 3
await pg.fill('#reqR','5');await pg.waitForTimeout(700);
s=await txt();ok('aluminium soft R5 t3.18 (1.57) -> 0.40',/K = 0\.40 \(aluminium, soft, air bending assumed, inside radius from 1× to 3×/.test(s),s);
// 3. R/t above 3
await pg.fill('#reqR','10');await pg.waitForTimeout(700);
s=await txt();ok('R10 (3.14) -> 0.50',/K = 0\.50/.test(s)&&/R\/t = 3\.14/.test(s),s);
// boundaries: R/t exactly 1 -> first row; exactly 3 -> second row
await pg.fill('#reqR','3.18');await pg.waitForTimeout(600);s=await txt();ok('R/t = 1 exactly -> first row 0.33',/K = 0\.33/.test(s),s);
await pg.fill('#reqR','9.54');await pg.waitForTimeout(600);s=await txt();ok('R/t = 3 exactly -> second row 0.40',/K = 0\.40/.test(s),s);
// 4. steel
await setup('ss','2','typ','1');
s=await txt();ok('stainless -> steel hard, R/t 0.5 -> 0.40',/K = 0\.40 \(steel, hard/.test(s),s);
await pg.fill('#reqR','4');await pg.waitForTimeout(600);s=await txt();ok('steel R/t 2 -> 0.45',/K = 0\.45/.test(s),s);
// 5. bottomed mode uses the bottoming rows (BIU-023 punch R1)
await pg.selectOption('#rMode','bot');await pg.waitForTimeout(900);
const rr=await pg.$eval('#reqR',e=>e.value);s=await txt();
ok('bottomed: bottoming table, no "assumed"',/bottoming/.test(s)&&!/assumed/.test(s),[rr,s]);
// 6. material without a column
await pg.selectOption('#mat','br');await pg.waitForTimeout(600);
s=await txt();ok('brass: no table column, asks to pick one',/no column for Brass/.test(s)&&!(await vis('#kUse')),s);
await pg.selectOption('#kCls','am');await pg.waitForTimeout(600);
s=await txt();ok('brass with picked aluminium medium column gives a value',/aluminium, medium/.test(s),s);
// 7. medium aluminium
await pg.selectOption('#mat','al');await pg.selectOption('#kCls','am');await pg.selectOption('#rMode','typ');await pg.fill('#reqR','1');await pg.fill('#t','3.18');await pg.waitForTimeout(700);
s=await txt();ok('aluminium medium, R/t 0.31 -> 0.38',/K = 0\.38 \(aluminium, medium/.test(s),s);
// 8. missing input and bend deduction mode
await pg.fill('#t','');await pg.waitForTimeout(500);s=await txt();ok('no thickness -> prompt',/Enter the thickness and the inside radius/.test(s),s);
await pg.fill('#t','3.18');await pg.waitForTimeout(400);
await pg.selectOption('#fdMethod','bd');await pg.waitForTimeout(500);
ok('bend deduction mode hides the suggestion',!(await vis('#kSug')));
await pg.selectOption('#fdMethod','k');await pg.waitForTimeout(500);
ok('K mode shows it again',await vis('#kSug'));
// 9. class survives save/load of the project state
const st=await pg.evaluate(()=>{try{return sbSnapshot().f.kCls}catch(e){return 'ERR '+e.message}});ok('kCls is part of the project state',st==='am',st);
await pg.screenshot({path:process.argv[3]||'ksug.png',clip:{x:0,y:0,width:900,height:1000}});
console.log('ERRS',errs.filter(e=>!/NaN/.test(e)));await b.close()})();
