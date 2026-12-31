"""Full-size design pictures of the menu and creation screens, with the game's own wording and numbers."""
import math
from pathlib import Path
from logo import lockup,petal,polar,F
O=Path(__file__).parent/'out'; FONT='file:///D:/dev/Perfect World/Content/UIResources/Fonts/HindSiliguri/HindSiliguri-'
REN='file:///D:/PWWork/results/mahakaran/step3_building/'
CSS='''<meta charset=utf-8><style>'''+''.join(f"@font-face{{font-family:Hind;font-weight:{w};src:url('{FONT}{n}.ttf')}}" for w,n in((400,'Regular'),(500,'Medium'),(600,'SemiBold'),(700,'Bold')))+'''
*{box-sizing:border-box;margin:0;padding:0}
:root{--ink:#f7ecd4;--soft:#b9cbc6;--dim:#8ba5a2;--brass:#e0b566;--brass2:#a97a35;--teal:#53d9ca;--deep:#04171b;--panel:rgba(6,32,38,.86);--line:rgba(224,181,102,.38)}
body{width:1920px;height:1080px;overflow:hidden;background:var(--deep);color:var(--ink);font:400 19px/1.45 Hind;position:relative}
h1,h2,h3,.serif{font-family:Constantia,serif;font-weight:400;letter-spacing:.01em}
.abs{position:absolute}.cut{--c:14px;clip-path:polygon(var(--c) 0,calc(100% - var(--c)) 0,100% var(--c),100% calc(100% - var(--c)),calc(100% - var(--c)) 100%,var(--c) 100%,0 calc(100% - var(--c)),0 var(--c))}
.frame{position:relative;background:linear-gradient(180deg,#e9c47e,#8b6229 55%,#d8ab5b);padding:1.5px}.frame>.in{background:linear-gradient(180deg,#0b3037,#061f25);height:100%}
.soft.frame{background:linear-gradient(180deg,rgba(224,181,102,.55),rgba(224,181,102,.22))}.lit.frame{background:linear-gradient(180deg,#8ff5e8,#24a79c);}
.lit.frame>.in{background:linear-gradient(180deg,#0f4b4f,#07292f)}
.btn{height:62px;min-width:220px;font-weight:600;font-size:21px}.btn .in{display:flex;align-items:center;justify-content:center;gap:14px;padding:0 34px}
.btn.gold .in{background:linear-gradient(180deg,#f8dc9f,#d29f4b);color:#1a1408}
.key{font:600 14px Hind;border:1.5px solid currentColor;border-radius:5px;padding:1px 8px;opacity:.75}
svg.i{fill:none;stroke:var(--brass);stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
</style>'''
ICON={ # 48 box, drawn lines
'appearance':'<path d="M24 5c9 0 13 7 13 16S31 40 24 40 11 30 11 21 15 5 24 5ZM24 40v5M16 45h16M17 21h4M27 21h4M20 30c2.500 2 5.500 2 8 0"/>',
'family':'<path d="M5 24 24 8l19 16M10 20v22h28V20M19 42V29h10v13M24 15v3"/>',
'physical':'<path d="M10 30c-3-9 0-18 6-22l6 2-1 6-5 1c-1 4 0 7 2 9 5-5 15-5 20 2 3 6-1 12-8 13-8 1-17-2-20-11Z"/>',
'cognition':'<path d="M24 12C19 7 11 7 5 9v28c6-2 14-2 19 3 5-5 13-5 19-3V9c-6-2-14-2-19 3ZM24 12v28M11 17c3-.5 6 0 8 1M11 24c3-.5 6 0 8 1M29 18c2-1 5-1.500 8-1M29 25c2-1 5-1.500 8-1"/>',
'talents':'<path d="m24 4 5 14 14 1-11 9 4 15-12-8-12 8 4-15L5 19l14-1Z"/>',
'social':'<circle cx="16" cy="16" r="6"/><circle cx="33" cy="18" r="5"/><path d="M5 40c0-9 5-14 11-14s11 5 11 14ZM28 28c8-3 15 2 15 12H32"/>',
'prior':'<circle cx="24" cy="24" r="18"/><path d="M24 12v12l8 6M24 6v3M24 39v3M6 24h3M39 24h3"/>',
'analytical_reasoning':'<circle cx="24" cy="8" r="4"/><circle cx="9" cy="38" r="4"/><circle cx="39" cy="38" r="4"/><circle cx="24" cy="27" r="5"/><path d="M24 12v10M20 30l-8 5M28 30l8 5M13 38h22"/>',
'learning_discipline':'<path d="M9 42h30M13 42V30h22v12M16 30v-7h18v7M24 23v-6M24 5c4 5 5 7 5 9a5 5 0 0 1-10 0c0-2 1-4 5-9Z"/>',
'perception':'<path d="M4 25c6-9 13-13 20-13s14 4 20 13c-6 8-13 12-20 12S10 33 4 25Z"/><circle cx="24" cy="25" r="7"/><circle cx="24" cy="25" r="2"/><path d="M24 3v4M11 6l2 4M37 6l-2 4"/>',
'tick':'<path d="M10 25l10 10 19-22"/>','coin':'<circle cx="24" cy="24" r="17"/><path d="M17 15h14M17 21h14M20 15c9 0 9 11 0 11l9 9"/>'}
def ic(n,s=48,extra=''): return f'<svg class=i width={s} height={s} viewBox="0 0 48 48" style="{extra}">{ICON[n]}</svg>'
def fr(cls,inner,style='',istyle='',c=14): return f'<div class="frame cut {cls}" style="--c:{c}px;{style}"><div class="in cut" style="--c:{c-.6}px;{istyle}">{inner}</div></div>'
def corner(sz=120):
    p='<path d="M4 118V30C4 14 14 4 30 4H118" stroke-width="2"/><path d="M12 118V38c0-15 11-26 26-26h80" stroke-width="1" opacity=".6"/><path d="M12 70c14 0 22-8 22-18 0-7-9-9-11-3-1 4 3 6 5 3M70 12c0 14-8 22-18 22-7 0-9-9-3-11 4-1 6 3 3 5" stroke-width="2"/><path d="M34 34c5-10 14-12 22-10-1 8-7 17-22 10ZM34 34c-10 5-12 14-10 22 8-1 17-7 10-22Z" stroke-width="1.6"/><circle cx="30" cy="30" r="3" fill="#e0b566"/>'
    return ''.join(f'<svg class="abs i" width={sz} height={sz} viewBox="0 0 120 120" style="{pos};transform:scale({a},{b})">{p}</svg>' for pos,a,b in(('left:18px;top:18px',1,1),('right:18px;top:18px',-1,1),('left:18px;bottom:18px',1,-1),('right:18px;bottom:18px',-1,-1)))
