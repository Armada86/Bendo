"""Adds the 'Flat Dimensions' tab + per-row Out/In and Crit toggles to the Bend Finder page.
Works on both the artifact source and the Streamlit component page (anchors are in the shared logic).
usage: python patch_flat.py IN.html OUT.html"""
import re, sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def sub1(old, new):
    global s
    n = s.count(old)
    assert n == 1, f"expected 1 match, got {n}: {old[:80]!r}"
    s = s.replace(old, new)


# ------------------------------------------------------------------ CSS
CSS = """
.tabbar{display:flex;gap:6px;margin:8px 0 12px}
.tabbar button{flex:1;padding:10px 12px;font-weight:600;border-radius:10px}
.tabbar button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
td.tg{width:1%;white-space:nowrap}
.tgb{padding:5px 7px;font-size:12px;border-radius:6px;margin-left:3px}
.tgb.tgIO.in{background:var(--warnbg);color:var(--warn);border-color:var(--warn);font-weight:700}
.tgb.tgCrit.on{background:var(--failbg);color:var(--fail);border-color:var(--fail);font-weight:700}
.fdtbl{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:6px}
.fdtbl th,.fdtbl td{padding:4px 6px;border-top:1px solid var(--line);text-align:left;vertical-align:top}
.fdtbl tr.critrow td{background:var(--failbg)}
.fdtbl small{color:var(--mute)}
.plen.auto{font-style:italic;color:var(--ok);background:var(--okbg)}
.calm,.calg{max-width:150px}
#calBox select{width:auto}
label[hidden]{display:none!important}
.fbox{grid-column:1/-1;border:1px solid var(--line);border-radius:8px;padding:8px 10px}
.fbox .ft{font-size:13px;font-weight:600;color:var(--mute);margin-bottom:6px}
"""
sub1('</style>', CSS + '</style>')
sub1('<body>', '<body class="nopj">')
sub1('</style>', 'body.nopj>*:not(h1):not(#pjBar):not(#pjModal):not(script){display:none!important}</style>')
# ---- big green button: "Auto calculate", greyed out and "Calculating…" while it works ----
sub1('cursor:pointer;max-width:100%">Auto recalculate</button>', 'cursor:pointer;max-width:100%">Auto calculate</button>')
sub1("document.addEventListener('click',e=>{if(e.target&&e.target.id==='useBestBtn'){const wasMan=mode==='manual',hadSupp=Object.values(supp).some(Boolean);if(wasMan)setMode('auto');supp={};suppUser={};autoPick('Recalculated'+(wasMan?' (manual sequence reset to automatic)':'')+(hadSupp?' (finger set back to back gauge)':'')+'.',(t,c)=>{const m=$('recalcMsg');if(m){m.textContent=t;m.className='note'+(c?' '+c:'')}},true)}});",
 r"""document.addEventListener('click',async e=>{const ub=e.target&&e.target.closest&&e.target.closest('#useBestBtn');if(ub){
  if(ub.disabled)return;
  const wasMan=mode==='manual',hadSupp=Object.values(supp).some(Boolean);if(wasMan)setMode('auto');supp={};suppUser={};
  const lab=ub.textContent;ub.disabled=true;ub.classList.add('busy');ub.textContent='Calculating…';
  await new Promise(r=>setTimeout(r,30));
  try{await autoPick('Calculated'+(wasMan?' (manual sequence reset to automatic)':'')+(hadSupp?' (finger set back to back gauge)':'')+'.',(t,c)=>{const m=$('recalcMsg');if(m){m.textContent=t;m.className='note'+(c?' '+c:'')}},true)}
  finally{ub.disabled=false;ub.classList.remove('busy');ub.textContent=lab}
}});""")
sub1('</style>', '#useBestBtn.busy,#useBestBtn:disabled{background:#9aa3ab!important;border-color:#7d868e!important;color:#eef0f2!important;cursor:wait!important}</style>')


KBOX = (
 '<div class="fbox"><div class="ft">Flat length – used by the Flat Dimensions tab</div><div class="grid g3">'
 '<label>Flat length from<select id="fdMethod"><option value="k">K-factor</option><option value="bd">Bend deduction</option></select></label>'
 '<label id="kLbl">K-factor<input id="kShow" type="text" inputmode="decimal" autocomplete="off" placeholder="0.40"></label>'
 '<label id="bdLbl" hidden>Bend deduction (mm), one bend<input id="bdShow" type="text" inputmode="decimal" autocomplete="off" placeholder="e.g. 4.89"></label>'
 '<label id="baLbl" hidden>…measured on a bend of (°)<input id="baShow" type="text" inputmode="decimal" autocomplete="off" placeholder="90"></label>'
 '</div></div>')
REQ = '<label>Required inside radius (<span class="uu">mm</span>) – optional<input id="reqR" type="text" inputmode="text" autocomplete="off" placeholder="not set"></label>'
REQ2 = '<label>Inside radius (<span class="uu">mm</span>) – required<input id="reqR" type="text" inputmode="text" autocomplete="off" placeholder="e.g. 1.016"></label>'
sub1(REQ, REQ2 + KBOX)
sub1("SB_SKIP=new Set(['imp',", "SB_SKIP=new Set(['kShow','bdShow','baShow','imp',")
# ------------------------------------------------------------------ HTML: tab bar, wrappers, new tab
FD_HTML = """
<div id="tabFD" hidden>
<div class="card c2">
<h2>Flat dimensions</h2>
<div class="note" id="fdInfo" style="margin-top:0"></div>
<div id="fkStore" hidden>
<input id="fb_ss" type="text" value="">
<input id="fa_ss" type="text" value="90">
<input id="fb_ms" type="text" value="">
<input id="fa_ms" type="text" value="90">
<input id="fb_al" type="text" value="">
<input id="fa_al" type="text" value="90">
<input id="fb_br" type="text" value="">
<input id="fa_br" type="text" value="90">
<input id="fb_bz" type="text" value="">
<input id="fa_bz" type="text" value="90">
<input id="fb_cu" type="text" value="">
<input id="fa_cu" type="text" value="90">
<input id="fk_ss" type="number" step="0.01" value="0.40">
<input id="fk_ms" type="number" step="0.01" value="0.40">
<input id="fk_al" type="number" step="0.01" value="0.40">
<input id="fk_br" type="number" step="0.01" value="0.40">
<input id="fk_bz" type="number" step="0.01" value="0.40">
<input id="fk_cu" type="number" step="0.01" value="0.40">
</div>
</div>
<div id="fdOut"></div>
<details id="calBox" style="margin:12px 0 0"><summary>Calibrate from a measured part</summary>
<div class="inner">
<div class="note" style="margin-top:0">Bend one test piece with the gauges shown above, measure it and enter the numbers. The app works out the K-factor that makes the real blank width agree with the measured legs (for the radius used above) and, if you also enter the gauges you used, how far the bend lines really landed from the gauge. Measure each leg the way its Out / In switch says.</div>
<div id="calRows"></div>
<div class="grid" style="margin-top:8px"><label>Real flat width of the blank (<span class="uu">mm</span>)<input id="cal_W" type="text" inputmode="text" autocomplete="off" placeholder="measured on the blank"></label></div>
<div id="calOut" style="margin-top:8px"></div>
</div></details>
</div>
"""
TABBAR = ('<div class="tabbar"><button id="tabBtnBF" class="on">Bend Finder</button>'
          '<button id="tabBtnFD">Flat Dimensions</button></div>\n<div id="tabBF">\n')
m = re.search(r'<div class="sub">.*?</div>\n', s, re.S)
assert m
s = s[:m.end()] + TABBAR + s[m.end():]
# close every div opened since <div id="tabBF"> (the original page leaves some open), then add the new tab
i_open = s.index('<div id="tabBF">')
i_script = s.index('<script>')
region = s[i_open:i_script]
unclosed = len(re.findall(r'<div\b', region)) - len(re.findall(r'</div>', region))
assert unclosed >= 1
s = s[:i_script] + '</div>' * unclosed + '\n' + FD_HTML + s[i_script:]

# ------------------------------------------------------------------ profile table: Out/In and Crit toggles
sub1('<th>Angle (°, ±)</th><th></th></tr>', '<th>Angle (°, ±)</th><th>Dim</th><th></th></tr>')
sub1('<td class="x">${rows.length>2?',
     '<td class="tg"><button class="tgb tgIO ${r.io===\'i\'?\'in\':\'\'}" data-i="${i}" title="Is this length an inside or an outside dimension? Tap to switch.">${r.io===\'i\'?\'In\':\'Out\'}</button>'
     '<button class="tgb tgCrit ${r.crit?\'on\':\'\'}" data-i="${i}" title="Mark as a critical dimension">Crit</button></td>\n    <td class="x">${rows.length>2?')

WIDTH_HTML = """<div class="grid" style="margin-top:10px"><label>Flat sheet width (<span class="uu">mm</span>) – optional<input id="fd_W" type="text" inputmode="text" autocomplete="off" placeholder="e.g. 206.10"></label></div>
<div class="note">Know the overall flat width but not every length? Enter it here and leave <b>one</b> length empty: that leg is calculated (green, italic) from the width, the thickness, the material K and the radius, and tools and sequence are found with it. If every length is filled in, the width is only a check.</div>
"""
sub1('<div class="btns" id="profBtns">', WIDTH_HTML + '<div class="btns" id="profBtns">')
sub1('class="plen" data-i="${i}"', 'class="plen${r.auto?\' auto\':\'\'}" data-i="${i}"')

# ------------------------------------------------------------------ hooks in the existing logic
sub1("function calc(){\n  syncImp();\n  renderToolDiagram();",
     "function calc(){\n  syncImp();\n  renderToolDiagram();\n  try{fdAuto();renderFD()}catch(e){console.error(e)}")
