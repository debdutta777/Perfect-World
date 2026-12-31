"""Cycles look at the neighbours and streets: blender -b --python town.py -- names(comma) of cams"""
import sys,os,json,math
sys.dont_write_bytecode=True
R='D:/PWWork/worktrees/w-renew/Tools/Art'; sys.path.insert(0,R+'/blender')
import bpy,pwkit
from mathutils import Vector,Matrix
import kit_landmark_lib as lib
pwkit.reset(); sc=bpy.context.scene
import kit_mahakaran_site as site, kit_mahakaran_around as ar
want=sys.argv[sys.argv.index('--')+1].split(',')
import time; T0=time.time()
A=lib.Work('around')
only=os.environ.get('B')
if only:
    F=ar.footprints; ar.footprints=lambda:{k:v for k,v in F().items() if k in [int(x) for x in only.split(',')]+[238,188,114,270,199]}
ar.build(A); S=lib.Work('site'); M={}
P=site.ground(lambda n,far=False:M.setdefault(n,lib.Mesh(far))); site.lamps(S,P)
for w in (A,S):
    for n,m in w.sections.items():
        if m.f: m.object('S_'+n)
for n,m in M.items(): m.object('G_'+n)
import kit_landmark_posthouse as post, kit_mahakaran_trees as kt
W=lib.Work('posthouse'); post.build(W); at=Matrix.Translation((*ar.POST_AT,0))
for n,m in W.sections.items():
    if m.f: m.object('H_'+n).matrix_world=at
L=site.layout(P,None); T={}
for n in {r[0] for r in L}:
    p=pwkit.Part('SM_'+n,seed=3); {**site.PLANTS,**kt.GREEN,**kt.TREES}[n](p); o=p.join(); T[n]=o.data; bpy.data.objects.remove(o)
data={}
for w in (A,S,W):
    for n in w.used():
        if n in data: continue
        x=lib.Mesh(); lib.PARTS[n](x); o=x.object('P_'+n); data[n]=o.data; bpy.data.objects.remove(o)
print("PIECES",len(data),round(time.time()-T0),flush=True)
for w in (A,S,W):
    for k,(n,m,_) in enumerate(w.items):
        o=bpy.data.objects.new(f"{w.name}{k}",data[n]); o.matrix_world=(at@m if w is W else m); sc.collection.objects.link(o)
for k,(n,x,y,z,yaw,sc_) in enumerate(L):
    o=bpy.data.objects.new(f"L{k}",T[n]); o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Scale(sc_,4); sc.collection.objects.link(o)
print("LINKED",round(time.time()-T0),flush=True); rows={}
for f in os.listdir(R):
    if f.startswith('surfaces') and f.endswith('.json'):
        for r in json.load(open(R+'/'+f,encoding='utf-8'))['surfaces']: rows[r['id']]=r
lin=lambda c:(c/255/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4)
for m in bpy.data.materials:
    r=rows.get(m.name)
    if not r: print('NO ROW',m.name); continue
    if r.get('kind')=='leaf' or r['id'].startswith(('renew_bark','trees_')): m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*[lin(v) for v in r.get('tint',[90,80,70])],1); continue
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*[lin(v) for v in r.get('tint',[120]*3)],1); b.inputs['Roughness'].default_value=.6
    g=nt.nodes.new('ShaderNodeNewGeometry'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,0,1,1); x=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(g.outputs['Backfacing'],x.inputs[0]); nt.links.new(b.outputs[0],x.inputs[1]); nt.links.new(e.outputs[0],x.inputs[2]); nt.links.new(x.outputs[0],nt.nodes['Material Output'].inputs[0])
s=bpy.data.lights.new('s','SUN'); s.energy=4; so=bpy.data.objects.new('s',s); sc.collection.objects.link(so); so.rotation_euler=(math.radians(48),0,math.radians(-36))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.65,.95,1)
C=dict(top=((0,-60,330),(0,-59,0),22),top2=((40,-150,150),(40,-149,0),20),yard=((104,-90,1.7),(68,-130,3),18),garden=((-20,-46,1.7),(-60,-70,4),20),post=((-147,-116,1.7),(-195,-72,22),18),corner=((85,-62,25),(120,-80,0),20),church=((113,-88,1.65),(133,-42,16),20),cside=((168,-60,1.7),(140,-28,14),18),red=((-119,-2,1.7),(-172,44,20),18),tower=((-110,-60,14),(-180,70,34),24),west=((70,-20,85),(-120,-60,0),24),east=((-150,-120,80),(90,-70,5),24),phones=((-28,-92,2.2),(-70,-235,13),24),bank=((96,-160,1.7),(112,-225,20),17),rail=((-4.5,-28.3,1.6),(9,-36,1),28),nb=((-122,46,1.7),(-90,140,10),20),eastn=((158,-52,1.7),(172,30,10),20))
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.cycles.max_bounces=3
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.render.resolution_x,sc.render.resolution_y=1300,760; sc.render.image_settings.file_format='JPEG'; sc.view_settings.view_transform='AgX'
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co; c.clip_end=2000
for n in want:
    a,l,f=C[n]; c.lens=f; co.location=a; co.rotation_euler=(Vector(l)-Vector(a)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'D:/PWWork/mahakaran/s5/town_{n}.jpg'; bpy.ops.render.render(write_still=True); print('SEEN',n,flush=True)
os._exit(0)
