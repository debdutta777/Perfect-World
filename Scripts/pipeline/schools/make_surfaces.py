"""Write surfaces_magischool.json from the colours in the kit, so that Unreal and the pictures agree."""
import json, re
D=str(__import__('pathlib').Path(__file__).resolve().parents[3]).replace(chr(92),'/')+'/Tools/Art/'
src=open(D+'blender/kit_magischool_lib.py',encoding='utf-8').read(); src=src[src.index('def looks()'):]+open(D+'blender/view_magischool_more.py',encoding='utf-8').read().replace('L.','')
def srgb(c): return [round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055)) for v in c]
num=lambda s:[float(v) for v in s.split(',') if v.strip()]
rows={}
for n,c,r,rest in re.findall(r'\bcast\("(ms_\w+)", \(([^)]*)\), ([\d.]+)(.*)',src):
    metal=1.0 if re.search(r', 0, 1\.0\)$',rest.strip()) else 0.0
    if n in rows: continue
    rows[n]=dict(id=n,kind='plain',tint=srgb(num(c)),roughness=float(r),metallic=metal)
    j=re.match(r', \(([^)]*)\)',rest)
    if j: rows[n]['joint_m']=num(j.group(1))[:2]
for n,c,_,r in re.findall(r'\bwood\("(ms_\w+)", \(([^)]*)\), \(([^)]*)\), ([\d.]+)',src): rows[n]=dict(id=n,kind='plain',tint=srgb(num(c)),roughness=float(r),metallic=0.0,note='strips along the length; needs a bamboo or timber texture')
for n,c,_ in re.findall(r'\bturf\("(ms_\w+)"(?:, \(([^)]*)\), \(([^)]*)\))?',src): rows[n]=dict(id=n,kind='plain',tint=srgb(num(c) if c else [.10,.17,.035]),roughness=.9,metallic=0.0)
teal=[47,209,196]
for n,c,p in re.findall(r'\blight\("(ms_\w+)", (TEAL|\([^)]*\)), ([\d.]+)',src):
    if n not in rows: rows[n]=dict(id=n,kind='emissive',tint=teal if c=='TEAL' else srgb(num(c.strip('()'))),strength=float(p))
for n in ('ms_glass','ms_glass_line','ms_glass_dense','ms_glass_rail'): rows[n]=dict(id=n,kind='glass',tint=[214,238,236],note={'ms_glass_line':'thin teal lines every 4.8 m'}.get(n,'clear'))
for n in ('ms_field','ms_veil','ms_holo','ms_holo_soft','ms_beast','ms_shield'): rows[n]=dict(id=n,kind='field',tint=teal,note='additive, bright at the edge, nearly clear face on; no such parent material in Unreal yet')
for n in ('ms_water','ms_water_still','ms_pool'): rows[n]=dict(id=n,kind='water',tint=[18,60,64] if n!='ms_pool' else [40,134,142],note='needs a water parent; single layer water costs a reflection pass')
json.dump({"about":"Magitech schools of 2042 (Docs/SCHOOLS_2042_LOOK.md). Colours are read from kit_magischool_lib.looks(). DRAFT: field and water rows need new parent materials, and glass_line needs a line mask. Not imported or seen in Unreal yet. ms_far_*, ms_person_* and leaf cards are for the pictures only.",
 "surfaces":sorted(rows.values(),key=lambda r:r['id'])},open(D+'surfaces_magischool.json.draft','w',encoding='utf-8',newline='\n'),indent=1)
print(len(rows))
