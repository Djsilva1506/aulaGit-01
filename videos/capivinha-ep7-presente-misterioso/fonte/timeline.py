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
    extra={"recap":0.3,"title":0.6,"door":0.3,"card":0.5,"detective":0.4,"clues":0.7,"behind":0.9,"vovo":0.5,"open":0.6,"reveal":0.5,"demo":1.0,"benefits":0.7,"album":0.6,"question":0.3,"teaser":1.5,"cta":0.3,"bye":0.0}
    t+=extra.get(l["scene"],0)
total=round(t+2.2,2)
json.dump({"fps":FPS,"total":total,"lines":L},open("timeline.json","w"),ensure_ascii=False)
print("total",total); [print(l["id"],l["scene"],l["start"],l["dur"]) for l in L]