def bg(img,blur=5,veil='linear-gradient(180deg,rgba(3,20,24,.90),rgba(4,27,32,.80) 45%,rgba(3,18,22,.93))'):
    return f'<div class=abs style="inset:-20px;background:url({REN}{img}) center/cover;filter:blur({blur}px) brightness(.7) saturate(.8)"></div><div class=abs style="inset:0;background:{veil}"></div>'
STEPS=['Household','Traits','Identity','Stream','Review']
def top(cur,head,sub):
    s=''
    for i,n in enumerate(STEPS):
        st='done' if i<cur else 'cur' if i==cur else ''
        dot=f'<span style="width:34px;height:34px;transform:rotate(45deg);display:inline-flex;align-items:center;justify-content:center;border:2px solid {"var(--teal)" if st=="cur" else "var(--brass)" if st else "#4b6a6a"};background:{"#0f5a5c" if st=="cur" else "#a97a35" if st=="done" else "transparent"}"><b style="transform:rotate(-45deg);font:600 16px Hind;color:{"#fff" if st else "#8ba5a2"}">{"✓" if st=="done" else i+1}</b></span>'
        s+=f'<div style="display:flex;align-items:center;gap:18px;color:{"var(--ink)" if st else "var(--dim)"};font-weight:{600 if st=="cur" else 500}">{dot}{n}</div>'
        if i<4: s+=f'<div style="width:46px;height:1.5px;background:{"var(--brass)" if st=="done" else "#35565a"}"></div>'
    return f'''<div class=abs style="left:88px;top:52px"><h1 style="font-size:46px;line-height:1.1">{head}</h1><p style="color:var(--soft);font-size:20px;margin-top:8px">{sub}</p></div>
    <div class=abs style="right:92px;top:66px;display:flex;align-items:center;gap:16px;font-size:18px">{s}</div>
    <div class=abs style="left:88px;right:88px;top:150px;height:1px;background:linear-gradient(90deg,var(--brass),rgba(224,181,102,.15))"></div>'''
