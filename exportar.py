"""Serialização glTF 2.0 binária e VRM 1.0. Não requer extensões do Blender."""
import json,struct,numpy as np
def build(bones,parts,arms,atlas):
    data=bytearray()
    d=dict(asset={'version':'2.0','generator':'Eclipse Carmesim • Oficina 01'},buffers=[],bufferViews=[],accessors=[],nodes=[],materials=[],meshes=[],scenes=[dict(nodes=[])],scene=0,extensionsUsed=['KHR_materials_unlit','VRMC_vrm'])
    def store(name,value):
        i=len(d[name]);d[name].append(value);return i
    def acc(arr,kind='VEC3',code=5126,mm=False,norm=False):
        a=np.ascontiguousarray(arr,dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[code])
        while len(data)%4:data.append(0)
        i=store('bufferViews',dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes))
        if kind!='MAT4':d['bufferViews'][i]['target']=34963 if kind=='SCALAR' else 34962
        data.extend(a.tobytes())
        fields=dict(bufferView=i,componentType=code,count=len(a),type=kind)
        if norm:fields['normalized']=True
        if mm:fields.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        return store('accessors',fields)
    def pose(P,s):
        v=P.copy()
        v[...,0]=s*(19.6+148-P[...,1])
        v[...,1]=148+s*P[...,0]-19.6
        return v
    joints=list(bones);ib=[]
    for name,(pos,parent) in bones.items():
        if name in arms:pos=pose(pos,arms[name])
        shift=pos.copy()*.01
        if parent:
            pp=bones[parent][0]
            shift-=(pose(pp,arms[parent]) if parent in arms else pp)*.01
        j=store('nodes',dict(name=name,translation=shift.tolist()))
        if not parent:d['scenes'][0]['nodes'].append(j)
        else:d['nodes'][joints.index(parent)].setdefault('children',[]).append(j)
        mat=np.eye(4);mat[:3,3]=-pos*.01;ib.append(mat.T.ravel())
    d['skins']=[dict(name='Eclipse',inverseBindMatrices=acc(ib,'MAT4'),skeleton=0,joints=list(range(len(joints))))]
    binds={};total=0
    tex={};d.update(images=[],textures=[])
    for group,chunks in parts.items():
        pp,cc,bb,mm,ff=zip(*chunks);P=np.concatenate(pp);C=np.concatenate(cc)
        F=np.concatenate([f+offset for f,offset in zip(ff,np.cumsum([0]+list(map(len,pp))))])
        keys=sorted(set(k for m in mm for k in m))
        offset={name:np.concatenate([m.get(name,np.zeros_like(p)) for p,m in zip(pp,mm)]) for name in keys}
        B=sum((list(b) for b in bb),[])
        ji=[];we=[]
        for b in B:
            a,l,t=(b,b,0) if type(b)==str else b
            if t>=1:a=l;t=0
            ji.append([joints.index(a),joints.index(l) if a!=l and t>0 else 0,0,0]);we.append([1-t,t,0,0] if a!=l else [1,0,0,0])
        if group.startswith('Braco'):
            s=1 if group.endswith('left') else -1
            for k,V in offset.items():offset[k]=pose(P+V,s)-pose(P,s)
            P=pose(P,s)
        weights=[]
        for name in keys:
            w=1 if name in ['Recolher','Ocultar'] else 0
            if w:
                P=P+offset[name];offset[name]*=-1
            weights.append(0.)
        keys2=['Eclipse' if k in ('Recolher','Ocultar') else k for k in keys]
        V=P[F];fn=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);N=np.zeros_like(P)
        for k in range(3):np.add.at(N,F[:,k],fn)
        norm=np.linalg.norm(N,axis=1)
        N/=np.maximum(norm,1e-12)[:,None];N[norm<1e-11]=[0,0,1]
        clr=np.clip(C/255,0,1);clr=np.where(clr>.04045,((clr+.055)/1.055)**2.4,clr/12.92)
        index=acc(F.flatten(),'SCALAR',5125 if len(P)>65535 else 5123)
        attrs=dict(POSITION=acc(P*.01,mm=True),NORMAL=acc(N),COLOR_0=acc(np.rint(65535*np.column_stack([clr,np.ones(len(clr))])),'VEC4',5123,norm=True),JOINTS_0=acc(ji,'VEC4',5121),WEIGHTS_0=acc(we,'VEC4'))
        # Dark overlay is toggled with a VRM material bind.
        alpha=0 if group.startswith('Esclera') else 1
        ma=dict(name=group,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,alpha],metallicFactor=0,roughnessFactor=.85),extensions={'KHR_materials_unlit':{}})
        if not alpha:ma['alphaMode']='BLEND'
        from materiais import mapa,textura
        name,uv=mapa(group,P,pp)
        if group in atlas:name,uv=group,atlas[group][1]
        if name:
            if name not in tex:
                image=atlas[name][0] if name in atlas else textura(name)
                while len(data)%4:data.append(0)
                i=store('bufferViews',dict(buffer=0,byteOffset=len(data),byteLength=len(image)))
                data.extend(image)
                tex[name]=store('textures',dict(source=store('images',dict(name=name,mimeType='image/png',bufferView=i))))
            attrs['TEXCOORD_0']=acc(uv,'VEC2')
            ma['pbrMetallicRoughness']['baseColorTexture']=dict(index=tex[name])
        m=store('materials',ma)
        pr=dict(attributes=attrs,indices=index,material=m)
        mesh=dict(name=group,primitives=[pr])
        if keys:
            pr['targets']=[dict(POSITION=acc(offset[name]*.01,mm=True)) for name in keys]
            mesh.update(weights=weights,extras=dict(targetNames=keys2))
        meshid=store('meshes',mesh);node=store('nodes',dict(name=group,mesh=meshid,skin=0))
        d['scenes'][0]['nodes'].append(node)
        for j,name in enumerate(keys2):
            if name=='Impulso':continue
            binds.setdefault(name,[]).append(dict(node=node,index=j,weight=1.))
        total+=len(F)
    presets={k:dict(morphTargetBinds=v) for k,v in binds.items() if k not in ['Eclipse','browLeft','browRight']}
    presets['blink']=dict(morphTargetBinds=binds['blinkLeft']+binds['blinkRight'])
    for k,v in [('ih',.34),('ee',.48),('oh',.78)]:
        presets[k]=dict(morphTargetBinds=[{**b,'weight':v} for b in binds['aa']]+(binds['ou'] if k=='oh' else []))
    custom={k:dict(morphTargetBinds=v) for k,v in binds.items() if k in ['Eclipse','browLeft','browRight']}
    custom['Eclipse']['materialColorBinds']=[dict(material=i,type='color',targetValue=[1,1,1,1]) for i,ma in enumerate(d['materials']) if ma['name'].startswith('Esclera')]
    meta=dict(name='Eclipse Carmesim',version='0.3.0',authors=['DanAaz1'],licenseUrl='https://vrm.dev/licenses/1.0/',avatarPermission='onlyAuthor',commercialUsage='personalProfit',allowRedistribution=False,modification='allowModification')
    human={k:{'node':j} for j,k in enumerate(joints) if not k.endswith(('Drop','Fringe','Bang','Chain','Tail','Tip')) and not k.startswith('Lock')}
    d['extensions']={'VRMC_vrm':dict(specVersion='1.0',meta=meta,humanoid=dict(humanBones=human),expressions=dict(preset=presets,custom=custom),lookAt={'type':'expression','offsetFromHeadBone':[0,.07,.07]})}
    springs=[]
    for j,n in enumerate(joints):
        if not n.endswith('Tip'):continue
        root=n[:-3];idx=joints.index(root)
        st,drag=(2.5,.47) if root.endswith('Tail') else (1.18,.34) if root.endswith('Drop') else (2.18,.51) if root=='Bang' else (1.82,.43)
        if root.startswith('Lock'):
            st,drag=1.61+.15*int(root[-1]),.37+.023*int(root[-1])
        spring=dict(name=root,joints=[dict(node=a,hitRadius=.003,stiffness=st,gravityPower=.125,gravityDir=dict(x=0,y=-1,z=0),dragForce=drag) for a in (idx,j)])
        if root.startswith('Lock') or root.endswith('Fringe') or root=='Bang':spring['colliderGroups']=[0]
        springs.append(spring)
    d['extensionsUsed'].append('VRMC_springBone')
    d['extensions']['VRMC_springBone']=dict(specVersion='1.0',springs=springs,
        colliders=[dict(node=joints.index('head'),shape=dict(sphere=dict(offset=dict(x=0,y=.084,z=-.003),radius=.074)))],
        colliderGroups=[dict(name='Crânio',colliders=[0])])
    while len(data)%4:data.append(0)
    d['buffers']=[dict(byteLength=len(data))]
    js=json.dumps(d,separators=(',',':'),allow_nan=False).encode()
    js+=b' '*(-len(js)%4)
    with open('Eclipse.vrm','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(data)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
    print(len(joints),'ossos',len(parts),'objetos',total,'triângulos',len(data),'bytes')

