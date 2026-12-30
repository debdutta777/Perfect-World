"""Draws the Perfect World: Awakening logo. All shapes are original; no font is used."""
import math
from pathlib import Path
F=lambda v:f"{v:.2f}"
def stem(x,w=14,y0=0,y1=100,f=4.5):
    r=x+w; h=min(30,(y1-y0)*.38)
    return (f"M{F(x-f)} {F(y0)}L{F(r+f)} {F(y0)}C{F(r+1)} {F(y0+4)} {F(r)} {F(y0+h*.5)} {F(r)} {F(y0+h)}L{F(r)} {F(y1-h)}"
            f"C{F(r)} {F(y1-h*.5)} {F(r+1)} {F(y1-4)} {F(r+f)} {F(y1)}L{F(x-f)} {F(y1)}C{F(x-1)} {F(y1-4)} {F(x)} {F(y1-h*.5)} {F(x)} {F(y1-h)}"
            f"L{F(x)} {F(y0+h)}C{F(x)} {F(y0+h*.5)} {F(x-1)} {F(y0+4)} {F(x-f)} {F(y0)}Z")
def arm(x0,x1,y,t,up=0,dn=0):
    """thin bar with a wedge end that grows up and/or down"""
    return (f"M{F(x0)} {F(y)}L{F(x1-16)} {F(y)}C{F(x1-7)} {F(y)} {F(x1-3)} {F(y-up*.4)} {F(x1-1)} {F(y-up)}L{F(x1+1)} {F(y-up)}"
            f"L{F(x1+1)} {F(y+t+dn)}L{F(x1-1)} {F(y+t+dn)}C{F(x1-3)} {F(y+t+dn*.4)} {F(x1-7)} {F(y+t)} {F(x1-16)} {F(y+t)}L{F(x0)} {F(y+t)}Z")
def para(x0,y0,x1,y1,w0,w1=None):
    w1=w0 if w1 is None else w1
    return f"M{F(x0)} {F(y0)}L{F(x0+w0)} {F(y0)}L{F(x1+w1)} {F(y1)}L{F(x1)} {F(y1)}Z"
def foot(x,w,y,f=6,d=1,s=0,s2=None,h=15):
    """small flare on a slanted stroke; s is the sideways shift per unit away from the end"""
    s2=s if s2 is None else s2
    X=lambda e,u:F(x+e+(s if e<=0 else s2)*u)
    return f"M{F(x-f)} {F(y)}L{F(x+w+f)} {F(y)}C{X(w+1.5,h*.3)} {F(y+d*h*.3)} {X(w,h*.6)} {F(y+d*h*.6)} {X(w,h)} {F(y+d*h)}L{X(0,h)} {F(y+d*h)}C{X(0,h*.6)} {F(y+d*h*.6)} {X(-1.5,h*.3)} {F(y+d*h*.3)} {F(x-f)} {F(y)}Z"
def bowl(x,y0,y1,rx,w,t):
    """half ring opening left, from x; w thick at side, t thin at top and bottom"""
    m=(y0+y1)/2; ry=(y1-y0)/2; k=.58; e=x+rx*.42
    o=f"M{F(x)} {F(y0)}L{F(e)} {F(y0)}C{F(e+(rx*.58)*k*1.1)} {F(y0)} {F(x+rx)} {F(m-ry*k)} {F(x+rx)} {F(m)}C{F(x+rx)} {F(m+ry*k)} {F(e+(rx*.58)*k*1.1)} {F(y1)} {F(e)} {F(y1)}L{F(x)} {F(y1)}"
    a,b=y0+t,y1-t; r=(b-a)/2; i=x+rx-w; e2=x+rx*.36
    return o+f"L{F(x)} {F(b)}L{F(e2)} {F(b)}C{F(e2+(i-e2)*k*1.1)} {F(b)} {F(i)} {F(m+r*k)} {F(i)} {F(m)}C{F(i)} {F(m-r*k)} {F(e2+(i-e2)*k*1.1)} {F(a)} {F(e2)} {F(a)}L{F(x)} {F(a)}Z"
def ring(cx,cy,rx,ry,w,t):
    def el(a,b,s): return f"M{F(cx-a)} {F(cy)}A{F(a)} {F(b)} 0 1 {s} {F(cx+a)} {F(cy)}A{F(a)} {F(b)} 0 1 {s} {F(cx-a)} {F(cy)}Z"
    return el(rx,ry,1)+el(rx-w,ry-t,0)