def foot(l,r,mid=''):
    return f'<div class=abs style="left:88px;right:88px;bottom:46px;display:flex;justify-content:space-between;align-items:center">{fr("soft btn",f"<span class=key>Esc</span>{l}")}<div style="display:flex;gap:16px;align-items:center">{mid}</div>{fr("btn gold",f"{r}<span class=key>Enter</span>")}</div>'
def title():
    menu=''.join(f'<span style="{"color:#fff" if False else ""}">{m}</span>'+('' if m=='Quit' else '<i style="width:7px;height:7px;transform:rotate(45deg);background:var(--brass)"></i>') for m in('New Life','Load','Practice Hall','Settings','Credits','Quit'))
    cont=fr('btn gold',f'''<div style="display:flex;align-items:center;gap:26px;text-align:left"><svg width=58 height=58 viewBox="30 40 500 500">{lockup("mark","flat","tt",True).split(">",1)[1]}
      <div style="line-height:1.25"><div style="font:600 28px Hind">Continue</div><div style="font:500 17px Hind;opacity:.85">Your most recent life</div></div></div>''','width:560px;height:98px')
    return CSS+f'''<body><div class=abs style="left:0;right:0;top:0;height:1080px;transform-origin:50% 100%;transform:translateY(84px) scale(1.02,1.02);background:url({REN}1_across_the_water.png) center/cover;filter:brightness(1.0) contrast(1.08) saturate(1.08)"></div>
    <div class=abs style="inset:0;background:linear-gradient(180deg,#04202a 0,#06323f 10%,rgba(8,62,74,.80) 27%,rgba(240,166,92,.42) 41%,rgba(240,166,92,.12) 52%,rgba(3,28,34,.06) 64%,rgba(3,26,32,.62) 74%,rgba(2,18,22,.95) 100%)"></div>
    <div class=abs style="inset:0;background:radial-gradient(700px 420px at 50% 22%,rgba(83,217,202,.20),transparent 70%),radial-gradient(1200px 900px at 50% 50%,transparent 60%,rgba(2,14,18,.6))"></div>
    <div class=abs style="left:0;right:0;top:20px;text-align:center;filter:drop-shadow(0 6px 26px rgba(0,0,0,.65))">{lockup("stack","full","t").replace("<svg","<svg style='height:380px'")}</div>
    <div class=abs style="left:680px;top:796px;filter:drop-shadow(0 10px 30px rgba(0,0,0,.5))">{cont}</div>
    <div class="abs serif" style="left:0;right:0;top:922px;display:flex;justify-content:center;align-items:center;gap:34px;font-size:28px;text-shadow:0 2px 10px #000">{menu}</div>
    <div class=abs style="left:0;right:0;bottom:52px;text-align:center;color:var(--soft);font-size:18px;text-shadow:0 2px 8px #000">A whole life begins here. &nbsp;Kolkata · 2 June 2042</div>{corner(110)}</body>'''
GR=[('appearance','Appearance & presentation',50),('family','Family resources & support',145),('physical','Physical',145),('cognition','Cognition',195),('talents','Talents',85),('social','Social',135),('prior','Prior experiences',195)]
def window(sel=3,w=440):
    """the seven groups as the seven panes of a fanlight; a pane fills as points go in"""
    mx=540; o=[]; st=180/7; k=GR
    for i,(ico,n,v) in enumerate(k):
        a1=180-i*st; a0=a1-st; d=petal(66,212,a0,a1,1.5,.80); f=.30+.70*v/200
        o.append(f'<clipPath id=w{i}><path d="{d}"/></clipPath><path d="{d}" fill="#0a2a30"/><circle r="{66+(212-66)*min(1,v/200):.0f}" clip-path="url(#w{i})" fill="url(#{"wa" if i%2 else "wt"})"/>'
                 f'<path d="{d}" fill="none" stroke="{"#dffff9" if i==sel else "#c2924a"}" stroke-width="{5 if i==sel else 2.2}"/>')
        x,y=polar(154,(a0+a1)/2); o.append(f'<g transform="translate({x-17:.0f} {y-17:.0f}) scale(.71)" fill="none" stroke="{"#04191d" if v>=130 else "#e0b566"}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">{ICON[ico]}</g>')
    return f'''<svg width={w} viewBox="-236 -236 472 250"><defs><radialGradient id=wt gradientUnits="userSpaceOnUse" cx="0" cy="0" r="215"><stop offset=.3 stop-color="#e2fff8"/><stop offset=.62 stop-color="#74e6d8"/><stop offset=1 stop-color="#1fa8a1"/></radialGradient><radialGradient id=wa gradientUnits="userSpaceOnUse" cx="0" cy="0" r="215"><stop offset=.3 stop-color="#fffae6"/><stop offset=.66 stop-color="#ffdf9f"/><stop offset=1 stop-color="#eba84e"/></radialGradient></defs>
    <path d="M-228 0A228 228 0 0 1 228 0Z" fill="#051d22" stroke="#e0b566" stroke-width="4"/>{"".join(o)}<path d="M-60 0A60 60 0 0 1 60 0Z" fill="#061f25" stroke="#e0b566" stroke-width="2.500"/>
    <text x="0" y="-23" text-anchor="middle" font-family="Hind" font-weight="600" font-size="33" fill="#fff6dc">50</text><text x="0" y="-8" text-anchor="middle" font-family="Hind" font-weight="600" font-size="11.5" fill="#e0b566">POINTS LEFT</text><path d="M-234 1.500H234" stroke="#e0b566" stroke-width="5"/></svg>'''