sub1("const FRACIDS=['t','L','reqR'];", "const FRACIDS=['t','L','reqR','fd_W'];")
sub1("'dh_H','mat','TS','sb'];", "'dh_H','mat','TS','sb','fk_ss','fk_ms','fk_al','fk_br','fk_bz','fk_cu','fdMethod','fb_ss','fb_ms','fb_al','fb_br','fb_bz','fb_cu','fa_ss','fa_ms','fa_al','fa_br','fa_bz','fa_cu'];")
sub1("['t','L','reqR'].forEach(id=>{const v=num(id);if(v!==null)$(id).value=round(v*f,to)});",
     "['t','L','reqR','fd_W'].forEach(id=>{const v=num(id);if(v!==null)$(id).value=round(v*f,to)});")
sub1("['t','L','reqR'].forEach(id=>{const e=$(id);if(e)e.value=''});",
     "['t','L','reqR','fd_W'].forEach(id=>{const e=$(id);if(e)e.value=''});")
sub1("document.addEventListener('input',e=>{\n  if(e.target.id==='mat'",
     "document.addEventListener('input',e=>{\n  if(e.target.id==='kShow'){const el=$('fk_'+$('mat').value),v=parseFloat(e.target.value);if(el&&v>0&&v<1){el.value=e.target.value.trim();try{saveState();renderFD();later()}catch(x){console.error(x)}}return}\n  if(e.target.id==='bdShow'||e.target.id==='baShow'){const el=$((e.target.id==='bdShow'?'fb_':'fa_')+$('mat').value);if(el){el.value=e.target.value.trim();try{saveState();renderFD();later()}catch(x){console.error(x)}}return}\n  if(e.target.closest&&e.target.closest('#tabFD')){try{renderFD();saveState()}catch(x){console.error(x)}return}\n  if(e.target.classList&&e.target.classList.contains('plen')){const r=rows[+e.target.dataset.i];if(r)r.auto=false;e.target.classList.remove('auto')}\n  if(e.target.id==='mat'")
sub1("document.addEventListener('change',e=>{\n  const t=e.target;\n",
     "document.addEventListener('change',e=>{\n  const t=e.target;\n"
     "  if(t.id==='mat')setTimeout(()=>{try{syncK(true)}catch(x){}},0);\n"
     "  if(t.id==='fdMethod'){try{syncK(true);saveState();renderFD();later()}catch(x){console.error(x)}return}\n"
     "  if(t.closest&&t.closest('#tabFD')){try{saveState()}catch(x){console.error(x)}return}\n")

sub1("||e.closest('#savedCard')||", "||e.closest('#sbSaveBox')||")

