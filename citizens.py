from pathlib import Path
exec((Path(__file__).parent/'assemble.py').read_text().split("for file in ['scene']")[0])
root=root/'People'
me=u.MaterialEditingLibrary
for name in ('Sam','Maya','Harper','Jordan'):
 folder='/Game/Citizens/'+name
 ui=setp(u.FbxImportUI(),import_mesh=True,import_as_skeletal=True,import_materials=False,import_textures=False,import_animations=True,create_physics_asset=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH)
 setp(ui.skeletal_mesh_import_data,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
 task(root/(name+'.fbx'),folder,ui)
 mesh=lib.load_asset(folder+'/'+name)
 if not mesh:continue
 print('CROWD',name,mesh.get_bounds(),[s.material_slot_name for s in mesh.materials])
 ui=setp(u.FbxImportUI(),import_mesh=False,import_as_skeletal=True,import_materials=False,import_textures=False,import_animations=True,skeleton=mesh.skeleton,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_ANIMATION)
 task(root/(name+'Rest.fbx'),folder,ui)
 lib.save_directory(folder,False,True)
 for file in root.glob(name+'*.png'):
    if 'Roots' not in file.stem:task(file,folder)
 print('PEOPLEFILES',lib.list_assets(folder))

 exec((root.parent.parent/'materials.py').read_text().split('neon={}')[0].replace('/Game/Neon','/Game/Clothes'))
 slots=mesh.materials
 for slot in slots:
    kind=str(slot.material_slot_name).split('_')[0]
    matname='M_'+(name if kind not in ['Top','Pants','Dark','Teeth'] else '')+kind
    path='/Game/Clothes/'+matname
    if lib.does_asset_exist(path):
        slot.material_interface=lib.load_asset(path)
        continue
    newmat(matname)
    setp(m,used_with_skeletal_mesh=True,two_sided=kind in ['Hair','Lash','Brow','Top','Pants'])
    if kind in ('Top','Pants'):
        tint=node('VectorParameter',-730,-260,parameter_name='Tint',default_value=u.LinearColor(.21,.22,.24,1))
        tex=lib.load_asset('/Game/Cove/Textures/T_Oatmeal_D')
        s=node('TextureSample',-740,0,texture=tex)
        uv=node('TextureCoordinate',-1090,0,u_tiling=6,v_tiling=6)
        me.connect_material_expressions(uv,'',s,'UVs')
        prod=node('Multiply',-330,-110)
        me.connect_material_expressions(s,'RGB',prod,'A')
        me.connect_material_expressions(tint,'',prod,'B')
        out(prod,'BASE_COLOR')
        out(mul(prod,.065,270),'EMISSIVE_COLOR')
    elif lib.does_asset_exist(folder+'/'+name+kind):
        tex=lib.load_asset(folder+'/'+name+kind)
        setp(tex,max_texture_size=2048 if kind=='Skin' else 1024)
        lib.save_loaded_asset(tex,False)
        s=node('TextureSample',-760,0,texture=tex)
        out(s,'BASE_COLOR','RGB')
        if kind in ['Brow','Lash','Hair']:
            setp(m,blend_mode=u.BlendMode.BLEND_MASKED,opacity_mask_clip_value=.24)
            out(s,'OPACITY_MASK','A')
        if kind=='Skin':out(mul(s,.09,220),'EMISSIVE_COLOR')
    else:
        out(node('Constant',-390,0,r=.52 if kind=='Teeth' else .019),'BASE_COLOR')
    out(node('Constant',-340,110,r=.25 if kind=='Eye' else .61),'ROUGHNESS')
    finish()
    slot.material_interface=m
 mesh.set_editor_property('materials',slots)
 lib.save_loaded_asset(mesh,False)
 lib.save_directory(folder,False,True)
 print('FINISHED',name)
