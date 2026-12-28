"""blender -b -P blender.py • cena com chaves de forma animadas e duas câmeras."""
import bpy as b, os, tempfile, shutil
from mathutils import Quaternion,Vector
from math import sin
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
with tempfile.TemporaryDirectory() as d:
    path=os.path.join(d,'Eclipse.glb')
    shutil.copyfile('Eclipse.vrm',path)
    b.ops.import_scene.gltf(filepath=path,bone_heuristic='BLENDER')
rig=b.data.objects['Eclipse']
rig.show_in_front=False
rig.data.display_type='STICK'
rig.data.show_names=False
def turn(n,axis,ang):
    pb=rig.pose.bones[n]
    q=pb.bone.matrix_local.to_quaternion()
    pb.rotation_mode='QUATERNION'
    pb.rotation_quaternion=q.inverted()@Quaternion(axis,ang)@q
for s,side in [(-1,'right'),(1,'left')]:
    turn(side+'UpperArm',(0,-1,0),-1.451*s)
    turn(side+'Foot',(0,0,1),.17*s)
    turn(side+'Hand',(1,0,0),.742)
sc.frame_end=144
sc.render.fps=30
for frame,label in [(1,'Normal'),(30,'Pulso'),(48,'Transição'),(74,'Eclipse'),(112,'Voltar')]:
    sc.timeline_markers.new(label,frame=frame)
def key(a,prop,seq):
    for f,v in seq:
        setattr(a,prop,v)
        a.keyframe_insert(data_path=prop,frame=f)
tf=[(1,0),(32,0),(53,.65),(72,1),(107,1),(138,0),(144,0)]
for o in sc.objects:
    if o.type!='MESH':continue
    if not o.active_material:o.hide_render=True;continue
    nodes=o.active_material.node_tree
    if o.name.startswith('Esclera'):
        # Explicit alpha controlled by the same timeline as the horns.
        nodes.nodes.clear()
        attrs=nodes.nodes.new('ShaderNodeVertexColor')
        attrs.layer_name=o.data.color_attributes[0].name
        src=nodes.nodes.new('ShaderNodeEmission')
        trans=nodes.nodes.new('ShaderNodeBsdfTransparent')
        mx=nodes.nodes.new('ShaderNodeMixShader')
        out=nodes.nodes.new('ShaderNodeOutputMaterial')
        for i,n in enumerate([attrs,src,trans,mx,out]):n.location=(220*i,50*(i%2))
        nodes.links.new(attrs.outputs[0],src.inputs[0])
        nodes.links.new(trans.outputs[0],mx.inputs[1])
        nodes.links.new(src.outputs[0],mx.inputs[2])
        nodes.links.new(mx.outputs[0],out.inputs[0])
        key(mx.inputs[0],'default_value',[(1,0),(39,0),(57,1),(113,1),(135,0)])
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks:
            if k.name=='Eclipse':key(k,'value',tf)
            if k.name=='Impulso':key(k,'value',[(1,0),(32,0),(49,1),(72,0),(107,0),(122,1),(138,0),(144,0)])
            if k.name=='happy':key(k,'value',[(f,v*.82) for f,v in tf])
            if k.name=='aa':key(k,'value',[(f,v*.135) for f,v in tf])
            if k.name.startswith('blink'):key(k,'value',[(1,0),(29,0),(37,1),(43,1),(51,0),(142,0)])
for f in range(1,146,3):
    for name,axis,v in [('head',(0,0,1),-.18*sin((f-1)*.043)),('Bang',(1,0,0),.021*sin(f*.092)),('leftFringe',(0,0,1),.023*sin(.085*f+.41)),('rightFringe',(0,0,1),.029*sin(.103*f+.78)),*[('Lock'+str(i),(0,1,0),.035*sin(f*.076+i*.42)) for i in range(6)],('rightDrop',(0,1,0),.083*sin(.168*f)),('leftDrop',(0,1,0),.073*sin(.168*f+.32))]:
        turn(name,axis,v)
        rig.pose.bones[name].keyframe_insert('rotation_quaternion',frame=f)
sc.world=b.data.worlds.new('Estúdio')
sc.world.color=(.09,.082,.126)
sc.render.engine='CYCLES'
sc.cycles.samples=5;sc.cycles.use_denoising=False
sc.render.resolution_x=sc.render.resolution_y=1080
sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard'
for n,y,h in [('Corpo inteiro',.925,1.98),('Busto',1.648,.458)]:
    cam=b.data.cameras.new(n)
    cam.type='ORTHO';cam.ortho_scale=h
    ob=b.data.objects.new(n,cam)
    sc.collection.objects.link(ob);ob.location=(0,-4,y);ob.rotation_euler=(1.570796327,0,0)
    sc.camera=ob
sc.frame_set(1)
b.ops.object.select_all(action='DESELECT')
for a in b.context.screen.areas:
    if a.type=='VIEW_3D':
        v=a.spaces.active;v.overlay.show_overlays=False
        v.region_3d.view_perspective='CAMERA'
        v.shading.type='MATERIAL'
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Eclipse.blend'),compress=True)

