import math
me=u.MaterialEditingLibrary
def newmat(n):
    global m
    path='/Game/Neon/'+n
    m=lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(n,'/Game/Neon',u.Material,u.MaterialFactoryNew())
    me.delete_all_material_expressions(m)
    return m
def node(t,x,y,**kw):
    return setp(me.create_material_expression(m,getattr(u,'MaterialExpression'+t),x,y),**kw)
def out(a,p,o=''):
    assert me.connect_material_property(a,o,getattr(u.MaterialProperty,'MP_'+p))
def mul(n,k,y=0):
    s=node('Multiply',-230,y,const_b=k)
    assert me.connect_material_expressions(n,'',s,'A')
    return s
def finish():
    me.recompile_material(m)
    lib.save_loaded_asset(m,False)
neon={}
for f in (root/'Signs').glob('*.png'):
    task(f,'/Game/Ads')
    tex=lib.load_asset('/Game/Ads/'+f.stem)
    neon[f.stem]=newmat('M_'+f.stem)
    setp(m,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True)
    out(mul(node('TextureSample',-590,0,texture=tex),6 if 'Ad' in f.stem else 9),'EMISSIVE_COLOR')
    finish()
wet=newmat('M_Rain')
uv=node('TextureCoordinate',-1110,0,u_tiling=.28,v_tiling=.28)
for idx,(ch,mult,prop,mode) in enumerate([('D',.32,'BASE_COLOR','COLOR'),('R',.25,'ROUGHNESS','MASKS'),('N',1,'NORMAL','NORMAL')]):
    tex=lib.load_asset('/Game/Cove/Textures/T_Charcoal_'+ch)
    n=node('TextureSample',-720,idx*320,texture=tex,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode))
    me.connect_material_expressions(uv,'',n,'UVs')
    out(mul(n,mult,idx*320) if idx<2 else n,prop)
out(node('Constant',-320,222,r=.24),'METALLIC')
finish()