# ------------------------------------------------------------------ the new logic
JS = r"""
/* ---------- Flat Dimensions tab ---------- */
const FD_MATS={ss:'Stainless',ms:'Mild steel',al:'Aluminium',br:'Brass',bz:'Bronze',cu:'Custom'};
const fd2=v=>v.toFixed(2),fd3=v=>(v/25.4).toFixed(3);
const fdMM=v=>`${fd2(v)} mm [${fd3(v)} in]`;
const fdCell=v=>`${fd2(v)} <small>[${fd3(v)} in]</small>`;
let fdText='',fdLast=null;
function setTab(t){
  $('tabBF').hidden=(t!=='bf');$('tabFD').hidden=(t!=='fd');
  $('tabBtnBF').classList.toggle('on',t==='bf');$('tabBtnFD').classList.toggle('on',t==='fd');
  if(t==='fd')renderFD();
}
$('tabBtnBF').onclick=()=>setTab('bf');
$('tabBtnFD').onclick=()=>setTab('fd');
/* the Out/In and Crit toggles in the profile table */
$('ptable').addEventListener('click',e=>{
  const b=e.target.closest&&e.target.closest('.tgb');if(!b)return;
  readProfile();const r=rows[+b.dataset.i];if(!r)return;
  if(b.classList.contains('tgIO'))r.io=(r.io==='i')?'o':'i';else r.crit=!r.crit;
  renderProfile();try{const ch=fdAuto();if(ch)calc();else renderFD()}catch(x){console.error(x)}
});
/* Geometry of the flat blank. Lengths are measured to the virtual sharp of each bend, on the outside (default) or inside face.
   tangent point = sharp ∓ setback;  outside setback = (R+t)·tan(α/2), inside setback = R·tan(α/2);  α = 180 − included angle.
   bend allowance BA = α·(R + K·t);  bend line = middle of the bend zone on the flat. */
function fdModel(){
  readProfile();
  const uf=ufac(),n=rows.length;
  if(n<2)return {err:'Add at least two segments in the Bend Finder tab.'};
  const t=(num('t')||0)*uf;
  if(!(t>0))return {err:'Enter the thickness in the Material section (Bend Finder tab).'};
  const mat=$('mat').value,mn0=FD_MATS[mat]||mat;
  let R,rsrc='the inside radius of the Material section',rauto=false,rV=0;
  {const rq=num('reqR');
    if(!(rq!==null&&rq>=0))return {err:'Enter the inside radius in the Material section (Bend Finder tab). It is required.'};
    R=rq*uf}
  let K,method='k',bd0=0,a0=90;
  if($('fdMethod').value==='bd'){
    method='bd';bd0=parseFloat($('fb_'+mat).value);a0=parseFloat($('fa_'+mat).value);
    if(!(bd0>0))return {err:'Enter the bend deduction (mm) for '+mn0+' in the Material section.'};
    if(!(a0>0&&a0<180))return {err:'Enter the bend angle (0–180°) that the bend deduction was measured on.'};
    K=((2*(R+t)*Math.tan(rad(a0/2))-bd0)/rad(a0)-R)/t;
    if(!(K>0&&K<1))return {err:`A bend deduction of ${bd0} mm on a ${a0}° bend does not fit a thickness of ${fd2(t)} mm and an inside radius of ${fd2(R)} mm (it would need K = ${K.toFixed(3)}; usual values are 0.25–0.55). Check the numbers.`};
  }else{
    K=parseFloat($('fk_'+mat).value);
    if(!(K>0&&K<1))return {err:'Enter a K-factor between 0 and 1 for '+mn0+'.'};
  }
  const wt=num('fd_W'),Wt=(wt!==null&&wt>0)?wt*uf:null;
  const cand=[];rows.forEach((r,i)=>{if(r.auto||!(r.len>0))cand.push(i)});
  if(Wt!==null&&cand.length>1)return {err:'More than one length is empty ('+cand.map(i=>'segment '+(i+1)).join(', ')+'). With the flat sheet width, only one length can be left empty.'};
  const k=(Wt!==null&&cand.length===1)?cand[0]:-1,solveOn=k>=0;
  const miss=[];
  rows.forEach((r,i)=>{
    if(!(solveOn&&i===k)&&(!(r.len>0)||(r.auto&&Wt===null)))miss.push('segment '+(i+1)+' length');
    if(i>0&&!(Math.abs(r.ang)>0&&Math.abs(r.ang)<180))miss.push('segment '+(i+1)+' angle');
  });
  if(miss.length)return {err:'Fill in the profile in the Bend Finder tab – still missing: '+miss.join(', ')+'.'};
  const B=[];
  for(let j=0;j<n-1;j++){
    const ang=Math.abs(rows[j+1].ang),al=180-ang,th=Math.tan(rad(al/2));
    B.push({j,ang,al,sign:rows[j+1].ang>0?'+':'−',BA:rad(al)*(R+K*t),so:(R+t)*th,si:R*th,dBA:rad(al)*0.05*t});
  }
  const Lg=rows.map((r,i)=>{
    const io=r.io==='i'?'i':'o',sbk=j=>io==='i'?B[j].si:B[j].so;
    return {i,io,crit:!!r.crit,D:r.len*uf,set:(i>0?sbk(i-1):0)+(i<n-1?sbk(i):0)};
  });
  const sumBA=B.reduce((a,b)=>a+b.BA,0),E=[];
  if(rauto)E.push(`The inside radius is a guess: no “Required inside radius” was typed, so the air-bend value 0.16 × V${rV} = ${R.toFixed(2)} mm of the selected die is used. Your drawing or your real bend can have a different radius, and every gauge changes with it. Type the real radius in “Required inside radius” (Material section, Bend Finder tab), or calibrate from a measured part (below).`);
  let solved=null;
  if(solveOn){
    let others=0;Lg.forEach((g,i)=>{if(i!==k)others+=g.D-g.set});
    const sk=Wt-others-sumBA;Lg[k].D=sk+Lg[k].set;solved={k,D:Lg[k].D};
    if(rows[k].crit)E.push(`Leg ${k+1} is marked critical but has no dimension – it is the leg calculated from the flat width.`);
  }
  Lg.forEach(g=>{g.s=g.D-g.set;if(g.s<0)E.push(`Leg ${g.i+1}: the ${g.io==='i'?'inside':'outside'} length ${fd2(g.D)} mm is shorter than its bend setbacks – check the Out/In switch, the radius or the length.`)});
  const W=Lg.reduce((a,g)=>a+g.s,0)+sumBA;
  if(!solveOn&&Wt!==null&&Math.abs(W-Wt)>0.005)E.push(`The legs add up to a flat width of ${fdMM(W)}, but the target is ${fdMM(Wt)} (difference ${fd2(W-Wt)} mm). Leave one length empty to have it calculated, or correct a length.`);
  let acc=0;const pos=[];
  for(let j=0;j<n-1;j++){acc+=Lg[j].s;pos.push(acc+B[j].BA/2);acc+=B[j].BA}
  const edges=[0].concat(pos,[W]);
  Lg.forEach((g,i)=>{g.span=edges[i+1]-edges[i];g.sens=(i>0?B[i-1].dBA/2:0)+(i<n-1?B[i].dBA/2:0)});
  return {t,K,mat,R,rsrc,rauto,method,bd0,a0,off:0,Wt,k,solveOn,solved,Lg,B,pos,W,sumBA,E,edges,L:(num('L')||0)*uf,n};
}
function fdSvg(m){
  const W=m.W,VW=1000,ml=40,mr=120,pw=VW-ml-mr,sc=pw/W,X=v=>ml+v*sc,y0=96,y1=300,yb1=190,yb2=214;
  const T=(x,y,txt,fs,fill,an,w,rot)=>`<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-size="${fs}" fill="${fill||'var(--ink)'}" text-anchor="${an||'middle'}"${w?` font-weight="${w}"`:''}${rot!==undefined?` transform="rotate(${rot} ${x.toFixed(1)} ${y.toFixed(1)})"`:''}>${txt}</text>`;
  const Ln=(a,b,c,d,col,sw,da)=>`<line x1="${a.toFixed(1)}" y1="${b.toFixed(1)}" x2="${c.toFixed(1)}" y2="${d.toFixed(1)}" stroke="${col||'var(--ink)'}" stroke-width="${sw||1.5}"${da?` stroke-dasharray="${da}"`:''}/>`;
  const hdim=(xa,xb,y,col)=>Ln(xa,y,xb,y,col)+`<polygon points="${xa},${y} ${xa+9},${y-4} ${xa+9},${y+4}" fill="${col}"/><polygon points="${xb},${y} ${xb-9},${y-4} ${xb-9},${y+4}" fill="${col}"/>`;
  let o='';
  /* shaded critical legs */
  m.Lg.forEach((g,i)=>{if(g.crit)o+=`<rect x="${X(m.edges[i]).toFixed(1)}" y="${y0}" width="${(g.span*sc).toFixed(1)}" height="${y1-y0}" fill="var(--fail)" opacity="0.09"/>`});
  /* outline with a break in the length */
  o+=Ln(ml,y0,ml+pw,y0,'',2.5)+Ln(ml,y1,ml+pw,y1,'',2.5)+Ln(ml,y0,ml,yb1-6,'',2.5)+Ln(ml+pw,y0,ml+pw,yb1-6,'',2.5)+Ln(ml,yb2+6,ml,y1,'',2.5)+Ln(ml+pw,yb2+6,ml+pw,y1,'',2.5);
  [yb1,yb2].forEach(yy=>{const pts=[];for(let i=0;i<=16;i++)pts.push(`${(ml+pw*i/16).toFixed(1)},${yy+(i%2?5:-5)}`);o+=`<polyline points="${pts.join(' ')}" fill="none" stroke="var(--ink)" stroke-width="1.5"/>`});
  /* leg labels */
  m.Lg.forEach((g,i)=>{
    const xm=X((m.edges[i]+m.edges[i+1])/2),px=g.span*sc,col=g.crit?'var(--fail)':'var(--mute)';
    o+=T(xm,y0+30,px>=40?'Leg '+(i+1):'L'+(i+1),13,col,'middle',g.crit?'700':'400');
    if(px>=70)o+=T(xm,y0+48,`${fd2(g.D)} ${g.io==='i'?'inside':'outside'}`,11,col);
  });
  /* bend lines */
  m.pos.forEach((p,j)=>{
    const x=X(p),b=m.B[j],near=(j>0&&(p-m.pos[j-1])*sc<75)?((j%2)?-26:0):0;
    o+=Ln(x,y0-16,x,y1+16,'var(--legcur)',2.5,'12 6');
    o+=T(x,y0-34+near,'B'+(j+1)+' '+b.ang+'° '+b.sign,13,'var(--legcur)','middle','700');
  });
  o+=T(ml,y0-6,'◀ edge 1 (start of leg 1)',12,'var(--mute)','start')+T(ml+pw,y0-6,'edge 2 (end of last leg) ▶',12,'var(--mute)','end');
  /* dimension row */
  const yd=y1+48;
  m.Lg.forEach((g,i)=>{
    const xa=X(m.edges[i]),xb=X(m.edges[i+1]),px=xb-xa,col=g.crit?'var(--fail)':'var(--acc)',xm=(xa+xb)/2,v=g.span;
    o+=Ln(xa,y1+20,xa,yd+8,col,1,'3 3')+Ln(xb,y1+20,xb,yd+8,col,1,'3 3')+hdim(xa,xb,yd,col);
    if(px>=110){o+=T(xm,yd-18,fd2(v),14,col,'middle','700')+T(xm,yd-4,`[${fd3(v)} in]`,11,col)}
    else if(px>=55)o+=T(xm,yd-8,fd2(v),12,col,'middle','700');
    else o+=T(xm+4,yd-8,fd2(v),12,col,'start','700',-90);
  });
  const yt=yd+52;
  o+=Ln(X(0),yd+8,X(0),yt+8,'',1,'3 3')+Ln(X(W),yd+8,X(W),yt+8,'',1,'3 3')+hdim(X(0),X(W),yt,'var(--ink)');
  o+=T(X(W/2),yt-8,`${fd2(W)} [${fd3(W)} in]  total flat width`,14,'var(--ink)','middle','700');
  if(m.L>0){
    const lx=ml+pw+46;
    o+=Ln(lx,y0,lx,yb1-6,'',1.5)+Ln(lx,yb2+6,lx,y1,'',1.5)+Ln(ml+pw+6,y0,lx+8,y0,'',1,'3 3')+Ln(ml+pw+6,y1,lx+8,y1,'',1,'3 3');
    o+=`<polygon points="${lx},${y0} ${lx-4},${y0+9} ${lx+4},${y0+9}" fill="var(--ink)"/><polygon points="${lx},${y1} ${lx-4},${y1-9} ${lx+4},${y1-9}" fill="var(--ink)"/>`;
    o+=T(lx+22,(y0+y1)/2,`${fd2(m.L)} [${fd3(m.L)} in]  bend length`,13,'var(--ink)','middle','700',-90);
  }
  return `<svg viewBox="0 0 ${VW} ${yt+24}" role="img" aria-label="Flat pattern with bend lines and dimensions">${o}</svg>`;
}
function syncK(f){
  const m=$('mat').value,bd=$('fdMethod')&&$('fdMethod').value==='bd',foc=document.activeElement;
  const put=(a,b)=>{const x=$(a),y=$(b);if(x&&y&&(f||foc!==x))x.value=y.value};
  put('kShow','fk_'+m);put('bdShow','fb_'+m);put('baShow','fa_'+m);
  if($('kLbl')){$('kLbl').hidden=bd;$('bdLbl').hidden=!bd;$('baLbl').hidden=!bd}
}
function renderFD(){syncK();
  const out=$('fdOut');if(!out)return;
  let m;try{m=fdModel()}catch(e){m={err:'Could not calculate: '+e.message}}
  if(m.err){fdText='';$('fdInfo').textContent='';fdLast=null;out.innerHTML=`<div class="card"><div class="note" style="margin-top:0">${m.err}</div></div>`;try{renderCal()}catch(x){console.error(x)}return}
  $('fdInfo').textContent=`Thickness ${fd2(m.t)} mm · material ${FD_MATS[m.mat]||m.mat}, ${m.method==='bd'?`bend deduction ${m.bd0} mm on a ${m.a0}° bend (equivalent K = ${m.K.toFixed(3)})`:`K = ${m.K}`} · inside radius ${m.R.toFixed(3)} mm · ${m.n-1} bend${m.n>2?'s':''}.`;
  let h='',sum=`Flat dimensions – t ${fd2(m.t)} mm, ${FD_MATS[m.mat]||m.mat} ${m.method==='bd'?'bend deduction '+m.bd0+' mm at '+m.a0+'° (K '+m.K.toFixed(3)+')':'K '+m.K}, inside radius ${m.R.toFixed(3)} mm\n`;
  h+=`<div class="verdict ${m.E.length?'v-warn':'v-ok'}">Flat blank ${fdMM(m.W)} wide${m.L>0?' × '+fdMM(m.L)+' long':''}<small>${m.E.length?m.E.length+' note'+(m.E.length>1?'s':'')+' below.':'Bend lines are the middle of each bend zone; the gauge is the distance from the sheet edge to the bend line (the V centre).'}</small></div>`;
  sum+=`Flat width ${fdMM(m.W)}${m.L>0?', length '+fdMM(m.L):''}\n`;
  if(m.rauto)sum+=`NOTE: the inside radius is the automatic air-bend guess – type the real radius in “Required inside radius”.\n`;
  if(m.off)sum+=`Gauge offset ${m.off>0?'+':''}${fd2(m.off)} mm is taken off the dial values.\n`;
  m.E.forEach(x=>{h+=`<div class="chk-item l-warn"><b>⚠ Check</b><span class="m">${x}</span></div>`});
  if(m.solved){
    const g=m.Lg[m.solved.k];
    h+=`<div class="chk-item l-ok"><b>✔ Leg ${m.solved.k+1}</b><span class="m">had no dimension – calculated from the flat sheet width: ${fd2(g.D)} mm [${fd3(g.D)} in] ${g.io==='i'?'inside':'outside'}. It is filled into the Bend Finder table (green, italic).</span></div>`;
    sum+=`Leg ${m.solved.k+1} calculated from the flat width: ${fdMM(g.D)} ${g.io==='i'?'inside':'outside'}\n`;
  }
  h+=`<div class="card bcard"><h3>Flat pattern</h3>${fdSvg(m)}<div class="note">Edge 1 is the free end of leg 1 (first row of the table), edge 2 the end of the last leg. Shaded legs are critical.</div></div>`;
  h+=`<div class="card bcard"><h3>Back gauge – edge to bend line</h3><table class="fdtbl"><tr><th>Bend</th><th>Bend allowance</th><th>From edge 1</th><th>From edge 2</th><th>From previous bend</th><th>Bend Finder step</th></tr>`;
  sum+='\nBack gauge (edge to bend line):\n';
  const stp=fdStepMap(m);
  m.B.forEach((b,j)=>{
    const prev=j>0?m.pos[j]-m.pos[j-1]:null;
    h+=`<tr><td><b>B${j+1}</b> ${b.ang}° ${b.sign}</td><td>${fd2(b.BA)}</td><td>${fdCell(m.pos[j]-m.off)}</td><td>${fdCell(m.W-m.pos[j]-m.off)}</td><td>${prev===null?'–':fdCell(prev)}</td><td>${stp[j]?`Step ${stp[j].k+1} · ${stp[j].g.via<0?'edge '+stp[j].g.edge:'formed bend '+(stp[j].g.via+1)} · <b>${fd2(stp[j].g.x)}</b>`:'–'}</td></tr>`;
    sum+=`  B${j+1} (${b.ang}° ${b.sign}): ${fdMM(m.pos[j]-m.off)} from edge 1, ${fdMM(m.W-m.pos[j]-m.off)} from edge 2${prev===null?'':', '+fdMM(prev)+' from the previous bend'}${stp[j]?'; Bend Finder step '+(stp[j].k+1)+': dial '+fdMM(stp[j].g.x)+(stp[j].g.via<0?' from edge '+stp[j].g.edge:' to formed bend '+(stp[j].g.via+1)):''}\n`;
  });
  h+=`</table>${m.off?`<div class="note"><b>Gauge offset ${m.off>0?'+':''}${fd2(m.off)} mm is already taken off these dial values.</b> The bend lands that much further from the edge than the gauge reads.</div>`:''}<div class="note">Measure from the edge on the side the bend is formed from. For a critical leg between two bends, gauge both bends from the same edge so its size depends only on the spacing between the two bend lines.</div></div>`;
  h+=`<div class="card bcard"><h3>Legs</h3><table class="fdtbl"><tr><th>Leg</th><th>Typed dimension</th><th>Straight flat part</th><th>Bend line to bend line</th><th>If ${m.method==='bd'?'the equivalent ':''}K is off by 0.05</th></tr>`;
  sum+='\nLegs:\n';
  m.Lg.forEach((g,i)=>{
    h+=`<tr class="${g.crit?'critrow':''}"><td><b>${i+1}</b>${g.crit?' · critical':''}</td><td>${fdCell(g.D)} ${g.io==='i'?'inside':'outside'}</td><td>${fd2(g.s)}</td><td>${fdCell(g.span)}</td><td>${g.crit?'±'+fd2(g.sens)+' mm':'–'}</td></tr>`;
    sum+=`  Leg ${i+1}${g.crit?' (critical)':''}: ${fd2(g.D)} mm ${g.io==='i'?'inside':'outside'}, straight ${fd2(g.s)}, bend line to bend line ${fd2(g.span)}\n`;
  });
  h+=`</table></div><div class="btns"><button id="fdCopy" class="pri">Copy summary</button><span id="fdCopied" class="note"></span></div>`;
  fdText=sum;if(fdLast!==h){out.innerHTML=h;fdLast=h}
  try{renderCal()}catch(x){console.error(x)}
}
$('fdOut').addEventListener('click',async e=>{
  if(e.target.id==='fdCopy'){const c=$('fdCopied');try{await navigator.clipboard.writeText(fdText);c.textContent='Copied.'}catch(x){c.textContent='Copy blocked here – select the text instead.'}}
});


/* ---------- real back gauge per Bend Finder step ----------
   The finger touches the sheet on the BACK side of the bend (the start of the profile when "start at BACK", the end otherwise).
   If no bend on that side is formed yet it touches the flat edge of the blank: gauge = edge to bend line (the Flat Dimensions number).
   If a bend on that side is already formed (nearest one wins) the leg stands up there and the finger stops against its outside face:
   gauge = flat distance to the tangent point of that bend + its outside setback (R+t)·tan(α/2). */
function fdSafe(){try{const m=fdModel();return m.err?null:m}catch(e){return null}}
function realGauge(idx,mask,fl,m){
  if(!m||!m.pos||idx<0||idx>=m.B.length)return null;
  const n1=m.B.length,formed=k=>(mask>>k)&1;
  let x,edge=0,via=-1;
  if(fl){
    for(let k=idx-1;k>=0;k--)if(formed(k)){via=k;break}
    if(via<0){x=m.pos[idx];edge=1}else x=m.pos[idx]-(m.pos[via]+m.B[via].BA/2)+m.B[via].so;
  }else{
    for(let k=idx+1;k<n1;k++)if(formed(k)){via=k;break}
    if(via<0){x=m.W-m.pos[idx];edge=2}else x=(m.pos[via]-m.B[via].BA/2)-m.pos[idx]+m.B[via].so;
  }
  return {x:x-m.off,edge,via,off:m.off,rauto:m.rauto,R:m.R,rsrc:m.rsrc};
}
function fdStepMap(m){
  const out={};let mask=0;
  if(!m||!lastPlan||!lastPlan.order)return out;
  lastPlan.order.forEach((i,k)=>{const g=realGauge(i,mask,lastPlan.side[k],m);if(g)out[i]={k,g};mask|=1<<i});
  return out;
}
function gaugeChip(g,sup){
  const where=g.via<0?`from edge ${g.edge} (the flat edge of the sheet)`:`to the outside face of the already formed bend ${g.via+1} (its leg stands there, so the finger stops against it)`;
  let msg=`<b>${fdMM(g.x)}</b> ${where}. Dial this value${sup?' (finger used as a support)':''}.`;
  if(g.off)msg+=` The gauge offset of ${g.off>0?'+':''}${fd2(g.off)} mm is already taken off.`;
  if(g.rauto)msg+=` <b>Radius is a guess</b> (${g.R.toFixed(2)} mm, ${g.rsrc}) – type the real radius in “Required inside radius” (Material section, Bend Finder tab).`;
  return `<div class="chk-item ${g.rauto?'l-warn':'l-ok'}"><b>Back gauge</b><span class="m">${msg}</span></div>`;
}
/* Calibration from a measured test piece.
   Width identity:  blank = Σ(measured leg − its bend setbacks) + Σ bend allowance,  bend allowance = α·(R + K·t)  → solve K for the radius in use.
   Real bend-line position from edge 1 = Σ straight parts up to the bend + earlier bend allowances + half its own. */
let calSig='';
function calBuild(m){
  const u=curUnit,n=m.n,sig=[n,u,m.Lg.map(g=>g.io).join('')].join('|');
  if(sig===calSig)return;
  const kM=[...document.querySelectorAll('.calm')].map(e=>e.value),kG=[...document.querySelectorAll('.calg')].map(e=>e.value),kE=[...document.querySelectorAll('.cale')].map(e=>e.value);
  let h=`<table class="fdtbl"><tr><th>Leg</th><th>Measured on the part (${u})</th></tr>`;
  m.Lg.forEach((g,i)=>{h+=`<tr><td>${i+1} · ${g.io==='i'?'inside':'outside'}</td><td><input class="calm" data-i="${i}" type="text" inputmode="text" autocomplete="off" value="${kM[i]||''}"></td></tr>`});
  h+=`</table><table class="fdtbl" style="margin-top:10px"><tr><th>Bend</th><th>Gauge you used (${u}) – optional</th><th>Measured from</th></tr>`;
  m.B.forEach((b,j)=>{h+=`<tr><td>B${j+1}</td><td><input class="calg" data-j="${j}" type="text" inputmode="text" autocomplete="off" value="${kG[j]||''}"></td><td><select class="cale" data-j="${j}"><option value="1"${kE[j]==='2'?'':' selected'}>edge 1</option><option value="2"${kE[j]==='2'?' selected':''}>edge 2</option></select></td></tr>`});
  $('calRows').innerHTML=h+'</table>';calSig=sig;
}
function renderCal(){
  const box=$('calOut');if(!box)return;
  let m;try{m=fdModel()}catch(e){m={err:e.message}}
  if(m.err){box.innerHTML='<div class="note">Complete the profile first (see above).</div>';return}
  calBuild(m);
  const uf=ufac(),rd=x=>{const v=parseQty(x);return v===null?null:v*uf};
  const M=[...document.querySelectorAll('.calm')].map(e=>rd(e.value)),Wm=rd($('cal_W').value);
  if(M.some(x=>x===null||!(x>0))||!(Wm>0)){box.innerHTML='<div class="note">Enter every measured leg and the real blank width to see the result.</div>';return}
  const sumAl=m.B.reduce((a,b)=>a+rad(b.al),0);
  let need=Wm;m.Lg.forEach((g,i)=>{need-=(M[i]-g.set)});
  const Kc=(need/sumAl-m.R)/m.t,mn=FD_MATS[m.mat]||m.mat;
  const BA=m.B.map(b=>rad(b.al)*(m.R+Kc*m.t)),sx=m.Lg.map((g,i)=>M[i]-g.set);
  const bad=sx.findIndex(v=>v<0);
  if(bad>=0){box.innerHTML=`<div class="chk-item l-warn"><b>⚠ Check</b><span class="m">Leg ${bad+1}: the measured length is shorter than its bend setbacks for this radius – check the number, the Out / In switch or the radius.</span></div>`;return}
  const land=[];let acc=0;
  for(let j=0;j<m.B.length;j++){acc+=sx[j];land.push(acc+BA[j]/2);acc+=BA[j]}
  const dl=[];
  const rows=m.B.map((b,j)=>{
    const gv=rd(document.querySelector('.calg[data-j="'+j+'"]').value),e2=document.querySelector('.cale[data-j="'+j+'"]').value==='2';
    let g1='–',dv='–';
    if(gv!==null){const c1=e2?Wm-gv:gv;g1=fd2(c1);const d=e2?(Wm-land[j])-gv:land[j]-gv;dl.push(d);dv=(d>0?'+':'')+fd2(d)}
    return `<tr><td><b>B${j+1}</b></td><td>${fd2(m.pos[j])}</td><td>${fd2(land[j])}</td><td>${g1}</td><td>${dv}</td></tr>`;
  });
  const odd=(Kc<0.25||Kc>0.55);
  let h=`<div class="verdict ${odd?'v-warn':'v-ok'}">Calibrated K = ${Kc.toFixed(3)} for ${mn} at inside radius ${m.R.toFixed(3)} mm<small>The table currently uses K = ${m.K}. ${odd?'That is outside the usual 0.25 – 0.55 range: check the measurements, or the radius used is far from the real one. ':''}For 90° bends the radius and K trade off against each other, so keep using this K only together with the same radius.</small></div>`;
  const BD90=2*(m.R+m.t)-rad(90)*(m.R+Kc*m.t);
  h+=`<div class="note">Equivalent bend deduction on a 90° bend with this K: <b>${BD90.toFixed(2)} mm</b>.</div>`;
  if(m.method==='bd'){if(Kc>0&&Kc<1)h+=`<div class="btns"><button id="calApplyBD" class="pri sm" data-mat="${m.mat}" data-bd="${BD90.toFixed(2)}">Use bend deduction ${BD90.toFixed(2)} mm at 90° for ${mn}</button></div>`}
  else if(Math.abs(Kc-m.K)>0.0005&&Kc>0&&Kc<1)h+=`<div class="btns"><button id="calApplyK" class="pri sm" data-mat="${m.mat}" data-k="${Kc.toFixed(3)}">Use K = ${Kc.toFixed(3)} for ${mn}</button></div>`;
  h+=`<table class="fdtbl" style="margin-top:8px"><tr><th>Bend</th><th>Planned (from edge 1)</th><th>Landed on your part (from edge 1)</th><th>Gauge you used (as from edge 1)</th><th>Offset (mm)</th></tr>${rows.join('')}</table>`;
  if(dl.length){
    const mean=dl.reduce((a,b)=>a+b,0)/dl.length,spread=Math.max(...dl)-Math.min(...dl);
    if(spread<=0.3)h+=`<div class="chk-item l-ok"><b>✔ Constant offset</b><span class="m">Every bend landed ${mean>0?'':'-'}${fd2(Math.abs(mean))} mm ${mean>0?'further from':'closer to'} the edge than its gauge read. A back gauge offset of ${mean>0?'+':''}${fd2(mean)} mm explains it.</span></div>`;
    else h+=`<div class="chk-item l-warn"><b>⚠ Not constant</b><span class="m">The offsets differ by ${fd2(spread)} mm from bend to bend, so one gauge offset cannot explain them. Check which edge each gauge was measured from, whether the blank is square and whether the part sat against the finger.</span></div>`;
  }else h+='<div class="note">Enter the gauges you used to also see how far each bend line landed from its gauge.</div>';
  h+='<div class="note">Planned = from the typed legs and the K now in use. Landed = from your measured legs and the calibrated K. Offset > 0 means the bend landed further from the edge than the gauge read; dial = needed value − offset.</div>';
  box.innerHTML=h;
}
$('calOut').addEventListener('click',e=>{
  const b=e.target.closest&&e.target.closest('button');if(!b)return;
  if(b.id==='calApplyK'){const el=$('fk_'+b.dataset.mat);if(el){el.value=b.dataset.k;saveState();renderFD();later()}}
  else if(b.id==='calApplyBD'){const e1=$('fb_'+b.dataset.mat),e2=$('fa_'+b.dataset.mat);if(e1&&e2){e1.value=b.dataset.bd;e2.value='90';syncK(true);saveState();renderFD();later()}}
});
/* a leg left empty + a flat sheet width: that leg is calculated and written into the table (marked .auto). Returns true if the table value changed. */
function fdAuto(){
  readProfile();
  const wt=num('fd_W'),has=(wt!==null&&wt>0);
  const setDom=(i,v,on)=>{const e=document.querySelector('.plen[data-i="'+i+'"]');if(e){e.value=v;e.classList.toggle('auto',!!on)}};
  const clearAuto=()=>{let ch=false;rows.forEach((r,i)=>{if(r.auto){r.auto=false;r.len=NaN;setDom(i,'',false);ch=true}});return ch};
  if(!has)return clearAuto();
  const cand=[];rows.forEach((r,i)=>{if(r.auto||!(r.len>0))cand.push(i)});
  if(cand.length!==1)return clearAuto();
  const m=fdModel();
  if(m.err||!m.solved)return false;
  const k=m.solved.k,v=round(m.solved.D/ufac(),curUnit),old=rows[k].len;
  rows[k].auto=true;rows[k].len=v;setDom(k,v,true);
  return !(Math.abs(old-v)<1e-9);
}

"""
sub1("function drawStage(p,idx,r){", "function drawStage(p,idx,r,real){")
sub1("${(gauT?gauT.x:gx).toFixed(1)} mm</text>", "${(real?real.x:(gauT?gauT.x:gx)).toFixed(2)} mm</text>")
sub1("""  res.forEach((s,k)=>{
    const p=s.p;
    const {r,alt,idx,fl}=s,b=p.bends[idx];""", """  const fdm=fdSafe();
  res.forEach((s,k)=>{
    const p=s.p;
    const {r,alt,idx,fl}=s,b=p.bends[idx];
    const rg=realGauge(idx,s.mask,fl,fdm);""")
