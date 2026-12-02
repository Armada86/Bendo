"""EXAMPLE ONLY – the exact patch used for the Bend Finder artifact (usage: python example_patch.py ORIGINAL.html OUT.html).
The string matches are specific to that artifact; copy the structure (assert-exactly-once replacements A-F), not the strings."""
import re, sys
SRC = sys.argv[1]; DST = sys.argv[2]
s = open(SRC, encoding='utf-8').read()

def sub1(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, f"expected {count} got {n} for: {old[:70]!r}"
    s = s.replace(old, new)

# ---- A. theme: follow the Streamlit theme (data-theme) as well as the OS setting
m = re.search(r'@media \(prefers-color-scheme:dark\)\{:root\{(.*?)\}\}', s)
assert m
dark = m.group(1)
s = s.replace(m.group(0),
    '@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){%s}}\n:root[data-theme="dark"]{%s}' % (dark, dark))
sub1('<title>Bend Finder</title>', '<title>Bend Finder</title>')
sub1('body{margin:0 auto;', 'html{overflow:hidden}body{margin:0 auto;')

# ---- B. Streamlit bridge (runs before the app script)
BRIDGE = r'''<script>
/* ===== Streamlit bridge: the page talks to Python (and the Neon database) through the component protocol ===== */
let ARGS={store:{}};let __booted=false;const __pend=new Map();let __rid=0;const __kvT={};
function __post(m){window.parent.postMessage(Object.assign({isStreamlitMessage:true},m),'*')}
let __lastH=0;
function __setH(){
  /* measure the BODY, never documentElement.scrollHeight (it is at least the iframe's own height -> grows forever) */
  const h=Math.ceil(document.body.getBoundingClientRect().height)+2;
  if(Math.abs(h-__lastH)<2)return;
  __lastH=h;__post({type:'streamlit:setFrameHeight',height:h});
}
function __send(v){__post({type:'streamlit:setComponentValue',value:v,dataType:'json'})}
/* rpc(type,payload,want): sends a request to Python; with want=true waits for the answer */
function rpc(type,payload,want){
  const id=Date.now().toString(36)+'-'+(++__rid);
  return new Promise((res,rej)=>{
    if(want){__pend.set(id,{res,rej});setTimeout(()=>{if(__pend.has(id)){__pend.delete(id);rej(new Error('timeout'))}},90000)}
    __send({id,type,payload:payload||{},want:!!want});
    if(!want)res(null);
  });
}
/* small saves (settings, tools): last write wins, debounced */
function kvSave(key,value){clearTimeout(__kvT[key]);__kvT[key]=setTimeout(()=>{rpc('kv',{key,value},false)},900)}
function scrollTop0(){try{const d=window.parent.document;const sc=d.querySelector('[data-testid="stMain"]')||d.querySelector('section.main');if(sc)sc.scrollTo({top:0,behavior:'smooth'})}catch(e){}}
window.addEventListener('message',ev=>{
  const d=ev.data;if(!d||d.type!=='streamlit:render')return;
  ARGS=d.args||ARGS;if(!ARGS.store)ARGS.store={};
  try{const b=d.theme&&d.theme.base;if(b)document.documentElement.setAttribute('data-theme',b==='dark'?'dark':'light')}catch(e){}
  if(!__booted){__booted=true;window.__boot()}
  const r=ARGS.resp;
  if(r&&__pend.has(r.id)){const p=__pend.get(r.id);__pend.delete(r.id);r.error?p.rej(new Error(r.error)):p.res(r)}
  __setH();
});
window.addEventListener('load',()=>{
  __post({type:'streamlit:componentReady',apiVersion:1});
  try{new ResizeObserver(__setH).observe(document.body)}catch(e){}
  __setH();
});
function blobToB64(b){return new Promise((res,rej)=>{const r=new FileReader();r.onload=()=>res(String(r.result).split(',')[1]);r.onerror=rej;r.readAsDataURL(b)})}
</script>
<script>
'''
idx = s.rindex('<script>')
s = s[:idx] + BRIDGE + s[idx + len('<script>\n'):] if s[idx:idx+9] == '<script>\n' else s[:idx] + BRIDGE + s[idx + len('<script>'):]

# ---- C. persistence: localStorage -> Neon (via Python)
sub1("localStorage.setItem('bendcheck_v4',JSON.stringify(o));", "kvSave('state',o);")
sub1("const o=JSON.parse(localStorage.getItem('bendcheck_v4')||'null');", "const o=ARGS.store.state||null;")
sub1("const o=JSON.parse(localStorage.getItem('bendcheck_tools_v1')||'null');", "const o=ARGS.store.tools||null;")
sub1("function saveTools(){try{localStorage.setItem('bendcheck_tools_v1',JSON.stringify({user:userTools,sel}))}catch(e){}}",
     "function saveTools(){try{kvSave('tools',{user:userTools,sel})}catch(e){}}")
sub1("const akSave=v=>{try{localStorage.setItem(AKEY,v?'1':'0')}catch(e){}};", "const akSave=v=>{try{kvSave('autoKeep',v?'1':'0')}catch(e){}};")

# ---- D. saved bends: Neon instead of the artifact database / localStorage
a = s.index("let sbDb=null,sbCol=null;")
b = s.index("function sbSnapshot(){")
s = s[:a] + s[b:]
sub1("const SB_LOCAL='bendcheck_saved_v1',SB_SKIP=", "const SB_SKIP=")
a = s.index("function sbLocalAll()")
b = s.index("$('sbSave').onclick=")
s = s[:a] + r'''const sbSay=(t,c)=>{const e=$('sbMsg');e.textContent=t;e.className='note'+(c?' '+c:'')};
async function sbAll(){
  try{await rpc('list_bends',{},true)}catch(e){sbSay('Could not reach the database – '+((e&&e.message)||'error'),'warn');return {}}
  const all={};(ARGS.store.bends||[]).forEach(r=>{all[r.key]=Object.assign({},r,{where:'database'})});
  return all;
}
''' + s[b:]
sub1("""  const k=sbKey(name),rec={name,at:Date.now(),state:sbSnapshot()};
  const loc=sbLocalAll(),existed=!!loc[k];loc[k]=rec;const okL=sbLocalPut(loc);
  let okD=false;
  if(sbDb){try{await sbDb.collection(sbCol).doc(k).set(rec);okD=true}catch(e){}}
  $('sbSaveBox').hidden=true;
  sbSay(okD?`Saved "${name}" to your account – it shows in Load bend on any device you are signed in on.`:okL?`Saved "${name}" in this browser.${sbDb?' (Could not save to your account just now.)':''}`:'Could not save here.',okD||okL?'':'warn');""",
"""  const k=sbKey(name),rec={name,at:Date.now(),state:sbSnapshot()};
  let okD=false,why='';
  try{await rpc('save_bend',{key:k,rec},true);okD=true}catch(e){why=(e&&e.message)||''}
  $('sbSaveBox').hidden=true;
  sbSay(okD?`Saved "${name}" to the database – it shows in Load bend on any device.`:('Could not save to the database. '+why),okD?'':'warn');""")
sub1("""      const loc=sbLocalAll();delete loc[k];sbLocalPut(loc);
      if(sbDb){try{await sbDb.collection(sbCol).doc(k).delete()}catch(e){}}
      row.remove();""", """      try{await rpc('delete_bend',{key:k},true)}catch(e){sbSay('Could not delete: '+((e&&e.message)||''),'warn');return}
      row.remove();""")
sub1("window.scrollTo({top:0,behavior:'smooth'})", "scrollTop0()")

# ---- E. photo reading: Claude vision through Python instead of the artifact `sample` capability
a = s.index("    const sample=await claude.use('sample');")
b = s.index("    const nr=applyDrawing(v);")
s = s[:a] + """    if(!ARGS.aiEnabled)throw new Error('Reading drawings needs an ANTHROPIC_API_KEY on the server.');
    const rr=await rpc('read_drawing',{prompt:DRAW_PROMPT,image:await blobToB64(drawBlob)},true);
    const v=rr.result;
""" + s[b:]
sub1("try{if(window.claude&&window.claude.use)window.claude.use('sample').then(sm=>{if(sm)$('photoBox').style.display='block'}).catch(()=>{})}catch(e){}", "")

# ---- F. deferred start-up: wait for the first render event so the stored settings are available
a = s.index("loadTools();\nfillSelects();\nloadState();")
b = s.index("</script>", a)
tail = s[a:b]
s = s[:a] + "window.__boot=function(){\n" + tail + "\n};\n" + s[b:]

open(DST, 'w', encoding='utf-8').write(s)
print('ok', len(s))