def cee(cx,cy,rx,ry,w,t,a0=43,a1=44):
    """open ring with sheared, flared ends"""
    p=lambda a,x,y,s:(cx+x*math.cos(math.radians(a)),cy+s*y*math.sin(math.radians(a)))
    ax,ay=p(a0,rx,ry,-1); bx,by=p(a1,rx,ry,1); ix,iy=p(a0+7,rx-w,ry-t,-1); jx,jy=p(a1+7,rx-w,ry-t,1)
    return (f"M{F(ax+1)} {F(ay+9)}L{F(ax+2.5)} {F(ay-10)}C{F(ax-3)} {F(ay-7.5)} {F(ax-9)} {F(ay-9)} {F(cx+rx*.44)} {F(cy-ry*.915)}"
            f"C{F(cx+rx*.3)} {F(cy-ry*.975)} {F(cx+rx*.15)} {F(cy-ry)} {F(cx)} {F(cy-ry)}A{F(rx)} {F(ry)} 0 0 0 {F(cx)} {F(cy+ry)}"
            f"C{F(cx+rx*.38)} {F(cy+ry)} {F(bx-4)} {F(by+7)} {F(bx+3)} {F(by-5)}L{F(bx+1)} {F(by-6.5)}"
            f"C{F(bx-10)} {F(by+6)} {F(cx+rx*.34)} {F(cy+ry-t*1.25)} {F(cx+rx*.1)} {F(cy+ry-t*1.25)}A{F(rx-w)} {F(ry-t*1.2)} 0 0 1 {F(cx+rx*.06)} {F(cy-ry+t)}"
            f"C{F(cx+rx*.42)} {F(cy-ry+t)} {F(ax-7)} {F(ay-1)} {F(ax-1)} {F(ay+9)}Z")
def glyph(c,W=14,T=5):
    if c=='P': return stem(5,W)+bowl(5+W-1,0,56,43,W,T),64
    if c=='E': return stem(5,W)+arm(12,58,0,T,0,13)+arm(12,48,46.5,T,8,8)+arm(12,61,100-T,T,14,0),67
    if c=='F': return stem(5,W)+arm(12,57,0,T,0,13)+arm(12,48,47.5,T,8,8),61
    if c=='R': return stem(5,W)+bowl(5+W-1,0,53,41,W,T)+para(24,50,59,100,W,W+2.5)+foot(59,W+2.5,100,f=5,d=-1,s=-.7,s2=-.75),80
    if c=='C': return cee(49,50,47,52,W+1,T),87
    if c=='G': return cee(49,50,47,52,W+1,T)+para(73,54,73,88,W-1)+foot(73,W-1,54,f=5),94
    if c=='T': return stem(33,W)+arm(40,79,0,T,0,15)+f'M40 0L16 0C9 0 4 0 1 0L-1 0L-1 {T+15}L1 {T+15}C3 {T+6} 7 {T} 16 {T}L40 {T}Z',80
    if c=='L': return stem(5,W)+arm(12,58,100-T,T,17,0),62
    if c=='I': return stem(5,W),24
    if c=='D': return stem(5,W)+bowl(5+W-1,0,100,67,W+1,T),88
    if c=='O': return ring(52,50,52,52,W+1.5,T),104
    if c=='W': return para(5,0,35,102,W+2,3)+para(66,0,35,102,T+.5,3)+para(59,0,89,102,W+2,3)+para(121,0,89,102,T+.5,3)+foot(5,W+2,0,f=5,s=.294,s2=.167)+foot(59,W+2,0,f=4,s=.294,s2=.167)+foot(121,T+.5,0,s=-.314,s2=-.338),131
    if c=='A': return para(43,-2,8,100,3,T+.5)+para(41,-2,71,100,8,W+3)+para(24,62,22.4,62+T,38,41)+foot(8,T+.5,100,d=-1,s=.343,s2=.319)+foot(71,W+3,100,d=-1,f=5,s=-.294,s2=-.353),94
    if c=='K': return stem(5,W)+para(65,0,17,56,T+1.5)+para(28,44,64,100,W+1,W+3)+foot(65,T+1.5,0,s=-.857,h=11)+foot(64,W+3,100,d=-1,f=4,s=-.643,s2=-.679,h=11),88
    if c=='N': return stem(6,T,f=6)+para(4,0,75,101,W+3,7)+stem(76,T,f=6),92
    return '',34
