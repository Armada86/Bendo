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
"""
sub1('</style>', CSS + '</style>')

# ------------------------------------------------------------------ HTML: tab bar, wrappers, new tab
FD_HTML = """
<div id="tabFD" hidden>
<div class="card c2">
<h2>Flat dimensions</h2>
<div class="note" id="fdInfo" style="margin-top:0"></div>
<div class="grid" style="margin-top:8px">
<label>Inside bend radius (<span class="uu">mm</span>)<input id="fd_R" type="text" inputmode="text" autocomplete="off" placeholder="blank = automatic"></label>
</div>
<div class="note">Everything else comes from the Bend Finder tab (including the flat sheet width, in the Profile section): thickness, material, the legs, angles and directions, and the Out / In and Crit marks on each row. Radius: if left blank, the "Required inside radius" of the Bend Finder tab is used, and if that is blank too, the air-bend radius of the selected die (0.16 × V).</div>
<details style="margin:10px 0 0"><summary>K-factor by material</summary>
<div class="inner"><div class="grid g3">
<label>Stainless<input id="fk_ss" type="number" step="0.01" value="0.40"></label>
<label>Mild steel<input id="fk_ms" type="number" step="0.01" value="0.40"></label>
<label>Aluminium<input id="fk_al" type="number" step="0.01" value="0.40"></label>
<label>Brass<input id="fk_br" type="number" step="0.01" value="0.40"></label>
<label>Bronze<input id="fk_bz" type="number" step="0.01" value="0.40"></label>
<label>Custom<input id="fk_cu" type="number" step="0.01" value="0.40"></label>
</div>
<div class="note">The K used is the one for the material chosen in the Bend Finder tab. 0.40 is only a starting value – calibrate it against a real part (the distance between two bend lines on the CAD flat pattern) and type your value here.</div></div></details>
</div>
<div id="fdOut"></div>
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
sub1("const FRACIDS=['t','L','reqR'];", "const FRACIDS=['t','L','reqR','fd_R','fd_W'];")
sub1("'dh_H','mat','TS','sb'];", "'dh_H','mat','TS','sb','fk_ss','fk_ms','fk_al','fk_br','fk_bz','fk_cu'];")
sub1("['t','L','reqR'].forEach(id=>{const v=num(id);if(v!==null)$(id).value=round(v*f,to)});",
     "['t','L','reqR','fd_R','fd_W'].forEach(id=>{const v=num(id);if(v!==null)$(id).value=round(v*f,to)});")
sub1("['t','L','reqR'].forEach(id=>{const e=$(id);if(e)e.value=''});",
     "['t','L','reqR','fd_R','fd_W'].forEach(id=>{const e=$(id);if(e)e.value=''});")
sub1("document.addEventListener('input',e=>{\n  if(e.target.id==='mat'",
     "document.addEventListener('input',e=>{\n  if(e.target.closest&&e.target.closest('#tabFD')){try{renderFD();saveState()}catch(x){console.error(x)}return}\n  if(e.target.classList&&e.target.classList.contains('plen')){const r=rows[+e.target.dataset.i];if(r)r.auto=false;e.target.classList.remove('auto')}\n  if(e.target.id==='mat'")
