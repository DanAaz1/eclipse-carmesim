import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const {sin,cos,abs,max,min,exp}=Math, clamp=(x,a=0,b=1)=>min(b,max(a,x));
const smooth=x=>(x=clamp(x),x*x*(3-2*x));
const v=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
const speed=(a,b,rate,dt)=>a+(b-a)*(1-exp(-rate*dt));
class Mola{
 constructor(k,c,lim){Object.assign(this,{k,c,lim,x:0,w:0,prev:0})}
 passo(input,dt){
  const n=Math.ceil(dt*120),h=dt/n;
  const delta=input-this.prev;this.prev=input;
  // A força é aplicada em subpassos, com o mesmo deslocamento a 30 ou 60 Hz.
  const a=clamp(delta/dt,-8,8);
  this.w-=a*6.9*dt;
  for(let i=0;i<n;i++){this.w-=(this.k*this.x+this.c*this.w)*h; this.x=clamp(this.x+this.w*h,-this.lim,this.lim);if(abs(this.x)>=this.lim&&this.w*this.x>0)this.w=0}
  return this.x;
 }
}
export const base=()=>({rx:0,ry:0,rz:0,x:0,y:0,zoom:1,aa:0,ou:0,blinkLeft:0,blinkRight:0,browLeft:0,browRight:0,happy:0,angry:0,surprised:0,gx:0,gy:0,tf:0,aura:0,mao:{},quadro:0,yaw:0});
function luz(cor,tam){
 const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d'),d=g.createRadialGradient(64,64,0,64,64,64);
 for(const [a,b] of [[0,1],[.13,.66],[.4,.21],[.75,.045],[1,0]])d.addColorStop(a,'rgba(255,255,255,'+b+')');
 g.fillStyle=d;g.fillRect(0,0,128,128);const m=new T.SpriteMaterial({map:new T.CanvasTexture(c),color:cor,depthWrite:false,blending:T.AdditiveBlending});
 const p=new T.Sprite(m);p.scale.set(tam,tam,1);return p
}
function fumaca(){
 const sh=new T.ShaderMaterial({uniforms:{time:{value:0},f:{value:0}},transparent:true,depthWrite:false,side:T.DoubleSide,
 vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec2 p;uniform float time,f;
 float rand(vec2 p){return fract(sin(dot(p,vec2(9.312,42.73)))*4375.764);}
 float noise(vec2 p){vec2 i=floor(p),r=fract(p);r=r*r*(3.-2.*r);
 return mix(mix(rand(i),rand(i+vec2(1,0)),r.x),mix(rand(i+vec2(0,1)),rand(i+1.),r.x),r.y);}
 float fb(vec2 x){float a=0.,b=.56;for(int i=0;i<5;i++){a+=b*noise(x);x=mat2(1.87,.92,-.92,1.87)*x+.64;b*=.52;}return a;}
 void main(){vec2 q=p*vec2(8.,10.)-vec2(0.,time*.44);
 float m=fb(q+fb(q+time*.29)*3.4);
 float r=length((p-vec2(.5,.51))*vec2(2.,2.1));
 float wave=abs(abs(p.x-.5)-(.19+.033*sin(p.y*38.+time*1.13)+.037*sin(19.*p.y-time*.83)+.012*(m-.5)));
 float w=1.-smoothstep(.0,.085,wave);
 float a=(1.-smoothstep(.44,.98,r))*smoothstep(.39,.731,m)*(.41+.59*w);
 gl_FragColor=vec4(mix(vec3(.035,.022,.068),vec3(.29,.059,.107),smoothstep(.68,.93,m)),a*f);}
 `});const ob=new T.Mesh(new T.PlaneGeometry(1.21,1.3),sh);ob.position.set(0,1.47,-.255);return ob
}
export async function criar(canvas) {
 const gl=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:true});
 gl.setPixelRatio(Math.min(2,devicePixelRatio));gl.setClearColor(0,0);
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.1,10);
 const root=new T.Group(),model=(await new GLTFLoader().loadAsync(window.embutido||'./Eclipse.vrm')).scene;
 scene.add(root);root.add(model);
 const b={},meshes=[];model.traverse(o=>{
  if(o.isBone)b[o.name]=o;
  if(!o.isMesh)return;
  o.frustumCulled=false;meshes.push(o);
  if(o.name.startsWith('Esclera')){o.material.depthWrite=false;o.renderOrder=2}
  if(o.name==='Marca'){o.material.transparent=true;o.material.depthWrite=false;o.renderOrder=3
   o.material.userData.phase={value:0};
   o.material.onBeforeCompile=shader=>{
    shader.uniforms.fase=o.material.userData.phase;
    shader.vertexShader='varying float altura;\n'+shader.vertexShader.replace('#include <morphtarget_vertex>','#include <morphtarget_vertex>\n altura=transformed.y;');
    shader.fragmentShader='uniform float fase; varying float altura;\n'+shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n diffuseColor.a*=1.-smoothstep(1.56+fase*.225,1.594+fase*.225,altura);');
   }
  }
 });
 const head=b.head,lights=[];
 for(const s of [-1,1]){
  let o=luz(0xff0019,.076);o.scale.y=.055;o.position.set(.035*s,.069,.097);head.add(o);lights.push(o)
  o=luz(0xff0824,.079);o.position.set(.075*s,.149,.115);head.add(o);lights.push(o)
 }
 let gem=luz(0xff0b1e,.113);gem.position.set(0,.017,.065);b.neck.add(gem);
 const fog=fumaca();scene.add(fog);fog.position.y=1.48;
 const ember=new T.InstancedMesh(new T.OctahedronGeometry(1),new T.MeshBasicMaterial({color:0xff3229,transparent:true,depthWrite:false}),128);
 ember.frustumCulled=false;scene.add(ember);const temp=new T.Object3D();
 let lagX=new Mola(116,10,.119),lagY=new Mola(137,11,.078),ear=new Mola(81,6,.35),coat=new Mola(55,9,.105),chain=new Mola(169,12,.057);
 const locks=Array.from({length:6},(_,i)=>new Mola(71+11*i,8+i*.63,.15));
 const sides=[new Mola(105,9.85,.127),new Mola(96,9.27,.132)];
 let lastTf=0;
 const filt=base(),hands={},target=v(),elbow=v(),wr=v(),X=v(1,0,0),q1=new T.Quaternion(),q2=q1.clone(),q3=q1.clone();
 function handPose(s,key,hand,z,dt,tf){
   const u=b[key+'UpperArm'],l=b[key+'LowerArm'],w=b[key+'Hand'];
   let h=hands[key]??={mix:0,pos:v(.28*s,1.23,.28),curl:Array(5).fill(.11),rot:0,spread:0};
   h.mix=speed(h.mix,hand?1:0,14,dt);
   if(hand){
    h.pos.lerp(v(hand.x,hand.y,hand.z),1-exp(-18*dt));
    h.rot=speed(h.rot,hand.rot,15,dt);h.spread=speed(h.spread,hand.spread,12,dt)
   }
   const baseAng=-s*(1.451-.12*tf);u.rotation.set(0,0,baseAng);l.rotation.set(0,0,0);w.rotation.set(.742+tf*.93,-s*.105*tf,0);
   if(h.mix>.002){
    // Two-link IK with a downward, outward elbow pole and limited reach.
    const origin=v(.196*s,1.48,0);target.copy(h.pos).sub(origin);
    const d=clamp(target.length(),.125,.58),along=(.32**2-.27**2+d*d)/(2*d);
    target.normalize();let pole=v(s*.44,-1,-.35);pole.addScaledVector(target,-target.dot(pole)).normalize();
    elbow.copy(target).multiplyScalar(along).addScaledVector(pole,Math.sqrt(max(0,.32**2-along*along)));
    wr.copy(target).multiplyScalar(d).sub(elbow).normalize();
    X.set(s,0,0);
    q1.setFromUnitVectors(X,elbow.normalize());
    q2.setFromUnitVectors(X,wr);
    q3.copy(q1).invert().multiply(q2);
    u.quaternion.slerp(q1,h.mix);l.quaternion.slerp(q3,h.mix);
    let palm=new T.Quaternion().setFromEuler(new T.Euler(-1.39,0,s*1.571+h.rot,'ZXY'));
    q3.copy(q2).invert().multiply(palm);w.quaternion.slerp(q3,h.mix)
   }
   ;['Thumb','Index','Middle','Ring','Little'].forEach((f,i)=>{
    let a=h.curl[i]=speed(h.curl[i],hand?hand.curl[i]:.014,17,dt);
    (i?['Proximal','Intermediate','Distal']:['Metacarpal','Proximal','Distal']).forEach((n,j)=>{
     const finger=b[key+f+n];
     finger.rotation.z=-s*a*(i?[.83,1.08,.71]:[.26,.49,.51])[j];
     finger.rotation.y=j===0?s*(i?i-2.39:-1.6)*(.134*h.spread*h.mix+.082*tf):0;
    })
   })
   b[key+'Foot'].rotation.y=.21*s
 }
 let lastWidth=0,lastHeight=0;
 function frame(t,dt,state,instant=false) {
  dt=clamp(dt,.0001,.08);
  const width=canvas.clientWidth,height=canvas.clientHeight;if(!width||!height)return;
  if(lastWidth!==width||lastHeight!==height){gl.setSize(width,height,false);lastWidth=width;lastHeight=height}
  for(let k of Object.keys(filt))if(typeof state[k]==='number'){
    filt[k]=instant?state[k]:speed(filt[k],state[k],k.startsWith('blink')?41:k==='tf'?4.25:k==='aa'?21:k==='quadro'?9:14,dt)
  }
  const o=filt,tf=smooth(o.tf),fx=max(tf,o.aura),breath=sin(t*1.66);
  let size=T.MathUtils.lerp(.474,2.025,o.quadro)/clamp(o.zoom,.7,1.46);
  size=max(size,(.32+.5*o.quadro)*height/width);
  cam.position.set(0,1.648-.717*o.quadro,4);
  cam.top=size/2;cam.bottom=-size/2;cam.right=size*width/height/2;cam.left=-cam.right;cam.updateProjectionMatrix();
  model.rotation.y=o.yaw;
  root.position.set(o.x,o.y+.0019*breath,0);
  b.chest.rotation.set(.005*breath,.103*o.ry,-.051*o.x);
  b.upperChest.scale.y=1+.009*breath;
  b.neck.rotation.set(.226*o.rx,.19*o.ry,.18*o.rz);
  head.rotation.set(.78*o.rx+.006*sin(2.1*t),.732*o.ry+.009*sin(t*1.52),.81*o.rz+.009*cos(t*1.03),'YXZ');
  const dx=lagX.passo(o.ry+o.rz+o.yaw+o.x*3.6,dt),dy=lagY.passo(o.rx+o.y*5,dt);
  const drop=ear.passo(o.rz+o.x*5+.34*o.ry,dt),tail=coat.passo(o.x*3+o.yaw+.28*o.ry,dt);
  const lift=clamp((tf-lastTf)*.055/dt,-.05,.057);lastTf=tf;
  b.Bang.rotation.set(clamp(dy-lift,-.071,.028),dx*.79,.65*dx+.011*sin(t*2));
  locks.forEach((spring,i)=>{
    const a=1+i*.85,m=spring.passo(o.ry+o.yaw+o.rx*cos(a)+o.rz*sin(a)+.51*tf*sin(a),dt);
    b['Lock'+i].rotation.set(.51*m*cos(a)+.018*sin(t*2.4+i),m,.84*m*sin(a))
  });
  for(const [s,k] of [[-1,'right'],[1,'left']]){
    b[k+'Drop'].rotation.set(-dy*.57,0,-o.rz*.72+drop+.026*sin(t*2.2+s));
    const swing=sides[+(s>0)].passo(o.ry+o.yaw+.67*o.rz+.3*s*o.rx+.24*tf*s,dt);
    b[k+'Fringe'].rotation.set(clamp(.76*dy-.35*lift,-.081,.031),swing*.71,swing*.59+sin(t*2.3+s)*.018);
    b[k+'Tail'].rotation.set(-.016-.022*sin(t*1.55+s)-tf*.057,tail,.4*tail+s*.012*sin(t*1.44));
    handPose(s,k,state.mao?.[k],o.ry,dt,tf)
  }
  b.Chain.rotation.z=chain.passo(o.x*5+o.rz,dt)+.003*breath;
  const face={...o,happy:clamp(o.happy+.46*tf),aa:max(o.aa,tf*.13),lookLeft:max(o.gx,0),lookRight:max(-o.gx,0),lookUp:max(o.gy,0),lookDown:max(-o.gy,0)};
  face.ou*=1-.47*face.aa;
  face.happy*=1-.52*face.ou;
  const blink=max(face.blinkLeft,face.blinkRight);face.surprised*=1-blink;
  for(const m of meshes){
    let mat=m.material,n=m.name;
    if(n.startsWith('Esclera'))mat.opacity=smooth((tf-.27)/.58);
    if(n==='Marca'){m.visible=tf>.21;mat.opacity=smooth((tf-.21)/.49);mat.userData.phase.value=tf}
    if(n==='Chifres')m.visible=tf>.015;
    if(n==='Cabelo')mat.color.setRGB(1.002,.99-.033*tf,1-.018*tf);
    if(n.startsWith('Iris'))mat.color.setRGB(1.03+.85*tf,1,1);
    if(n==='Rubi'||n==='Garganta')mat.color.setRGB(1+.048*tf,1,1);
    if(m.morphTargetDictionary)for(let [k,i] of Object.entries(m.morphTargetDictionary)){
     let value=k==='Eclipse'?(n==='Marca'?1:tf):(face[k]||0);
     if(k==='Impulso')value=4*tf*(1-tf);
     if(n==='Cabelo')value=tf*(1+.55*(1-tf));
     if(k.startsWith('look'))value*=1-(n.endsWith('left')?face.blinkLeft:face.blinkRight);
     m.morphTargetInfluences[i]=value
    }
  }
  gem.material.opacity=.035+.251*fx+.19*sin(tf*Math.PI)+.032*breath;
  lights.forEach((l,i)=>l.material.opacity=fx*(.355+sin(t*3)*.065)*(i%2?.65:1-clamp(i===0?o.blinkRight:o.blinkLeft)));
  fog.visible=ember.visible=fx>.005;fog.material.uniforms.f.value=fx;fog.material.uniforms.time.value=t;
  if(fog.visible){
   for(let i=0;i<ember.count;i++){
    let h=(i*.618+t*(.133+.056*sin(i)))%1,x=(i%2?1:-1)*(.152+.29*(.5+.5*sin(i*84.4))+.054*sin(t*1.38+i*31));
    temp.position.set(x,1.145+.88*h,.26*sin(i*2.41));temp.rotation.z=-x*1.3+.46*sin(t+i);
    temp.scale.set(.00116,.0048,.001).multiplyScalar(sin(h*Math.PI)*(.9+.62*sin(i)));
    temp.updateMatrix();ember.setMatrixAt(i,temp.matrix)
   }
   ember.material.opacity=fx;ember.instanceMatrix.needsUpdate=true
  }
  gl.render(scene,cam)
 }
 return {frame,b,model,gl}
}
