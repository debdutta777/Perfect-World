"""Quick Cycles look at plants or models: blender -b --python see.py -- out.jpg name[,name] [cam x y z] [look x y z] lens"""
import sys,os,json,math,time
sys.dont_write_bytecode=True
R='D:/PWWork/worktrees/w-renew/Tools/Art'; sys.path.insert(0,R+'/blender')
import bpy,pwkit
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out,names=a[0],a[1].split(',')
cam=[float(x) for x in a[2:5]]; look=[float(x) for x in a[5:8]]; lens=float(a[8]); gap=float(a[9]) if len(a)>9 else 14
pwkit.reset(); sc=bpy.context.scene
import kit_mahakaran_trees as kt
x=0
for n in names:
    t=time.time(); p=pwkit.Part('SM_mahakaran_'+n,seed=3); {**kt.TREES,**kt.GREEN}[n](p); ob=p.join(); ob.location.x=x; x+=gap
    c=[v.co for v in ob.data.vertices]; print('MADE',n,round(time.time()-t,1),'s tris',sum(len(q.vertices)-2 for q in ob.data.polygons),[round(min(v[i] for v in c),1) for i in range(3)],[round(max(v[i] for v in c),1) for i in range(3)],flush=True)
rows={}
for f in os.listdir(R):
    if f.startswith('surfaces') and f.endswith('.json'):
        for r in json.load(open(R+'/'+f,encoding='utf-8'))['surfaces']: rows[r['id']]=r
lin=lambda c:(c/255/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4)
for m in bpy.data.materials:
    r=rows.get(m.name)
    if not r: print('NO ROW',m.name); continue
    b=m.node_tree.nodes['Principled BSDF']; col=[lin(v) for v in r.get('tint',[120,120,120])]
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=.6
    if r.get('kind')=='leaf':
        nt=m.node_tree; tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(min(1,col[0]*1.6),min(1,col[1]*1.7),col[2]*.6,1)
        mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.4; o=nt.nodes['Material Output']
        nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
bpy.ops.mesh.primitive_plane_add(size=300); g=bpy.data.materials.new('g'); g.use_nodes=True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.12,.05,1); bpy.context.object.data.materials.append(g)
s=bpy.data.lights.new('s','SUN'); s.energy=4.5; s.angle=.01; so=bpy.data.objects.new('s',s); sc.collection.objects.link(so); so.rotation_euler=(math.radians(48),0,math.radians(35))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.62,.95,1)
c=bpy.data.cameras.new('c'); c.lens=lens; co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); co.location=cam; co.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6
P=bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type='OPTIX'; P.get_devices()
for d in P.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.view_settings.view_transform='AgX'; sc.render.resolution_x,sc.render.resolution_y=1500,800
sc.render.image_settings.file_format='JPEG'; sc.render.filepath=out; bpy.ops.render.render(write_still=True); print('SEEN',out,flush=True); sys.stdout.flush(); os._exit(0)