KERN={'RF':-1,'FE':-1,'CT':-3,'WO':-9,'OR':1,'RL':-1,'AW':-13,'WA':-13,'AK':-1,'EN':1,'LD':0}
def word(s,x=0,y=0,h=100,track=10,W=14,T=5):
    k=h/100; out=[]; p=0
    for i,c in enumerate(s):
        d,a=glyph(c,W,T)
        parts=[d] if c=='O' else ['M'+q for q in d.split('M')[1:]]
        if d: out.append(f'<g transform="translate({F(x+p*k)} {F(y)}) scale({k:.4f})">'+''.join(f'<path d="{q}"/>' for q in parts)+'</g>')
        p+=a+track+KERN.get(s[i:i+2],0)
    return '<g fill-rule="nonzero">'+''.join(out)+'</g>',(p-track)*k
def polar(r,a): return r*math.cos(math.radians(a)),-r*math.sin(math.radians(a))
def petal(r0,r1,a0,a1,gap=1.1,round_=.76):
    """one pane of the fanlight: narrow at the hub, pointed arch at the rim"""
    g0=math.degrees(gap*1.6/r0); g1=math.degrees(gap*1.6/(r1*round_)); m=(a0+a1)/2; rs=r1*round_
    A=polar(r0,a0+g0);B=polar(rs,a0+g1);C=polar(r1,m);D=polar(rs,a1-g1);E=polar(r0,a1-g0)
    c1=polar(r1*.93,a0+g1+1.5);c2=polar(r1*.93,a1-g1-1.5)
    return f"M{F(A[0])} {F(A[1])}L{F(B[0])} {F(B[1])}Q{F(c1[0])} {F(c1[1])} {F(C[0])} {F(C[1])}Q{F(c2[0])} {F(c2[1])} {F(D[0])} {F(D[1])}L{F(E[0])} {F(E[1])}A{F(r0)} {F(r0)} 0 0 1 {F(A[0])} {F(A[1])}Z"
