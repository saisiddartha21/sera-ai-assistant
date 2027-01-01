document.querySelectorAll('.logo-img').forEach(i=>i.src=window.SERA_LOGO);
const chat=document.getElementById('chat'),input=document.getElementById('input');
let clientId=localStorage.getItem('seraClient');if(!clientId){clientId='c'+Math.random().toString(36).slice(2)+Date.now().toString(36);localStorage.setItem('seraClient',clientId)}
let history=JSON.parse(localStorage.getItem('seraHistory')||'[]'),voiceOn=false,lastUser='';
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const md=s=>{let h=esc(s).replace(/!\[([^\]]*)\]\((https:[^)]+)\)/g,'<img class="genimg" alt="$1" src="$2" loading="lazy">')
 .replace(/```(\w*)\n([\s\S]*?)```/g,(m,lang,code)=>'<div class="codeblock"><span class="codelang">'+(lang||'code')+'</span><button class="copycode" type="button">⧉ Copy code</button><button class="previewcode" type="button">👁 Preview</button><pre><code>'+code.replace(/\b(def|class|return|import|from|if|else|elif|for|while|function|const|let|var|new|print|public|static|void|int|await|async)\b/g,'<span class="tok-k">$1</span>').replace(/(&quot;[^&]*?&quot;|'[^']*')/g,'<span class="tok-s">$1</span>').replace(/\b(\d+)\b/g,'<span class="tok-n">$1</span>')+'</code></pre></div>')
 .replace(/\[([^\]]+)\]\((https:[^)]+)\)/g,'<a href="$2" target="_blank" rel="noopener noreferrer">$1 ↗</a>')
 .replace(/\$\$([^$]+)\$\$/g,'<span class="math math-block">$1</span>').replace(/\$([^$\n]+)\$/g,'<span class="math">$1</span>')
 .replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>');
 // markdown tables -> artifact table
 h=h.replace(/(\|.+\|\n\|[\s:|-]+\|(?:\n\|.+\|)+)/g,m=>{const rows=m.trim().split('\n').filter((_,i)=>i!==1)
  .map(r=>r.trim().replace(/^\||\|$/g,'').split('|').map(c=>c.trim()));
  return '<div class="tablewrap"><table>'+rows.map((r,i)=>'<tr>'+r.map(c=>i?'<td>'+c+'</td>':'<th>'+c+'</th>').join('')+'</tr>').join('')+'</table></div>'});
 return h};
const artifact=document.createElement('div');artifact.className='authmodal';artifact.hidden=true;
artifact.innerHTML='<div class="authcard artifactcard"><h2>Artifact preview</h2><div id="artifactBody"></div><div class="authrow"><button id="artifactClose">Close</button></div></div>';
document.body.appendChild(artifact);
artifact.querySelector('#artifactClose').onclick=()=>artifact.hidden=true;
document.addEventListener('click',e=>{const pv=e.target.closest('.previewcode');
 if(pv){const code=pv.parentElement.querySelector('code').innerText;
  artifact.querySelector('#artifactBody').innerHTML='<pre></pre>';
  artifact.querySelector('pre').textContent=code;artifact.hidden=false;return}
 const b=e.target.closest('.copycode');if(b){navigator.clipboard?.writeText(b.parentElement.querySelector('code').innerText);b.textContent='✅ Copied';setTimeout(()=>b.textContent='⧉ Copy code',1500)}});