def ranks(cur,prop=None):
    cost=[0,25,60,110,180]; o=''
    for r in range(5):
        on=r<=cur and r>0; pr=prop is not None and cur<r<=prop
        fill='linear-gradient(135deg,#ffe9b8,#cf9743)' if on else 'linear-gradient(135deg,rgba(143,245,232,.95),rgba(36,167,156,.9))' if pr else ('#17383d' if r else '#17383d')
        ring='#8ff5e8' if pr else '#e0b566' if on or r==cur else '#4b6a6a'
        o+=f'<div style="text-align:center;width:62px"><div style="width:36px;height:36px;margin:4px auto 8px;transform:rotate(45deg);background:{fill};border:2px solid {ring};display:flex;align-items:center;justify-content:center"><b style="transform:rotate(-45deg);font:700 16px Hind;color:{"#1a1408" if on or pr else "#b9cbc6"}">{r}</b></div><span style="font-size:14px;color:{"var(--ink)" if r==(prop if prop is not None else cur) else "var(--dim)"}">{cost[r]}</span></div>'
    return f'<div style="display:flex">{o}</div>'
def traits():
    nav=''.join(fr('lit' if i==3 else 'soft',f'<div style="display:flex;align-items:center;height:100%;padding:0 20px;gap:16px">{ic(ico,28)}<span style="flex:1;font-weight:{600 if i==3 else 500};font-size:18px">{n}</span><b style="font:600 18px Hind;color:var(--brass)">{v}</b></div>','height:54px;margin-top:8px',c=10) for i,(ico,n,v) in enumerate(GR))
    rows=[('analytical_reasoning','Analytical Reasoning','Practice taking problems apart and working through the pieces.',2,3),('learning_discipline','Learning Discipline',"Study routines you've developed through practice.",3,None),('perception','Perception','Practice pausing to notice details around you.',1,None)]
    mid=''.join(fr('lit' if p else 'soft',f'''<div style="display:flex;height:100%;padding:24px 26px;gap:24px;align-items:center"><div class=cut style="--c:12px;width:92px;height:92px;background:#0a2a30;display:flex;align-items:center;justify-content:center;flex:none">{ic(i,60)}</div>
      <div style="flex:1"><h3 style="font-size:29px;line-height:1.15">{n}</h3><p style="color:var(--soft);font-size:18px;margin:4px 0 12px">{d}</p>{ranks(c,p)}</div></div>''','height:198px;margin-bottom:16px') for i,n,d,c,p in rows)
    ins=f'''<div style="padding:30px 32px;height:100%;display:flex;flex-direction:column"><div style="display:flex;gap:22px;align-items:center">{ic("analytical_reasoning",84)}<div><h2 style="font-size:35px;line-height:1.1">Analytical Reasoning</h2><span style="color:var(--brass);font-weight:600">Cognition</span></div></div>
     <div style="display:flex;align-items:center;gap:20px;margin:26px 0 20px"><div style="flex:1"><div style="color:var(--dim);font-size:16px">Now</div><div class=serif style="font-size:30px">Rank 2</div></div><span class=serif style="font-size:36px;color:var(--teal)">→</span><div style="flex:1"><div style="color:var(--teal);font-size:16px;font-weight:600">If you choose this</div><div class=serif style="font-size:30px">Rank 3</div></div></div>
     <p style="font-size:20px;padding:16px 0;border-top:1px solid var(--line)">You've spent plenty of time comparing explanations and checking your reasoning.</p>
     <div style="border-top:1px solid var(--line);padding:18px 0"><div style="color:var(--soft);font-size:17px">Progress from logic and problem-solving activities</div><div style="display:flex;align-items:baseline;gap:16px;margin-top:4px"><span class=serif style="font-size:34px;color:var(--dim)">+2%</span><span style="color:var(--teal);font-size:24px">→</span><span class=serif style="font-size:46px;color:#8ff5e8">+3%</span></div></div>
     <div style="border-top:1px solid var(--line);padding-top:16px;display:grid;grid-template-columns:repeat(4,1fr);gap:8px;text-align:center">{"".join(f'<div style="padding:7px 0 5px;background:{"rgba(83,217,202,.16)" if k==3 else "rgba(255,255,255,.035)"};color:{"#8ff5e8" if k==3 else "var(--soft)"}"><div style="font-size:14px">Rank {k}</div><b style="font:600 21px Hind">+{k}%</b></div>' for k in (1,2,3,4))}</div>
     <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;font-size:20px"><span style="color:var(--soft)">Costs</span><b style="font:600 24px Hind;color:var(--brass)">50 points</b></div>{fr("btn gold","Apply rank 3",'width:100%')}</div>'''
    pips=''.join('<i style="width:20px;height:20px;transform:rotate(45deg);border:2px solid #4b6a6a"></i>' for _ in range(4))
    midf=f'<div style="font-size:19px;color:var(--soft)"><b style="color:var(--ink);font-weight:600">950 / 1,000</b> points used</div><span style="width:1px;height:30px;background:var(--line);margin:0 16px"></span><span style="font-size:19px;color:var(--soft);margin-right:8px">Rank 4 used 0 / 4</span><div style="display:flex;gap:14px">{pips}</div>'
    tool=''.join(fr('soft',f'<div style="padding:0 22px;height:100%;display:flex;align-items:center;font-weight:600;font-size:17px;gap:10px">{t}</div>','height:46px',c=9) for t in('Choose a starting background','Undo','Redo'))
    return CSS+f'''<body>{bg("6_along_the_road.png")}{top(1,"What is your background?","Spend exactly 1,000 points across twenty traits. You can change any choice before starting.")}
    <div class=abs style="left:88px;top:178px;width:440px">{window()}{nav}</div>
    <div class=abs style="left:566px;top:178px;width:770px"><div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:18px"><h2 style="font-size:32px">Cognition</h2><div style="display:flex;gap:10px">{tool}</div></div>{mid}</div>
    <div class=abs style="left:1374px;top:178px;width:458px;height:722px">{fr("",ins,"height:100%",c=20)}</div>{foot("Back","Next: Identity",midf)}{corner(84)}</body>'''
