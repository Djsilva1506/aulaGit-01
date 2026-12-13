import json, numpy as np, wave
L=json.load(open("lines_d.json"))
FPS=30; GAP=0.24; t=0.6
def readwav(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768; return a
extra={"hook":2.8,"title":0.3,"morning":0.2,"sneak":0.7,"arrive":0.2,"class":0.1,"chaos":0.7,"panic":0.2,"calm":0.1,"reveal":0.5,"search":0.8,"found":1.2,"mascot":0.6,"benefits":0.3,"question":0.3,"teaser":1.1,"cta":0.2,"bye":0.0}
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
