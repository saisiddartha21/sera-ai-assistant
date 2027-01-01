const chat=document.getElementById('chat'),form=document.getElementById('form'),input=document.getElementById('input');
function add(text,who){const d=document.createElement('div');d.className='msg '+who;d.textContent=text;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;}
add("Hello! I'm SERA 🤖 Type 'help', tap a chip, or use the mic to talk to me.",'bot');
async function send(message){
  add(message,'user');
  try{
    const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message})});
    const data=await r.json(); add(data.reply||'No reply.','bot');
    if('speechSynthesis' in window && window.seraVoice) speechSynthesis.speak(new SpeechSynthesisUtterance(data.reply));
  }catch(e){add('Server error — is Flask running?','bot');}
}
form.addEventListener('submit',e=>{e.preventDefault();const m=input.value.trim();if(!m)return;input.value='';send(m);});
document.querySelectorAll('.chips button').forEach(b=>b.onclick=()=>send(b.dataset.msg));
document.getElementById('theme').onclick=()=>document.body.classList.toggle('dark');
const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
document.getElementById('mic').onclick=()=>{
  if(!SR){add('Voice input is not supported in this browser. Try Chrome.','bot');return;}
  const rec=new SR();rec.lang='en-IN';window.seraVoice=true;
  rec.onresult=e=>{input.value=e.results[0][0].transcript;form.requestSubmit();};
  rec.onerror=()=>add('Could not hear that, please try again.','bot');
  rec.start();add('🎤 Listening…','bot');
};
