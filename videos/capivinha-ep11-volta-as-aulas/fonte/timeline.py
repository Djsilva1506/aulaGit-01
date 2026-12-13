import json, numpy as np, wave
L=json.load(open("lines_d.json"))
FPS=30; GAP=0.35; t=0.6
def readwav(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768; return a
extra={"hook":2.5,"title":0.5,"morning":0.4,"sneak":0.8,"arrive":0.3,"class":0.3,"chaos":0.8,"panic":0.4,"calm":0.3,"reveal":0.7,"search":1.0,"found":1.2,"mascot":0.8,"benefits":0.5,"question":0.4,"teaser":1.2,"cta":0.3,"bye":0.0}
for l in L:
    a=readwav(l["id"]+".wav")
    thr=0.01; idx=np.where(np.abs(a)>thr)[0]
    end=(idx[-1]/44100+0.08) if len(idx) else len(a)/44100
    l["dur"]=round(min(end,len(a)/44100),3)
    hop=44100//FPS; n=int(l["dur"]*FPS)+1
    env=[float(np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2)) if i*hop<len(a) else 0) for i in range(n)]
    mx=max(env) or 1; l["env"]=[round(min(1,e/mx*1.6),2) for e in env]
    l["start"]=round(t,3); t+=l["dur"]+GAP+extra.get(l["scene"],0)
total=round(t+2.0,2)
json.dump({"fps":FPS,"total":total,"lines":L},open("timeline.json","w"),ensure_ascii=False)
print("total",total)
for l in L: print(l["id"],l["scene"],l["start"],l["dur"])