sub1("""start at ${sideName(fl)}</h3>`;
    if(multi)""", """start at ${sideName(fl)}</h3>`;
    if(rg)h+=gaugeChip(rg,!!supp[idx]);
    if(multi)""")
sub1("h+=fingerSeg(idx,sideSeg)+drawStage(p,idx,r)+", "h+=fingerSeg(idx,sideSeg)+drawStage(p,idx,r,rg)+")
sub1(r"""finger as ${supp[idx]?'support':'back gauge'}\n`;""", r"""finger as ${supp[idx]?'support':'back gauge'}\n`;
    if(rg)sum+=`  Back gauge: dial ${fdMM(rg.x)} ${rg.via<0?'from edge '+rg.edge:'to the outside of formed bend '+(rg.via+1)}${rg.rauto?' (radius is a guess)':''}\n`;""")
sub1("lastSummary=sum;", "lastSummary=sum;\n  try{renderFD()}catch(e){console.error(e)}")
sub1('/* ---------- events ---------- */', JS + '/* ---------- events ---------- */')

# ------------------------------------------------------------------ Projects menu (file management) above the two tabs
# Replaces the old New / Save bend / Load bend buttons that sat inside the Bend Finder tab.
PJ_HTML = """<div class="card" id="pjBar">
<div class="pjhead"><b>Projects</b><span id="pjName" class="pjname none">No project open</span><span id="pjDirty" class="pjdirty" hidden>● unsaved changes</span></div>
<div class="pjbtns"><button id="pjNew">New</button><button id="pjSave" class="pri">Save</button><button id="pjLoad">Load</button><button id="pjRename" disabled>Rename</button><button id="pjDelete" disabled>Delete</button></div>
<div class="pjbtns" style="margin-top:6px"><button id="pjPdf" style="flex:1 1 auto">Export PDF – steps and flat sheet</button></div>
<div class="note" id="sbMsg" role="status"></div>
</div>
<div id="pjModal" hidden><div class="pjbox" role="dialog" aria-modal="true" aria-labelledby="pjTitle"><h3 id="pjTitle"></h3><div id="pjBody"></div></div></div>
"""
PJ_CSS = """
.pjhead{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap;margin-bottom:8px}
.pjname{font-weight:600}.pjname.none{color:var(--mute);font-weight:400}
.pjdirty{color:var(--warn);font-size:13px;font-weight:600}
.pjbtns{display:flex;gap:8px;flex-wrap:wrap}
@media (max-width:640px){.pjbtns{flex-wrap:nowrap;gap:5px}.pjbtns button{flex:1 1 0;min-width:0;padding:10px 2px;font-size:clamp(11px,3.5vw,15px);white-space:nowrap}}
#pjBar{margin-bottom:10px}
#pjModal{position:fixed;inset:0;background:rgba(0,0,0,.45);display:flex;justify-content:center;align-items:flex-start;padding:16px;z-index:50;overflow:auto}
#pjModal[hidden]{display:none}
.pjbox{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;max-width:520px;width:100%;margin-top:40px;max-height:calc(100vh - 90px);overflow:auto}
.pjbox h3{margin:0 0 10px;font-size:16px}
.pjerr{color:var(--fail);font-size:13px;margin-top:6px}
.pjrow{display:flex;gap:8px;align-items:center;padding:6px 0;border-top:1px solid var(--line)}
.pjrow .nm{flex:1;min-width:0;word-break:break-word}.pjrow .nm small{display:block;color:var(--mute);font-size:11px}
"""
sub1('<div class="tabbar">', PJ_HTML + '<div class="tabbar">')
sub1('</style>\n</head>', PJ_CSS + '</style>\n</head>')
mm = re.search(r'<div class="btns" style="margin-top:0"><button id="sbNew">.*?<div class="note" id="sbMsg"></div>\n', s, re.S)
assert mm
s = s[:mm.start()] + s[mm.end():]

