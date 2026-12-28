import assert from 'node:assert/strict';
import fs from 'node:fs';
import validator from 'gltf-validator';
import {rosto,mao} from './captura.js';
import {distancia} from './voz.js';
const bytes=fs.readFileSync('Eclipse.vrm'), meta=JSON.parse(bytes.subarray(20,20+bytes.readUInt32LE(12)).toString());
const {issues}=await validator.validateBytes(new Uint8Array(bytes));
assert.equal(issues.numErrors+issues.numWarnings,0);
const vrm=meta.extensions.VRMC_vrm;
assert.equal(meta.skins[0].joints.length,80);
assert.equal(meta.extensions.VRMC_springBone.springs.length,14);
assert(vrm.expressions.custom.Eclipse.morphTargetBinds.length>=5);
for(let n of ['left','right'])for(let finger of ['Index','Middle','Ring','Little','Thumb'])assert(vrm.humanoid.humanBones[n+finger+'Distal']);
const f={x:.5,y:.5,scale:.1,eyeBlinkLeft:.81,jawOpen:.5,browDownRight:.8,mouthSmileLeft:.8};
const pose=rosto(f,{x:.5,y:.5,scale:.11},1);
assert.equal(pose.blinkRight,0);assert.equal(pose.blinkLeft,1);
assert(pose.aa>.7&&pose.angry>.4&&pose.happy>.4&&pose.zoom<1);
let p=Array.from({length:21},(_,i)=>({x:i*.01,y:0,z:0}));
assert.equal(mao(p,p,'left').horns,false);
for(const j of [9,13]){
 p[j+2]={...p[j+2],x:p[j+1].x,y:.01};
 p[j+3]={...p[j+3],x:p[j].x,y:.01}
}
assert(mao(p,p,'right').horns);
assert.equal(distancia([[1,0],[0,1]],[[1,0],[0,1]]),0);
assert(distancia([[1,0],[1,0]],[[0,1],[0,1]])>.25);
console.log('OK • glTF, rig, transformação, dedos, calibração, gesto e distância de voz');
// A correção intermediária dos chifres não pode substituir o alvo do VRM.
const springs=meta.extensions.VRMC_springBone;
assert.equal(Object.keys(vrm.humanoid.humanBones).length,52);
assert.equal(Object.keys(vrm.expressions.preset).length+Object.keys(vrm.expressions.custom).length,18);
assert.equal(springs.colliders[0].node,vrm.humanoid.humanBones.head.node);
assert.equal(springs.springs.filter(s=>s.colliderGroups?.includes(0)).length,9);
const transform=vrm.expressions.custom.Eclipse;
assert.equal(transform.materialColorBinds.length,2);
for (const bind of transform.morphTargetBinds) {
 const mesh=meta.meshes[meta.nodes[bind.node].mesh];
 assert.equal(mesh.extras.targetNames[bind.index],'Eclipse');
}
assert(transform.morphTargetBinds.some(b=>meta.nodes[b.node].name==='Chifres'));
for(const side of ['left','right']){
 const target=meta.meshes.find(m=>m.name==='Iris_'+side).extras.targetNames;
 assert(target.includes(side==='left'?'blinkLeft':'blinkRight'));
 assert(!target.includes(side==='left'?'blinkRight':'blinkLeft'));
 for(const dir of ['Up','Down','Left','Right'])assert(target.includes('look'+dir));
}
const facial=meta.images.find(i=>i.name==='Rosto');
const offset=28+bytes.readUInt32LE(12)+meta.bufferViews[facial.bufferView].byteOffset;
assert.equal(bytes.readUInt32BE(offset+16),1536);
assert.equal(bytes.readUInt32BE(offset+20),1024);
console.log('OK • textura facial, colisão do crânio, alvos dos chifres e controles dos olhos');
