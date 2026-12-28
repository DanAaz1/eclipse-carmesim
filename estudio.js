import {criar,base} from './palco.js';
import {Captura} from './captura.js';
import {Voz} from './voz.js';
const $=id=>document.getElementById(id),ui=(id,fn)=>$(id).onclick=fn;
const demo=location.protocol==='file:'||!!window.embutido,obs=!demo&&new URLSearchParams(location.search).has('obs');
document.body.classList.toggle('demo',demo);document.body.classList.toggle('obs',obs);
const say=t=>$('estado').textContent=t;
let modo=0,emote='',yaw=0,pitch=0,full=0,auto=false,zoom=1,test=-10,last=performance.now(),sent=0,lastClick=null,bgUrl=null,remote=base(),seen=0,online=true;
const cam=new Captura(),mic=new Voz(),main=$('scene'),canvas=$('canvas');
function phase(value){
 modo=value;
 $('phase').value=Math.round(modo*100);
 $('value').textContent=$('phase').value+'%';
 $('tf').textContent=modo>=.5?'Voltar à forma normal':'Ativar transformação';$('tf').setAttribute('aria-pressed',String(modo>=.5));main.classList.toggle('red',modo>=.5)
}
function eclipse(){phase(modo<.5?1:0)}
$('phase').oninput=e=>phase(e.target.valueAsNumber/100);
ui('tf',eclipse);
for(const id of ['happy','angry','surprised'])ui(id,()=>{
 emote=emote===id?'':id;
 for(let key of ['happy','angry','surprised'])$(key).setAttribute('aria-pressed',String(key===emote))
});
const angles=[0,-Math.PI/2,0,Math.PI,0,-Math.PI*.219];
function view(i){
 if(i!==4){yaw=angles[i];pitch=0;full=+(i===2||i===3);auto=false;zoom=1}else auto=!auto;
 document.querySelectorAll('#views button').forEach(b=>b.classList.toggle('on',+b.dataset.v===i&&(i!==4||auto)))
}
document.querySelectorAll('#views button').forEach(b=>b.onclick=()=>view(+b.dataset.v));
ui('reset',()=>{view(0);if(emote)$(emote).click();test=-10});
ui('wind',()=>{view(0);test=performance.now()/1e3});
canvas.onpointerdown=e=>{lastClick=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId);auto=false};
canvas.onpointermove=e=>{if(lastClick!==null){yaw+=(e.clientX-lastClick[0])*.009;pitch=Math.min(.42,Math.max(-.42,pitch+.005*(e.clientY-lastClick[1])));lastClick=[e.clientX,e.clientY]}};
canvas.onlostpointercapture=canvas.onpointerup=()=>lastClick=null;
canvas.onwheel=e=>{e.preventDefault();zoom=Math.min(1.4,Math.max(.72,zoom*Math.exp(-e.deltaY*.001)))};
ui('full',async()=>{try{await document.documentElement.requestFullscreen()}catch{}document.body.classList.add('clean')});
document.onfullscreenchange=()=>document.body.classList.toggle('clean',!!document.fullscreenElement);
canvas.ondblclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else document.body.classList.remove('clean')};
const keys={tf:'KeyT',happy:'Digit1',angry:'Digit2',surprised:'Digit3',cal:'KeyC',wind:'KeyV',reset:'KeyR',full:'KeyF'};
for(let [id,key] of Object.entries(keys)){
 if(demo&&id==='cal')continue;
 let line=document.createElement('label'),input=document.createElement('input');input.className='key';input.readOnly=true;
 try{keys[id]=localStorage.getItem('tecla_'+id)||key}catch{}
 input.value=keys[id];input.onkeydown=e=>{
  e.preventDefault();if(e.code==='Escape'){input.blur();return}
  if(Object.values(keys).includes(e.code))return;
  input.value=keys[id]=e.code;try{localStorage.setItem('tecla_'+id,e.code)}catch{}input.blur()
 };
 line.textContent=id==='full'?'Tela cheia':$(id).textContent;line.append(input);$('keys').append(line)
}
window.onkeydown=e=>{
 if(e.code==='Escape')document.body.classList.remove('clean');
 if(e.repeat||e.altKey||e.ctrlKey||e.metaKey||/INPUT|SELECT/.test(e.target.tagName)||obs)return;
 const key=Object.keys(keys).find(k=>keys[k]===e.code);if(key)$(key).click()
};
$('background').onchange=e=>{main.style.background=e.target.value;document.body.style.background=e.target.value==='transparent'?'transparent':''};
$('bg').onchange=e=>{if(e.target.files[0]){if(bgUrl)URL.revokeObjectURL(bgUrl);bgUrl=URL.createObjectURL(e.target.files[0]);main.style.background='center / cover url('+bgUrl+')'}};
ui('obs',async()=>{const url=location.origin+'/?obs';try{await navigator.clipboard.writeText(url);say('URL copiada para o OBS. '+url)}catch{say(url)}});
async function devices(){
 const list=await navigator.mediaDevices?.enumerateDevices()||[];
 for(const [k,kind] of [['camera','videoinput'],['micro','audioinput']]){
  const sel=$(k),prev=sel.value;sel.length=1;
  for(let item of list.filter(d=>d.kind===kind&&d.deviceId))sel.add(new Option(item.label||'Dispositivo '+sel.length,item.deviceId));
  sel.value=[...sel.options].some(o=>o.value===prev)?prev:''
 }
}
if(!demo&&!obs){devices().catch(()=>{});navigator.mediaDevices?.addEventListener('devicechange',()=>devices().catch(()=>{}))}
function refresh(){
 $('cal').disabled=!cam.active;$('start').textContent=cam.active?'Parar câmera':'Ligar câmera';
 $('listen').textContent=mic.active?'Parar microfone':'Ligar microfone';
 $('camera').disabled=$('hands').disabled=cam.active;$('micro').disabled=mic.active;
 say((cam.active?'Câmera ativa':'Câmera desligada')+' · '+(mic.active?'Microfone ativo':'Microfone desligado'))
}
async function toggle(obj,btn,start){
 $(btn).disabled=true;say('Configurando dispositivo local…');
 try{
  if(obj.active)obj.stop();else await start();
  if(!mic.active){$('vol').value=0;$('train').textContent='Ensinar comando de voz';$('command').textContent='Padrões de voz apagados ao desligar o microfone.'}
  refresh();devices().catch(()=>{})
 }catch(e){obj.stop();refresh();say('Falha de captura. Confira a permissão e o dispositivo. '+e.message)}finally{$(btn).disabled=false}
}
ui('start',()=>toggle(cam,'start',()=>cam.start($('camera').value,$('hands').checked)));
ui('listen',()=>toggle(mic,'listen',()=>mic.start($('micro').value)));
ui('cal',()=>say(cam.calibrar()?'Rosto neutro calibrado.':'Olhe de frente para a câmera e tente de novo.'));
ui('train',()=>{
 if(!mic.active)return say('Ligue o microfone antes de ensinar a frase.');
 mic.learn();$('command').textContent=mic.training?'Diga “Eclipse Carmesim” três vezes com pausas de um segundo.':'Comando desligado e padrões apagados.';
 $('train').textContent=mic.training?'Esquecer comando':'Ensinar comando de voz'
});
window.addEventListener('pagehide',()=>{cam.stop();mic.stop();if(bgUrl)URL.revokeObjectURL(bgUrl)});
async function begin(){
 const stage=await criar(canvas);
 $('wait').hidden=true;
 if(demo)say('Prévia 3D local • use T para transformar e V para testar o cabelo.');
 if(obs){
  let sse=new EventSource('/obs');sse.onmessage=e=>{remote=JSON.parse(e.data);seen=performance.now()}
 }
 let pending=false;
 function animate(now){
  requestAnimationFrame(animate);
  const dt=(now-last)*.001,t=now*.001;last=now;
  if(obs){stage.frame(t,dt,now-seen<1800?remote:base());return}
  let live={};
  try{live=cam.tick(now,+$('sens').value,eclipse)}catch(e){cam.stop();refresh();say('Captura interrompida. '+e.message)}
  const o=Object.assign(base(),live);
  let [amp,round]=mic.tick(now,+$('gain').value,$('monitor').checked,$('demon').checked?+$('amount').value:0,eclipse,msg=>$('command').textContent=msg);
  $('vol').value=amp;
  o.aa=Math.max(o.aa,amp*.95);o.ou=Math.max(o.ou,round);
  if(!cam.raw)o.blinkLeft=o.blinkRight=Math.exp(-(((t%4.31-2.6)/.072)**2));
  if(emote){o[emote]=1;if(emote==='surprised'){o.aa=Math.max(.58,o.aa);o.ou=Math.max(.54,o.ou)}}
  if(auto)yaw+=dt*.62;
  let u=t-test;
  if(u>=0&&u<4){o.ry=.84*Math.sin(u*3.14)*Math.sin(u*.785);o.rz=.16*Math.sin(6.28*u);o.rx=.162*Math.sin(4.71*u)}
  o.rx=Math.min(.43,Math.max(-.43,o.rx+pitch));o.zoom*=zoom;o.yaw=yaw;o.tf=.5-Math.sin(Math.asin(1-2*modo)/3);o.quadro=full;
  stage.frame(t,dt,o);
  if(!demo&&online&&!pending&&now-sent>=33){
   sent=now;pending=true;
   fetch('/pose',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(o)}).then(r=>{if(!r.ok)online=false}).catch(()=>{online=false}).finally(()=>pending=false)
  }
 }
 requestAnimationFrame(animate)
}
begin().catch(e=>{$('wait').textContent='Falha ao carregar. Use um navegador com WebGL 2. '+e.message;console.error(e)})
