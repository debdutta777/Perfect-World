"""What of the new set stands in the way of the scripted walks: blender -b --python clear.py -- route files"""
import bpy,sys,os,glob
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
F='D:/PWWork/artlab/fbx/mahakaran/SM_mahakaran_solid_%s.fbx'; P=[]
for n in ('planting','near'):
    bpy.ops.import_scene.fbx(filepath=F%n); o=bpy.context.selected_objects[0]; M=o.matrix_world
    import collections
    # top faces joined by shared vertices make one shape
    top=[p for p in o.data.polygons if (M.to_3x3()@p.normal).normalized().z>.9]
    par={}
    def f(a):
        while par.setdefault(a,a)!=a: a=par[a]
        return a
    key=lambda i:tuple(round(c,3) for c in M@o.data.vertices[i].co)
    for p in top:
        k=[key(i) for i in p.vertices]
        for a in k[1:]: par[f(a)]=f(k[0])
    g=collections.defaultdict(list)
    for p in top: g[f(key(p.vertices[0]))].append([Vector(key(i)[:2]) for i in p.vertices])
    P+=[(n,v) for v in g.values()]
print('SHAPES',len(P))
import json; json.dump([[n,[[[q.x,q.y] for q in r] for r in v]] for n,v in P],open('D:/PWWork/mahakaran/s5/shapes.json','w'))
def seg(p,a,b):
    t=max(0,min(1,(p-a).dot(b-a)/max((b-a).length_squared,1e-9))); return (p-a-(b-a)*t).length
def inside(p,r):
    h=False
    for a,b in zip(r,r[1:]+r[:1]):
        if (a.y>p.y)!=(b.y>p.y) and p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x: h=not h
    return h
def dist(p,shape): return min((0 if inside(p,r) else min(seg(p,a,b) for a,b in zip(r,r[1:]+r[:1]))) for r in shape)
box=[(n,s,Vector((sum(q.x for r in s for q in r),sum(q.y for r in s for q in r)))/sum(len(r) for r in s)) for n,s in P]
box=[(n,s,c,max((q-c).length for r in s for q in r)) for n,s,c in box]
for file in sys.argv[sys.argv.index('--')+1:]:
    at=None
    for i,l in enumerate(open(file)):
        w=l.split()
        if not w or w[0] not in('walk','run','jump','push','at','start') or len(w)<3: continue
        try: q=Vector((float(w[1])/100,-float(w[2])/100))
        except ValueError: continue
        if at is not None:
            n=max(1,int((q-at).length/.15)); worst=(9,None)
            for k in range(n+1):
                p=at.lerp(q,k/n)
                for kind,s,c,r in box:
                    if (p-c).length<r+.5:
                        d=dist(p,s)
                        if d<worst[0]: worst=(d,(kind,tuple(round(v,1) for v in c)))
            if worst[0]<.40: print('NEAR',os.path.basename(file),i+1,l.strip(),round(worst[0],2),worst[1])
        at=q
print('CLEAR_DONE',flush=True); os._exit(0)
