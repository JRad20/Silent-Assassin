from pathlib import Path
base=Path(__file__).with_name('Plaza.py').read_text()
exec(base.split("zone='Promenade'")[0])
zone='Nightlife'
for side in range(4):
 a=pi*side/2
 def pt(x,y,z):
    return Vec((x*cos(a)-y*sin(a),y*cos(a)+x*sin(a),z))
 def bar(m,x,y,z,w,d,h):
    box(m,*pt(x,y,z),w,d,h,a,bev=.003)
 for i in range(-2,3):
    x=6*i
    X,Y,Z=pt(x,16.65,0)
    cone('Onyx',X,Y,0,.094,.073,8.1,16)
    for z in [.14,.22,1.12,6.74,7.16,7.98]:cone('Brass',X,Y,z,.126,.126,.056,16)
    bar('Onyx',x,16.65,7.18,.1,1.6,.12)
    bar('Onyx',x,16.65,2.3,.3,.34,.79)
    for j in range(6):bar('Brass',x,16.456,2.18+j*.052,.23,.015,.024)
 for strand in range(5):
    for i in range(-36,36):
        def wire(k):
            return pt(k*.5,16+strand*.287,7.26-(.31+strand*.17)*sin(k*pi/12)**2)
        taper(wire(i),wire(i+1),.012,.012,6,'Onyx')
 for shop in range(6):
    x=-15+shop*6
    if (shop+side)%2==0:
        bar('Onyx',x,17.02,2.87,5.9,1.46,.12)
        for k in range(-4,5):
            X,Y,_=pt(x+k*.568,16.56,0)
            cone('Onyx',X,Y,2.55,.024,.024,.34,10)
            cone('Onyx',X,Y,2.09,.105,.105,.55,16)
            for j in range(10):
                radius=lambda t: .11+.057*sin(pi*t/10)**.55
                cone('Amber' if k%3 else 'Glow',X,Y,2.132+j*.046,radius(j),radius(j+1),.0446,20)
    else:
        for k in range(13):bar('Teak1',x-2.6+k*.17,17.74,1.46,.073,.15,2.83)
        for k in range(3):
            bar('Onyx',x+1.44,17.78,.62+k*.75,2.16,.24,.058)
            bar('Glow',x+1.44,17.649,.59+k*.75,2.04,.024,.012)
 for j in range(15):
    bar('Stone',(j-7)*.73,12.48,.004,.36,2.21,.006)
 for x in [-8,8]:
    bar('Brass',x,12.47,.004,3.45,.14,.006)
    for j in range(31):bar('Onyx',x+(j-15)*.1,12.47,.009,.045,.094,.004)
exec(base[base.index('assets={}'):base.index('json.dump')])
b.ops.wm.save_as_mainfile(filepath=os.path.join(root,'Nightlife.blend'))
