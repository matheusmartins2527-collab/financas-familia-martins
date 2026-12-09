import sys, json
src,dst=sys.argv[1],sys.argv[2]
s=open(src).read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:80],s.count(old));s=s.replace(old,new)

# ---- document shell ----
i=s.index('</style>')+len('</style>')
head,body=s[:i],s[i:]
head=head.replace('<meta name="claude:viewport-fit-sides" content="cover">\n','')
head=head.replace('[hidden]{display:none!important}','''[hidden]{display:none!important}
:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}
body{margin:0}
img{max-width:100%}
.authwrap{position:fixed;inset:0;z-index:40;display:grid;place-items:center;overflow:auto;
  padding:max(16px,env(safe-area-inset-top,0px)) max(16px,env(safe-area-inset-right,0px)) max(16px,env(safe-area-inset-bottom,0px)) max(16px,env(safe-area-inset-left,0px));
  background:radial-gradient(42vmax 42vmax at 4% 2%,var(--blob1),transparent 70%),radial-gradient(36vmax 36vmax at 100% 22%,var(--blob2),transparent 70%),radial-gradient(40vmax 40vmax at 40% 108%,var(--blob3),transparent 70%),var(--bg)}
.authcard{width:100%;max-width:400px;border-radius:26px;padding:26px 22px;display:flex;flex-direction:column;gap:14px}
.authcard h1{font-size:24px}
.authcard .field input{background:var(--surface-2);border:1px solid transparent;border-radius:12px;padding:11px 12px;font-size:16px}
.authcard .btn.primary{padding:12px 16px;font-size:15px}
.authcard .notice.ok{color:var(--pos)}
.gbtn{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;padding:12px 16px;border-radius:999px;border:1px solid var(--line);background:var(--surface-solid);color:var(--ink);font-weight:600;font-size:15px;box-shadow:0 2px 8px rgba(0,0,0,.06)}
.gbtn:hover{filter:brightness(.97)}
.gbtn:disabled{opacity:.6}
.keep{display:flex;align-items:center;gap:8px;font-size:14px;color:var(--ink-2);cursor:pointer;user-select:none}
.keep input{width:18px;height:18px;accent-color:var(--accent);margin:0}
.or{display:flex;align-items:center;gap:10px;color:var(--ink-3);font-size:12px}
.or::before,.or::after{content:"";flex:1;height:1px;background:var(--line)}
.linkbtn{border:0;background:none;color:var(--accent);font-weight:600;padding:4px 0;font-size:13px}
.logout{border:1px solid var(--glass-edge);background:var(--glass-2);border-radius:999px;padding:6px 12px;font-weight:600;font-size:13px;color:var(--ink-2)}''',1)
shell_head='''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#eef1f8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b0e17" media="(prefers-color-scheme: dark)">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Finanças">
<meta name="mobile-web-app-capable" content="yes">
<meta name="robots" content="noindex">
<link rel="icon" href="icon-mm.svg" type="image/svg+xml">
<link rel="icon" href="icon-mm-180.png" type="image/png" sizes="180x180">
<link rel="apple-touch-icon" sizes="180x180" href="icon-mm-180.png">
<link rel="manifest" href="manifest.webmanifest">
'''
s=shell_head+head+'\n</head>\n<body>\n'+body+'\n</body>\n</html>\n'