# storage adapters differ between the two builds
if 'const SB_LOCAL' in s:      # artifact: this device + the signed-in artifact database
    PJ_STORE = r"""
async function pjPut(k,rec){const loc=sbLocalAll();loc[k]=rec;const okL=sbLocalPut(loc);let okD=false;
  if(sbDb){try{await sbDb.collection(sbCol).doc(k).set(rec);okD=true}catch(e){}}
  if(!okD&&!okL)throw new Error('could not save here')}
async function pjDel(k){const loc=sbLocalAll();delete loc[k];sbLocalPut(loc);
  if(sbDb){try{await sbDb.collection(sbCol).doc(k).delete()}catch(e){}}}
function pjSetOpen(k){}
function pjFast(){return null}
async function pjFresh(){return sbAll()}
async function pjRec(k){const r=(await sbAll())[k];if(!r||!r.state)throw new Error('not found');return r}
"""
else:                          # Streamlit component: Neon through the bridge
    PJ_STORE = r"""
/* the list (key, name, time – no page content) is kept in the page, so the Load list opens instantly; the page content of one project is fetched only when it is opened */
let pjMap=null;
const pjMapOf=a=>{const m={};(a||[]).forEach(r=>{m[r.key]={key:r.key,name:r.name,at:r.at,where:'database'}});return m};
function pjFast(){if(!pjMap)pjMap=pjMapOf(ARGS.store.bends);return pjMap}
async function pjFresh(){try{const r=await rpc('list_bends',{},true);pjMap=pjMapOf(r.bends)}catch(e){pjFast()}return pjMap}
async function pjRec(k){const r=await rpc('get_bend',{key:k},true);if(!r.rec||!r.rec.state)throw new Error('not found');return r.rec}
async function pjPut(k,rec){await rpc('save_bend',{key:k,rec},true);pjFast()[k]={key:k,name:rec.name,at:rec.at,where:'database'}}
async function pjDel(k){await rpc('delete_bend',{key:k},true);delete pjFast()[k]}
function pjSetOpen(k){}
"""

