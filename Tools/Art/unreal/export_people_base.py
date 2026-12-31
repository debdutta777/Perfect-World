import unreal, os, json
O='D:/PWWork/mahakaran/s8/mh'; os.makedirs(O,exist_ok=True)
def ex(path,kind):
    a=unreal.load_asset(path)
    if not a: print('PWX MISSING',path); return
    t=unreal.AssetExportTask(); t.object=a; t.filename='%s/%s.%s'%(O,path.split('/')[-1],'tga' if kind=='tex' else 'fbx'); t.automated=True; t.prompt=False; t.replace_identical=True
    if kind=='mesh': t.exporter=unreal.SkeletalMeshExporterFBX(); o=unreal.FbxExportOption(); o.level_of_detail=True; o.vertex_color=False; o.export_morph_targets=False; t.options=o
    elif kind=='anim': t.exporter=unreal.AnimSequenceExporterFBX(); t.options=unreal.FbxExportOption()
    else: t.exporter=unreal.TextureExporterTGA()
    print('PWX',path,type(a).__name__,unreal.Exporter.run_asset_export_task(t))
M='/MetaHumanCharacter/'
for p in ('Body/IdentityTemplate/SKM_Body','Face/SKM_Face'): ex(M+p,'mesh')
for t in ('Textures/T_Gray_Head_D','Textures/T_Gray_Body_D','Textures/T_Gray_Eyes_D','Textures/T_Gray_Body_R','Textures/T_BodyHideMask','Textures/T_MH_BentNormal_AO','Lookdev_UHM/Eye/Textures/T_EyeSclera_D'): ex(M+t,'tex')
for t in ('T_MetaHumanIdentity_Head_D','T_MetaHumanIdentity_Head_N','T_MetaHumanIdentity_Eye_D'): ex('/MetaHuman/IdentityTemplate/DefaultArchetypeTexture/'+t,'tex')
C='/Game/Characters/Mannequins/'
ex(C+'Meshes/SKM_Quinn_Simple','mesh'); ex(C+'Meshes/SKM_Manny_Simple','mesh')
for a in ('MM_Idle','Walk/MF_Unarmed_Walk_Fwd','Jog/MF_Unarmed_Jog_Fwd'): ex(C+'Anims/Unarmed/'+a,'anim')
AL=unreal.AnimationLibrary
for p in unreal.EditorAssetLibrary.list_assets(C+'Anims/Unarmed'):
    a=unreal.load_asset(p.split('.')[0])
    if isinstance(a,unreal.AnimSequence): print('PWX ANIM',a.get_name(),AL.get_sequence_length(a),AL.is_root_motion_enabled(a),a.get_editor_property('skeleton').get_path_name(), a.get_editor_property('rate_scale'))
for m in (M+'Body/IdentityTemplate/SKM_Body',M+'Face/SKM_Face'):
    a=unreal.load_asset(m)
    if a: print('PWX SK',m,a.get_editor_property('skeleton').get_path_name() if a.get_editor_property('skeleton') else None,[ (str(x.material_slot_name),x.material_interface.get_path_name() if x.material_interface else None) for x in a.get_editor_property('materials')])
r=unreal.AssetRegistryHelpers.get_asset_registry(); r.scan_paths_synchronous(['/MetaHumanCharacter','/MetaHuman'],True)
for x in r.get_assets_by_path('/MetaHumanCharacter',True)+r.get_assets_by_path('/MetaHuman',True):
    c=str(x.asset_class_path.asset_name)
    if c in('SkeletalMesh','GroomAsset','GroomBindingAsset','AnimSequence','ChaosOutfitAsset','PoseAsset','Skeleton') or (c=='Texture2D' and any(k in str(x.asset_name).lower() for k in('head','face','body','skin'))): print('PWX REG',c,x.package_name)

# how fast the walk and the jog really go: the lower foot against the hips
P=unreal.AnimPoseExtensions
for n in ('Walk/MF_Unarmed_Walk_Fwd','Walk/MF_Unarmed_Walk_Bwd','Walk/MF_Unarmed_Walk_Left','Walk/MF_Unarmed_Walk_Right','Jog/MF_Unarmed_Jog_Fwd','Jog/MF_Unarmed_Jog_Bwd','Jog/MF_Unarmed_Jog_Left','Jog/MF_Unarmed_Jog_Right'):
    a=unreal.load_asset(C+'Anims/Unarmed/'+n)
    if not a: print('PWX no',n); continue
    L=AL.get_sequence_length(a); N=60; o=unreal.AnimPoseEvaluationOptions(); rows=[]
    for i in range(N+1):
        p=P.get_anim_pose_at_time(a,min(L*i/N,L-.0001),o); W=unreal.AnimPoseSpaces.WORLD
        rows.append([ (v.translation.x,v.translation.y,v.translation.z) for v in (P.get_bone_pose(p,b,W) for b in ('root','pelvis','foot_l','foot_r','ball_l','ball_r'))])
    print('PWX SPEED',n,round(L,3),'root end',[round(x,1) for x in rows[-1][0]],'z', [ [round(r[k][2]) for r in rows[::10]] for k in (2,3)],
      'v', [round(((rows[i+1][k][0]-rows[i][k][0])**2+(rows[i+1][k][1]-rows[i][k][1])**2)**.5/(L/N)) for i in range(0,N,3) for k in ([4] if rows[i][4][2]<rows[i][5][2] else [5])])
