plane=lib.load_asset('/Engine/BasicShapes/Plane')
cube=lib.load_asset('/Engine/BasicShapes/Cube')
black=lib.load_asset('/Game/Cove/Materials/M_Onyx')
def at(s,x,y,z):
    a=s*math.pi/2
    return V((x*math.cos(a)-y*math.sin(a))*100,(y*math.cos(a)+x*math.sin(a))*100,z*100)
def panel(s,x,y,z,w,h,n):
    for face in [False,True]:
        rot=u.Rotator(pitch=0,yaw=s*90,roll=90 if face else 0)
        a=actors.spawn_actor_from_class(u.StaticMeshActor,at(s,x,y if face else y-.09,z),rot)
        a.set_actor_enable_collision(False)
        a.set_actor_label(n if face else 'Frame')
        cmp=a.static_mesh_component
        cmp.set_static_mesh(plane if face else cube)
        cmp.set_material(0,neon[n] if face else black)
        cmp.set_cast_shadow(False)
        a.set_actor_scale3d(V(w,h,1) if face else V(w+.11,.15,h+.11))
colors=[(1,.012,.14),(.01,.48,1),(1,.12,.02),(.58,.02,1),(.01,1,.65),(1,.44,.06)]
for s in range(4):
    for j in range(10):
        x=-27+j*6
        k=(s*5+j)%12
        panel(s,x,-28.48,3.53,5.26,1.21,'Store'+str(k))
        panel(s,x-2.67,-28.24,8.57+(j%2)*.9,1.25,8+(j%2)*1.5,'Tower'+str((k+3)%12))
        if j%2==0:panel(s,x+1.69,-28.92,8.57,6.68,7.22,'Ad'+str((s*3+j//2)%6))
        else:panel(s,x+1.61,-29.05,6.52,2.18,4.09,'Tower'+str((k+7)%12))
        if j%2==1:
            p=actors.spawn_actor_from_class(u.PointLight,at(s,x,-27.67,3.48))
            c=light(p,74,colors[k%6])
            setp(c,attenuation_radius=1110,source_radius=64,cast_shadows=False,specular_scale=.56)
    for j in [-1,1]:
        panel(s,16*j,-29.26,14.55,9.1,2.14,'Store'+str((s*3+j+4)%12))
        p=actors.spawn_actor_from_class(u.PointLight,at(s,8*j,-8.5,4.9))
        c=light(p,82,(.48,.62,1) if j<0 else (1,.58,.49))
        setp(c,attenuation_radius=1650,source_radius=105,cast_shadows=False,specular_scale=.16)

    for j in [-1,0,1]:
        p=actors.spawn_actor_from_class(u.PointLight,at(s,12*j,-18,4.3))
        c=light(p,68,(.77,.82,1) if j else (1,.59,.38))
        setp(c,attenuation_radius=1350,source_radius=80,cast_shadows=False,specular_scale=.21)