PJ_JS = r"""
/* ---------- Projects menu (file management): New / Save / Load / Rename / Delete, above the two tabs ----------
   A project = the whole page (material, profile, tools, sequence, Flat settings) saved under a name. Names are unique,
   case-insensitive (the key is the lower-case name). New / Load ask before throwing away unsaved changes. */
const pj={key:null,name:'',sig:null,at0:0};
let pjFT=null;
const PJ_NOSIG=new Set(['selP','selD','selH','selDH','p_ang','p_H','p_max','V','d_ang','d_H','d_max','ph_H','dh_H']);
function pjSig(){
  const s=sbSnapshot(),f={};
  Object.keys(s.f).forEach(k=>{if(!PJ_NOSIG.has(k))f[k]=s.f[k]});
  return JSON.stringify([s.unit,f,s.rows.map(r=>[isNaN(r.len)?null:r.len,isNaN(r.ang)?null:r.ang,r.io==='i'?1:0,r.crit?1:0])]);
}
const pjDirty=()=>pj.sig!==null&&pjSig()!==pj.sig;
function pjSetBase(now){if(now){pj.sig=pjSig();pj.at0=0}else{pj.sig=null;pj.at0=Date.now()}}
function pjRefresh(){
  const wasHid=document.body.classList.contains('nopj'),nowHid=!pj.key;
  document.body.classList.toggle('nopj',nowHid);
  $('pjSave').disabled=nowHid;$('pjPdf').disabled=nowHid||$('pjPdf').hasAttribute('data-busy');
  if(wasHid&&!nowHid){try{calc()}catch(e){}try{renderFD()}catch(e){}}
  const n=$('pjName');n.textContent=pj.key?pj.name:'No project open';n.className='pjname'+(pj.key?'':' none');
  $('pjDirty').hidden=!pjDirty();$('pjRename').disabled=!pj.key;$('pjDelete').disabled=!pj.key;
}
function pjTick(){
  if(pj.sig===null){
    if(typeof __booted!=='undefined'&&!__booted)return;
    if(!pj.at0)pj.at0=Date.now();
    if(Date.now()-pj.at0>2500){pj.sig=pjSig();pj.at0=0}
  }
  pjRefresh();
}
setInterval(()=>{try{pjTick()}catch(e){}},1200);
function pjFlash(t,bad){const e=$('sbMsg');e.textContent=t;e.className='note'+(bad?' pjerr':'');clearTimeout(pjFT);pjFT=setTimeout(()=>{e.textContent=''},9000)}
function h(tag,props,...kids){const e=document.createElement(tag);Object.assign(e,props||{});kids.forEach(k=>e.append(k));return e}
function pjDialog(title){document.body.style.minHeight='700px';$('pjTitle').textContent=title;const b=$('pjBody');b.innerHTML='';$('pjModal').hidden=false;return b}
function pjClose(){document.body.style.minHeight='';$('pjModal').hidden=true;$('pjBody').innerHTML=''}
$('pjModal').addEventListener('click',e=>{if(e.target.id==='pjModal')pjClose()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('pjModal').hidden)pjClose()});
/* the checkbox that must be ticked before unsaved changes are thrown away */
function pjDiscard(b,btns){
  if(!pjDirty())return;
  const cb=h('input',{type:'checkbox'});
  btns.forEach(x=>{x.disabled=true});
  cb.onchange=()=>btns.forEach(x=>{x.disabled=!cb.checked});
  b.append(h('label',{className:'chk'},cb,'Discard the unsaved changes of the current project'));
}
function pjOpened(key,name){pj.key=key;pj.name=name;pjSetBase(false);pjSetOpen(key);pjRefresh()}
/* an empty page for a new part (machine settings and the tool library stay) */
function pjBlank(keepMat){
  if(!keepMat){$('mat').value='ss';const pr=PRESETS.ss;$('TS').value=pr.TS;$('sb').value=pr.sb}
  ['t','L','reqR','fd_W'].forEach(id=>{const e=$(id);if(e)e.value=''});
  rows=[{len:NaN,ang:null},{len:NaN,ang:NaN}];
  mode='auto';document.querySelectorAll('input[name=mode]').forEach(r=>r.checked=(r.value===mode));
  supp={};suppUser={};selRow=-1;impDirty=false;
  const im=$('imp');if(im)im.value='';
  drawBlob=null;const dg=$('drawGo');if(dg)dg.disabled=true;const dp=$('drawPrev');if(dp){dp.style.display='none';dp.removeAttribute('src')}const dm=$('drawMsg');if(dm)dm.textContent='';
  resetManual();renderProfile();calc();
}
function pjNameField(b,val){
  const inp=h('input',{type:'text',value:val||'',placeholder:'Name, e.g. Job 1234 bracket'}),err=h('div',{className:'pjerr'});
  b.append(h('label',{},'Name',inp),err);return {inp,err};
}
/* New */
function pjNewDialog(){
  const b=pjDialog('New project'),{inp,err}=pjNameField(b,'');
  const go=h('button',{className:'pri',textContent:'Create'}),cn=h('button',{textContent:'Cancel',onclick:pjClose});
  b.append(h('div',{className:'btns'},go,cn));pjDiscard(b,[go]);
  go.onclick=async()=>{
    const name=inp.value.trim();if(!name){err.textContent='Type a name first.';return}
    const k=sbKey(name),all=await pjFresh();
    if(all[k]){err.textContent='A project with this name already exists.';return}
    pjBlank();
    try{await pjPut(k,{name,at:Date.now(),state:sbSnapshot()})}catch(e){err.textContent='Could not save: '+((e&&e.message)||'');return}
    pjClose();pjOpened(k,name);pj.sig=pjSig();pj.at0=0;pjFlash(`Created “${name}”.`);
    const e0=document.querySelector('.plen[data-i="0"]');if(e0)e0.focus();
  };
  inp.addEventListener('keydown',e=>{if(e.key==='Enter'&&!go.disabled)go.click()});setTimeout(()=>inp.focus(),30);
}
/* Save: into the open project; with none open it asks for a name first */
async function pjSave(){
  if(!pj.key){pjSaveAsDialog();return}
  try{await pjPut(pj.key,{name:pj.name,at:Date.now(),state:sbSnapshot()})}catch(e){pjFlash('Could not save: '+((e&&e.message)||''),true);return}
  pj.sig=pjSig();pj.at0=0;pjRefresh();pjFlash(`Saved “${pj.name}”.`);
}
function pjSaveAsDialog(){
  const b=pjDialog('Save project'),p=readParams();
  const {inp,err}=pjNameField(b,`${rows.length-1} bends · ${p.t} ${curUnit} · ${sel.punch} / ${sel.die}`);
  const go=h('button',{className:'pri',textContent:'Save'}),cn=h('button',{textContent:'Cancel',onclick:pjClose});
  b.append(h('div',{className:'btns'},go,cn));
  go.onclick=async()=>{
    const name=inp.value.trim();if(!name){err.textContent='Type a name first.';return}
    const k=sbKey(name),all=await pjFresh();
    if(all[k]){err.textContent='A project with this name already exists. Load it, or pick another name.';return}
    try{await pjPut(k,{name,at:Date.now(),state:sbSnapshot()})}catch(e){err.textContent='Could not save: '+((e&&e.message)||'');return}
    pjClose();pjOpened(k,name);pj.sig=pjSig();pj.at0=0;pjFlash(`Saved “${name}”.`);
  };
  inp.addEventListener('keydown',e=>{if(e.key==='Enter')go.click()});setTimeout(()=>{inp.focus();inp.select()},30);
}
/* Load */
async function pjLoadDialog(){
  const b=pjDialog('Load project');
  const draw=all=>{
    b.innerHTML='';
    const ks=Object.keys(all).sort((x,y)=>(all[y].at||0)-(all[x].at||0));
    if(!ks.length){b.append(h('div',{className:'note'},'There are no projects yet.'),h('div',{className:'btns'},h('button',{textContent:'Close',onclick:pjClose})));return}
    const btns=[];
    ks.forEach(k=>{
      const r=all[k],nm=h('div',{className:'nm'},r.name||k),sm=h('small',{},new Date(r.at||0).toLocaleString()+' · '+(r.where||''));nm.append(sm);
      const lb=h('button',{className:'sm pri',textContent:'Load'});btns.push(lb);
      lb.onclick=async()=>{
        lb.disabled=true;lb.textContent='Loading…';
        try{const rec=await pjRec(k);sbApply(rec.state);pjClose();pjOpened(k,rec.name||r.name||k);pjFlash(`Opened “${rec.name||r.name||k}”.`)}
        catch(e){lb.disabled=false;lb.textContent='Load';pjFlash('That project could not be loaded.',true)}
      };
      b.append(h('div',{className:'pjrow'},nm,lb));
    });
    b.append(h('div',{className:'btns'},h('button',{textContent:'Cancel',onclick:pjClose})));
    pjDiscard(b,btns);
  };
  const sig=m=>JSON.stringify(Object.keys(m).sort().map(k=>[k,m[k].name,m[k].at]));
  const fast=pjFast();
  if(fast){draw(fast)}else{b.append(h('div',{className:'note'},'Loading…'))}
  const fresh=await pjFresh();
  if($('pjModal').hidden||$('pjTitle').textContent!=='Load project')return;
  if(!fast||sig(fast)!==sig(fresh)){const cb=b.querySelector('input[type=checkbox]');if(!(cb&&cb.checked))draw(fresh)}
}
/* Rename: only the name changes (the saved content is untouched, unsaved page changes stay unsaved) */
function pjRenameDialog(){
  if(!pj.key)return;
  const b=pjDialog('Rename project'),{inp,err}=pjNameField(b,pj.name);
  const go=h('button',{className:'pri',textContent:'Rename'}),cn=h('button',{textContent:'Cancel',onclick:pjClose});
  b.append(h('div',{className:'btns'},go,cn));
  go.onclick=async()=>{
    const name=inp.value.trim();if(!name){err.textContent='Type a name first.';return}
    if(name===pj.name){err.textContent='That is already the name.';return}
    const nk=sbKey(name),all=await pjFresh();
    if(all[nk]&&nk!==pj.key){err.textContent='Another project already has this name.';return}
    let old;try{old=await pjRec(pj.key)}catch(e){err.textContent='The open project no longer exists. Save it again.';return}
    try{await pjPut(nk,{name,at:old.at||Date.now(),state:old.state});if(nk!==pj.key)await pjDel(pj.key)}catch(e){err.textContent='Could not rename: '+((e&&e.message)||'');return}
    const was=pj.name;pj.key=nk;pj.name=name;pjSetOpen(nk);pjClose();pjRefresh();pjFlash(`Renamed “${was}” to “${name}”.`);
  };
  inp.addEventListener('keydown',e=>{if(e.key==='Enter')go.click()});setTimeout(()=>{inp.focus();inp.select()},30);
}
/* Delete */
function pjDeleteDialog(){
  if(!pj.key)return;
  const b=pjDialog('Delete project');
  b.append(h('div',{},'Delete ',h('b',{},pj.name),'? This cannot be undone.'));
  const go=h('button',{className:'pri',textContent:'Delete'}),cn=h('button',{textContent:'Cancel',onclick:pjClose}),err=h('div',{className:'pjerr'});
  b.append(err,h('div',{className:'btns'},go,cn));
  go.onclick=async()=>{
    const was=pj.name;
    try{await pjDel(pj.key)}catch(e){err.textContent='Could not delete: '+((e&&e.message)||'');return}
    pj.key=null;pj.name='';pjSetOpen('');pjClose();pjBlank();pjSetBase(false);pjRefresh();pjFlash(`Deleted “${was}”.`);
  };
}
$('pjNew').onclick=pjNewDialog;$('pjSave').onclick=pjSave;$('pjLoad').onclick=pjLoadDialog;$('pjRename').onclick=pjRenameDialog;$('pjDelete').onclick=pjDeleteDialog;
"""

