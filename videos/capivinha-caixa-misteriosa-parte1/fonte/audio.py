import json, numpy as np, wave
SR=44100; TL=json.load(open("timeline.json")); T=TL["total"]; N=int(T*SR)+SR
L={l["scene"]:l for l in TL["lines"]}
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
def add(buf,sig,t,g=1.0):
    i=int(t*SR)
    if i<0 or i>=len(buf): return
    n=min(len(sig),len(buf)-i); buf[i:i+n]+=sig[:n]*g
tt=lambda d:np.arange(int(d*SR))/SR
def kt(l,w):
    i=l["text"].lower().find(w.lower()); return 0 if i<0 else i/len(l["text"])*l["dur"]*.95
nf=lambda n:440*2**((n-69)/12)
def pluck(f,d,a=.25,dec=7):
    x=tt(d);env=np.exp(-x*dec)*(1-np.exp(-x*500));return a*env*(np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)+.1*np.sin(6*np.pi*f*x))
def ding(f=1320,d=1.2,a=.35):x=tt(d);return (np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*2.01*x))*np.exp(-x*4)*a
def pop():x=tt(.12);return np.sin(2*np.pi*(300+900*x/.12)*x)*np.exp(-x*30)*.5
def boing():x=tt(.4);return np.sin(2*np.pi*(200+150*np.sin(x*40)*np.exp(-x*5))*x)*np.exp(-x*6)*.4
def thump():x=tt(.35);return np.sin(2*np.pi*(55+70*np.exp(-x*18))*x)*np.exp(-x*9)*.9
def whoosh(d=.45):x=tt(d);f=300+900*(x/d);ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.sin(np.pi*x/d)**2*.18
def tick():x=tt(.08);return (np.sin(2*np.pi*1500*x)+.5*np.sin(2*np.pi*2300*x))*np.exp(-x*70)*.5
def shimmer(d=1.4,a=.25):
    s=np.zeros(int(d*SR))
    for i,n in enumerate([81,84,88,91,93,96,100]):
        p=ding(nf(n),1.0,.6); o=int(i*.07*SR); s[o:o+len(p)]+=p[:len(s)-o]
    return s*a
def stinger():
    s=np.zeros(int(2.5*SR))
    for n in (45,57,60,64,69): s+=pluck(nf(n),2.5,.22,2.2)
    x=tt(2.5);s+=np.sin(2*np.pi*(40+30*np.exp(-x*6))*x)*np.exp(-x*2.5)*.7
    return s
def rise(d):x=tt(d);f=180+620*(x/d)**1.5;ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*(x/d)**1.2*.12
def doorbell():return np.concatenate([ding(nf(81),.55,.45)[:int(.45*SR)],ding(nf(77),1.2,.45)])
voice=np.zeros(N,np.float32);sfx=np.zeros(N,np.float32);mus=np.zeros(N,np.float32)
for l in TL["lines"]: add(voice,rd(l["id"]+".wav"),l["start"])
# ---- suspense music: Am F Dm E, pizzicato, 104 bpm
b=60/104;prog=[[57,60,64],[53,57,60],[50,53,57],[52,56,59]];t=0;bar=0
while t<T:
    ch=prog[bar%4]
    for k in range(8):
        n=ch[[0,1,2,1,0,2,1,2][k]]+12; add(mus,pluck(nf(n),b,.08,9),t+k*b/2)
    add(mus,pluck(nf(ch[0]-12),b*2,.25,3),t); add(mus,pluck(nf(ch[0]-12),b*2,.2,3),t+2*b)
    for k in (0,2): add(mus,thump()*.25,t+k*b)
    t+=4*b;bar+=1
# music envelope: quieter in note/wink, stop at freeze, back in CTA
env=np.ones(N,np.float32)
op=L["open"];fz=op["start"]+op["dur"]*.95;cta=L["cta"]["start"]
a=int((op["start"])*SR);bz=int(fz*SR);c=int(cta*SR)
env[a:bz]=np.linspace(1,.3,bz-a);env[bz:c]=0;env[c:c+int(1.5*SR)]=np.linspace(0,1,int(1.5*SR))
mus*=env
# ---- sfx
for tt_ in (0.35,1.0,1.65,2.6,3.25,3.9): add(sfx,thump(),tt_,.9)
add(sfx,shimmer(1.4,.2),0.1)
add(sfx,doorbell(),L["door"]["start"]-.15,.9); add(sfx,pop(),L["door"]["start"]+.5)
n=L["note"]; add(sfx,whoosh(.4),n["start"]-.1,.8); add(sfx,shimmer(1.2,.2),n["start"]+kt(n,"mudar"))
m=L["mom"]; add(sfx,whoosh(.6),m["start"]+.2,.9); add(sfx,pop(),m["start"]+1.5); add(sfx,boing(),m["start"]+1.3,.5)
d=L["detective"]; seg=L["pause"]["start"]-d["start"]
for i in range(3): add(sfx,pop(),d["start"]+i*seg/3); add(sfx,whoosh(.3),d["start"]+i*seg/3-.1,.6)
add(sfx,boing(),d["start"]+.3,.6)
for k in range(3): add(sfx,thump(),d["start"]+2*seg/3+k*.8,.9)
p=L["pause"]; add(sfx,pop(),p["start"],1.0); [add(sfx,ding(1568,.8,.3),p["start"]+1+i*.45) for i in range(3)]
s=L["signals"]; add(sfx,shimmer(1.6,.3),s["start"]); add(sfx,thump(),s["start"]+.2,.7)
w=L["wink"]; add(sfx,ding(2637,.9,.35),w["start"]+w["dur"]*.45)
cd=L["countdown"]; add(sfx,rise(cd["dur"]+.2),cd["start"],1.0)
for wd in ("três","dois","um..."): add(sfx,tick(),cd["start"]+kt(cd,wd)); add(sfx,thump(),cd["start"]+kt(cd,wd),.6)
add(sfx,shimmer(2.0,.35),op["start"]+.3); add(sfx,whoosh(.7),op["start"]+.3,.8)
add(sfx,stinger(),fz,1.0)
ct=L["cta"]
for wd in ("segue","curte","comenta","link"): add(sfx,pop(),ct["start"]+kt(ct,wd)); add(sfx,ding(1568,.8,.3),ct["start"]+kt(ct,wd)+.45)
add(sfx,boing(),L["bye"]["start"],.6)
def lp(x,a):
    y=np.empty_like(x);acc=0.0
    for i in range(len(x)): acc+=a*(x[i]-acc);y[i]=acc
    return y
mus=lp(mus,.3);sfx=lp(sfx,.55)
ev=np.abs(voice);k=int(.25*SR);sm=np.convolve(ev,np.ones(k)/k,mode='same');duck=1-0.65*np.clip(sm*12,0,1)
mix=voice+mus*duck*.45+sfx*.4
fade=np.ones(N);fl=int(1.2*SR);fade[-fl:]=np.linspace(1,0,fl);mix*=fade
mix=mix[:int(T*SR)];mix=mix/max(1e-6,np.max(np.abs(mix)))*0.75
wv=wave.open("mix.wav","wb");wv.setnchannels(1);wv.setsampwidth(2);wv.setframerate(SR);wv.writeframes((mix*32767).astype(np.int16).tobytes());wv.close()
P=np.abs(np.fft.rfft(mix))**2;fr=np.fft.rfftfreq(len(mix),1/SR);print("ok",T,"HF%%=%.2f"%(100*P[fr>6000].sum()/P.sum()))