# ---- login screen + logout ----
rep('<nav class="tabs rail"','''<div id="authScreen" class="authwrap" hidden>
  <form class="authcard glass" id="authForm" novalidate>
    <div style="display:flex;align-items:center;gap:12px"><svg viewBox="0 0 64 64" width="52" height="52" aria-hidden="true"><defs><linearGradient id="mmgLogin" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3d9bff"/><stop offset="1" stop-color="#4b2fd6"/></linearGradient></defs><rect width="64" height="64" rx="15" fill="url(#mmgLogin)"/><path d="M11 45 V22 L19 33 L27 22 V40 L35 28 L43 37 L51 18" fill="none" stroke="#fff" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="51" cy="18" r="4.2" fill="#7cf0c8"/></svg><h1>Finanças Família Martins</h1></div>
    <p class="muted" id="authSub" style="font-size:13px;margin:0">Entre com sua conta Google ou com e-mail e senha.</p>
    <div id="authGoogleWrap" style="display:flex;flex-direction:column;gap:12px">
      <button type="button" class="gbtn" id="authGoogle"><svg viewBox="0 0 48 48" width="20" height="20" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.3 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg><span>Entrar com Google</span></button>
      <label class="keep" for="authKeep"><input type="checkbox" id="authKeep" checked><span>Manter conectado</span></label>
      <div class="or"><span>ou com e-mail</span></div>
    </div>
    <div id="authFields" style="display:flex;flex-direction:column;gap:12px">
      <div class="field" id="authNameRow" hidden><label for="authName">Seu nome</label><input id="authName" type="text" autocomplete="given-name"></div>
      <div class="field"><label for="authEmail">E-mail</label><input id="authEmail" type="email" autocomplete="email" inputmode="email" required></div>
      <div class="field"><label for="authPass">Senha</label><input id="authPass" type="password" autocomplete="current-password" minlength="8" required></div>
    </div>
    <div class="notice err" id="authErr" hidden></div>
    <button class="btn primary" id="authGo" type="submit">Entrar</button>
    <div class="rowflex" id="authLinks"><button type="button" class="linkbtn" id="authToggle">Criar conta</button><button type="button" class="linkbtn" id="authReset">Esqueci a senha</button></div>
    <div id="verifyBox" hidden style="display:flex;flex-direction:column;gap:10px">
      <button type="button" class="btn primary" id="vDone">Já confirmei</button>
      <div class="rowflex"><button type="button" class="linkbtn" id="vResend">Reenviar e-mail</button><button type="button" class="linkbtn" id="vOut">Sair</button></div>
    </div>
    <div class="lang month" role="group" aria-label="Idioma" style="align-self:center"><button type="button" data-lang="pt" aria-pressed="true">PT</button><button type="button" data-lang="de" aria-pressed="false">DE</button></div>
  </form>
</div>
<nav class="tabs rail"''')
rep('''<button data-lang="de" aria-pressed="false">DE</button></div>''','''<button data-lang="de" aria-pressed="false">DE</button></div>
    <button class="logout" id="btnLogout" title="Sair da conta">Sair</button>''')

# ---- scripts: Firebase SDK ----
rep('<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js"></script>','''<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js"></script>
<script src="https://www.gstatic.com/firebasejs/10.14.1/firebase-app-compat.js"></script>
<script src="https://www.gstatic.com/firebasejs/10.14.1/firebase-auth-compat.js"></script>
<script src="https://www.gstatic.com/firebasejs/10.14.1/firebase-firestore-compat.js"></script>''')

# ---- storage: Firestore merge writes ----
rep('''function queueWrite(mk,txmap){const run=async()=>{const ref=S.col.doc(mk);
    if(S.monthIds&&S.monthIds.has(mk)){try{await ref.update({tx:txmap});return}catch(e){if(e.code!=="invalid_argument")throw e}}
    const snap=await ref.get();
    if(snap.exists)await ref.update({tx:txmap});else{await ref.set({kind:"month",month:mk.slice(1),tx:txmap});S.monthIds&&S.monthIds.add(mk)}};''',
'''function queueWrite(mk,txmap){const run=async()=>{const del=firebase.firestore.FieldValue.delete(),tx={};
    for(const[k,v]of Object.entries(txmap))tx[k]=v===null?del:v;
    await S.col.doc(mk).set({kind:"month",month:mk.slice(1),tx},{merge:true})};''')

# ---- files: plain browser download ----
rep('''async function saveFile(name,data){if(!S.downloads){toast("Não foi possível exportar (unavailable).");return}
  try{await S.downloads.save({filename:name,data})}catch(e){if(e.code!=="declined")toast("Não foi possível exportar ("+e.code+").")}}''',
'''async function saveFile(name,data){const type=name.endsWith(".json")?"application/json":"text/csv;charset=utf-8";
  const url=URL.createObjectURL(new Blob([data],{type}));const a=el("a",{href:url,download:name});document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),10000)}''')