def person(x,h,w,c,cloth=0,bag=False):
    """a plain standing silhouette: head, neck, shoulders, arms, legs or a sari/long kurta"""
    k=h/110; W=w/17
    head=f'<ellipse cx="0" cy="-101" rx="8.2" ry="9.6"/>'
    hair='<circle cx="7.5" cy="-99" r="5.2"/>' if cloth==1 else ''
    body='<path d="M-3.6 -94H3.6V-88C9 -86.500 16 -85 17 -78L19.500 -48C19.500 -44 15 -44 14.500 -47L12.500 -66L12 -50C15 -30 16.500 -12 17 0H-17C-16.500 -12 -15 -30 -12 -50L-12.500 -66L-14.500 -47C-15 -44 -19.500 -44 -19.500 -48L-17 -78C-16 -85 -9 -86.500 -3.600 -88Z"/>' if cloth else '<path d="M-3.8 -94H3.8V-88C9 -86.500 17 -86 18 -78L20.500 -46C20.500 -42 16 -42 15.500 -45L13 -68L12.500 -44L11 0H2.200L0 -40L-2.200 0H-11L-12.500 -44L-13 -68L-15.500 -45C-16 -42 -20.500 -42 -20.500 -46L-18 -78C-17 -86 -9 -86.500 -3.800 -88Z"/>'
    b='<path d="M12 -44h17v18h-17zM17 -44c0-6 7-6 7 0" stroke="currentColor" stroke-width="1.500"/>' if bag else ''
    return f'<g transform="translate({x} 237) scale({k*W:.3f} {k:.3f})" fill="{c}" color="{c}">{head}{hair}{body}{b}</g>'
