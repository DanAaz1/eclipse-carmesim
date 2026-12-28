import {FilesetResolver, FaceLandmarker, HandLandmarker} from '@mediapipe/tasks-vision';
import {Euler,Matrix4,Vector3} from 'three';
const clip=(x,lo=0,hi=1)=>Math.min(hi,Math.max(lo,x)),vec=q=>new Vector3(q.x,q.y,q.z);
function medidas(resultado){
 let pts=resultado.faceLandmarks[0],mat=resultado.facialTransformationMatrixes?.[0];
 if(!pts||!mat)return null;
 let rot=new Euler().setFromRotationMatrix(new Matrix4().fromArray(mat.data),'YXZ');
 let a=pts[33],b=pts[263],scale=Math.hypot(a.x-b.x,a.y-b.y);
 let curves=Object.fromEntries(resultado.faceBlendshapes[0].categories.map(c=>[c.categoryName,c.score]));
 return {...curves,x:(a.x+b.x)/2,y:(a.y+b.y)/2,scale,rx:rot.x,ry:rot.y,rz:rot.z}
}
export function rosto(f,n,s){
 const delta=k=>((f[k]||0)-(n[k]||0))*s, d=k=>clip(delta(k)),avg=k=>.5*(d(k+'Left')+d(k+'Right'));
 return {rx:clip(delta('rx'),-.43,.43),ry:clip(-delta('ry'),-.83,.83),rz:clip(-delta('rz'),-.46,.46),
 x:clip(-delta('x')*.57,-.145,.145),y:clip(-delta('y')*.31,-.075,.075),
 zoom:clip(1+s*.71*(f.scale/Math.max(.035,n.scale)-1),.78,1.24),
 blinkLeft:clip((d('eyeBlinkLeft')-.034)*1.74),blinkRight:clip((d('eyeBlinkRight')-.034)*1.74),
 happy:clip(avg('mouthSmile')*1.53),angry:clip(avg('browDown')*1.56+avg('noseSneer')*.47),
 surprised:clip(.87*d('browInnerUp')+1.18*avg('eyeWide')),
 browLeft:d('browOuterUpLeft'),browRight:d('browOuterUpRight'),
 aa:clip(1.62*d('jawOpen')-.55*d('mouthClose')),ou:clip(1.31*d('mouthPucker')+d('mouthFunnel')),
 gx:clip((delta('eyeLookInLeft')+delta('eyeLookOutRight')-delta('eyeLookOutLeft')-delta('eyeLookInRight'))*1.51,-1,1),
 gy:clip((avg('eyeLookUp')-avg('eyeLookDown'))*2.2,-1,1)}
}
export function mao(p,l,name){
 let m=l.map(vec),curl=[];
 for(let a of [1,5,9,13,17]){
  let u=m[a+1].clone().sub(m[a]),v=m[a+2].clone().sub(m[a+1]),w=m[a+3].clone().sub(m[a+2]);
  curl.push(clip((u.angleTo(v)+v.angleTo(w)-.19)/2.12))
 }
 const spread=clip((m[8].distanceTo(m[20])/Math.max(.012,m[5].distanceTo(m[17]))-.99)/1.3);
 const x=.5-p[0].x,horns=curl[1]<.27&&curl[2]>.53&&curl[3]>.53&&curl[4]<.3;
 const victory=curl[1]<.33&&curl[2]<.33&&curl[3]>.51&&curl[4]>.51;
 return {x:clip(x*.98,-.54,.54),y:clip(1.94-p[0].y*.88,1.01,1.91),z:clip(.37-.54*Math.hypot(p[0].x-p[9].x,p[0].y-p[9].y),.14,.39),
 rot:clip(Math.atan2(p[9].x-p[0].x,p[0].y-p[9].y),-1.65,1.65),spread,curl,horns,victory}
}
export class Captura {
 constructor(){this.video=document.createElement('video');this.video.muted=true;this.video.playsInline=true;this.stop()}
 async start(id,hands){
  this.stop();
  this.stream=await navigator.mediaDevices.getUserMedia({audio:false,video:{deviceId:id?{exact:id}:undefined,width:{ideal:640},height:{ideal:480},frameRate:{ideal:30}}});
  this.video.srcObject=this.stream;await this.video.play();
  let wasm=await FilesetResolver.forVisionTasks('.');
  this.face=await FaceLandmarker.createFromOptions(wasm,{baseOptions:{modelAssetPath:'./face.task'},runningMode:'VIDEO',numFaces:1,outputFaceBlendshapes:true,outputFacialTransformationMatrixes:true});
  if(hands)this.hand=await HandLandmarker.createFromOptions(wasm,{baseOptions:{modelAssetPath:'./hand.task'},runningMode:'VIDEO',numHands:2});
  this.active=true
 }
 stop(){
  this.active=false;this.stream?.getTracks().forEach(t=>t.stop());this.video.srcObject=null;
  this.face?.close();this.hand?.close();this.hand=this.face=this.stream=null;this.neutral=this.raw=null;
  this.lastH=this.lastF=this.since=this.cool=0;this.maos={};this.pose={};this.blocked=false
 }
 calibrar(){if(this.raw)this.neutral=this.raw;return !!this.raw}
 tick(t,s,transform){
  if(!this.active||this.video.readyState<2)return {};
  if(t-this.lastF>=34){
   this.lastF=t;
   this.raw=medidas(this.face.detectForVideo(this.video,t));
   if(this.raw){this.neutral??=this.raw;this.pose=rosto(this.raw,this.neutral,s)}
   else this.pose={}
  }
  if(this.hand&&t-this.lastH>66){
   this.lastH=t;this.maos={};
   let r=this.hand.detectForVideo(this.video,t);
   r.landmarks.forEach((v,i)=>{
    const key=r.handedness[i][0].categoryName==='Left'?'right':'left';
    this.maos[key]=mao(v,r.worldLandmarks[i],key)
   });
   if(Object.values(this.maos).some(h=>h.horns)){
    this.since||=t;
    if(!this.blocked&&t-this.since>650&&t>this.cool){transform();this.blocked=true;this.cool=t+1800}
   }else{this.since=0;this.blocked=false}
  }
  return {...this.pose,mao:this.maos,aura:+Object.values(this.maos).some(h=>h.victory)}
 }
}
