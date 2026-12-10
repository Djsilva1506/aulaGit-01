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
E=lambda sc:L[sc]["start"]+L[sc]["dur"]
rng=np.random.default_rng(7)
def knock():
    s=np.zeros(int(.6*SR))
    for i in range(3):
        p=thump(); o=int(i*.17*SR); s[o:o+len(p)]+=p[:len(s)-o]
    return s
sad=track([[57,60,64],[53,57,60],[48,52,55],[55,59,62]],80,0,T,a=.065,dec=5,bass=.16)
lull=track([[72,76,79],[69,72,76],[65,69,72],[67,71,74]],92,0,T,oct=12,a=.06,dec=5,bass=.15)
uke=track([[60,64,67],[67,71,74],[69,72,76],[65,69,72]],116,0,T,oct=12,a=.07,dec=10,bass=.2)
susp=track([[57,60,64],[53,57,60],[50,53,57],[52,56,59]],104,0,T,a=.08,dec=9)
mus=sad*gate(0,S("towel"),.4)*.9+lull*gate(S("towel"),S("hairy"),.5)+uke*gate(S("hairy"),S("teaser"),.4)+susp*gate(S("teaser"),S("cta"),.3)+uke*gate(S("cta"),T+1,.4)*.9
def meow(d=.5,f0=620,a=.35):
    x=tt(d);u=x/d;f=f0*(1+.45*np.sin(np.pi*np.clip(u*1.25,0,1))-.15*u)*(1+.012*np.sin(2*np.pi*7*x))
    ph=2*np.pi*np.cumsum(f)/SR;op=np.clip(u*3,0,1)
    env=(1-np.exp(-x*60))*np.sin(np.pi*u)**.6
    return a*env*(np.sin(ph)+.5*op*np.sin(2*ph)+.22*op*np.sin(3*ph)+.08*np.sin(4*ph))
def thunder(d=2.4,a=.8):
    x=tt(d);s=np.zeros(len(x))
    for f,p in ((38,0),(47,1.3),(55,2.1),(66,.7)): s+=np.sin(2*np.pi*f*x+p)*(.6+.4*np.sin(2*np.pi*(1.3+f/40)*x))
    return a*s/4*np.exp(-x*1.6)*(1-np.exp(-x*12))
def plink(f):x=tt(.18);return np.sin(2*np.pi*f*x)*np.exp(-x*35)*.06
def rain(t0,t1,g=1.0,dens=7):
    t=t0
    while t<t1:
        add(sfx,plink(nf(rng.integers(76,92))),t,g);t+=rng.exponential(1/dens)
def swish(up,d=.6):x=tt(d);f=(260+260*(x/d)) if up else (520-260*(x/d));ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.sin(np.pi*x/d)**2*.2
def crash():
    s=np.zeros(int(1.4*SR))
    for i in range(9):
        p=ding(nf(int(rng.integers(79,95))),.9,.22);o=int(rng.uniform(0,.18)*SR);s[o:o+len(p)]+=p[:len(s)-o]
    s[:len(thump())]+=thump()*1.1;return s
def tiptoe(t0,n,gap=.22):
    for k in range(n): add(sfx,pluck(nf([69,72,69,76][k%4]),.25,.18,14),t0+k*gap)
def boop(up,d=.35):x=tt(d);f=(300+500*x/d) if up else (800-500*x/d);ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.exp(-x*5)*.25
# rain + recap
add(sfx,rewind(.7),0.1,1.0);add(sfx,tick(),0.15,.8)
rain(0,S("towel")+.6,1.0);rain(S("towel")+.6,S("hairy"),.35,4)
re=L["recap"];kb=re["start"]+kt(re,"bateu")-.1
for k in range(3): add(sfx,knock(),kb+k*1.0,.9)
ti=L["title"];add(sfx,shimmer(1.6,.3),ti["start"]+.2);add(sfx,thunder(),ti["start"]+1.8+.12,.9);add(sfx,ding(1568,.8,.3),ti["start"]+.5)
w=L["window"];add(sfx,thunder(),w["start"]+.25+.1,1.0);add(sfx,thunder(2.0,.6),w["start"]+2.7+.1,.8)
add(sfx,pop(),w["start"]+kt(w,"tremendo"),.6)
for m in ("window","towel","adopt","welcome","happy","bye"):
    d={"window":.05,"towel":.1,"adopt":.15,"welcome":.1,"happy":.1,"bye":.15}[m]
    add(sfx,meow(.5,620 if m!="window" else 560,.4 if m!="window" else .32),E(m)+d)
to=L["towel"];add(sfx,chime(),to["start"],.7)
ad=L["adopt"]
for i,o in enumerate((0,kt(ad,"família")-.2,kt(ad,"nome"))): add(sfx,whoosh(.35),ad["start"]+o-.15,.6);add(sfx,tick(),ad["start"]+o+.3,.9);add(sfx,pop(),ad["start"]+o+.35,.6)
add(sfx,shimmer(1.4,.3),ad["start"]+kt(ad,"nome")+.3)
we=L["welcome"];add(sfx,chime(),we["start"]);add(sfx,shimmer(1.6,.3),we["start"]+.1)
add(sfx,boop(False),S("hairy")-.5,.8)
h=L["hairy"];add(sfx,boop(True),h["start"],.8);add(sfx,ding(1760,.9,.25),h["start"]+.2);add(sfx,boing(),h["start"]+.9,.6);add(sfx,pop(),h["start"]+.9,.6)
i_=L["idea"];add(sfx,ding(2637,1.0,.3),i_["start"]+.1);add(sfx,shimmer(1.0,.25),i_["start"]+.15)
r=L["reveal"];add(sfx,whoosh(.6),r["start"]-.2,.7);add(sfx,chime(),r["start"]);add(sfx,shimmer(1.5,.3),r["start"]+.5)
de=L["demo"];add(sfx,swish(False,.7),de["start"]+.05,1.0);add(sfx,swish(True,.7),de["start"]+.75,1.0);add(sfx,chime(),de["start"]+1.45);add(sfx,shimmer(1.4,.3),de["start"]+1.55)
be=L["benefits"];a0=be["start"]+kt(be,"abrir")
add(sfx,tick(),a0,.9);add(sfx,whoosh(.5),a0+.3,.5);add(sfx,thump(),a0+.9,.6);add(sfx,pop(),a0+.9,.6)
for wd in ("junta","abrir","refil"): add(sfx,whoosh(.35),be["start"]+kt(be,wd),.6);add(sfx,pop(),be["start"]+kt(be,wd)+.3,.7)
add(sfx,whoosh(.35),be["start"]+be["dur"]*.92,.6);add(sfx,pop(),be["start"]+be["dur"]*.92+.3,.7)
hp=L["happy"];add(sfx,boing(),hp["start"]+.25,.7);add(sfx,pop(),hp["start"]+.95,.7);add(sfx,shimmer(1.2,.25),hp["start"]+.95)
q=L["question"]; [add(sfx,pop(),q["start"]+o) for o in (0,1.0,1.3,1.6,kt(q,"comenta"))]
ts=L["teaser"];tc=ts["start"]+kt(ts,"bagunça")+.15
tiptoe(ts["start"]+.3,int((tc-1.15-ts["start"]-.3)/.22)+1);add(sfx,rise(.45),tc-.45,1.0);add(sfx,crash(),tc,1.0)
add(sfx,stinger(),ts["start"]+ts["dur"]*.92+.2,.9)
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