def door(k,lit,fig):
    g=f'd{k}'; st=180/5; pan=''.join(f'<path d="{petal(16,66,i*st,(i+1)*st,1.3,.8)}" fill="{("#ffd993" if i%2 else "#7ff0e0") if lit else ("#6d6342" if i%2 else "#2b6a69")}"/>' for i in range(5))
    return f'''<svg width=100% height=100% viewBox="-28 0 336 250" preserveAspectRatio="xMidYMax slice"><defs><linearGradient id={g} x1=0 y1=0 x2=0 y2=1><stop offset=0 stop-color="{"#ffe3a6" if lit else "#1c4a4f"}"/><stop offset=1 stop-color="{"#c9823a" if lit else "#0c2b31"}"/></linearGradient></defs>
    <rect x=-28 width=336 height=250 fill="{"#6f2622" if lit else "#12333a"}"/>{"".join(f'<path d="M-28 {y}H308" stroke="#000" stroke-opacity=".16"/>' for y in range(10,250,12))}
    <path d="M56 250V98A84 84 0 0 1 224 98V250Z" fill="#f0dfba" opacity="{1 if lit else .42}"/><path d="M68 250V98A72 72 0 0 1 212 98V250Z" fill="#071f24"/><g transform="translate(140 97)">{pan}</g><rect x=70 y=103 width=140 height=147 fill="url(#{g})"/>{fig}<rect x=-28 y=236 width=336 height=14 fill="{"#e9d3a6" if lit else "#28474b"}"/></svg>'''
def household():
    D='#32150f'; N='#061a1e'
    data=[('Parent household','One or two parents or stepparents',lambda c:person(117,116,17,c)+person(162,108,17,c,1)),('Extended family','Aunt, uncle or multigenerational adults',lambda c:person(89,104,15,c,1)+person(122,116,16,c)+person(157,107,15,c,1)+person(190,112,15,c)),
     ('Grandparent household','One or two grandparents',lambda c:person(117,103,17,c,1)+person(161,106,17,c,2)+f'<path d="M185 237V188c0-8 10-8 10-1" stroke="{c}" stroke-width="3.500" fill="none"/>'),('Adult sibling household','A sibling aged 21 or older',lambda c:person(140,114,17,c)),('Appointed guardian','A family friend or hostel warden',lambda c:person(136,113,17,c,2,True))]
    cards=''.join(f'<div style="flex:1">'+fr('lit' if i==0 else 'soft',f'<div style="height:248px">{door(i,i==0,f(D if i==0 else N))}</div><div style="padding:18px 20px"><h3 style="font-size:25px;line-height:1.15">{n}</h3><p style="font-size:17px;color:var(--soft);margin-top:6px;line-height:1.35">{d}</p></div>','height:374px',c=16)+'</div>' for i,(n,d,f) in enumerate(data))
    det=f'''<div style="display:flex;height:100%"><div style="flex:1.25;padding:30px 36px"><span style="color:var(--brass);font-weight:600">Your opening home</span><h2 style="font-size:36px;margin:4px 0 12px">Compact family flat · Modest household</h2><p style="font-size:21px;color:var(--soft);max-width:900px">A family home where the main room does everything: a bed, a study corner cleared at mealtimes, a fan, and storage the household looks after together.</p></div>
     <div style="width:1px;background:var(--line);margin:28px 0"></div><div style="flex:.9;padding:30px 36px"><span style="color:var(--brass);font-weight:600">Everyday life</span><p style="font-size:20px;margin:6px 0 16px">Work schedules and school plans share the same calendar.</p><div style="display:flex;align-items:center;gap:20px"><span style="color:var(--soft);font-size:18px">Household Resources: <b style="color:var(--ink)">rank 1</b></span>{fr("soft",'<div style="padding:0 20px;height:100%;display:flex;align-items:center;font-weight:600;font-size:17px">Edit Household Resources</div>','height:44px',c=9)}</div></div></div>'''
    return CSS+f'''<body>{bg("b3_court.png")}{top(0,"Where did you grow up?","Choose your starting household. This choice costs no points.")}
    <div class=abs style="left:88px;right:88px;top:186px;display:flex;gap:20px">{cards}</div><div class=abs style="left:88px;right:88px;top:592px;height:250px">{fr("",det,"height:100%",c=20)}</div>
    <p class=abs style="left:88px;right:88px;top:866px;text-align:center;color:var(--soft)">Every starting home has a place to sleep, meals, storage and access to school.</p>{foot("Back to title","Next: Traits")}{corner(84)}</body>'''
if __name__=='__main__':
  for n,f in(('1_title',title),('2_traits',traits),('3_household',household)): (O/f'{n}.html').write_text(f(),encoding='utf-8')
