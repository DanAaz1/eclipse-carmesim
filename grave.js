// Mudança de altura por duas janelas de atraso com sobreposição.
class Grave extends AudioWorkletProcessor{
 constructor(){
  super();this.ring=new Float32Array(16384);this.pos=0;this.phase=0;this.mix=0;this.port.onmessage=e=>this.mix=Number(e.data)
 }
 read(phase){
  const p=this.pos-5-phase*sampleRate*.059,j=Math.floor(p),t=p-j;
  return this.ring[j&16383]*(1-t)+this.ring[(j+1)&16383]*t
 }
 process(inputs,outputs){
  let out=outputs[0][0],src=inputs[0][0];
  if(!src)return true;
  for(let i=0;i<out.length;i++){
   const x=src[i],p=this.phase;
   this.ring[this.pos]=x;
   const w=.5-.5*Math.cos(2*Math.PI*p),low=this.read(p)*w+this.read((p+.5)%1)*(1-w);
   out[i]=(1-this.mix)*x+this.mix*Math.tanh(low*1.43+.16*this.ring[(this.pos-Math.round(.091*sampleRate))&16383]);
   this.pos=(this.pos+1)&16383;this.phase=(p+(.13+.22*this.mix)/(.059*sampleRate))%1
  }
  return true
 }
}
registerProcessor('grave',Grave)