# ---- AI error messages and "how it works" text (Gemini instead of Claude) ----
a=s.index('function aiErr(e){');b=s.index('\n',a)
s=s[:a]+'function aiErr(e){const c=e&&e.code;return c==="not_signed_in"?"Entre na sua conta para usar a leitura automática.":c==="rate_limited"?"Muitas leituras seguidas. Aguarde um minuto e tente de novo.":c==="network"?"Sem conexão com a internet.":c==="prompt_too_large"?"O arquivo é grande demais. Tente enviar menos páginas.":c==="cancelled"?"Cancelado.":c==="refused"?"A IA recusou analisar este arquivo.":c==="billing"?"A leitura automática ainda não foi liberada pelo Google para este projeto (conta de cobrança). Por enquanto, use o lançamento manual.":"Não consegui ler o arquivo ("+(c||"erro")+(e&&e.message?": "+String(e.message).slice(0,120):"")+")."}'+s[b:]
rep('O PDF é lido no seu navegador e o texto vai para o Claude, que identifica data, descrição, valor e categoria de cada transação.',
    'O PDF é lido no seu navegador e o texto vai para o Gemini (IA do Google, processada em Frankfurt), que identifica data, descrição, valor e categoria de cada transação.',2)

# ---- AI not configured yet ----
rep('''function needAI(){if(!S.sample){toast("A leitura automática não está disponível nesta visualização. Use o lançamento manual.");return false}return true}''',
'''function needAI(){if(!S.sample){toast("A leitura automática de PDF e fotos ainda não está configurada nesta versão. Por enquanto, use o lançamento manual.");return false}return true}''')

