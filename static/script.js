document.querySelectorAll('.logo-img').forEach(i=>i.src=window.SERA_LOGO);
const chat=document.getElementById('chat'),input=document.getElementById('input');
let clientId=localStorage.getItem('seraClient');if(!clientId){clientId='c'+Math.random().toString(36).slice(2)+Date.now().toString(36);localStorage.setItem('seraClient',clientId)}
let history=JSON.parse(localStorage.getItem('seraHistory')||'[]'),voiceOn=false,lastUser='';
const esc=s=>s.replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const md=s=>esc(s).replace(/```(\w*)\n([\s\S]*?)```/g,'<pre><code>$2</code></pre>').replace(/`([^`]+)`/g,'<code>$1</code>').replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>');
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
async function send(message,regen){
 show('chat');lastUser=message;
 if(!regen){add(message,'user');history.push({role:'user',content:message})}
 const t=add('','bot');t.querySelector('.bubble').innerHTML='<span class="typing"><i></i><i></i><i></i></span>';
 for(let a=0;a<3;a++){
  try{
   const ctrl=new AbortController();setTimeout(()=>ctrl.abort(),45000);
   const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message,history:history.slice(-8),client:clientId}),signal:ctrl.signal});
   const d=await r.json();t.remove();const reply=d.reply||'Reply raledu bro, malli try chey.';
   add(reply,'bot');history.push({role:'assistant',content:reply});
   localStorage.setItem('seraHistory',JSON.stringify(history.slice(-30)));renderRecent();
   if(voiceOn&&'speechSynthesis' in window)speechSynthesis.speak(new SpeechSynthesisUtterance(reply.replace(/[*`#]/g,'')));
   return;
  }catch(e){if(a<2){t.querySelector('.bubble').textContent='⏳ Server waking up… retry chesthunna';await new Promise(s=>setTimeout(s,4000))}}
 }
 t.remove();add('Server slow ga undi bro 😅 30 seconds tarvata malli "hi" pampu!','bot');
}
document.getElementById('heroForm').addEventListener('submit',e=>{e.preventDefault();const v=document.getElementById('heroInput').value.trim();if(v){document.getElementById('heroInput').value='';send(v)}});
document.getElementById('form').addEventListener('submit',e=>{e.preventDefault();const v=input.value.trim();if(v){input.value='';send(v)}});
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();document.getElementById('form').requestSubmit()}});
document.getElementById('searchInput')?.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.value.trim())send(e.target.value.trim())});
document.querySelectorAll('[data-msg]').forEach(b=>b.addEventListener('click',()=>send(b.dataset.msg)));
document.getElementById('newChat').onclick=()=>{history=[];localStorage.removeItem('seraHistory');chat.innerHTML='';welcome();renderRecent();show('chat')};
document.getElementById('historyBtn').onclick=()=>show('home','recent');
document.getElementById('settingsBtn').onclick=()=>send('help');
document.getElementById('profileBtn').onclick=()=>send('Who are you?');
document.getElementById('voiceToggle').onclick=e=>{voiceOn=!voiceOn;e.target.textContent=voiceOn?'🔊':'🔇';if(!voiceOn)speechSynthesis.cancel()};
['fileInput','fileInput2'].forEach(id=>document.getElementById(id)?.addEventListener('change',e=>{
 const f=e.target.files[0];if(f)send('I attached a file named '+f.name+'. What can you do with attachments?');
}));
const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
document.querySelectorAll('[data-mic]').forEach(b=>b.onclick=()=>{
 if(!SR){send('Voice input not supported');return}
 const rec=new SR();rec.lang='en-IN';rec.onresult=e=>send(e.results[0][0].transcript);
 rec.onerror=()=>add('Vinapadaledu bro, malli try chey 🎤','bot');show('chat');rec.start();add('🎤 Listening… matladu bro','bot');
});
function welcome(){add("Hi Siddhu! 👋 Nenu **SERA AI** ✨\nCoding, doubts, tasks, general questions — anything adugu bro! Tanglish lo kuda matladagalanu 💜",'bot')}
async function ping(){try{const r=await fetch('/api/health');const d=await r.json();
 document.getElementById('statusText').textContent='● Online · v'+(d.version||'2');
}catch(e){document.getElementById('statusText').textContent='● Waking server…'}}
ping();welcome();renderRecent();