PDF_JS = r"""
/* ---------- Export PDF: profile, tools, every bend step (diagrams + checks + back gauge) and the flat sheet (diagram + tables) ---------- */
const PDF_PAL={bg:'#f6f7f8',card:'#ffffff',ink:'#1b1f23',mute:'#5d6670',line:'#d9dde1',ok:'#17703a',okbg:'#e4f4ea',warn:'#8a5a00',warnbg:'#fff1d6',fail:'#a4161a',failbg:'#fde4e4',na:'#5d6670',nabg:'#eceef0',acc:'#1f5fbf',leg:'#e08a1e',legcur:'#c25a00',tool:'#1f5fbf',die:'#9aa3ab'};
const pdfClean=t=>String(t==null?'':t).replace(/\s+/g,' ').trim()
  .replace(/[✔✓]/g,'OK').replace(/⚠/g,'!').replace(/[✖✗✕]/g,'X').replace(/−/g,'-').replace(/≥/g,'>=').replace(/≤/g,'<=').replace(/≈/g,'~').replace(/→/g,'->').replace(/●/g,'*').replace(/Σ/g,'Sum')
  .replace(/[^\x20-\x7E\xA0-\xFF\u2013\u2014\u2018\u2019\u201C\u201D\u2022\u2026\u20AC]/g,'');
function pdfLoadLib(){
  if(window.jspdf&&window.jspdf.jsPDF)return Promise.resolve();
  return new Promise((res,rej)=>{
    const s=document.createElement('script');s.src='https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js';
    const to=setTimeout(()=>rej(new Error('timeout')),20000);
    s.onload=()=>{clearTimeout(to);window.jspdf&&window.jspdf.jsPDF?res():rej(new Error('library missing'))};
    s.onerror=()=>{clearTimeout(to);rej(new Error('could not load'))};
    document.head.appendChild(s);
  });
}
/* an inline svg -> PNG (light colours, white background) */
function pdfSvg(svg){
  return new Promise(res=>{
    try{
      const vb=(svg.getAttribute('viewBox')||'').split(/[\s,]+/).map(Number);
      if(vb.length!==4||!(vb[2]>0&&vb[3]>0)||vb.some(isNaN))return res(null);
      const W=1300,H=Math.max(40,Math.min(2600,Math.round(W*vb[3]/vb[2])));
      const c=svg.cloneNode(true);c.setAttribute('width',W);c.setAttribute('height',H);c.setAttribute('font-family','Arial, Helvetica, sans-serif');c.removeAttribute('style');c.removeAttribute('class');
      if(!c.getAttribute('xmlns'))c.setAttribute('xmlns','http://www.w3.org/2000/svg');
      const xml=new XMLSerializer().serializeToString(c).replace(/var\(--([a-z]+)\)/g,(m,k)=>PDF_PAL[k]||'#000000');
      const img=new Image();
      img.onload=()=>{try{const cv=document.createElement('canvas');cv.width=W;cv.height=H;const cx=cv.getContext('2d');cx.fillStyle='#ffffff';cx.fillRect(0,0,W,H);cx.drawImage(img,0,0,W,H);res({data:cv.toDataURL('image/jpeg',0.9),ratio:vb[3]/vb[2]})}catch(e){res(null)}};
      img.onerror=()=>res(null);
      img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(xml);
    }catch(e){res(null)}
  });
}
async function pdfBuild(){
  const {jsPDF}=window.jspdf;
  const doc=new jsPDF({unit:'mm',format:'a4'});
  const PW=210,PH=297,M=12,CW=PW-2*M;
  let y=M;
  const rgb=h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];
  const col=(k,fill)=>{const c=rgb(PDF_PAL[k]||'#000000');fill?doc.setFillColor(...c):doc.setTextColor(...c)};
  const ensure=hh=>{if(y+hh>PH-M-6){doc.addPage();y=M}};
  const text=(t,o)=>{
    o=o||{};const fs=o.size||9,lh=fs*0.42+0.8;
    doc.setFont('helvetica',o.bold?'bold':'normal');doc.setFontSize(fs);col(o.color||'ink');
    const x0=M+(o.indent||0),w=(o.width||CW)-(o.indent||0);
    const lines=doc.splitTextToSize(pdfClean(t),w);
    for(const ln of lines){ensure(lh);doc.text(ln,x0,y+fs*0.3);y+=lh}
    y+=o.gap===undefined?0.8:o.gap;
  };
  const head=(t,size,color)=>{ensure(10);y+=1.5;text(t,{size:size||12,bold:true,color:color||'ink',gap:1})};
  const rule=()=>{ensure(3);doc.setDrawColor(...rgb(PDF_PAL.line));doc.line(M,y,PW-M,y);y+=2};
  async function images(svgs,maxH){
    const ims=[];for(const s of svgs){const r=await pdfSvg(s);if(r)ims.push(r)}
    if(!ims.length)return;
    const n=ims.length,gap=4,wEach=(CW-gap*(n-1))/n;
    let hmax=0;const dims=ims.map(im=>{let w=wEach,h=w*im.ratio;if(h>maxH){h=maxH;w=h/im.ratio}hmax=Math.max(hmax,h);return {w,h}});
    ensure(hmax+2);
    ims.forEach((im,i)=>{const x=M+i*(wEach+gap)+(wEach-dims[i].w)/2;doc.addImage(im.data,'JPEG',x,y,dims[i].w,dims[i].h);doc.setDrawColor(...rgb(PDF_PAL.line));doc.rect(x,y,dims[i].w,dims[i].h)});
    y+=hmax+2.5;
  }
  function table(tb){
    const trs=[...tb.querySelectorAll('tr')].map(tr=>[...tr.children].map(c=>({t:pdfClean(c.textContent),th:c.tagName==='TH',crit:tr.classList.contains('critrow')})));
    const cols=Math.max(0,...trs.map(r=>r.length));if(!cols)return;
    const wt=Array(cols).fill(3);trs.forEach(r=>r.forEach((c,i)=>{wt[i]=Math.max(wt[i],Math.min(26,Math.max(...c.t.split(' ').map(w=>w.length),Math.min(c.t.length,18))))}));
    const sum=wt.reduce((a,b)=>a+b,0),cw=wt.map(w=>w/sum*CW);
    const fs=7.6,lh=fs*0.42+0.7;doc.setFontSize(fs);
    trs.forEach(r=>{
      doc.setFont('helvetica',r[0]&&r[0].th?'bold':'normal');doc.setFontSize(fs);
      const cells=r.map((c,i)=>doc.splitTextToSize(c.t,cw[i]-2));
      const rh=Math.max(...cells.map(c=>c.length))*lh+1.6;
      ensure(rh);
      if(r[0]&&r[0].crit){col('failbg',true);doc.rect(M,y,CW,rh,'F')}
      else if(r[0]&&r[0].th){col('nabg',true);doc.rect(M,y,CW,rh,'F')}
      col('ink');let x=M;
      cells.forEach((c,i)=>{c.forEach((ln,k)=>doc.text(ln,x+1,y+1+fs*0.3+k*lh));x+=cw[i]});
      doc.setDrawColor(...rgb(PDF_PAL.line));doc.line(M,y+rh,PW-M,y+rh);
      y+=rh;
    });
    y+=2.5;
  }
  let seenChk=new Set(),onlyAlarms=false;
  const SKIP=new Set(['BUTTON','INPUT','SELECT','TEXTAREA','SCRIPT','STYLE','LABEL']);
  const BLOCK=new Set(['DIV','P','H1','H2','H3','H4','TABLE','SVG','DETAILS','UL','OL','SECTION']);
  async function walk(el){
    if(el.nodeType===3){const t=pdfClean(el.textContent);if(t)text(t,{size:8.5});return}
    if(el.nodeType!==1||el.hidden||SKIP.has(el.tagName)||el.classList.contains('fseg')||el.classList.contains('fsegrow')||el.classList.contains('btns'))return;
    if(el.classList.contains('stp')){const t=[...el.children].map(c=>pdfClean(c.textContent)).filter(Boolean).join('  -  ');if(t)text(t,{size:8.8,indent:2,gap:0.4});return}
    const tag=el.tagName.toUpperCase(),cl=el.classList;
    if(tag==='SVG'){await images([el],95);return}
    if(tag==='TABLE'){table(el);return}
    if(cl.contains('bcard'))seenChk=new Set();
    if(cl.contains('halves')){await images([...el.querySelectorAll('svg')],75);return}
    if(cl.contains('chk-item')){
      const m=cl.contains('l-ok')?'ok':cl.contains('l-warn')?'warn':cl.contains('l-fail')?'fail':'na';
      const b=el.querySelector('b'),mm=el.querySelector('.m');
      const tt=pdfClean(b?b.textContent:'');
      if(onlyAlarms&&m!=='fail'&&!/^Back gauge/.test(tt))return;
      const body=mm?pdfClean(mm.textContent):pdfClean(el.textContent.replace(b?b.textContent:'',''));
      const dk=tt+'|'+body;if(seenChk.has(dk))return;seenChk.add(dk);
      ensure(7);text(tt+' - '+body,{size:8.3,color:m==='na'?'mute':m,indent:2,gap:0.6});return}
    if(cl.contains('verdict')){ensure(14);const m=cl.contains('v-ok')?'ok':cl.contains('v-warn')?'warn':'fail';
      const big=el.childNodes[0]?pdfClean(el.childNodes[0].textContent):'';const sm=el.querySelector('small');
      col(m+'bg',true);const lines=doc.splitTextToSize(big,CW-4);const h2=lines.length*5+(sm&&!(onlyAlarms&&m!=='fail')?doc.splitTextToSize(pdfClean(sm.textContent),CW-4).length*3.6+1:0)+3;ensure(h2+1);doc.rect(M,y,CW,h2,'F');
      y+=1;text(big,{size:11,bold:true,color:m,indent:2,width:CW,gap:0.4});if(sm&&!(onlyAlarms&&m!=='fail'))text(sm.textContent,{size:8,color:m,indent:2,gap:0.4});y+=1.5;return}
    if(tag==='H3'&&onlyAlarms)ensure(105);
    if(tag==='H1'||tag==='H2'||tag==='H3'){head(el.textContent,tag==='H3'?11:12.5,'ink');return}
    if(tag==='DETAILS'){const sm=el.querySelector('summary');if(sm&&!onlyAlarms)text(sm.textContent,{size:8.5,bold:true,color:'mute'});const inner=el.querySelector('.inner')||el;for(const c of [...inner.childNodes])if(c!==sm)await walk(c);return}
    const kids=[...el.childNodes];
    if(onlyAlarms&&cl.contains('nums'))return;
    const hasBlock=kids.some(k=>k.nodeType===1&&(BLOCK.has(k.tagName.toUpperCase())||k.classList.contains('chk-item')||k.classList.contains('halves')));
    if(!hasBlock){const t=pdfClean(el.textContent);if(t)text(t,{size:cl.contains('nums')||cl.contains('note')?7.8:8.5,color:cl.contains('note')||cl.contains('nums')?'mute':'ink'});return}
    for(const k of kids)await walk(k);
  }
  /* ---- page 1: header, part, tools ---- */
  const now=new Date(),when=now.toLocaleString();
  doc.setFont('helvetica','bold');doc.setFontSize(17);col('ink');doc.text('Bend Finder - bend report',M,y+5);y+=8;
  text(`${pj&&pj.key?pj.name:'Unsaved part'}  ·  ${when}`,{size:9,color:'mute',gap:1});
  rule();
  head('Part and material',11);
  const val=id=>{const e=$(id);return e?e.value:''},selTxt=id=>{const e=$(id);return e&&e.selectedOptions&&e.selectedOptions[0]?e.selectedOptions[0].textContent:''};
  const unit=curUnit;
  text(`Material: ${selTxt('mat')}   ·   thickness ${val('t')} ${unit}   ·   tensile strength ${val('TS')} N/mm2   ·   springback allowance ${val('sb')} deg   ·   bend length ${val('L')} ${unit}   ·   inside radius ${val('reqR')} ${unit}`,{size:9});
  const fi=$('fdInfo');if(fi&&fi.textContent.trim())text('Flat length: '+fi.textContent,{size:9});
  text(`Tools: punch ${sel.punch}  ·  die ${sel.die}  ·  punch holder ${sel.holder}  ·  die holder ${sel.dholder}`,{size:9});
  /* profile table */
  const prow=[['#','Length ('+unit+')','Angle','Dimension','Critical']];
  rows.forEach((r,i)=>prow.push([String(i+1),isNaN(r.len)?'':String(r.len),i===0?'-':(isNaN(r.ang)?'':String(r.ang)),r.io==='i'?'Inside':'Outside',r.crit?'Yes':'']));
  {const tb=document.createElement('table');prow.forEach((r,k)=>{const tr=document.createElement('tr');r.forEach(c=>{const td=document.createElement(k?'td':'th');td.textContent=c;tr.appendChild(td)});tb.appendChild(tr)});head('Profile',11);table(tb)}
  await images([$('preview')],62);
  /* ---- the verdict and every step ---- */
  head('Bend sequence and checks',12.5);
  text('Only the back gauge for each step and any red alarm are listed. Everything else passed or is a caution - see the screen for details.',{size:7.8,color:'mute'});
  onlyAlarms=true;
  const top=$('outTop');if(top)await walk(top);
  const seq=$('seq');if(seq&&seq.textContent.trim()){void 0}
  const out=$('out');if(out)for(const k of [...out.children])await walk(k);
  onlyAlarms=false;
  /* ---- the flat sheet ---- */
  if(y>M+0.5){doc.addPage();y=M}
  head('Flat sheet',14);
  const fd=$('fdOut');if(fd&&fd.textContent.trim())for(const k of [...fd.children])await walk(k);else text('The flat dimensions are not available yet - fill in thickness, radius and the profile.',{size:9,color:'mute'});
  /* ---- footer on every page ---- */
  const n=doc.getNumberOfPages();
  for(let i=1;i<=n;i++){doc.setPage(i);doc.setFont('helvetica','normal');doc.setFontSize(7.5);col('mute');doc.text(`Bend Finder  ·  ${pdfClean(pj&&pj.key?pj.name:'Unsaved part')}  ·  page ${i} of ${n}`,M,PH-6);doc.text('Screening tool - confirm on the controller',PW-M,PH-6,{align:'right'})}
  return doc.output('blob');
}
async function pdfDeliver(blob,name){
  try{
    if(window.claude&&window.claude.use){
      const d=await window.claude.use('downloads');
      if(d){try{await d.save({filename:name,data:blob});return 'saved'}catch(e){if(e&&e.code==='declined')return 'declined';if(!(e&&/unavailable|not_granted|capability/.test(e.code||'')))throw e}}
    }
  }catch(e){throw e}
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.style.display='none';document.body.appendChild(a);a.click();
  setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},4000);
  return 'saved';
}
let pdfBusy=false;
async function pdfExport(){
  if(pdfBusy)return;pdfBusy=true;const b=$('pjPdf'),lab=b.textContent;b.setAttribute('data-busy','1');b.disabled=true;b.textContent='Making PDF…';
  try{
    await pdfLoadLib();
    try{calc()}catch(e){}try{renderFD()}catch(e){}
    const blob=await pdfBuild();
    const nm=((pj&&pj.key?pj.name:'bend-report').replace(/[^\w\-]+/g,'_').replace(/^_+|_+$/g,'')||'bend-report')+'-'+new Date().toISOString().slice(0,10)+'.pdf';
    const r=await pdfDeliver(blob,nm);
    pjFlash(r==='declined'?'PDF not saved.':`PDF ready: ${nm}`);
  }catch(e){pjFlash('Could not make the PDF: '+((e&&e.message)||'error')+(/load|timeout/.test((e&&e.message)||'')?' (the PDF library needs an internet connection).':''),true)}
  finally{pdfBusy=false;b.removeAttribute('data-busy');b.disabled=!pj.key;b.textContent=lab}
}
$('pjPdf').onclick=pdfExport;
"""

