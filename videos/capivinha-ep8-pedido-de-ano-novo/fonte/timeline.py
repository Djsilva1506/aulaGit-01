import json, numpy as np, wave
L=json.load(open("lines_d.json"))
FPS=30; GAP=0.35; t=0.8
def readwav(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768; return a
for l in L:
    a=readwav(l["id"]+".wav")
    # trim trailing silence
    thr=0.01; idx=np.where(np.abs(a)>thr)[0]
    end=(idx[-1]/44100+0.08) if len(idx) else len(a)/44100
    l["dur"]=round(min(end,len(a)/44100),3)
    hop=44100//FPS; n=int(l["dur"]*FPS)+1
    env=[float(np.sqrt(np.mean(a[i*hop:(i+1)*hop]**2)) if i*hop<len(a) else 0) for i in range(n)]
    mx=max(env) or 1; l["env"]=[round(min(1,e/mx*1.6),2) for e in env]
    l["start"]=round(t,3); t+=l["dur"]+GAP
    extra={"hook":0.2,"title":0.5,"boom":0.5,"ears":0.2,"wish":0.4,"idea":0.6,"reveal":0.6,"demo":1.1,"benefits":0.4,"pipoca":0.5,"count":0.15,"newyear":0.3,"question":0.6,"share":0.4,"teaser":1.4,"cta":0.3,"bye":0.0}
    t+=extra.get(l["scene"],0)
    if l["id"].startswith("l12"): t=l["start"]+1.0
    if l["id"]=="l13": t+=0.9
total=round(t+2.2,2)
S={l["scene"]:l["start"] for l in reversed(L)}
booms=[S["hook"]+d for d in (.1,1.4,2.8,3.9)]+[S["boom"]+d for d in (.1,1.3,2.5,3.4)]+[S["ears"]+d for d in (.6,2.6)]+[S["wish"]+1.3,S["idea"]+.5]
json.dump({"fps":FPS,"total":total,"lines":L,"booms":[round(b,3) for b in booms]},open("timeline.json","w"),ensure_ascii=False)
print("total",total); [print(l["id"],l["scene"],l["start"],l["dur"]) for l in L]