sub1("document.addEventListener('change',e=>{\n  const t=e.target;\n",
     "document.addEventListener('change',e=>{\n  const t=e.target;\n"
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
  const mat=$('mat').value,K=parseFloat($('fk_'+mat).value);
  if(!(K>0&&K<1))return {err:'Enter a K-factor between 0 and 1 for '+(FD_MATS[mat]||mat)+'.'};
  let R,rsrc;const rt=num('fd_R');
  if(rt!==null&&rt>=0){R=rt*uf;rsrc='typed in this tab'}
  else{const rq=num('reqR');
    if(rq!==null&&rq>=0){R=rq*uf;rsrc='the "Required inside radius" of the Bend Finder tab'}
    else{const V=num('V');R=V>0?0.16*V:0;rsrc='the air-bend radius 0.16 × V'+(V>0?V:'?')+' of the selected die'}}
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
  return {t,K,mat,R,rsrc,Wt,k,solveOn,solved,Lg,B,pos,W,sumBA,E,edges,L:(num('L')||0)*uf,n};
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
function renderFD(){
  const out=$('fdOut');if(!out)return;
  let m;try{m=fdModel()}catch(e){m={err:'Could not calculate: '+e.message}}
  if(m.err){fdText='';$('fdInfo').textContent='';fdLast=null;out.innerHTML=`<div class="card"><div class="note" style="margin-top:0">${m.err}</div></div>`;return}
  $('fdInfo').textContent=`Thickness ${fd2(m.t)} mm · material ${FD_MATS[m.mat]||m.mat}, K = ${m.K} · inside radius ${m.R.toFixed(3)} mm (from ${m.rsrc}) · ${m.n-1} bend${m.n>2?'s':''}.`;
  let h='',sum=`Flat dimensions – t ${fd2(m.t)} mm, ${FD_MATS[m.mat]||m.mat} K ${m.K}, inside radius ${m.R.toFixed(3)} mm\n`;
  h+=`<div class="verdict ${m.E.length?'v-warn':'v-ok'}">Flat blank ${fdMM(m.W)} wide${m.L>0?' × '+fdMM(m.L)+' long':''}<small>${m.E.length?m.E.length+' note'+(m.E.length>1?'s':'')+' below.':'Bend lines are the middle of each bend zone; the gauge is the distance from the sheet edge to the bend line (the V centre).'}</small></div>`;
  sum+=`Flat width ${fdMM(m.W)}${m.L>0?', length '+fdMM(m.L):''}\n`;
  m.E.forEach(x=>{h+=`<div class="chk-item l-warn"><b>⚠ Check</b><span class="m">${x}</span></div>`});
  if(m.solved){
    const g=m.Lg[m.solved.k];
    h+=`<div class="chk-item l-ok"><b>✔ Leg ${m.solved.k+1}</b><span class="m">had no dimension – calculated from the flat sheet width: ${fd2(g.D)} mm [${fd3(g.D)} in] ${g.io==='i'?'inside':'outside'}. It is filled into the Bend Finder table (green, italic).</span></div>`;
    sum+=`Leg ${m.solved.k+1} calculated from the flat width: ${fdMM(g.D)} ${g.io==='i'?'inside':'outside'}\n`;
  }
  h+=`<div class="card bcard"><h3>Flat pattern</h3>${fdSvg(m)}<div class="note">Edge 1 is the free end of leg 1 (first row of the table), edge 2 the end of the last leg. Shaded legs are critical.</div></div>`;
  h+=`<div class="card bcard"><h3>Back gauge – edge to bend line</h3><table class="fdtbl"><tr><th>Bend</th><th>Bend allowance</th><th>From edge 1</th><th>From edge 2</th><th>From previous bend</th></tr>`;
  sum+='\nBack gauge (edge to bend line):\n';
  m.B.forEach((b,j)=>{
    const prev=j>0?m.pos[j]-m.pos[j-1]:null;
    h+=`<tr><td><b>B${j+1}</b> ${b.ang}° ${b.sign}</td><td>${fd2(b.BA)}</td><td>${fdCell(m.pos[j])}</td><td>${fdCell(m.W-m.pos[j])}</td><td>${prev===null?'–':fdCell(prev)}</td></tr>`;
    sum+=`  B${j+1} (${b.ang}° ${b.sign}): ${fdMM(m.pos[j])} from edge 1, ${fdMM(m.W-m.pos[j])} from edge 2${prev===null?'':', '+fdMM(prev)+' from the previous bend'}\n`;
  });
  h+=`</table><div class="note">Measure from the edge on the side the bend is formed from. For a critical leg between two bends, gauge both bends from the same edge so its size depends only on the spacing between the two bend lines.</div></div>`;
  h+=`<div class="card bcard"><h3>Legs</h3><table class="fdtbl"><tr><th>Leg</th><th>Typed dimension</th><th>Straight flat part</th><th>Bend line to bend line</th><th>If K is off by 0.05</th></tr>`;
  sum+='\nLegs:\n';
  m.Lg.forEach((g,i)=>{
    h+=`<tr class="${g.crit?'critrow':''}"><td><b>${i+1}</b>${g.crit?' · critical':''}</td><td>${fdCell(g.D)} ${g.io==='i'?'inside':'outside'}</td><td>${fd2(g.s)}</td><td>${fdCell(g.span)}</td><td>${g.crit?'±'+fd2(g.sens)+' mm':'–'}</td></tr>`;
    sum+=`  Leg ${i+1}${g.crit?' (critical)':''}: ${fd2(g.D)} mm ${g.io==='i'?'inside':'outside'}, straight ${fd2(g.s)}, bend line to bend line ${fd2(g.span)}\n`;
  });
  h+=`</table></div><div class="btns"><button id="fdCopy" class="pri">Copy summary</button><span id="fdCopied" class="note"></span></div>`;
  fdText=sum;if(fdLast!==h){out.innerHTML=h;fdLast=h}
}
$('fdOut').addEventListener('click',async e=>{
  if(e.target.id==='fdCopy'){const c=$('fdCopied');try{await navigator.clipboard.writeText(fdText);c.textContent='Copied.'}catch(x){c.textContent='Copy blocked here – select the text instead.'}}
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
sub1('/* ---------- events ---------- */', JS + '/* ---------- events ---------- */')

open(dst, 'w', encoding='utf-8').write(s)
print('ok', len(s), 'closed extra divs:', unclosed)
