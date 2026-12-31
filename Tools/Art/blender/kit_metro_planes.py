"""Finds faces of the metro kit that lie in one plane, overlap and look the same way: they flicker in a game. Needs no Blender window.

  <blender>/5.3/python/bin/python.exe kit_metro_planes.py [part of a piece name ...] [station]
No names: every piece, then the assembled station. "open" counts the samples with nothing within 4 cm in front. Undersides on a floor and
the butt ends of repeating bays are reported too and do no harm."""
import sys, math, collections, importlib, types
sys.argv,A=["x"],sys.argv[1:]
H=__import__("os").path.dirname(__import__("os").path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np, kit_metro_dry as D
for m in ("kit_metro","kit_metro_b","kit_metro_c","kit_metro_d","kit_metro_e"): importlib.import_module(m)
rng=np.random.default_rng(1); TOL=0.00025
def load(pid):
    d=D.make(pid); t,m=D.fan(d); return d["v"],t,m,[n.replace("metro_","") for n in d["names"]]
def test(P,mat,names,own,on,label,cross):
    a,b,c=P[:,0],P[:,1],P[:,2]; n=np.cross(b-a,c-a); l=np.linalg.norm(n,axis=1); ar=l/2; n=n/np.maximum(l,1e-15)[:,None]
    ok=np.where(ar>3e-6)[0]; dd=(a*n).sum(1); out=collections.defaultdict(lambda:[0.0,[]])
    done=set()
    q=np.round(n*250).astype(int)
    for off in (0,0.5):
        k=np.floor(dd/0.002+off).astype(int)
        key=np.stack([q[ok,0],q[ok,1],q[ok,2],k[ok]],1); order=np.lexsort(key.T); ks=key[order]; ids=ok[order]
        cut=np.flatnonzero(np.any(ks[1:]!=ks[:-1],1))+1
        for g in np.split(ids,cut):
            if len(g)<2 or (cross and len(np.unique(own[g]))<2) : continue
            ax=np.argmax(np.abs(n[g[0]])); uv=[i for i in range(3) if i!=ax]
            T=P[g][:,:,uv]; lo,hi=T.min(1),T.max(1)
            e0,e1=T[:,1]-T[:,0],T[:,2]-T[:,0]; det=e0[:,0]*e1[:,1]-e0[:,1]*e1[:,0]
            od=np.argsort(lo[:,0]); 
            for ii,i in enumerate(g):
                cand=np.flatnonzero((lo[:,0]<hi[ii,0])&(hi[:,0]>lo[ii,0])&(lo[:,1]<hi[ii,1])&(hi[:,1]>lo[ii,1])&(np.abs(dd[g]-dd[i])<TOL)&(np.arange(len(g))!=ii))
                if cross: cand=cand[own[g[cand]]!=own[i]]
                if not len(cand): continue
                N=min(24,max(3,int(ar[i]/0.001))); r=rng.dirichlet((1,1,1),N); pt=r@T[ii]
                w=pt[:,None]-T[cand][:,0][None]; u=(w[...,0]*e1[cand,1]-w[...,1]*e1[cand,0])/det[cand]; v=(e0[cand,0]*w[...,1]-e0[cand,1]*w[...,0])/det[cand]
                hit=(u>1e-3)&(v>1e-3)&(u+v<0.999)
                # the real distance at that point
                p3=r@P[i]; dist=np.abs(p3@n[g[cand]].T-dd[g[cand]]) ; hit&=dist<TOL
                for s in np.flatnonzero(hit.any(1)):
                    j=g[cand[np.flatnonzero(hit[s])[0]]]
                    if (i,off>0) in done: continue
                    A_,B_=(on[own[i]],names[mat[i]]),(on[own[j]],names[mat[j]]); w_=A_+B_ if A_<=B_ else B_+A_
                    e=out[w_]; e[0]+=ar[i]/N/(2 if off else 1)/(1 if off else 2)*(1); e[1].append((p3[s],n[i]))
    # hidden ones out: a short ray outward that meets something within 4 cm
    rows=[]
    e0,e1=b-a,c-a
    for w_,(s,pts) in sorted(out.items(),key=lambda x:-x[1][0]):
        if s<1e-4: continue
        see=[]
        for p,d in [pts[z] for z in rng.permutation(len(pts))[:12]]:
            near=np.flatnonzero(np.all((P.min(1)<p+0.045)&(P.max(1)>p-0.045),1)); o=p+d*0.0008
            h=np.cross(d,e1[near]); de=(e0[near]*h).sum(1); f=1/np.where(abs(de)<1e-14,1e-14,de); s_=o-a[near]; u=f*(s_*h).sum(1); q_=np.cross(s_,e0[near]); v=f*(q_@d); t=f*(e1[near]*q_).sum(1)
            if not np.any((u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<0.04)): see.append(p)
        if see: rows.append((s,w_,len(see),np.array(see)))
    for s,w_,k,x in rows[:25]: print(f"COPL {label} {w_} {1e4*s:.0f} cm2, open {k}/12, e.g. {x[0].round(3)} box {x.min(0).round(2)}..{x.max(0).round(2)}",flush=True)
    print("SUM",label,len(rows),flush=True)
src=open(H+r"\kit_metro_scene.py",encoding="utf8").read().rsplit("\nmain()",1)[0]
mu=sys.modules["mathutils"]; mu.Matrix=mu.Vector=object
ns={"__file__":H+r"\kit_metro_scene.py","__name__":"x"}; exec(compile(src,"s","exec"),ns); rows=ns["layout"](0.0)
data={}
for pid in sorted({r[0] for r in rows}|{p for p in D.pwkit.PIECES if "metro" in p}):
    s=pid.split(".")[-1]; data[pid]=load(pid)
    if A and not any(q in s for q in A): continue
    v,t,m,nm=data[pid]; test(v[t],m,nm,np.zeros(len(t),int),[s],s,False)
if not A or "station" in A:
    PP=[];MM=[];OO=[];NM=[];ON=[]
    for pid,at,yaw in rows:
        s=pid.split(".")[-1]
        if s.startswith("tile_mural") and abs(at[0])>10: continue
        if s=="track_bay_600" and (at[1]<0 or (abs(at[0])>10 and at[0]<20)): continue
        if s.startswith("tunnel_ring") and (at[1]<0 or abs(at[0])>34): continue
        if s.startswith("car") and at[0]<0 and at[0]>-20: continue
        v,t,m,nm=data[pid]; g=math.radians(yaw); R=np.array([[math.cos(g),-math.sin(g),0],[math.sin(g),math.cos(g),0],[0,0,1]])
        PP.append((v@R.T+np.array(at))[t]); MM.append(m+len(NM)); NM+=nm; OO.append(np.full(len(t),len(ON))); ON.append(f"{s}@{at[0]:.1f},{at[1]:.1f}")
    test(np.concatenate(PP),np.concatenate(MM),NM,np.concatenate(OO),ON,"STATION",True)