# ---- boot: Firebase auth + Firestore ----
a=s.index('(async()=>{\n  const timer=setTimeout(')
b=s.index('const h0=(location.hash')
s=s[:a]+r'''const FB_CONFIG={apiKey:"AIzaSyDKBfG5_IdJfCt_s-DUh0nk7wS6REzx7Zo",authDomain:"financas-familia-martins.firebaseapp.com",projectId:"financas-familia-martins",storageBucket:"financas-familia-martins.firebasestorage.app",messagingSenderId:"142968876794",appId:"1:142968876794:web:f2c52c317ebe7ff052a343"};
firebase.initializeApp(FB_CONFIG);
const auth=firebase.auth(),fdb=firebase.firestore();
try{fdb.enablePersistence({synchronizeTabs:true}).catch(()=>{})}catch{}
S.downloads=true;
/* Leitura automática: Gemini 3.5 Flash via Firebase AI Logic (backend Vertex AI, região europe-west3 / Frankfurt).
   Mesmo formato de pedido do SDK oficial firebase/ai; o projeto exige usuário logado (trafficFilter.firebaseAuthRequired). */
const AI_MODEL="gemini-3.5-flash",AI_LOCATION="europe-west3";
const AI_URL=`https://firebasevertexai.googleapis.com/v1beta/projects/${FB_CONFIG.projectId}/locations/${AI_LOCATION}/publishers/google/models/${AI_MODEL}:generateContent`;
const blobToB64=b=>new Promise((res,rej)=>{const r=new FileReader();r.onload=()=>res(String(r.result).split(",")[1]||"");r.onerror=()=>rej(r.error);r.readAsDataURL(b)});
function makeAI(){
  const call=async(prompt,opts={})=>{
    const u=auth.currentUser;if(!u)throw{code:"not_signed_in"};
    const tok=await u.getIdToken();
    const parts=[{text:String(prompt)}];
    for(const im of [].concat(opts.images||[]))parts.push({inlineData:{mimeType:im.type||"image/jpeg",data:await blobToB64(im)}});
    const body={contents:[{role:"user",parts}],generationConfig:{responseMimeType:"application/json",maxOutputTokens:16384,thinkingConfig:{thinkingBudget:0}}};
    let res;
    try{res=await fetch(AI_URL,{method:"POST",signal:opts.signal,headers:{"Content-Type":"application/json","x-goog-api-key":FB_CONFIG.apiKey,"X-Firebase-Appid":FB_CONFIG.appId,"Authorization":"Firebase "+tok},body:JSON.stringify(body)})}
    catch(e){if(e&&e.name==="AbortError")throw{code:"cancelled"};throw{code:"network",message:String(e&&e.message||e)}}
    const d=await res.json().catch(()=>({}));const msg=(d&&d.error&&d.error.message)||("HTTP "+res.status);
    if(!res.ok)throw{code:res.status===429?"rate_limited":res.status===401?"not_signed_in":/billing account/i.test(msg)?"billing":(res.status===400&&/token|too large|size/i.test(msg))?"prompt_too_large":"upstream_error",message:msg};
    const cand=d.candidates&&d.candidates[0];const txt=((cand&&cand.content&&cand.content.parts)||[]).map(x=>x.text||"").join("");
    if(!txt)throw{code:cand&&cand.finishReason==="SAFETY"?"refused":"empty_completion"};
    try{return JSON.parse(txt)}catch{const m=txt.match(/[\[{][\s\S]*[\]}]/);if(m){try{return JSON.parse(m[0])}catch{}}throw{code:"invalid_json"}}};
  const f=async(p,o)=>({text:JSON.stringify(await call(p,o))});
  f.json=call;
  f.limits=async()=>({maxPromptBytes:400000,images:{maxCount:8,maxInputBytes:7000000,mediaTypes:["image/jpeg","image/png","image/webp","image/heic","image/heif"]}});
  return f}
S.sample=makeAI();
/* carteira de investimentos: merge no Firestore (null apaga o campo) */
const fbDel=v=>{if(v===null)return firebase.firestore.FieldValue.delete();if(v&&typeof v==="object"&&!Array.isArray(v)){const o={};for(const[k,x]of Object.entries(v))o[k]=fbDel(x);return o}return v};
S.fbMerge=(id,patch)=>S.col.doc(id).set({kind:id,...fbDel(patch)},{merge:true});
S.market={};
S.fbGetDoc=path=>fdb.doc(path).get().then(d=>d.exists?d.data():null);$("#btnCsv").hidden=false;
let unsubs=[],authMode="login";
const aErr=(m,ok)=>{const e=$("#authErr");e.textContent=m||"";e.hidden=!m;e.className="notice "+(ok?"ok":"err")};
function authView(mode,u){ // mode: login | signup | verify | hidden
  $("#authScreen").hidden=mode==="hidden";if(mode==="hidden")return;
  const v=mode==="verify";$("#authGoogleWrap").hidden=v||mode==="reset";$("#authFields").hidden=v;$("#authGo").hidden=v;$("#authLinks").hidden=v;$("#verifyBox").hidden=!v;
  if(v){$("#authSub").textContent=`Enviamos um link de confirmação para ${u.email}. Abra o e-mail, confirme e depois toque em “Já confirmei”.`;return}
  authMode=mode;const su=mode==="signup",rs=mode==="reset";$("#authNameRow").hidden=!su;
  $("#authEmail").closest(".field").hidden=rs;$("#authLinks").hidden=rs;
  if(rs){$("#authGo").textContent="Salvar nova senha";$("#authSub").textContent=`Crie uma nova senha para ${u}.`;$("#authPass").value="";$("#authPass").setAttribute("autocomplete","new-password");return}
  $("#authGo").textContent=su?"Criar conta":"Entrar";$("#authToggle").textContent=su?"Já tenho conta":"Criar conta";
  $("#authSub").textContent=su?"Crie sua conta com e-mail e senha (mínimo de 8 caracteres), ou use a sua conta Google.":"Entre com sua conta Google ou com e-mail e senha.";
  $("#authPass").setAttribute("autocomplete",su?"new-password":"current-password")}
function authMsg(e){const c=(e&&e.code)||"";
  return /invalid-credential|wrong-password|user-not-found|invalid-login/.test(c)?"E-mail ou senha incorretos.":/email-already-in-use/.test(c)?"Já existe uma conta com este e-mail. Use Entrar.":
  /weak-password/.test(c)?"A senha precisa ter pelo menos 8 caracteres.":/invalid-email/.test(c)?"E-mail inválido.":/too-many-requests/.test(c)?"Muitas tentativas. Aguarde alguns minutos e tente de novo.":
  /network/.test(c)?"Sem conexão com a internet.":/operation-not-allowed/.test(c)?"Este tipo de login não está ativado no Firebase.":
  /account-exists-with-different-credential/.test(c)?"Já existe uma conta com este e-mail. Entre com e-mail e senha.":/unauthorized-domain/.test(c)?"Este endereço não está autorizado para login.":"Não foi possível concluir ("+(c||"erro")+")."}
const KEEP_KEY="fm_keep";try{$("#authKeep").checked=localStorage.getItem(KEEP_KEY)!=="0"}catch{}
async function applyKeep(){const keep=$("#authKeep").checked;try{localStorage.setItem(KEEP_KEY,keep?"1":"0")}catch{}
  try{await auth.setPersistence(keep?firebase.auth.Auth.Persistence.LOCAL:firebase.auth.Auth.Persistence.SESSION)}catch{}}
$("#authGoogle").onclick=async()=>{aErr("");const b=$("#authGoogle");b.disabled=true;await applyKeep();
  const prov=new firebase.auth.GoogleAuthProvider();prov.setCustomParameters({prompt:"select_account"});auth.languageCode=S.lang==="de"?"de":"pt";
  try{await auth.signInWithPopup(prov)}
  catch(x){const c=x.code||"";
    if(/popup-blocked|operation-not-supported-in-this-environment|web-storage-unsupported/.test(c)){try{await auth.signInWithRedirect(prov);return}catch(y){aErr(authMsg(y))}}
    else if(!/popup-closed-by-user|cancelled-popup-request|user-cancelled/.test(c))aErr(authMsg(x))}
  finally{b.disabled=false}};
auth.getRedirectResult().catch(x=>{if(!/no-auth-event/.test(x.code||""))aErr(authMsg(x))});
$("#authToggle").onclick=()=>{aErr("");authView(authMode==="login"?"signup":"login")};
$("#authForm").addEventListener("submit",async e=>{e.preventDefault();aErr("");
  const em=$("#authEmail").value.trim(),pw=$("#authPass").value,btn=$("#authGo");
  if(!em||!pw){aErr("Preencha e-mail e senha.");return}
  if(authMode==="reset"){if(pw.length<8){aErr("A senha precisa ter pelo menos 8 caracteres.");return}
    btn.disabled=true;try{await auth.confirmPasswordReset(S.resetCode,pw);S.resetCode=null;S.resetDone&&S.resetDone();aErr("Senha alterada. Agora entre com a nova senha.",true);authView("login")}
    catch(x){aErr(/invalid-action-code|expired-action-code/.test(x.code||"")?"Este link já foi usado ou expirou. Peça um novo em “Esqueci a senha”.":authMsg(x));authView("login")}finally{btn.disabled=false}return}
  if(authMode==="signup"&&pw.length<8){aErr("A senha precisa ter pelo menos 8 caracteres.");return}
  btn.disabled=true;auth.languageCode=S.lang==="de"?"de":"pt";await applyKeep();
  try{if(authMode==="login")await auth.signInWithEmailAndPassword(em,pw);
    else{const c=await auth.createUserWithEmailAndPassword(em,pw);const n=$("#authName").value.trim();if(n)await c.user.updateProfile({displayName:n});await c.user.sendEmailVerification();authView("verify",c.user)}}
  catch(x){aErr(authMsg(x))}finally{btn.disabled=false}});
$("#authReset").onclick=async()=>{const em=$("#authEmail").value.trim();if(!em){aErr("Digite seu e-mail acima e toque de novo em “Esqueci a senha”.");return}
  auth.languageCode=S.lang==="de"?"de":"pt";try{await auth.sendPasswordResetEmail(em)}catch(x){if(/invalid-email/.test(x.code||"")){aErr(authMsg(x));return}}
  aErr("Se existir uma conta com este e-mail, enviamos um link para criar uma nova senha.",true)};
$("#vResend").onclick=async()=>{try{auth.languageCode=S.lang==="de"?"de":"pt";await auth.currentUser.sendEmailVerification();aErr("E-mail reenviado.",true)}catch(x){aErr(authMsg(x))}};
$("#vDone").onclick=async()=>{const u=auth.currentUser;if(!u)return;await u.reload();if(auth.currentUser.emailVerified){await auth.currentUser.getIdToken(true);aErr("");startData(auth.currentUser)}else aErr("O e-mail ainda não foi confirmado. Abra o link que enviamos e tente de novo.")};
$("#vOut").onclick=()=>auth.signOut();
$("#btnLogout").onclick=()=>auth.signOut();
function stopData(){unsubs.forEach(f=>{try{f()}catch{}});unsubs=[];S.col=null;S.txs=[];S.inv=null;S.invExists=false;S.market={};S.loaded=false;S.uid=null;render()}
function startData(u){stopData();authView("hidden");
  S.uid=u.uid;$("#who").textContent="de "+((u.displayName||u.email||"").split(/[ @]/)[0]);
  S.col=fdb.collection("users").doc(u.uid).collection("data");
  const timer=setTimeout(()=>{if(!S.loaded)status("Ainda não consegui carregar seus dados. Verifique a conexão; a página continua tentando.")},10000);
  const denied=e=>{clearTimeout(timer);S.loaded=true;
    status(e&&e.code==="permission-denied"?`A conta ${u.email} ainda não tem acesso aos dados. Peça ao administrador para liberar este e-mail.`:"Seus dados não puderam ser carregados ("+((e&&e.code)||"erro")+"). Recarregue a página.",true);render()};
  for(const k of["prices","panorama_week","panorama_month"])unsubs.push(fdb.doc("market/"+k).onSnapshot(d=>{if(k==="prices")S.histCache={};S.market={...S.market,[k]:d.exists?d.data():null};if(S.view==="invest")render()},()=>{}));
  unsubs.push(S.col.doc("cfg").onSnapshot(d=>{const cfg=d.exists?d.data()||{}:null;if(!cfg)return;
    S.cfg={budgets:cfg.budgets||{},currency:cfg.currency||"EUR",categories:cfg.categories||null,tax:cfg.tax||{},rules:cfg.rules||{}};S.cfgVersion=(S.cfgVersion||0)+1;
    if(cfg.lang&&cfg.lang!==S.lang&&!S.langTouched)setLang(cfg.lang,false);else render()},()=>{}));
  unsubs.push(S.col.onSnapshot(snap=>{
    const txs=[];S.monthIds=new Set();
    for(const d of snap.docs){const v=d.data()||{};if(d.id==="inv"){S.inv=v;S.invExists=true;continue}if(d.id==="cfg"||v.kind!=="month")continue;S.monthIds.add(d.id);
      for(const[id,t]of Object.entries(v.tx||{})){if(t&&validISO(t.date))txs.push({...t,id,amount:+t.amount||0})}}
    txs.sort((a,b)=>a.date<b.date?1:a.date>b.date?-1:(b.createdAt||0)-(a.createdAt||0));
    S.txs=txs;S.txVer=(S.txVer||0)+1;
    if(!snap.metadata.fromCache){S.loaded=true;clearTimeout(timer);status("")}
    else if(!S.loaded&&snap.size)S.loaded=true;
    render();
  },denied));
}
/* links from the confirmation / password e-mails land here (?mode=...&oobCode=...); tolerant of links rewritten by mail programs */
function actionParams(){const pick=str=>{const q=new URLSearchParams(str.replace(/^\?/,""));return{mode:q.get("mode"),code:q.get("oobCode"),lang:q.get("lang")}};
  let r=pick(location.search||"");if(r.mode&&r.code)return r;
  let raw=(location.search||"")+"&"+(location.hash||"").slice(1);try{raw=decodeURIComponent(raw)}catch{}
  return pick(raw.replace(/&amp;/g,"&").replace(/amp;/g,""))}
async function handleAction(){const {mode,code,lang}=actionParams();if(!mode||!code)return;
  try{history.replaceState(null,"",location.pathname)}catch{}
  if(lang&&/^de/.test(lang)&&S.lang!=="de")setLang("de",false);
  $("#authScreen").hidden=false;
  if(mode==="verifyEmail"||mode==="recoverEmail"){
    try{await auth.applyActionCode(code);
      if(auth.currentUser){await auth.currentUser.reload();await auth.currentUser.getIdToken(true)}
      aErr(mode==="verifyEmail"?"E-mail confirmado! Agora é só entrar com seu e-mail e senha.":"O e-mail da conta foi restaurado. Entre de novo.",true)}
    catch(x){aErr(/invalid-action-code|expired-action-code/.test(x.code||"")?"Este link já foi usado ou expirou. Entre com seu e-mail e senha; se o e-mail ainda não estiver confirmado, peça um novo link.":authMsg(x))}
    return}
  if(mode==="resetPassword"){
    try{const email=await auth.verifyPasswordResetCode(code);S.resetCode=code;authView("reset",email);await new Promise(r=>S.resetDone=r)}
    catch(x){aErr("Este link já foi usado ou expirou. Peça um novo em “Esqueci a senha”.")}
    return}
  aErr("Este link não é válido. Peça um novo e-mail pelo app.")}
handleAction().catch(()=>{}).finally(()=>auth.onAuthStateChanged(u=>{
  if(!u){stopData();S.cfg={budgets:{},currency:"EUR"};$("#who").textContent="";authView("login");return}
  if(!u.emailVerified){stopData();authView("verify",u);return}
  startData(u)}));
'''+s[b:]
open(dst,'w').write(s)
print("ok")

