import bpy as b, os, json, random as r, mathutils
from math import *
r.seed(95)
R=r.uniform
root=os.path.dirname(__file__)
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
palette={}
groups={}
def mat(name,rgb,rough=.5,metal=0,emit=0):
    m=b.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.roughness=rough
    m.metallic=metal
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    for k,v in [('Base Color',(*rgb,1)),('Roughness',rough),('Metallic',metal),('Emission Color',(*rgb,1)),('Emission Strength',emit)]:p.inputs[k].default_value=v
    palette[name]=[rgb,rough,metal,emit]
for n,c in dict(Chalk=(.72,.66,.54),Sand=(.46,.39,.30),Stone=(.34,.31,.27),Slate=(.055,.065,.07),Linen=(.75,.68,.54),Clay=(.48,.12,.045),Moss=(.085,.115,.045),Fir=(.023,.064,.047),Olive=(.22,.27,.08),Rock=(.105,.113,.12),Snow=(.86,.89,.92)).items():mat(n,c)
for i in range(5):
    t=.68+i*.093
    mat('Teak'+str(i),(.39*t,.143*t,.042*t),.36)
mat('Onyx',(.026,.03,.034),.27,.63)
mat('Brass',(.73,.365,.11),.24,.83)
mat('Lagoon',(.012,.19,.22),.105,.38)
mat('Lake',(.029,.103,.145),.21,.38)
mat('Amber',(1,.415,.115),.4,0,18)
mat('Glow',(1,.69,.34),.4,0,7)
def shape(m,verts,faces,bev=0,smooth=False):
    vs,fs=groups.setdefault((zone,m,bev,smooth),([],[]))
    i=len(vs)
    vs.extend(verts)
    fs.extend(tuple(i+j for j in f) for f in faces)
def box(m,x,y,z,w,d,h,a=0,bev=.012):
    shape(m,[(x+i*w*cos(a)/2-j*d*sin(a)/2,y+j*d*cos(a)/2+i*w*sin(a)/2,z+k*h/2) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],min(bev,w*.2,d*.2,h*.2))
def cone(m,x,y,z,rad,top,h,n=32,jit=0):
    shape(m,[(x+cos(i*tau/n)*s*R(1-jit,1+jit),y+sin(i*tau/n)*s*R(1-jit,1+jit),z+k*h+R(-jit,jit)*h*.4) for k,s in enumerate([rad,top]) for i in range(n)],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],0,not jit)
def teak():return 'Teak'+str(r.randrange(5))
from mathutils import Vector as Vec
from mathutils.noise import ridged_multi_fractal as ridged, noise as perlin
r.seed(13828)
up=Vec((0,0,1))
for _name,_color in {
    'Bark':(.088,.055,.036),'Root':(.047,.035,.026),
    'LeafCedar':(.026,.073,.046),'LeafCypress':(.013,.038,.025),
    'LeafBeech':(.079,.138,.032),'LeafOlive':(.155,.219,.055),
    'LeafWillow':(.234,.298,.104),'LeafReed':(.253,.232,.119),
    'LeafSedge':(.116,.162,.049),'LeafLaurel':(.031,.072,.022),
    'Slopes':(.041,.069,.059),'Forest':(.026,.051,.044),
    'Shale':(.135,.141,.144),'Granite':(.217,.221,.213),
    'Glacier':(.67,.72,.74),'Scree':(.255,.258,.247),
}.items():
    if _name not in palette:mat(_name,_color,.78)

def rayon(a,h=0):
    return Vec((cos(a),sin(a),h))

