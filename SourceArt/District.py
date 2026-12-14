from pathlib import Path
base=Path(__file__).with_name('Plaza.py').read_text()
area=base[base.index("zone='Promenade'"):base.index("zone='Grove'")]
area=area.replace("Promenade","District").replace("39,39","63,63").replace("range(-15,15)","range(-25,25)").replace('bev=.003','bev=0').replace('range(-12,12)','range(-20,20)').replace('range(-2,3)','range(-4,5)').replace('38,','62,').replace('36,','60,').replace('x,22,','x,34,').replace('x*2,52','x*2,64').replace('x*2,44.88','x*2,56.88').replace('a,b)','a,0)')
import re
area=re.sub(r'(?<=,)(1[678]\.\d+)',lambda m:str(float(m[1])+12),area)
decor=Path(__file__).with_name('Nightlife.py').read_text().split("zone='Nightlife'")[1].split('exec(base')[0]
decor=decor.replace('range(-2,3)','range(-4,5)').replace('range(-36,36)','range(-60,60)').replace('shop in range(6)','shop in range(10)').replace('x=-15+','x=-27+').replace('16+strand','28+strand')
decor=re.sub(r'(?<=,)(1[267]\.\d+)',lambda m:str(float(m[1])+12),decor)
exec(base.split("zone='Promenade'")[0])
exec(area)
zone='Shopfronts'
exec(decor)
exec(base[base.index('assets={}'):base.index('json.dump')])
b.ops.wm.save_as_mainfile(filepath=os.path.join(root,'District.blend'))
