import math,random,wave,struct,pathlib
root=pathlib.Path(__file__).resolve().parent
random.seed(791)
for name,notes in dict(Pulse=[120,72],Won=[392,587,784],Miss=[185,139],Lost=[293,220,146],Ready=[392,523]).items():
    samples=[]
    for i in range(44100):
        v=0
        for j,f in enumerate(notes):
            t=i/44100-j*(.012 if name=='Pulse' else .114)
            if t<0:continue
            phase=math.tau*f*t
            if name=='Pulse':
                v+=(math.sin(phase+3*(1-math.exp(-100*t)))+random.uniform(-1,1)*math.exp(-170*t))*math.exp(-29*t)
            else:
                v+=(math.sin(phase)+.22*math.sin(phase*2.003))*min(1,t*220)*math.exp(-7*t)
        samples.append(int(8400*v))
    with wave.open(str(root/(name+'.wav')),'wb') as out:
        out.setparams((1,2,44100,0,'NONE','NONE'))
        out.writeframes(struct.pack('<44100h',*samples))
