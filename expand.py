import unreal as u, pathlib,json
root=pathlib.Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'SourceArt'
tools=u.AssetToolsHelpers.get_asset_tools()
lib=u.EditorAssetLibrary
def setp(obj,**kw):
    for k,v in kw.items():obj.set_editor_property(k,v)
    return obj
def task(file,folder,options=None):
    if lib.does_asset_exist(folder+'/'+file.stem):return
    task=setp(u.AssetImportTask(),filename=str(file),destination_path=folder,destination_name=file.stem,automated=True,save=True,options=options,replace_existing=True)
    tools.import_asset_tasks([task])
    print('IMPORTED',task.imported_object_paths[:3])
for file in ['scene']:
    for name in ['District','Shopfronts']:
        if name=='Highlands' and (root/'HighlandsB.fbx').exists():name='HighlandsB'
        if lib.does_asset_exist('/Game/Cove/Meshes/'+name):continue
        ui=setp(u.FbxImportUI(),import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False,automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH)
        setp(ui.static_mesh_import_data,combine_meshes=True,auto_generate_collision=False,generate_lightmap_u_vs=False,normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        task(root/(name+'.fbx'),'/Game/Cove/Meshes',ui)
        mesh=lib.load_asset('/Game/Cove/Meshes/'+name)
        print('SLOTS',name,[s.material_slot_name for s in mesh.static_materials])
        setp(mesh.get_editor_property('body_setup'),collision_trace_flag=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        lib.save_loaded_asset(mesh,False)
def setp(obj,**kw):
    for k,v in kw.items():
        try:obj.set_editor_property(k,v)
        except Exception as ex:print('WARNING',k,str(ex))
    return obj
V=u.Vector;C=u.LinearColor
import math
wet=lib.load_asset('/Game/Neon/M_Rain')
neon={f.stem:lib.load_asset('/Game/Neon/M_'+f.stem) for f in (root/'Signs').glob('*.png')}
w=u.EditorLoadingAndSavingUtils.new_blank_map(False)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
def spawn(cls,x=0,y=0,z=0,pitch=0,yaw=0):
    return actors.spawn_actor_from_class(cls,V(x*100,-y*100,z*100),u.Rotator(roll=0,pitch=pitch,yaw=yaw))

def place(name,x,y,yaw=0,layout=-1):
    mesh=lib.load_asset('/Game/Cove/Meshes/'+name)
    a=spawn(u.StaticMeshActor,x,y,0,yaw=yaw)
    cmp=a.static_mesh_component
    cmp.set_static_mesh(mesh)
    a.set_actor_label(name+str(layout))
    if name=='Shopfronts':a.set_actor_enable_collision(False)
    if layout>=0:
        setp(a,tags=[u.Name('Layout'+str(layout))])
        a.set_actor_enable_collision(False)
        a.set_actor_hidden_in_game(True)
    for i,slot in enumerate(mesh.static_materials):
        m=lib.load_asset('/Game/Cove/Materials/M_'+str(slot.material_slot_name))
        assert m,slot
        cmp.set_material(i,wet if name=='District' and str(slot.material_slot_name) in ('Slate','Stone') else m)
place('District',0,0)
place('Shopfronts',0,0)
for x in [-25,25]:
    for y in [-24,-14,-6,6,14,24]:
        place('Grove',x,y)
for n,plan in enumerate([
 'T.T.T/.T.T./T.A.T/.T.T./T.T.T',
 'G...G/.A.A./G.G.G/.A.A./G...G',
 'A.A.A/.G.G./T...T/.G.G./A.A.A',
 '.T.T./G...G/.AAA./G...G/.T.T.',
 'T.G.T/.A.A./..T../.A.A./T.G.T',
 '..G../TT.TT/A...A/TT.TT/..G..']):
    for i,row in enumerate(plan.split('/')):
        for j,c in enumerate(row):
            if c!='.':place(dict(G='Gallery',T='Grove',A='Arcade')[c],(i-2)*7,(j-2)*7,90*((i+n)%2),n)
    for side in range(4):
        for k in range(-2,3):
            if (k+n+side)%4==0:continue
            t=side*math.pi/2
            x=k*8
            y=20
            place(['Gallery','Grove','Arcade'][(side+k+n)%3],x*math.cos(t)-y*math.sin(t),x*math.sin(t)+y*math.cos(t),side*90,n)
spawn(u.PlayerStart,-27,0,1)
spawn(u.PlayerStart,27,0,1,0,180)
atmo=spawn(u.SkyAtmosphere).root_component
setp(atmo,sky_luminance_factor=C(1.89,2.18,2.55,1),aerial_pespective_view_distance_scale=3.1)
def light(a,i,col):
    c=a.light_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_intensity(i)
    c.set_light_color(C(*col,1))
    return c
exec((root.parent/'avenues.py').read_text())
sun=spawn(u.DirectionalLight,0,0,15,-33,-24)
setp(light(sun,.62,(.29,.44,1)),atmosphere_sun_light=True,light_source_angle=1.6,contact_shadow_length=.025,dynamic_shadow_distance_movable_light=8200,dynamic_shadow_cascades=4)
sc=spawn(u.SkyLight).light_component
sc.set_mobility(u.ComponentMobility.MOVABLE)
setp(sc,real_time_capture=True,intensity=.42)
fog=spawn(u.ExponentialHeightFog,0,0,-3)
setp(fog.component,fog_density=.047,fog_height_falloff=.061,start_distance=1820,fog_inscattering_luminance=C(.08,.06,.19,1),fog_max_opacity=.18,enable_volumetric_fog=False)
pp=spawn(u.PostProcessVolume)
setp(pp,unbound=True)
settings=pp.get_editor_property('settings')
for k,v in dict(bloom_intensity=.69,vignette_intensity=.21,motion_blur_amount=0.,film_grain_intensity=0.,auto_exposure_min_brightness=1.15,auto_exposure_max_brightness=1.15,auto_exposure_bias=0.0,auto_exposure_speed_down=1.65,auto_exposure_speed_up=3.,lumen_scene_lighting_quality=1.28,lumen_final_gather_quality=1.36,lumen_scene_detail=1.36,lumen_reflection_quality=1.46,lumen_skylight_leaking=.025,lumen_front_layer_translucency_reflections=False,local_exposure_highlight_contrast_scale=.81,local_exposure_shadow_contrast_scale=.83,color_saturation=u.Vector4(1,1,1,.96)).items():
    setp(settings,**{'override_'+k:True,k:v})
setp(pp,settings=settings)
print('SAVED_MAP',u.EditorLoadingAndSavingUtils.save_map(w,'/Game/Metro'))