PJ_JS += PDF_JS
a = s.index("$('sbSave').onclick=()=>{")
endk = """  const e=document.querySelector('.plen[data-i="0"]');if(e)e.focus();\n};\n"""
b = s.index(endk, a) + len(endk)
s = s[:a] + PJ_STORE + PJ_JS + s[b:]
# the profile diagram only needs legs and angles: draw it even while thickness / bend length are still missing
sub1("  if(errs.length){setSug(false);$('seq').innerHTML='';out.innerHTML=`<div class=\"err\">",
     "  if(errs.length){try{drawProfile(Object.assign({},p,{t:p.t>0?p.t:2}))}catch(e){$('preview').innerHTML=''}setSug(false);$('seq').innerHTML='';out.innerHTML=`<div class=\"err\">")
sub1("  const missing=[];\n", "  if(p.reqR===null)errs.push('Enter the inside radius in the Material section. It is required.');\n  const missing=[];\n")
# the page opens blank: no sample part, no project (machine settings, material preset and tools are kept)
sub1("renderProfile();\ncalc();\n$('autoKeep').addEventListener('change'", "pjBlank(true);\n$('autoKeep').addEventListener('change'")
for old in ("getElementById('sbSave')", "$('sbSave')", "$('sbNew')", "$('sbLoad')", "$('sbList')", "$('sbSaveBox')", "$('sbName')"):
    assert old not in s, old

open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s), 'closed extra divs:', unclosed)
