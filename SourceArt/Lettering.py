from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from math import *
root=Path(__file__).parent/'Signs'
root.mkdir(exist_ok=True)
colors=['#ff155a','#06deff','#ff5727','#ce29ff','#23ffc0','#ffa32b']
def label(text,x,y,w,h,c,font='arialbd'):
    f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',140)
    a,b,e,g=f.getbbox(text)
    sz=int(140*min(w/(e-a),h/(g-b)))
    f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',sz)
    a,b,e,g=f.getbbox(text)
    d.text((x-(a+e)/2,y-(b+g)/2),text,font=f,fill=c)
def save(n):
    for y in range(0,im.height,5):d.line((0,y,im.width,y),fill=(0,0,0,42))
    im.save(root/(n+'.png'))
ink='#050513'
white='#faf4ff'
for i,name in enumerate(['HOTEL','ARCADE','RAMEN','KARAOKE','VINYL','COFFEE','TOKYO','METRO','CINEMA','CLUB','OPEN','GRILL']):
    c=colors[i%6]
    im=Image.new('RGB',(256,1536),ink if i%3 else c)
    d=ImageDraw.Draw(im,'RGBA')
    d.rounded_rectangle((9,9,246,1526),23,outline=white if i%3==0 else c,width=9)
    d.rectangle((26,26,230,190),fill=c if i%3 else ink)
    label(str(i+1).zfill(2),128,108,165,120,ink if i%3 else white,'impact')
    for j,ch in enumerate(name):
        label(ch,128,215+1180*(j+.5)/len(name),168,1040/len(name),ink if i%3==0 else (white if i%2==0 else c),'impact')
    for y in [1410,1455]:d.line((65,y,128,y+35,191,y),fill=white,width=12)
    save('Tower'+str(i))
for i,(name,sub) in enumerate([('MIDNIGHT','TOKYO   /   RECORDS'),('SKYLINE','HOTEL    +    SPA'),('SUNSET','NOODLE   BAR'),('ELECTRIC','GAME   CENTER'),('ECHO','LIVE   MUSIC'),('WEST END','FOOD   HALL'),('PULSE','DANCE   STUDIO'),('EXPRESS','TOKYO    METRO'),('LANTERN','OPEN   ALL   NIGHT'),('NOVA','CINEMA    /    4F'),('NEON','COCKTAILS'),('NORTH','STATION   EXIT')]):
    c=colors[i%6]
    im=Image.new('RGB',(1024,256),ink)
    d=ImageDraw.Draw(im,'RGBA')
    d.rounded_rectangle((9,9,1015,246),22,outline=c,width=8)
    for j in range(3):d.ellipse((44+14*j,42+14*j,216-14*j,214-14*j),outline=c,width=6)
    label(str(10+i),130,128,83,90,white,'impact')
    label(name,605,94,702,112,white if i%2 else c,'impact')
    label('  '.join(sub),609,196,710,36,c if i%2 else white)
    save('Store'+str(i))
for i,(name,tag) in enumerate([('AFTERGLOW','FESTIVAL    /    TOKYO'),('ORBIT','DIGITAL   GALLERY'),('SUNRISE','THE   CITY   NEVER   SLEEPS'),('REPLAY','RETRO   GAMES'),('WAVE','RADIO    96.4   FM'),('ZENITH','OBSERVATION   DECK')]):
    im=Image.new('RGB',(1024,1024),ink)
    d=ImageDraw.Draw(im,'RGBA')
    c=colors[i]
    for y in range(1024):
        q=sin(pi*y/1024)**2
        d.line((0,y,1024,y),fill=(int(80*q),8,int(133*q)))
    if i%2==0:
        for y in range(70,698):
            w=sqrt(max(0,314**2-(y-384)**2))
            if y<378 or y%29>=(y-378)/16:d.line((512-w,y,512+w,y),fill=(255,int(219-y*.27),int(y*.24)))
        for j in range(52):
            x=j*20
            d.rectangle((x,660-abs(sin(j*94))*145,x+21,739),fill=ink)
    else:
        for k in range(28):
            x=512+105*sin(k*.2)
            y=391+69*cos(k*.22)
            r=299-8*k
            d.ellipse((x-r,y-r,x+r,y+r),outline=c if k%4 else white,width=6)
    label(name,512,810,935,145,white,'impact')
    label('  '.join(tag),512,951,860,46,c)
    save('Ad'+str(i))

