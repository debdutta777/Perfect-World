"""newer.py <from> <to>: copies the FBX files whose shape, normals, UVs or surfaces differ (an FBX also carries its export time and random ids), and the listings."""
import sys,os,shutil,hashlib
sys.dont_write_bytecode=True; sys.path.insert(0,'D:/PWWork/worktrees/w-renew/Tools/Art/unreal')
import pw_fbx
a,b=sys.argv[1:3]
def dump(n,h):
    h.update(n.name.encode() if isinstance(n.name,str) else n.name)
    for p in n.props: h.update(p.tobytes() if hasattr(p,'tobytes') else repr(p).encode())
    for k in n.kids: dump(k,h)
def body(p):
    f=pw_fbx.Fbx(p); h=hashlib.sha256(); h.update(repr((f.slots,f.name,f.scaling,f.rotation,f.translation)).encode())
    for g in f.geometries:
        for k in g.kids: dump(k,h)
    return h.digest()
n=[]
for f in sorted(os.listdir(a)):
    p,q=os.path.join(a,f),os.path.join(b,f)
    if not f.endswith('.fbx') or not os.path.exists(q) or body(p)!=body(q): shutil.copy2(p,q); n.append(f)
print('COPIED',len(n),'of',len(os.listdir(a)),[x for x in n][:60])