def emblem(mode='full',uid='e',small_size=False):
    """radius 200, centre 0,0. mode: full | flat (one colour, currentColor)"""
    flat=mode=='flat'; o=[]
    brass='currentColor' if flat else f'url(#{uid}brass)'
    st=180/7
    up=[petal(58,172,i*st,(i+1)*st) for i in range(7)]
    small=[] if small_size else [petal(24,51,i*180/5,(i+1)*180/5,.9,.8) for i in range(5)]
    tower="M0 -236C1.6 -214 3.4 -196 5 -176L8 -176L8 -170L6 -170L9.5 -112L13 -112L13 -105L10.5 -105L15 -42L19 -42L19 -34L16 -34L18.5 0L-18.5 0L-16 -34L-19 -34L-19 -42L-15 -42L-10.5 -105L-13 -105L-13 -112L-9.5 -112L-6 -170L-8 -170L-8 -176L-5 -176C-3.4 -196 -1.6 -214 0 -236Z"
    slit="M0 -166L1.7 -118L-1.7 -118ZM-1.6 -98L1.6 -98L2.4 -50L-2.4 -50ZM-2.6 -28L2.6 -28L3 -4L-3 -4Z"
    o.append(f'<defs><linearGradient id="{uid}brass" gradientUnits="userSpaceOnUse" x1="-120" y1="-200" x2="120" y2="200"><stop offset="0" stop-color="#fff0c4"/><stop offset=".28" stop-color="#e2b96b"/><stop offset=".55" stop-color="#a87732"/><stop offset=".78" stop-color="#ecca86"/><stop offset="1" stop-color="#94662a"/></linearGradient>'
      f'<radialGradient id="{uid}g1" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="176"><stop offset=".2" stop-color="#fff6d6"/><stop offset=".5" stop-color="#6fe6d6"/><stop offset=".82" stop-color="#12958f"/><stop offset="1" stop-color="#07585c"/></radialGradient>'
      f'<radialGradient id="{uid}g2" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="176"><stop offset=".2" stop-color="#fffbe9"/><stop offset=".55" stop-color="#ffe0a0"/><stop offset="1" stop-color="#d8903c"/></radialGradient>'
      f'<linearGradient id="{uid}tw" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#fffaf0"/><stop offset=".48" stop-color="#f3e2bb"/><stop offset=".52" stop-color="#b98b48"/><stop offset="1" stop-color="#7f5721"/></linearGradient>'
      f'<radialGradient id="{uid}sun" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff7d8" stop-opacity=".95"/><stop offset=".25" stop-color="#ffe2a1" stop-opacity=".5"/><stop offset="1" stop-color="#ffd37a" stop-opacity="0"/></radialGradient>'
      f'<linearGradient id="{uid}wf" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="180"><stop offset="0" stop-color="#fff" /><stop offset="1" stop-color="#fff" stop-opacity=".38"/></linearGradient>'
      f'<clipPath id="{uid}strips">')
    y=7;i=0
    wob=[0,5,-4,7,-6,4,-7,6,-3,5,-5,3]
    while y<180:
        h=(24+i*3) if small_size else 7.2+i*.75; hw=math.sqrt(max(0,176**2-y*y))+6
        o.append(f'<rect x="{F(-hw+wob[i%12])}" y="{F(y)}" width="{F(2*hw)}" height="{F(h)}" rx="{F(h/2)}"/>'); y+=h+(9 if small_size else 3.1+i*.32);i+=1
    o.append(f'</clipPath><mask id="{uid}wm"><rect x="-200" y="0" width="400" height="200" fill="url(#{uid}wf)"/></mask>'
             f'<mask id="{uid}tm"><rect x="-260" y="-260" width="520" height="520" fill="#fff"/><path d="{tower}" fill="#000" stroke="#000" stroke-width="9"/></mask></defs>')
    if not flat: o.append(f'<circle r="190" fill="#04191d"/>')
    fan=[]
    for i,d in enumerate(up): fan.append(f'<path d="{d}" fill="{brass if flat else f"url(#{uid}g{2 if i%2 else 1})"}"/>')
    for i,d in enumerate(small): fan.append(f'<path d="{d}" fill="{brass if flat else f"url(#{uid}g{1 if i%2 else 2})"}"/>')
    fan=''.join(fan)
    o.append(f'<g mask="url(#{uid}tm)">{fan}'+('' if flat else f'<path d="M-58 0A58 58 0 0 1 58 0" fill="none" stroke="{brass}" stroke-width="3"/>')+'</g>')
    o.append(f'<g clip-path="url(#{uid}strips)" mask="url(#{uid}wm)"><g transform="scale(1 -1)" opacity="{1 if flat else .86}"><g mask="url(#{uid}tm)">{fan}</g>'
             f'<path d="{tower}" transform="scale(1 .74)" fill="{brass if flat else "#f6dfae"}"/></g></g>')
    if not flat: o.append(f'<circle cx="0" cy="-4" r="110" fill="url(#{uid}sun)" opacity=".75"/>')
    # ring, broken at the top for the Tower
    a=5.2; x=190*math.sin(math.radians(a)); yy=-190*math.cos(math.radians(a))
    o.append(f'<path d="M{F(x)} {F(yy)}A190 190 0 1 1 {F(-x)} {F(yy)}" fill="none" stroke="{brass}" stroke-width="{17 if small_size else 9}"/>')
    x2=179*math.sin(math.radians(a+.6)); y2=-179*math.cos(math.radians(a+.6))
    if not flat and not small_size: o.append(f'<path d="M{F(x2)} {F(y2)}A179 179 0 1 1 {F(-x2)} {F(y2)}" fill="none" stroke="{brass}" stroke-width="1.8" opacity=".8"/>')
    o.append(f'<path d="M-232 0L-184 -3.2L184 -3.2L232 0L184 3.2L-184 3.2Z" fill="{brass}"/>')
    o.append(f'<path d="{tower}" fill="{brass if flat else f"url(#{uid}tw)"}"/>')
    if not flat:
        o.append(f'<path d="{slit}" fill="#22b7ad"/><circle cx="0" cy="-236" r="44" fill="url(#{uid}sun)"/>')
    o.append(f'<path d="M0 -262C1.6 -243 3 -238.500 20 -236C3 -233.500 1.600 -229 0 -210C-1.600 -229 -3 -233.500 -20 -236C-3 -238.500 -1.600 -243 0 -262Z" fill="{brass if flat else "#fffdf2"}"/>')
    return ''.join(o)
