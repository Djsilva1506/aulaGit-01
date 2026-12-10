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
def chime():
    s=np.zeros(int(1.5*SR))
    for i,n in enumerate([72,76,79,84]):
        p=ding(nf(n),1.2,.25); o=int(i*.09*SR); s[o:o+len(p)]+=p[:len(s)-o]
    return s
def breeze(d=1.0,a=.12):
    x=tt(d);f=600+300*np.sin(np.pi*x/d);ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.sin(np.pi*x/d)**2*a
def rewind(d=.6):x=tt(d);f=1400-1100*(x/d);ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.sin(np.pi*x/d)*.15
def track(prog,bpm,t0,t1,lead=None,oct=12,a=.08,dec=9,bass=.22):
    buf=np.zeros(N,np.float32);bb=60/bpm;t=t0;bar=0
    while t<t1:
        ch=prog[bar%len(prog)]
        for k in range(8):
            n=ch[[0,1,2,1,0,2,1,2][k]]+oct; i=int((t+k*bb/2)*SR)
            p=pluck(nf(n),bb,a,dec); n2=min(len(p),N-i)
            if n2>0: buf[i:i+n2]+=p[:n2]
        p=pluck(nf(ch[0]-12),bb*2,bass,3);i=int(t*SR);n2=min(len(p),N-i)
        if n2>0: buf[i:i+n2]+=p[:n2]
        t+=4*bb;bar+=1
    return buf
def gate(t0,t1,f=.5):
    e=np.zeros(N,np.float32);i0=int(t0*SR);i1=min(N,int(t1*SR));fl=int(f*SR)
    e[i0:i1]=1;r=np.linspace(0,1,fl);e[i0:i0+fl]=r[:len(e[i0:i0+fl])];e[max(i0,i1-fl):i1]=r[::-1][:len(e[max(i0,i1-fl):i1])]
    return e
S=lambda sc:L[sc]["start"]
spooky=track([[57,60,64],[56,59,64],[53,57,60],[52,56,59]],84,0,T,a=.07,dec=8)
lull=track([[72,76,79],[69,72,76],[65,69,72],[67,71,74]],92,0,T,oct=12,a=.06,dec=5,bass=.15)
susp=track([[57,60,64],[53,57,60],[50,53,57],[52,56,59]],104,0,T,a=.08,dec=9)
mus=lull*gate(0,S("night"),.3)*.9+spooky*gate(S("night"),S("bright"),.4)*.9+spooky*gate(S("surprise"),S("reveal"),.3)*.6+lull*gate(S("reveal"),S("teaser"),.6)+susp*gate(S("teaser"),S("cta"),.3)+lull*gate(S("cta"),T+1,.5)
def creak(d=.9):x=tt(d);f=140+40*np.sin(x*9)+30*np.sin(x*23);ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.sin(np.pi*x/d)*.22
def scary():
    s=np.zeros(int(2*SR));x=tt(2)
    for n in (40,46,52): s+=np.sin(2*np.pi*nf(n)*x)*np.exp(-x*1.8)*.18
    return s
def knock():
    s=np.zeros(int(.6*SR))
    for i in range(3):
        p=thump(); o=int(i*.17*SR); s[o:o+len(p)]+=p[:len(s)-o]
    return s
add(sfx,shimmer(1.6,.3),0.2)
n=L["night"];[add(sfx,tick()*.5,n["start"]+k*.5) for k in range(7)];add(sfx,creak(),n["start"]+1.4,1.0)
m=L["monster"];add(sfx,scary(),m["start"],1.0);add(sfx,boing(),m["start"]+.1,.5)
li=L["light"];add(sfx,tick(),li["start"]+li["dur"]+.1,1.2)
br=L["bright"];add(sfx,ding(2637,1.0,.3),br["start"]);add(sfx,shimmer(1.2,.25),br["start"])
su=L["surprise"];add(sfx,ding(2637,.9,.35),su["start"]+.4);add(sfx,shimmer(1.2,.3),su["start"]+.9)
r=L["reveal"];add(sfx,chime(),r["start"]);add(sfx,whoosh(.6),r["start"]-.2,.7);add(sfx,shimmer(1.5,.3),r["start"]+1.2)
g=L["galaxy"];add(sfx,shimmer(2.2,.45),g["start"]);add(sfx,whoosh(.8),g["start"]-.1,.9)
u=L["unmask"];add(sfx,rise(1.0),u["start"],.8);add(sfx,pop(),u["start"]+.9);add(sfx,boing(),u["start"]+.95,.5)
te=L["teddy"];add(sfx,chime(),te["start"],.8);[add(sfx,pop(),te["start"]+.2+k*.15,.5) for k in range(3)]
be=L["benefits"]
for w in ("cores","aconchegante","dormir"): add(sfx,whoosh(.35),be["start"]+kt(be,w),.6); add(sfx,pop(),be["start"]+kt(be,w)+.3,.7)
add(sfx,whoosh(.35),be["start"]+be["dur"]*.9,.6)
q=L["question"]; [add(sfx,pop(),q["start"]+o) for o in (0,1.0,1.3,1.6,kt(q,"comenta"))]
ts=L["teaser"];kb=ts["start"]+kt(ts,"bateu")-.2
for k in range(int((ts["dur"]-kt(ts,"bateu")+1.4)*3)//3+1): add(sfx,knock(),kb+k*1.0,1.0)
add(sfx,stinger(),ts["start"]+ts["dur"]*.9+.2,.9)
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