function show(view,scroll){
 document.getElementById('homeView').hidden=view!=='home';
 document.getElementById('chatView').hidden=view!=='chat';
 document.querySelectorAll('[data-view]').forEach(b=>b.classList.toggle('active',b.dataset.view===view&&!b.dataset.scroll));
 if(scroll)setTimeout(()=>document.getElementById(scroll)?.scrollIntoView({behavior:'smooth'}),50);
 if(view==='chat')input.focus();
}
document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>show(b.dataset.view,b.dataset.scroll)));
function add(text,who){
 const row=document.createElement('div');row.className='row '+who;
 row.innerHTML=(who==='bot'?'<img class="avatar" src="'+window.SERA_LOGO+'">':'<div class="uavatar">S</div>')+'<div class="bubble"></div>';
 row.querySelector('.bubble').innerHTML=md(text);
 if(who==='bot'&&text){
  const c=document.createElement('button');c.className='copy';c.textContent='⧉ Copy';c.onclick=()=>navigator.clipboard?.writeText(text);
  const r=document.createElement('button');r.className='regen';r.textContent='↻ Regenerate';r.onclick=()=>lastUser&&send(lastUser,true);
  row.querySelector('.bubble').append(document.createElement('br'),c,r);
 }
 if(who==='user'&&text){const ed=document.createElement('button');ed.className='copy';ed.textContent='✏️ Edit';
  ed.onclick=async()=>{const t=prompt('Edit message',text);if(!t||t===text)return;
   if(window.currentConv){await getCsrf();const r=await api('/api/conversations/'+window.currentConv+'/branch',
    {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({edited_message:t})});
    const d=await r.json();if(d.id){window.currentConv=d.id;localStorage.setItem('seraConv',d.id)}}
   send(t)};row.querySelector('.bubble').append(document.createElement('br'),ed)}
 chat.appendChild(row);chat.scrollTop=chat.scrollHeight;return row;
}
function renderRecent(){
 const list=document.getElementById('recentList');
 const items=history.filter(h=>h.role==='user').slice(-4).reverse();
 const defaults=[['Project Planning Strategy','2 hours ago'],['Creative Poster Design','5 hours ago']];
 const rows=items.length?items.map(h=>[h.content.slice(0,60),'Recent chat']):defaults;
 list.innerHTML=rows.map(r=>'<div class="recent-item" data-recent="'+esc(r[0])+'"><div class="ic purple">💬</div><div><strong>'+esc(r[0])+'</strong><small>'+esc(r[1])+'</small></div><span>›</span></div>').join('');
 list.querySelectorAll('[data-recent]').forEach(el=>el.onclick=()=>send(el.dataset.recent));
}
let _busy=false;
async function send(message,regen){
 const fm=message.trim().match(/^forget\s+(\d+|all)$/i);
 if(fm&&window._memRows){show('chat');add(message,'user');await getCsrf();
  if(fm[1]==='all')await api('/api/memories',{method:'DELETE'});
  else{const m=window._memRows[parseInt(fm[1])-1];if(m)await api('/api/memories/'+m.id,{method:'DELETE'})}
  add('🧠 Memory delete chesa bro.','bot');return}
 if(_busy)return; _busy=true;
 show('chat');lastUser=message;
 if(!regen){add(message,'user');history.push({role:'user',content:message})}
 const t=add('','bot');t.querySelector('.bubble').innerHTML='<span class="typing"><i></i><i></i><i></i></span>';
 for(let a=0;a<3;a++){
  try{
   const ctrl=new AbortController();window._sendCtrl=ctrl;setTimeout(()=>ctrl.abort(),45000);
   const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message,history:history.slice(-8),client:clientId,conversation_id:window.currentConv||null}),signal:ctrl.signal});
   const d=await r.json();t.remove();if(d.conversation_id){window.currentConv=d.conversation_id;localStorage.setItem('seraConv',d.conversation_id)}const reply=d.reply||'Reply raledu bro, malli try chey.';
   const row=add('','bot');await streamText(row,reply);history.push({role:'assistant',content:reply});
   localStorage.setItem('seraHistory',JSON.stringify(history.slice(-30)));renderRecent();
   if(voiceOn)window.seraSpeak(reply);
   _busy=false;return;
  }catch(e){if(e.name==='AbortError'){t.remove();add('⏹ Stopped bro.','bot');_busy=false;return}if(a<2){t.querySelector('.bubble').textContent='⏳ Server waking up… retry chesthunna';await new Promise(s=>setTimeout(s,4000))}}
 }
 t.remove();const er=add('Server slow ga undi bro 😅','bot');
 const rt=document.createElement('button');rt.className='copy';rt.textContent='↻ Retry';
 rt.onclick=()=>send(message,true);er.querySelector('.bubble').append(document.createElement('br'),rt);_busy=false;
}
document.getElementById('heroForm').addEventListener('submit',e=>{e.preventDefault();const v=document.getElementById('heroInput').value.trim();if(v){document.getElementById('heroInput').value='';send(v)}});
document.getElementById('form').addEventListener('submit',e=>{e.preventDefault();const v=input.value.trim();if(v){input.value='';send(v)}});
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();document.getElementById('form').requestSubmit()}});
document.getElementById('searchInput')?.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.value.trim())send(e.target.value.trim())});
document.querySelectorAll('[data-msg]').forEach(b=>b.addEventListener('click',()=>send(b.dataset.msg)));
document.getElementById('newChat').onclick=()=>{history=[];window.currentConv=null;localStorage.removeItem('seraConv');localStorage.removeItem('seraHistory');chat.innerHTML='';welcome();renderRecent();show('chat')};
document.getElementById('historyBtn').onclick=()=>show('home','recent');
document.getElementById('settingsBtn').onclick=()=>send('help');
const _pb=document.getElementById('profileBtn');if(_pb)_pb.onclick=()=>send('Who are you?');
document.getElementById('voiceToggle').onclick=e=>{voiceOn=!voiceOn;e.target.textContent=voiceOn?'🔊':'🔇';if(!voiceOn)speechSynthesis.cancel()};
/* upload handled v3 */
// --- Voice upgrade: Telugu/English auto, interim transcript, clean TTS ---
window.seraVoiceLang=localStorage.getItem('seraVoiceLang')||'te-IN';
window.seraSpeak=text=>{
 if(!('speechSynthesis' in window))return;
 speechSynthesis.cancel();
 const clean=text.replace(/```[\s\S]*?```/g,' code block. ').replace(/!\[[^\]]*\]\([^)]+\)/g,'').replace(/\[([^\]]+)\]\([^)]+\)/g,'$1').replace(/[*`#>|]/g,'').replace(/\s+/g,' ').trim().slice(0,1200);
 if(!clean)return;
 const u=new SpeechSynthesisUtterance(clean);
 const telugu=/[\u0C00-\u0C7F]/.test(clean);
 u.lang=telugu?'te-IN':'en-IN';u.rate=1.0;u.pitch=1.05;
 const vs=speechSynthesis.getVoices();
 u.voice=vs.find(v=>v.lang===u.lang&&/female|zira|heera|priya|veena/i.test(v.name))||vs.find(v=>v.lang===u.lang)||vs.find(v=>v.lang.startsWith(u.lang.slice(0,2)))||null;
 speechSynthesis.speak(u);
};
if('speechSynthesis' in window)speechSynthesis.getVoices();
const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
let _rec=null;
document.querySelectorAll('[data-mic]').forEach(b=>b.onclick=()=>{
 if(_rec){_rec.stop();return}
 if(!SR){add('Voice input ee browser lo ledu bro — Chrome lo try chey 🎤','bot');show('chat');return}
 const rec=new SR();_rec=rec;
 rec.lang=window.seraVoiceLang;rec.interimResults=true;rec.continuous=false;rec.maxAlternatives=1;
 let final='';
 rec.onresult=e=>{
  let interim='';
  for(const r of e.results){if(r.isFinal)final+=r[0].transcript;else interim+=r[0].transcript}
  input.value=(final+interim).trim();
  input.dispatchEvent(new Event('input'));
 };
 rec.onend=()=>{_rec=null;b.classList.remove('listening');const v=input.value.trim();if(v){input.value='';input.dispatchEvent(new Event('input'));send(v)}};
 rec.onerror=e=>{_rec=null;b.classList.remove('listening');
  if(e.error==='not-allowed')add('Mic permission ivvu bro 🎤 Browser settings lo allow chey.','bot');
  else if(e.error!=='aborted')add('Vinapadaledu bro, malli try chey 🎤','bot')};
 show('chat');b.classList.add('listening');
 try{rec.start()}catch(_){_rec=null;b.classList.remove('listening')}
});
window.currentUser=null;
function applyAuth(user){window.currentUser=user||null;
 const first=user&&user.name?user.name.trim().split(/\s+/)[0]:'';
 const g=document.getElementById('greetingTitle');
 if(g)g.textContent=first?('Hi '+first+'! How can I help you today?'):'Hi! How can I help you today?';
 document.querySelectorAll('.profile-name').forEach(el=>el.textContent=user?(user.name||user.email):'Guest');
 document.querySelectorAll('.profile-avatar').forEach(el=>el.textContent=(first||(user?'U':'G')).charAt(0).toUpperCase());
 const ab=document.getElementById('v3Auth');if(ab)ab.textContent=user?('👤 '+(user.name||user.email)):'👤 Login';}
function clearPersonalLocal(){['seraHistory','seraConv','seraLibrary','seraProjects','seraFeedback','seraClient'].forEach(k=>localStorage.removeItem(k));history=[];window.currentConv=null}
function welcome(){const first=window.currentUser&&window.currentUser.name?window.currentUser.name.trim().split(/\s+/)[0]:'';
 add(first?('Hi '+first+'! How can I help you today?'):'Hi! How can I help you today?','bot')}
async function ping(){try{const r=await fetch('/api/health');const d=await r.json();
 document.getElementById('statusText').textContent='● Online · v'+(d.version||'2');
}catch(e){document.getElementById('statusText').textContent='● Waking server…'}}
ping();renderRecent();
(async()=>{try{applyAuth((await (await fetch('/api/auth/me')).json()).user)}catch(e){applyAuth(null)}
 const cid=localStorage.getItem('seraConv');if(cid){try{const d=await(await fetch('/api/conversations/'+cid)).json();if(d.messages&&d.messages.length){history=d.messages;chat.innerHTML='';d.messages.forEach(m=>add(m.content,m.role==='user'?'user':'bot'));show('chat');return}}catch(e){}}welcome()})();


// --- Action dock: single overflow menu (fixes mobile toolbar overlap) ---
const actionDock=document.createElement('div');actionDock.className='action-dock';
actionDock.innerHTML='<div class="action-panel" id="actionPanel" hidden></div><button class="action-toggle" id="actionToggle" aria-label="More actions" aria-expanded="false">•••</button>';
document.body.appendChild(actionDock);
const actionPanel=actionDock.querySelector('#actionPanel');
const actionToggle=actionDock.querySelector('#actionToggle');
actionToggle.onclick=e=>{e.stopPropagation();const open=actionPanel.hidden;actionPanel.hidden=!open;actionToggle.setAttribute('aria-expanded',open)};
document.addEventListener('click',e=>{if(!actionDock.contains(e.target)){actionPanel.hidden=true;actionToggle.setAttribute('aria-expanded','false')}});
actionPanel.addEventListener('click',e=>{if(e.target.closest('button')){actionPanel.hidden=true;actionToggle.setAttribute('aria-expanded','false')}});

// --- Phase 2 features ---
async function streamText(row,text){const b=row.querySelector('.bubble');const words=text.split(/(\s+)/);let cur='';
 for(let i=0;i<words.length;i+=6){cur+=words.slice(i,i+6).join('');b.innerHTML=md(cur);chat.scrollTop=chat.scrollHeight;await new Promise(r=>setTimeout(r,18))}
 b.innerHTML=md(text);
 const c=document.createElement('button');c.className='copy';c.textContent='⧉ Copy';c.onclick=()=>navigator.clipboard?.writeText(text);
 const sv=document.createElement('button');sv.className='copy';sv.textContent='🔖 Save';sv.onclick=()=>{const lib=JSON.parse(localStorage.getItem('seraLibrary')||'[]');lib.push({text,at:Date.now()});localStorage.setItem('seraLibrary',JSON.stringify(lib));sv.textContent='✅ Saved'};
 const up=document.createElement('button');up.className='copy';up.textContent='👍';up.onclick=()=>{localStorage.setItem('seraFeedback',JSON.stringify([...JSON.parse(localStorage.getItem('seraFeedback')||'[]'),{text:text.slice(0,80),v:1}]));up.textContent='👍 Thanks'};
 const dn=document.createElement('button');dn.className='copy';dn.textContent='👎';dn.onclick=()=>{localStorage.setItem('seraFeedback',JSON.stringify([...JSON.parse(localStorage.getItem('seraFeedback')||'[]'),{text:text.slice(0,80),v:-1}]));dn.textContent='👎 Noted'};
 const rg=document.createElement('button');rg.className='copy';rg.textContent='↻ Regenerate';rg.onclick=()=>{if(lastUser)send(lastUser,true)};
 const sp=document.createElement('button');sp.className='copy';sp.textContent='🔊 Listen';
 sp.onclick=()=>window.seraSpeak(text);
 const fb=v=>{fetch('/api/csrf').then(r=>r.json()).then(d=>fetch('/api/feedback',{method:'POST',headers:{'Content-Type':'application/json','X-CSRF-Token':d.csrf},body:JSON.stringify({value:v,text:text.slice(0,200)})})).catch(()=>{})};
 up.addEventListener('click',()=>fb(1));dn.addEventListener('click',()=>fb(-1));
 b.append(document.createElement('br'),c,rg,sv,sp,up,dn);}
(function toolbar(){
 const bar=document.createElement('div');bar.className='toolbar';
 bar.innerHTML='<button id="tbExport">⬇ Export chat</button><button id="tbTheme">🌙 Theme</button><button id="tbLibrary">🔖 Library</button><button id="tbProject">📁 Save project</button><button id="tbPlans">👑 Plans</button><input id="tbSearch" placeholder="Search history…">';
 actionPanel.appendChild(bar);
 if(localStorage.getItem('seraTheme')==='dark')document.body.classList.add('dark');
 bar.querySelector('#tbTheme').onclick=()=>{document.body.classList.toggle('dark');localStorage.setItem('seraTheme',document.body.classList.contains('dark')?'dark':'light')};
 bar.querySelector('#tbExport').onclick=()=>{const txt=history.map(h=>(h.role==='user'?'You: ':'SERA: ')+h.content).join('\n\n');
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([txt],{type:'text/markdown'}));a.download='sera-chat.md';a.click()};
 bar.querySelector('#tbLibrary').onclick=()=>{const lib=JSON.parse(localStorage.getItem('seraLibrary')||'[]');
  show('chat');add(lib.length?('🔖 **Library ('+lib.length+')**\n'+lib.map((x,i)=>(i+1)+'. '+x.text.slice(0,120)).join('\n')):'Library empty bro. Reply kinda 🔖 Save tap chey.','bot')};
 bar.querySelector('#tbProject').onclick=()=>{const pr=JSON.parse(localStorage.getItem('seraProjects')||'[]');
  pr.push({name:'Project '+(pr.length+1),history,at:Date.now()});localStorage.setItem('seraProjects',JSON.stringify(pr));show('chat');add('📁 Project saved bro ('+pr.length+' total).','bot')};
 bar.querySelector('#tbPlans').onclick=()=>{show('chat');add('👑 **Plans**\n• **Free (current):** chat, code, voice, image generation, tasks\n• **Pro:** coming soon — inka payment ledu, fake claim cheyanu bro.','bot')};
 bar.querySelector('#tbSearch').addEventListener('input',e=>{const q=e.target.value.toLowerCase();
  document.querySelectorAll('.recent-item').forEach(el=>el.style.display=el.textContent.toLowerCase().includes(q)?'':'none')});
})();

// --- SERA v3: auth, real upload, edit/stop, projects/library/usage ---
let csrfTok='',abortCtrl=null,lastDocId=null;window.currentConv=localStorage.getItem('seraConv')?+localStorage.getItem('seraConv'):null;
async function getCsrf(){const r=await fetch('/api/csrf');csrfTok=(await r.json()).csrf;return csrfTok}
getCsrf();
async function api(path,opts={}){opts.headers={...(opts.headers||{}),'X-CSRF-Token':csrfTok};return fetch(path,opts)}
(function v3ui(){
 const bar=document.createElement('div');bar.className='toolbar v3bar';
 bar.innerHTML='<button id="v3Auth">👤 Login</button><button id="v3Stop">⏹ Stop</button><button id="v3Edit">✏️ Edit last</button><button id="v3Usage">📊 Usage</button><button id="v3Lib">🗂 Library</button>';
 actionPanel.appendChild(bar);
 const modal=document.createElement('div');modal.className='authmodal';modal.hidden=true;
 modal.setAttribute('role','dialog');modal.setAttribute('aria-modal','true');modal.setAttribute('aria-label','SERA AI login');
 modal.innerHTML='<div class="authcard"><div class="authhead"><h2>SERA AI</h2><button id="aClose" type="button" aria-label="Close">✕</button></div><p class="authsub">Welcome! Login chey, nee chats save avthayi.</p><div class="authtabs" role="tablist"><button id="tabLogin" type="button" class="on">Login</button><button id="tabSignup" type="button">Sign up</button></div><label id="aNameWrap" hidden>Full name<input id="aName" placeholder="Nee peru" autocomplete="name"></label><label>Email<input id="aEmail" type="email" placeholder="you@example.com" autocomplete="email" inputmode="email"></label><label>Password<input id="aPw" type="password" placeholder="Min 8 characters" autocomplete="current-password"></label><label id="aPw2Wrap" hidden>Confirm password<input id="aPw2" type="password" placeholder="Malli type chey" autocomplete="new-password"></label><button id="aShow" type="button" class="authlink">👁 Show password</button><button id="aSubmit" type="button" class="authprimary">Login</button><button id="aForgot" type="button" class="authlink">Forgot password?</button><div id="aResetBox" hidden><label>Reset token (email nunchi)<input id="aToken" autocomplete="one-time-code"></label><label>New password<input id="aNewPw" type="password" placeholder="Min 8 characters" autocomplete="new-password"></label><button id="aReset" type="button" class="authprimary">Reset password</button></div><p id="aMsg" role="alert" aria-live="polite"></p></div>';
 document.body.appendChild(modal);
 const msg=t=>modal.querySelector('#aMsg').textContent=t;
 bar.querySelector('#v3Auth').onclick=async()=>{const me=await (await fetch('/api/auth/me')).json();
  if(me.user){if(confirm('Logout '+me.user.email+'?')){await api('/api/auth/logout',{method:'POST'});clearPersonalLocal();applyAuth(null);location.reload()}}
  else{modal.hidden=false;setTimeout(()=>modal.querySelector('#aEmail').focus(),50)}};
 let authMode='login';
 const setMode=m=>{authMode=m;const su=m==='signup';modal.querySelector('#aNameWrap').hidden=!su;modal.querySelector('#aPw2Wrap').hidden=!su;modal.querySelector('#tabLogin').classList.toggle('on',!su);modal.querySelector('#tabSignup').classList.toggle('on',su);modal.querySelector('#aSubmit').textContent=su?'Create account':'Login';modal.querySelector('#aPw').autocomplete=su?'new-password':'current-password';msg('')};
 modal.querySelector('#tabLogin').onclick=()=>setMode('login');
 modal.querySelector('#tabSignup').onclick=()=>setMode('signup');
 modal.querySelector('#aClose').onclick=()=>modal.hidden=true;
 modal.addEventListener('click',e=>{if(e.target===modal)modal.hidden=true});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!modal.hidden)modal.hidden=true});
 modal.querySelector('#aForgot').addEventListener('click',()=>{modal.querySelector('#aResetBox').hidden=false});
 modal.querySelector('#aShow').onclick=e=>{const pw=modal.querySelector('#aPw'),pw2=modal.querySelector('#aPw2');
  const show=pw.type==='password';pw.type=pw2.type=show?'text':'password';e.target.textContent=show?'🙈 Hide password':'👁 Show password'};
 modal.querySelector('#aForgot').onclick=async()=>{const email=modal.querySelector('#aEmail').value.trim();
  if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)){msg('Valid email enter chey');return}
  await getCsrf();const r=await api('/api/auth/forgot',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email})});
  const d=await r.json();msg(d.message||'Account unte reset instructions vastayi.')};
 modal.querySelector('#aReset').onclick=async()=>{const token=modal.querySelector('#aToken').value.trim(),password=modal.querySelector('#aNewPw').value;
  if(!token||password.length<8){msg('Token + new password (min 8) kavali');return}
  await getCsrf();const r=await api('/api/auth/reset',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({token,password})});
  msg(r.ok?'Password reset ayindi ✅ Login chey.':'Invalid/expired token');};
 async function auth(path){const name=modal.querySelector('#aName').value.trim(),email=modal.querySelector('#aEmail').value.trim(),password=modal.querySelector('#aPw').value;
  if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)){msg('Valid email enter chey');return}
  if(password.length<8){msg('Password min 8 chars kavali');return}
  if(path.includes('signup')){if(name.length<2){msg('Name kavali');return}
   if(modal.querySelector('#aPw2').value!==password){msg('Passwords match avvatledu');return}}
  const btn=modal.querySelector('#aSubmit');btn.disabled=true;btn.textContent='Please wait…';
  try{await getCsrf();const r=await api(path,{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({name,email,password,confirm_password:modal.querySelector('#aPw2').value})});
  const d=await r.json();if(r.ok){clearPersonalLocal();msg('Welcome 💜');setTimeout(()=>location.reload(),600)}else msg(d.error||'Failed')}
  catch(e){msg('Network error. Malli try chey.')}finally{btn.disabled=false;btn.textContent=authMode==='signup'?'Create account':'Login'}}
 modal.querySelector('#aSubmit').onclick=()=>auth(authMode==='signup'?'/api/auth/signup':'/api/auth/login');
 bar.querySelector('#v3Stop').onclick=()=>{window._sendCtrl?.abort();abortCtrl?.abort();speechSynthesis?.cancel()};
 bar.querySelector('#v3Edit').onclick=()=>{if(lastUser){show('chat');input.value=lastUser;input.focus()}};
 bar.querySelector('#v3Usage').onclick=async()=>{const d=await (await fetch('/api/usage/detail')).json();show('chat');add('📊 **Usage** plan: '+d.plan+'\n'+JSON.stringify(d.usage),'bot')};
 bar.querySelector('#v3Lib').onclick=async()=>{const d=await (await fetch('/api/library')).json();show('chat');
  const row=add('🗂 **Library / Files** — Ask, Chart, Download, Delete','bot');
  if(!d.files.length)add('Files levu bro. 📎 tho PDF/DOCX/CSV/Excel upload chey.','bot');
  d.files.forEach(f=>{const div=document.createElement('div');div.className='convrow';
   const nm=document.createElement('button');nm.className='copy';nm.textContent='📄 '+f.filename;
   nm.onclick=()=>{lastDocId=f.id;input.value='doc: ';input.focus();add('**'+f.filename+'** select chesa. `doc: your question` adugu bro.','bot')};
   const ch=document.createElement('button');ch.className='copy';ch.textContent='📈 Chart';
   ch.onclick=()=>add('![chart](/api/files/'+f.id+'/chart.svg)','bot');
   const dl=document.createElement('a');dl.className='copy';dl.textContent='⬇ Download';dl.href='/api/files/'+f.id+'/download';
   const del=document.createElement('button');del.className='copy';del.textContent='🗑';
   del.onclick=async()=>{if(!confirm('Delete file?'))return;await getCsrf();await api('/api/files/'+f.id,{method:'DELETE'});div.remove()};
   div.append(nm,ch,dl,del);row.querySelector('.bubble').appendChild(div)});
  add('Saved items: '+d.saved.length,'bot')};
 const convBar=document.createElement('div');convBar.className='toolbar';
 convBar.innerHTML='<input id="convSearch" placeholder="Search chats…"><button id="convList">💬 My chats</button>';
 actionPanel.appendChild(convBar);
 convBar.querySelector('#convList').onclick=async()=>{
  const q=convBar.querySelector('#convSearch').value.trim();
  const rows=await (await fetch('/api/conversations'+(q?'?q='+encodeURIComponent(q):''))).json();
  show('chat');
  if(!rows.length){add('Chats levu bro.','bot');return}
  const row=add('**My chats** — tap title to open, ✏️ rename, 🗑 delete','bot');
  rows.slice(0,20).forEach(c=>{
   const div=document.createElement('div');div.className='convrow';
   const open=document.createElement('button');open.className='copy';open.textContent='💬 '+c.title;
   open.onclick=async()=>{const d=await (await fetch('/api/conversations/'+c.id)).json();
    window.currentConv=c.id;localStorage.setItem('seraConv',c.id);history=d.messages||[];
    localStorage.setItem('seraHistory',JSON.stringify(history.slice(-30)));chat.innerHTML='';
    history.forEach(m=>add(m.content,m.role==='user'?'user':'bot'));renderRecent()};
   const ren=document.createElement('button');ren.className='copy';ren.textContent='✏️';
   ren.onclick=async()=>{const t=prompt('New title',c.title);if(!t)return;await getCsrf();
    await api('/api/conversations/'+c.id,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({title:t})});
    open.textContent='💬 '+t};
   const del=document.createElement('button');del.className='copy';del.textContent='🗑';
   del.onclick=async()=>{if(!confirm('Delete this chat?'))return;await getCsrf();
    await api('/api/conversations/'+c.id,{method:'DELETE'});div.remove();
    if(window.currentConv===c.id){window.currentConv=null;localStorage.removeItem('seraConv')}};
   div.append(open,ren,del);row.querySelector('.bubble').appendChild(div);
  });
 };
 fetch('/api/auth/me').then(r=>r.json()).then(d=>applyAuth(d.user)).catch(()=>applyAuth(null));
 ['fileInput','fileInput2'].forEach(id=>document.getElementById(id)?.addEventListener('change',async e=>{
  const f=e.target.files[0];if(!f)return;show('chat');add('📎 Uploading **'+f.name+'**…','user');
  await getCsrf();const fd=new FormData();fd.append('file',f);
  try{const r=await api('/api/upload',{method:'POST',body:fd});const d=await r.json();
   if(r.ok){lastDocId=d.id;add(d.summary+'\n\nDocument gurinchi adagali ante: `doc: your question`','bot')}
   else add('Upload fail: '+(d.error||r.status),'bot');
  }catch(err){add('Upload fail bro, malli try chey.','bot')}
 }));
})();

// --- Mobile drawer + clean composer (ChatGPT-style structure, SERA brand) ---
(function drawerUi(){
 const drawer=document.getElementById('drawer'),scrim=document.getElementById('scrim'),ham=document.getElementById('hamburger');
 const open=()=>{drawer.classList.add('open');scrim.hidden=false;ham.setAttribute('aria-expanded','true')};
 const close=()=>{drawer.classList.remove('open');scrim.hidden=true;ham.setAttribute('aria-expanded','false')};
 document.getElementById('drawerClose')?.addEventListener('click',close);
 scrim?.addEventListener('click',close);
 document.addEventListener('keydown',e=>{if(e.key==='Escape')close()});
 drawer?.querySelectorAll('button').forEach(b=>b.addEventListener('click',close));
 document.querySelectorAll('.js-newchat').forEach(b=>b.addEventListener('click',()=>{close();document.getElementById('newChat').click()}));
 document.querySelectorAll('[data-proxy]').forEach(b=>b.addEventListener('click',()=>{close();document.getElementById(b.dataset.proxy)?.click()}));
 document.getElementById('drawerSettings')?.addEventListener('click',()=>send('help'));
 // send button appears when typing, wave button when empty
 const form=document.getElementById('form');
 const sync=()=>{form.classList.toggle('has-text',!!input.value.trim());
  input.style.height='auto';input.style.height=Math.min(input.scrollHeight,120)+'px'};
 input.addEventListener('input',sync);sync();
 form.addEventListener('submit',()=>setTimeout(sync,0));
 // voice wave: voice replies on + listen
 const wave=document.getElementById('waveBtn');
 wave?.addEventListener('click',()=>{
  voiceOn=true;const vt=document.getElementById('voiceToggle');if(vt)vt.textContent='🔊';
  wave.classList.add('listening');setTimeout(()=>wave.classList.remove('listening'),6000);
  document.querySelector('#form [data-mic]')?.click();
 });
})();

// --- Advanced: custom instructions, export/delete, shortcuts/a11y ---
(function advanced(){
 const bar=document.createElement('div');bar.className='toolbar';
 bar.innerHTML='<button id="advCustom">⚙️ Custom instructions</button><button id="advExport">⬇ Export my data</button><button id="advDelete">🗑 Delete account/data</button>';
 actionPanel.appendChild(bar);
 bar.querySelector('#advCustom').onclick=async()=>{
  const cur=await (await fetch('/api/custom-instructions')).json();
  const v=prompt('SERA ela reply ivvali? Example: short ga Tanglish lo cheppu',cur.custom_instructions||'');
  if(v===null)return;await getCsrf();
  await api('/api/custom-instructions',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({custom_instructions:v})});
  show('chat');add('⚙️ Custom instructions save chesa bro.','bot')};
 bar.querySelector('#advExport').onclick=()=>{location.href='/api/account/export'};
 bar.querySelector('#advDelete').onclick=async()=>{
  if(!confirm('Nee chats/files anni delete avthayi. Sure aa?'))return;
  const pw=prompt('Login ayunte password, guest ayunte empty vadulu')||'';
  await getCsrf();const r=await api('/api/account',{method:'DELETE',headers:{'Content-Type':'application/json'},body:JSON.stringify({password:pw})});
  const d=await r.json();show('chat');add(r.ok?'🗑 Data delete chesa bro.':('Delete fail: '+(d.error||r.status)),'bot');
  if(r.ok){history=[];window.currentConv=null;localStorage.clear()}};
 document.addEventListener('keydown',e=>{
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'){e.preventDefault();document.getElementById('newChat').click()}
  if((e.ctrlKey||e.metaKey)&&e.key==='/'){e.preventDefault();show('chat');input.focus()}
 });
 input.setAttribute('aria-label','Message SERA');chat.setAttribute('role','log');chat.setAttribute('aria-live','polite');
})();

// --- Drawer direct actions v3.3 (no hidden proxies) ---
(function drawerActions(){
 const drawer=document.getElementById('drawer'),scrim=document.getElementById('scrim'),ham=document.getElementById('hamburger');
 const close=()=>{drawer?.classList.remove('open');if(scrim)scrim.hidden=true;ham?.setAttribute('aria-expanded','false')};
 const clickId=id=>document.getElementById(id)?.click();
 const actions={
  newchat:()=>clickId('newChat'),
  home:()=>show('home'),
  chat:()=>show('chat'),
  explore:()=>show('home','explore'),
  library:()=>clickId('v3Lib'),
  history:()=>clickId('convList'),
  projects:()=>clickId('tbProject'),
  settings:()=>clickId('advCustom'),
  profile:async()=>{const r=await fetch('/api/dashboard');show('chat');
   if(r.ok){const d=await r.json();add('👤 **Dashboard**\n'+(d.user.name||'')+'\n'+d.user.email+' · '+d.user.plan+' plan\n💬 Chats: '+d.counts.conversations+' · 📁 Files: '+d.counts.files+' · 🧠 Memories: '+d.counts.memories+' · 🔖 Saved: '+d.counts.saved,'bot')}
   else add('👤 **Guest**\nYou are not logged in. Login chesthe nee chats save avthayi.','bot')},
  login:()=>clickId('v3Auth'),
  plans:()=>clickId('tbPlans'),
  usage:()=>clickId('v3Usage'),
  theme:()=>clickId('tbTheme'),
  export:()=>clickId('tbExport'),
  edit:()=>clickId('v3Edit'),
  stop:()=>{clickId('v3Stop');show('chat');add('⏹ Stopped bro.','bot')},
  memory:async()=>{show('chat');const rows=await (await fetch('/api/memories')).json();
   add('🧠 **Na memories**\n'+(rows.length?rows.map((m,i)=>(i+1)+'. '+m.text).join('\n'):'Inka memories levu bro. "Remember that ..." ani cheppu, save chestha.')+'\n\nDelete cheyali ante number cheppu: `forget 1`','bot');
   window._memRows=rows},
 };
 document.querySelectorAll('[data-action]').forEach(b=>b.addEventListener('click',e=>{
  e.preventDefault();e.stopPropagation();close();
  const fn=actions[b.dataset.action];if(fn)setTimeout(fn,60);
 }));
 // desktop sidebar library/history/settings direct
 document.querySelectorAll('.side .nav').forEach(b=>{
  if(b.textContent.includes('Library'))b.addEventListener('click',()=>setTimeout(()=>clickId('v3Lib'),60));
 });
})();


/* v4.7 keyboard: prompt sits directly above keyboard (iOS Safari visualViewport) */
(function(){
 const root=document.documentElement;
 function fit(){
  const vv=window.visualViewport;
  const h=vv?vv.height:window.innerHeight;
  const top=vv?vv.offsetTop:0;
  root.style.setProperty('--vvh',h+'px');
  root.style.setProperty('--vvt',top+'px');
  const kb=window.innerHeight-h>120;
  document.body.classList.toggle('kb-open',kb);
  const chat=document.getElementById('chat');
  if(chat&&!document.getElementById('chatView').hidden)chat.scrollTop=chat.scrollHeight;
 }
 if(window.visualViewport){
  visualViewport.addEventListener('resize',fit);
  visualViewport.addEventListener('scroll',fit);
 }
 window.addEventListener('resize',fit);
 window.addEventListener('orientationchange',()=>setTimeout(fit,250));
 document.addEventListener('focusin',e=>{
  if(e.target.matches('textarea,input'))setTimeout(fit,60);
 });
 document.addEventListener('focusout',()=>setTimeout(fit,60));
 fit();
})();
