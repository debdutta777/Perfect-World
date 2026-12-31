"""Blender check pictures of the secretariat from the solved photo cameras. blender -b --factory-startup --python preview.py -- names scale samples"""
import faulthandler; faulthandler.dump_traceback_later(40,repeat=True)
import sys,json,math,os,time
sys.dont_write_bytecode=True
R='D:/PWWork/worktrees/w-renew/Tools/Art'
sys.path.insert(0,R+'/blender')
import bpy, pwkit
from mathutils import Matrix,Vector
import kit_landmark_lib as lib
a=sys.argv[sys.argv.index('--')+1:]; names=a[0].split(','); scale=float(a[1]); samples=int(a[2])
t=time.time()
import pickle
def cached(n):
    m=lib.Mesh(); f='D:/PWWork/mahakaran/pre/'+n+'.pkl'
    slow=n.startswith(('figure','lion','lions'))
    if slow and os.path.exists(f):
        m.__dict__.update(pickle.load(open(f,'rb'))); return m
    lib.PARTS[n](m)
    if slow: pickle.dump({k:v for k,v in m.__dict__.items() if k in ('v','f','m','uv','smooth','fm','mats') or isinstance(v,(list,dict))},open(f,'wb'))
    return m
pwkit.reset()
import kit_landmark_secretariat as sec
w=lib.Work('secretariat'); sec.build(w)
for q in w.doors:
    w.items+=[(q['art'],q['m'],''),(q['art'],q['m']@Matrix.Translation((2*q['leaf'],0,0))@Matrix.Rotation(math.pi,4,'Z'),'')]
objs=[m.object('SM_'+s) for s,m in w.sections.items() if m.f]
own=sum(len(o.data.polygons) for o in objs); drawn=0
sc=bpy.context.scene; data={}
for n in w.used():
    m=cached(n); o=m.object('P_'+n); data[n]=o.data; sc.collection.objects.unlink(o)
cnt={}
for n,m,_ in w.items:
    o=bpy.data.objects.new(n,data[n]); o.matrix_world=m; sc.collection.objects.link(o); cnt[n]=cnt.get(n,0)+1
tri=lambda me: sum(len(p.vertices)-2 for p in me.polygons)
print('BUILT',round(time.time()-t),'s own',own,'instances',len(w.items),'drawn',sum(tri(data[n])*c for n,c in cnt.items()))
print('HEAVY',sorted(((tri(data[n])*c,n,c) for n,c in cnt.items()),reverse=True)[:12])
tint={}
for f in os.listdir(R):
    if f.startswith('surfaces'):
        for s in json.load(open(R+'/'+f,encoding='utf-8'))['surfaces']:
            if s.get('tint'): tint[s['id']]=s['tint']
lin=lambda c:(c/255/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4)
for m in bpy.data.materials:
    n=m.name.replace('PW_','').replace('M_','')
    k=next((k for k in tint if k==n or n.endswith(k)),None)
    if not k: print('NO TINT',m.name); 
    c=[lin(x) for x in tint.get(k,[255,0,255])]
    m.use_nodes=True; b=m.node_tree.nodes.get('Principled BSDF')
    if b: b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.7
    m.diffuse_color=(*c,1)
rows={}
for f in os.listdir(R):
    if f.startswith('surfaces'):
        for r in json.load(open(R+'/'+f,encoding='utf-8'))['surfaces']: rows[r['id']]=r
TEXED=0
for m in bpy.data.materials:
    r=next((r for i,r in rows.items() if m.name.replace('PW_','').replace('M_','')==i),None)
    if not r or not r.get('set') or not os.path.exists(f"D:/PWWork/artlab/tex/T_{r['set']}_BC.png"): continue
    T=f"D:/PWWork/artlab/tex/T_{r['set']}"; mean=json.load(open(T+'.json'))['mean_linear']; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new
    uv=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/r['tile_m'],)*3
    nt.links.new(uv.outputs['UV' if r['scalars'].get('UseMeshUV',1) else 'Object'],mp.inputs[0])
    tx=N('ShaderNodeTexImage'); tx.image=bpy.data.images.load(T+'_BC.png',check_existing=True); nt.links.new(mp.outputs[0],tx.inputs[0])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.clamp_result=False
    nt.links.new(tx.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*[lin(c)/k for c,k in zip(r['tint'],mean)],1); nt.links.new(x.outputs[2],b.inputs['Base Color'])
    tx=N('ShaderNodeTexImage'); tx.image=bpy.data.images.load(T+'_N.png',check_existing=True); tx.image.colorspace_settings.name='Non-Color'; nt.links.new(mp.outputs[0],tx.inputs[0])
    n=N('ShaderNodeNormalMap'); n.inputs[0].default_value=r['scalars'].get('NormalStrength',1); nt.links.new(tx.outputs[0],n.inputs[1]); nt.links.new(n.outputs[0],b.inputs['Normal']); TEXED+=1