def taper(p,q,ra,rb,n=6,m='Bark'):
    ax=(q-p).normalized()
    u=ax.orthogonal().normalized()
    v=ax.cross(u)
    ring=[u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    shape(m,[pt+t*radius for pt,radius in ((p,ra),(q,rb)) for t in ring],
          [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],smooth=True)

def leafblade(p,angle,length,tilt,m):
    d=rayon(angle,tilt).normalized()*length
    side=rayon(angle+pi/2,R(-.7,.7))*(length*R(.174,.267))
    mid=p+d*.48+up*(length*.128)
    tip=p+d
    shape(m,[p,mid-side,mid+up*(length*.05),mid+side,tip],
          [(0,1,2),(0,2,3),(2,1,4),(2,4,3)])

def limb(p,v,rad,depth,shade):
    tip=p+v
    q=p+v*.44+rayon(R(0,tau))*v.length*R(.03,.13)
    if depth>=2:
        taper(p-v*.055,q,rad,rad*.72,7)
        taper(q-v*.02,tip,rad*.75,rad*.4,7)
    else:
        taper(p,tip,rad,rad*.27,4)
    if depth==0:
        a=R(0,tau)
        for j in range(14):
            a+=2.39996
            at=p+v*R(.08,1.1)
            leafblade(at,a,R(.106,.231),R(-.68,.65),r.choice(shade))
        return
    a=R(0,tau)
    for j in range(3 if depth<4 else 6):
        a+=R(1.85,2.56)
        f=1-j*(.22 if depth<4 else .104)
        start=q.lerp(tip,2*f-1)
        nd=rayon(a,R(-.32,.79))+v.normalized()*.71+up*.15
        if depth==4:nd=rayon(a,R(.58,1.28))
        if start.z<1.75:nd.z=max(nd.z,.41)
        limb(start,nd.normalized()*(v.length*R(.57,.77)),rad*.52,depth-1,shade)

def specimen(x,y,s):
    base=Vec((x,y,.402))
    shade=r.choice([['LeafOlive','LeafBeech','LeafBeech','LeafWillow'],
                    ['LeafBeech','LeafOlive','LeafLaurel','LeafBeech']])
    for k in range(2):
        v=rayon(R(0,tau))*s*.21+up*s
        if k:v=rayon(R(0,tau))*s*.42+up*s*.73
        limb(base,v,.075*s/(k+1),4,shade)

def clump(x,y,h):
    a=R(0,tau)
    for j in range(38):
        a+=2.3999
        d=rayon(a)
        lift=R(.32,1)
        span=h*R(.45,1.18)
        ground=Vec((x,y,.399))+d*R(.01,.098)
        w=rayon(a+pi/2)*R(.009,.023)
        bend=ground+(d*(1-lift)*.48+up*lift*.72)*span
        tip=ground+(d*(1.18-lift)+up*(lift-.13))*span
        shape(r.choice(('LeafSedge','LeafSedge','LeafOlive','LeafReed','LeafLaurel')),
              [ground-w*.68,ground+w*.68,bend+w,bend-w,tip],
              [(0,1,2,3),(3,2,4)])


mat('Honed',(.6,.54,.4));mat('Paving',(.5,.47,.42))
zone='Promenade'
box('Slate',0,0,-.17,39,39,.28)
for i in range(-15,15):
 for j in range(-15,15):
    box('Stone' if i%6==0 or j%6==0 else 'Slate',(i+.5)*1.2,(j+.5)*1.2,-.04,1.194,1.194,.08,bev=.003)
for side in range(4):
 a=side*pi/2
 def wall(m,x,y,z,w,d,h,b=.01):
    box(m,x*cos(a)-y*sin(a),y*cos(a)+x*sin(a),z,w,d,h,a,b)
 wall('Onyx',0,18.5,2,38,1,4)
 wall('Brass',0,17.95,.21,36,.12,.42)
 wall('Honed',0,17.95,3.94,38,2.68,.32)
 wall('Amber',0,16.63,3.76,36,.04,.06)
 for i in range(-12,12):
    x=(i+.5)*1.5
    wall('Lake',x,17.96,2.04,1.435,.09,3.1)
    wall('Brass',x-.75,17.87,2,.04,.13,3.35)
    if i%4==0:
        wall('Glow',x,17.88,3.37,1.3,.04,.05)
        wall('Paving',x-.75,17.46,1.9,.56,.68,3.8)
    for j in range(5):wall(teak(),x-.6+j*.3,17.58,3.7,.076,1.85,.16)
 for k in range(-2,3):
    x=k*8
    floors=r.randint(2,6) if side!=2 else 1
    wall('Onyx',x,22,4+floors*1.6,7.95,7,floors*3.2)
    for f in range(floors):
        h=4+3.2*f
        wall('Chalk',x,18.2,h+.2,8,1.35,.4)
        for j in range(6):
            t=x+(j-2.5)*1.31
            wall(r.choice(['Lake','Lake','Onyx','Lake','Glow']),t,18.44,h+1.79,1.26,.15,2.75)
            wall('Brass',t-.655,18.2,h+1.8,.066,.58,2.86)
        if k%2:
            for j in range(19):wall(teak(),x+(j-9)*.411,17.9,h+1.8,.085,.44,2.82)
    w=R(9,16)
    h=R(20,68)
    wall('Slate',x*2,52,h/2,w,14,h)
    for f in range(int(h/3)):wall('Lake',x*2,44.88,f*3+1,w,.25,2.48)
zone='Grove'
cone('Stone',0,0,0,1.47,1.47,.42,64)
cone('Brass',0,0,.35,1.49,1.49,.035,64)
for i in range(48):
 a=i*tau/48
 box(teak(),1.32*cos(a),1.32*sin(a),.46,.48,.156,.085,a)
 clump(cos(a)*R(.4,1),sin(a)*R(.4,1),R(.23,.69))
specimen(0,0,2.34)
zone='Gallery'
box('Slate',0,0,1.62,2.75,1.28,3.24)
for s in [-1,1]:
 box('Honed',0,.65*s,1.65,2.56,.06,2.94)
 for j in range(13):
    box(teak(),1.405*s,(j-6)*.1,1.62,.1,.058,3.24)
 box('Amber',0,.695*s,.23,2.49,.02,.045)
box('Onyx',0,0,3.32,3.68,2.4,.16)
zone='Arcade'
for i in [-1,1]:
 cone('Paving',i*1.46,0,0,.42,.33,4.2,48)
 cone('Brass',i*1.46,0,.23,.435,.435,.1,48)
for j in range(15):box(teak(),0,(j-7)*.24,4.26,4.82,.145,.3)
box('Onyx',0,0,4.04,4,.32,.19)
box('Amber',0,0,3.93,3.2,.15,.04)
assets={}
for (zone,m,bev,smooth),(vs,fs) in groups.items():
    mesh=b.data.meshes.new(m)
    mesh.from_pydata(vs,[],fs)
    mesh.materials.append(b.data.materials[m])
    mesh.update()
    uv=mesh.uv_layers.new()
    for face in mesh.polygons:
        axis=max(range(3),key=lambda k:abs(face.normal[k]))
        for idx in face.loop_indices:
            co=mesh.vertices[mesh.loops[idx].vertex_index].co
            uv.data[idx].uv=(co[(axis+1)%3],co[(axis+2)%3])
    obj=b.data.objects.new(zone+'_'+m,mesh)
    scene.collection.objects.link(obj)
    if bev:
        mod=obj.modifiers.new('Edge','BEVEL');mod.width=bev;mod.segments=3;mod.harden_normals=True
        obj.modifiers.new('Normals','WEIGHTED_NORMAL')
    if smooth:
        for f in mesh.polygons:f.use_smooth=len(f.vertices)==4
    assets.setdefault(zone,[]).append(obj)
for name,objs in assets.items():
    b.ops.object.select_all(action='DESELECT')
    for obj in objs:obj.select_set(True)
    b.context.view_layer.objects.active=objs[0]
    b.ops.export_scene.fbx(filepath=os.path.join(root,name+'.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=False,mesh_smooth_type='FACE')
json.dump([palette,list(assets)],open(os.path.join(root,'scene.json'),'w'))
b.ops.object.camera_add(location=(8,-17,2))
cam=scene.camera=b.context.object
cam.rotation_euler=(mathutils.Vector((0,0,3.2))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=24
world=scene.world=b.data.worlds.new('Alpine')
world.use_nodes=True
sky=world.node_tree.nodes.new('ShaderNodeTexSky')
sky.sun_elevation=.065
sky.sun_rotation=2.5
world.node_tree.links.new(sky.outputs[0],world.node_tree.nodes.get('Background').inputs[0])
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.render.resolution_x=1280
scene.render.resolution_y=720
scene.render.filepath=os.path.join(root,'Plaza.png')
b.ops.wm.save_as_mainfile(filepath=os.path.join(root,'Plaza.blend'))

