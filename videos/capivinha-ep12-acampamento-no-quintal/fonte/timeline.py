import json, numpy as np, wave
L=json.load(open("lines_d.json"))
FPS=30; GAP=0.24; t=0.6
def readwav(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768; return a
extra={"hook":1.0,"title":0.3,"setup":0.2,"vovo":0.2,"night":0.6,"scared":0.2,"dark":0.8,"calm":0.2,"reveal":0.6,"tatu":0.5,"help":0.2,"search":0.6,"found":0.8,"roll":1.0,"benefits":0.3,"question":0.3,"teaser":1.1,"cta":0.2,"bye":0.0}
for l in L:
    a=readwav(l["id"]+".wav")
    thr=0.01; idx=np.where(np.abs(a)>thr)[0]
    end=(idx[-1]/44100+0.08) if len(idx) else len(a)/44100
    l["dur"]=round(min(end,len(a)/44100),3)
    hop=44100//FPS; n=int(l["dur"]*FPS)+1
    env=[float(np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2)) if i*hop<len(a) else 0) for i in range(n)]
    mx=max(env) or 1; l["env"]=[round(min(1,e/mx*1.6),2) for e in env]
    l["start"]=round(t,3); t+=l["dur"]+GAP+extra.get(l["scene"],0)
total=round(t+1.95,2)
json.dump({"fps":FPS,"total":total,"lines":L},open("timeline.json","w"),ensure_ascii=False)
print("total",total)
for l in L: print(l["id"],l["scene"],l["start"],l["dur"])