def textdefs(uid,y0,y1):
    return (f'<defs><linearGradient id="{uid}t" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="0" y2="100"><stop offset="0" stop-color="#fffdf4"/><stop offset=".5" stop-color="#f7ead0"/><stop offset=".53" stop-color="#e9cf9c"/><stop offset="1" stop-color="#fbf0d6"/></linearGradient>'
            f'<linearGradient id="{uid}b" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="0" y2="100"><stop offset="0" stop-color="#fbe3ae"/><stop offset="1" stop-color="#c8933f"/></linearGradient></defs>')
def lockup(kind='stack',mode='full',uid='k',tiny=False):
    flat=mode=='flat'; ink='currentColor' if flat else f'url(#{uid}t)'; br='currentColor' if flat else f'url(#{uid}b)'
    if kind=='stack':
        w1,l1=word('PERFECT WORLD',0,0,100,12); w2,l2=word('AWAKENING',0,0,34,58,15,7.5); W=max(l1,500)+80
        cx=W/2; ey=275; ty=530; sy=668
        body=(f'<g transform="translate({F(cx)} {ey})">{emblem(mode,uid+"e")}</g><g fill="{ink}" transform="translate({F(cx-l1/2)} {ty})">{w1}</g>'
              f'<g fill="{br}" transform="translate({F(cx-l2/2)} {sy})">{w2}</g>')
        for s in(-1,1):
            x0=cx+s*(l2/2+26); x1=cx+s*(l1/2)
            body+=f'<path d="M{F(x0)} {sy+17}L{F(x0+s*7)} {sy+12.5}L{F(x0+s*14)} {sy+16}L{F(x1)} {sy+16.6}L{F(x1)} {sy+17.4}L{F(x0+s*14)} {sy+18}L{F(x0+s*7)} {sy+21.5}Z" fill="{br}"/>'
        H=730
    elif kind=='wide':
        w1,l1=word('PERFECT WORLD',0,0,100,12); w2,l2=word('AWAKENING',0,0,36,62,15,7.5); W=520+l1+30;H=560
        body=(f'<g transform="translate(250 290)">{emblem(mode,uid+"e")}</g><g fill="{ink}" transform="translate(520 205)">{w1}</g><g fill="{br}" transform="translate(526 352)">{w2}</g>'
              f'<path d="M{F(526+l2+24)} 370L{F(520+l1)} 369.300L{F(520+l1)} 370.700Z" fill="{br}" stroke="{br}" stroke-width="1"/>')
    else:
        W,H=560,560; body=f'<g transform="translate(280 292)">{emblem(mode,uid+"e",tiny)}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {F(W)} {H}">{"" if flat else textdefs(uid,0,1)}{body}</svg>'
if __name__=='__main__':
    o=Path(__file__).parent/'out'
    for k in('stack','wide','mark'):
        for m in('full','flat'): (o/f'logo_{k}_{m}.svg').write_text(lockup(k,m,k[0]+m[1]),encoding='utf-8')
    (o/'logo_mark_small.svg').write_text(lockup('mark','full','ms',True),encoding='utf-8')
    S=lambda k,m:(o/f'logo_{k}_{m}.svg').read_text(encoding='utf-8')
    (o/'logo_sheet.html').write_text(f'''<meta charset=utf-8><style>*{{box-sizing:border-box;margin:0}}body{{width:1920px;height:1080px;display:grid;grid-template:720px 360px/1fr 1fr 1fr 1fr;background:#04171b;overflow:hidden}}
    div{{display:flex;align-items:center;justify-content:center}}.a{{grid-column:1/5;background:radial-gradient(900px 560px at 50% 42%,#0d4047,#04171b 75%)}}.a svg{{height:660px}}
    .b svg{{width:430px}}.c{{background:#f3ead6;color:#0b3036}}.c svg{{width:400px}}.d{{gap:26px;background:#0a2328}}.e{{background:#8d2a24;color:#fbf0d6}}.e svg{{height:300px}}</style>
    <div class=a>{S("stack","full")}</div><div class=b>{S("wide","full")}</div><div class=c>{S("wide","flat").replace("wl","wm")}</div><div class=e>{S("mark","flat")}</div>
    <div class=d>{"".join('<svg style="width:%dpx;height:%dpx"'%(s,s)+(S("mark","full") if s>64 else (o/"logo_mark_small.svg").read_text(encoding="utf-8"))[4:] for s in(180,96,48,32,20))}</div>''',encoding='utf-8')