print('TEXED',TEXED)
S=json.load(open('D:/PWWork/mahakaran/solve.json'))
west=Vector((-103.61,39.83,0)); d=Vector((207.21,-79.65,0)).normalized()
F=Matrix.Translation(west)@Matrix(((d.x,-d.y,0,0),(d.y,d.x,0,0),(0,0,1,0),(0,0,0,1)))
bpy.ops.mesh.primitive_plane_add(size=900,location=(0,0,-.02)); g=bpy.data.materials.new('g'); g.use_nodes=True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.12,.12,.12,1); bpy.context.object.data.materials.append(g)
sun=bpy.data.lights.new('s','SUN'); sun.energy=4; sun.angle=.02; so=bpy.data.objects.new('s',sun); sc.collection.objects.link(so)
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.45,.6,.85,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.8
sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for x in p.devices: x.use=x.type=='OPTIX'
sc.cycles.device='GPU'; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
SUN=dict(p05=(250,18),p13=(200,60),p12=(215,38),p11=(215,38),p01=(215,30),p04=(230,40))
extra=dict(door=((108.5,-3.2,1.7),(111.3,.9,1.7),20),igate=((129,76.5,1.7),(125.6,70.6,2.4),20),cdoor=((123.5,19.5,1.7),(126.9,14,1.9),20),back=((60,-160,70),(111,40,8),28),front=((111,-110,6),(111,0,12),26),plan=((111,-60,120),(111,30,0),20),court=((75,30,14),(62,14,10),20),wing=((70,-6,1.7),(60,7,9),20),wbal=((63,2.2,13.6),(82,8.5,13.4),24),rear=((150,140,40),(111,60,8),24),gate=((111,105,3),(108,66,7),22),north=((150,112,14),(90,60,9),22),esid=((262,30,9),(222,22,10),22),wall2=((36,5.5,1.7),(31,7.5,2.9),24),rgate2=((140,79.5,1.7),(125,71,5.5),18),wpav=((-13,-9,6),(0,6,10),26),g6x=((-60,-40,1.7),(-6,8,12),24),wside=((-62,40,6),(-14,16,12),22),rgate=((133,83,1.7),(124.5,71,4),17),rg2=((126,90,6),(126,71,5),18),pass_=((125.0,69.4,1.7),(126,40,3),18),crt=((132,30,1.7),(118,58,8),18),inner=((38,-4,8),(30,6,14),20))
for n in names:
    cam=bpy.data.cameras.new(n); co=bpy.data.objects.new(n,cam); sc.collection.objects.link(co); cam.clip_end=2000; cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36
    if n in S['cams']:
        c=S['cams'][n]; y,pi,r=(math.radians(c[k]) for k in('yaw','pitch','roll'))
        fw=Vector((math.cos(pi)*math.cos(y),math.cos(pi)*math.sin(y),math.sin(pi))); ri=Vector((math.sin(y),-math.cos(y),0)); up=ri.cross(fw)
        R2=ri*math.cos(r)+up*math.sin(r); U2=up*math.cos(r)-ri*math.sin(r)
        M=Matrix.Translation((c['x'],7.5-c['y'],c['z']))@Matrix((( R2.x,U2.x,-fw.x,0),(R2.y,U2.y,-fw.y,0),(R2.z,U2.z,-fw.z,0),(0,0,0,1)))
        co.matrix_world=F@M; W,H=c['wh']; cam.lens=c['f']/W*36; cam.shift_y=c['cy']/W
    else:
        at,look,l=extra[n]; at=F@Vector(at); look=F@Vector(look); co.location=at; co.rotation_euler=(look-at).to_track_quat('-Z','Y').to_euler(); cam.lens=l; W,H=1600,900
    az,el=SUN.get(n,(215,40)); v=Vector((math.sin(math.radians(az))*math.cos(math.radians(el)),math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el))))
    so.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    sc.camera=co; sc.render.resolution_x=int(W*scale); sc.render.resolution_y=int(H*scale); sc.render.filepath=f'D:/PWWork/mahakaran/pre/{n}.png'
    bpy.ops.render.render(write_still=True); print('SHOT',n,round(time.time()-t),flush=True)