# ---- German strings for the Firebase-only screens ----
s=open(dst).read()
extra='''"Seu nome":"Dein Name","E-mail":"E-Mail","Senha":"Passwort","Entrar":"Anmelden","Criar conta":"Konto erstellen","Já tenho conta":"Ich habe ein Konto","Esqueci a senha":"Passwort vergessen","Sair":"Abmelden","Sair da conta":"Abmelden",
"Já confirmei":"Ich habe bestätigt","Reenviar e-mail":"E-Mail erneut senden","E-mail reenviado.":"E-Mail erneut gesendet.",
"Entre com seu e-mail e senha.":"Melde dich mit E-Mail und Passwort an.","Crie sua conta com e-mail e senha (mínimo de 8 caracteres).":"Erstelle dein Konto mit E-Mail und Passwort (mindestens 8 Zeichen).",
"E-mail ou senha incorretos.":"E-Mail oder Passwort falsch.","Já existe uma conta com este e-mail. Use Entrar.":"Mit dieser E-Mail gibt es bereits ein Konto. Nutze „Anmelden“.","A senha precisa ter pelo menos 8 caracteres.":"Das Passwort muss mindestens 8 Zeichen haben.",
"E-mail inválido.":"Ungültige E-Mail.","Muitas tentativas. Aguarde alguns minutos e tente de novo.":"Zu viele Versuche. Warte ein paar Minuten und versuche es erneut.","Sem conexão com a internet.":"Keine Internetverbindung.","Preencha e-mail e senha.":"Gib E-Mail und Passwort ein.",
"Digite seu e-mail acima e toque de novo em “Esqueci a senha”.":"Gib oben deine E-Mail ein und tippe erneut auf „Passwort vergessen“.","Se existir uma conta com este e-mail, enviamos um link para criar uma nova senha.":"Falls ein Konto mit dieser E-Mail existiert, haben wir einen Link zum Zurücksetzen gesendet.",
"O e-mail ainda não foi confirmado. Abra o link que enviamos e tente de novo.":"Die E-Mail wurde noch nicht bestätigt. Öffne den Link und versuche es erneut.",
"Salvar nova senha":"Neues Passwort speichern","Entre na sua conta para usar a leitura automática.":"Melde dich an, um das automatische Auslesen zu nutzen.","A IA recusou analisar este arquivo.":"Die KI hat die Analyse dieser Datei abgelehnt.","A leitura automática ainda não foi liberada pelo Google para este projeto (conta de cobrança). Por enquanto, use o lançamento manual.":"Das automatische Auslesen wurde von Google für dieses Projekt noch nicht freigeschaltet (Rechnungskonto). Nutze vorerst die manuelle Buchung.",
"O PDF é lido no seu navegador e o texto vai para o Gemini (IA do Google, processada em Frankfurt), que identifica data, descrição, valor e categoria de cada transação. Para recibos, a foto é analisada da mesma forma. Nada é lançado sem você revisar; transações que já existem são marcadas como duplicadas.":"Das PDF wird in deinem Browser gelesen und der Text an Gemini (KI von Google, verarbeitet in Frankfurt) geschickt, das Datum, Beschreibung, Betrag und Kategorie jeder Buchung erkennt. Fotos von Belegen werden genauso ausgewertet. Nichts wird ohne deine Prüfung gebucht; bereits vorhandene Buchungen werden als Duplikat markiert.","Entrar com Google":"Mit Google anmelden","Manter conectado":"Angemeldet bleiben","ou com e-mail":"oder mit E-Mail",
"Entre com sua conta Google ou com e-mail e senha.":"Melde dich mit deinem Google-Konto oder mit E-Mail und Passwort an.",
"Crie sua conta com e-mail e senha (mínimo de 8 caracteres), ou use a sua conta Google.":"Erstelle dein Konto mit E-Mail und Passwort (mindestens 8 Zeichen) oder nutze dein Google-Konto.",
"Este tipo de login não está ativado no Firebase.":"Diese Anmeldeart ist in Firebase nicht aktiviert.","Já existe uma conta com este e-mail. Entre com e-mail e senha.":"Mit dieser E-Mail gibt es bereits ein Konto. Melde dich mit E-Mail und Passwort an.",
"Este endereço não está autorizado para login.":"Diese Adresse ist für die Anmeldung nicht freigegeben.","Senha alterada. Agora entre com a nova senha.":"Passwort geändert. Melde dich jetzt mit dem neuen Passwort an.",
"Este link já foi usado ou expirou. Peça um novo em “Esqueci a senha”.":"Dieser Link wurde bereits verwendet oder ist abgelaufen. Fordere über „Passwort vergessen“ einen neuen an.",
"E-mail confirmado! Agora é só entrar com seu e-mail e senha.":"E-Mail bestätigt! Melde dich jetzt mit E-Mail und Passwort an.","O e-mail da conta foi restaurado. Entre de novo.":"Die E-Mail des Kontos wurde wiederhergestellt. Melde dich erneut an.",
"Este link já foi usado ou expirou. Entre com seu e-mail e senha; se o e-mail ainda não estiver confirmado, peça um novo link.":"Dieser Link wurde bereits verwendet oder ist abgelaufen. Melde dich an; falls die E-Mail noch nicht bestätigt ist, fordere einen neuen Link an.",
"Este link não é válido. Peça um novo e-mail pelo app.":"Dieser Link ist ungültig. Fordere in der App eine neue E-Mail an.",
"A leitura automática de PDF e fotos ainda não está configurada nesta versão. Por enquanto, use o lançamento manual.":"Das automatische Auslesen von PDFs und Fotos ist in dieser Version noch nicht eingerichtet. Nutze vorerst die manuelle Buchung.",
'''
patt='''[/^Itens: (.+)$/,"Artikel: $1"],'''
extrap='''[/^Enviamos um link de confirmação para (.+)\\. Abra o e-mail, confirme e depois toque em “Já confirmei”\\.$/,"Wir haben einen Bestätigungslink an $1 gesendet. Öffne die E-Mail, bestätige und tippe dann auf „Ich habe bestätigt“."],
[/^A conta (.+) ainda não tem acesso aos dados\\. Peça ao administrador para liberar este e-mail\\.$/,"Das Konto $1 hat noch keinen Zugriff. Bitte den Administrator, diese E-Mail freizuschalten."],
[/^Não foi possível concluir \\((.+)\\)\\.$/,"Vorgang nicht möglich ($1)."],
[/^Crie uma nova senha para (.+)\\.$/,"Lege ein neues Passwort für $1 fest."],
'''
assert s.count('/* categories */')==1 and s.count(patt)==1
s=s.replace('/* categories */',extra+'/* categories */').replace(patt,patt+'\n'+extrap)
# ---- app version + automatic update for the home-screen shortcut ----
upd=r'''
/* Atualização automática: compara a versão carregada com public/version.json (sem cache)
   ao voltar para o app e a cada 10 minutos; recarrega sozinho se não houver formulário aberto. */
const APP_VERSION="__APP_VERSION__";
let updPending=false;
async function checkUpdate(){
  try{const r=await fetch("/version.json?t="+Date.now(),{cache:"no-store"});if(!r.ok)return;const {version}=await r.json();
    if(!version||version===APP_VERSION)return;
    const busy=document.querySelector("#modalRoot .scrim")||/^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement||{}).tagName||"");
    if(busy){if(!updPending){updPending=true;toast("Nova versão do app disponível. Toque em Atualizar (↻) quando terminar.")}return}
    try{sessionStorage.setItem("fm_month",ym(S.month))}catch{}
    try{history.replaceState(null,"",S.view==="painel"?location.pathname:"#"+S.view)}catch{}
    location.reload()}catch{}}
document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="visible")checkUpdate()});
window.addEventListener("pageshow",e=>{if(e.persisted)checkUpdate()});
setInterval(()=>{if(document.visibilityState==="visible")checkUpdate()},10*60*1000);
'''
assert s.count('const h0=(location.hash')==1
s=s.replace('const h0=(location.hash',upd+'const h0=(location.hash',1)
s=s.replace('"Atualizar":"Aktualisieren",','"Atualizar":"Aktualisieren","Nova versão do app disponível. Toque em Atualizar (↻) quando terminar.":"Neue App-Version verfügbar. Tippe auf Aktualisieren (↻), wenn du fertig bist.",',1)
import hashlib,os
ver=hashlib.sha256(s.encode()).hexdigest()[:12]
s=s.replace("__APP_VERSION__",ver)
open(dst,'w').write(s)
json.dump({"version":ver},open(os.path.join(os.path.dirname(dst),'version.json'),'w'))
print("i18n ok · versão",ver)
