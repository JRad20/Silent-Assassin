from pathlib import Path
import bpy as b,json,struct
root=Path(__file__).parent
def read(n):
 f=open(root/(n+'.glb'),'rb');f.seek(12);size=struct.unpack('<I',f.read(4))[0];f.read(4);d=json.loads(f.read(size));f.read(8)
 return d,f.read()
for n in ['Sam','Maya','Harper','Jordan']:
 for idle in [False,True]:
    base=(('harper' if n=='Jordan' else n.lower())+'-idle') if idle else n.lower()
    if not (root/(base+'.glb')).exists():continue
    d,buf=read(base)
    b.ops.wm.read_factory_settings(use_empty=True)
    sc=b.context.scene
    sc.render.fps=30
    b.ops.import_scene.gltf(filepath=str(root/(base+'.glb')))
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    rig.name='Pedestrian'
    sc.frame_start=0
    sc.frame_end=round(rig.animation_data.action.frame_range.y)
    sc.frame_set(0)
    print(n,idle,sc.frame_end,rig.matrix_world,flush=True)
    world=rig.matrix_world.copy()
    rig.parent=None
    rig.matrix_world=world
    b.context.view_layer.update()
    objs=[]
    for m in d['materials']:
        old=b.data.materials.get(m['name'])
        if not old:continue
        lower=m['name'].lower()
        kind='Dark'
        for phrase,key in [('eyebrow','Brow'),('eyelashes','Lash'),('low-poly','Eye'),('.body','Skin'),('.shoes','Shoe'),('short01','Hair'),('ponytail','Hair'),('afro','Hair'),('teeth','Teeth'),('top','Top'),('bottom','Pants'),('trousers','Pants'),('business','Top'),('fine hair','Roots')]:
            if phrase in lower:kind=key
        old.name=kind
        if idle or kind in ['Dark','Teeth','Top','Pants']:continue
        tex=m.get('pbrMetallicRoughness',{}).get('baseColorTexture')
        if tex:
            img=d['images'][d['textures'][tex['index']]['source']]
            view=d['bufferViews'][img['bufferView']]
            off=view.get('byteOffset',0)
            ext='.png' if 'png' in img['mimeType'] else '.jpg'
            (root/(n+kind+ext)).write_bytes(buf[off:off+view['byteLength']])
    for o in list(sc.objects):
        if o.type!='MESH':continue
        if o.parent!=rig or max(o.dimensions)<.001 or o.name.startswith('Hairline'):
            b.data.objects.remove(o,do_unlink=True);continue
        if len(o.material_slots)==1 and o.material_slots[0].name=='Top':
            o.data.materials.append(b.data.materials.new('Pants'))
            print('SPLIT',o.name,min(v.co.z for v in o.data.vertices),max(v.co.z for v in o.data.vertices))
            cutoff=max(v.co.z for v in o.data.vertices)*.638
            for p in o.data.polygons:
                if p.center.z<cutoff and abs(p.center.x)<.205:p.material_index=1
        if len(o.data.vertices)>18000:
            b.context.view_layer.objects.active=o
            mod=o.modifiers.new('Budget','DECIMATE')
            mod.ratio=.42
            b.ops.object.modifier_move_to_index(modifier=mod.name,index=0)
            b.ops.object.modifier_apply(modifier=mod.name)
        objs.append(o)
    b.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    b.context.view_layer.objects.active=objs[0]
    b.ops.object.join()
    skin=b.context.object
    skin.name=n
    print(n,[(m.name)for m in skin.material_slots],skin.dimensions,flush=True)
    rig.select_set(True)
    b.context.view_layer.objects.active=rig
    name=n+('Rest' if idle else '')
    if not idle:b.ops.wm.save_as_mainfile(filepath=str(root/(n+'.blend')))
    b.ops.export_scene.fbx(filepath=str(root/(name+'.fbx')),use_selection=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,mesh_smooth_type='FACE',use_mesh_modifiers=False)
