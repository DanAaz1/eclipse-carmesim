const max=Math.max,min=Math.min, clip=x=>min(1,max(0,x));
// Distância temporal entre sequências de bandas espectrais normalizadas.
export function distancia(a,b){
 const n=a.length,m=b.length;if(!m||!n||n>m*1.85||m>n*1.85)return Infinity;
 let v=Array(m+1).fill(Infinity);v[0]=0;
 for(let i=1;i<=n;i++){
  const w=Array(m+1).fill(Infinity);
  for(let j=1;j<=m;j++){
   let d=1-a[i-1].reduce((s,k,l)=>s+k*b[j-1][l],0);
   w[j]=d+min(v[j]+.043,w[j-1]+.043,v[j-1])
  }
  v=w
 }
 return v[m]/max(m,n)
}
export class Voz{
 constructor(){this.stop()}
 async start(id){
  this.stop();this.mix=undefined;this.ctx=new AudioContext();const c=this.ctx;await c.resume();
  this.stream=await navigator.mediaDevices.getUserMedia({audio:{deviceId:id?{exact:id}:undefined,echoCancellation:true,noiseSuppression:true},video:false});
  const src=c.createMediaStreamSource(this.stream);
  this.a=c.createAnalyser();this.a.fftSize=1024;this.a.smoothingTimeConstant=.54;src.connect(this.a);
  this.time=new Float32Array(1024);this.freq=new Float32Array(512);
  await c.audioWorklet.addModule('./grave.js');
  this.effect=new AudioWorkletNode(c,'grave',{outputChannelCount:[1]});this.out=c.createGain();this.out.gain.value=0;
  const comp=c.createDynamicsCompressor();src.connect(this.effect).connect(comp).connect(this.out).connect(c.destination);this.active=true
 }
 stop(){
  this.stream?.getTracks().forEach(t=>t.stop());this.ctx?.close();this.stream=this.ctx=null;this.active=false;
  this.command=false;this.training=false;this.templates=[];this.seq=[];this.silent=0;this.next=0;this.cool=0
 }
 learn(){if(!this.active)return;this.seq=[];this.templates=[];this.training=!this.command&&!this.training;this.command=false}
 tick(t,gain,monitor,mix,trigger,msg){
  if(!this.active)return [0,0];
  if(this.mix!==mix){this.mix=mix;this.effect.port.postMessage(mix)}
  this.out.gain.setTargetAtTime(monitor?.76:0,this.ctx.currentTime,.025);
  this.a.getFloatTimeDomainData(this.time);this.a.getFloatFrequencyData(this.freq);
  let rms=Math.sqrt(this.time.reduce((s,x)=>s+x*x,0)/this.time.length);
  let volume=clip((rms-.008)*10.7*gain);
  const hz=this.ctx.sampleRate/1024;
  let energy=0,centroid=0;
  for(let i=1;i<Math.min(500,5200/hz);i++){let g=10**(this.freq[i]/20);centroid+=i*hz*g;energy+=g}
  let round=clip((1550-centroid/max(.00001,energy))/1200)*volume;
  if(t>this.next&&(this.training||this.command)){
   this.next=t+26;
   if(volume>.075){
    let b=[];
    for(let j=0;j<16;j++){
     let a=Math.round(105*1.285**j/hz),z=max(a+1,Math.round(105*1.285**(j+1)/hz));
     let val=-93;
     for(let h=a;h<z;h++)val=max(this.freq[h],val);
     b.push(val)
    }
    const avg=b.reduce((s,k)=>s+k,0)/16;b=b.map(x=>x-avg);let d=Math.hypot(...b)||1;
    if(this.seq.length<80)this.seq.push(b.map(x=>x/d));
    this.silent=0
   }else if(++this.silent>=5&&this.seq.length){
    const q=this.seq;this.seq=[];
    if(q.length>6&&q.length<76){
     if(this.training){
      this.templates.push(q);msg('Amostra '+this.templates.length+' de 3. Repita a mesma frase após uma pausa.');
      if(this.templates.length===3){this.command=true;this.training=false;msg('Comando ativado. Repita a frase isoladamente para transformar.')}
     }else if(t>this.cool&&this.templates.filter(v=>distancia(q,v)<.23).length>=2){
      trigger();this.cool=t+2000
     }
    }
   }
  }
  return [volume,round]
 }
}
