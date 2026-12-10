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

lull=track([[72,76,79],[69,72,76],[65,69,72],[67,71,74]],92,0,T,oct=12,a=.06,dec=5,bass=.15)
uke=track([[60,64,67],[67,71,74],[69,72,76],[65,69,72]],116,0,T,oct=12,a=.07,dec=10,bass=.2)
susp=track([[57,60,64],[53,57,60],[50,53,57],[52,56,59]],104,0,T,a=.08,dec=9)
spy=track([[45,48,52],[45,48,52],[41,45,48],[43,47,50]],132,0,T,oct=12,a=.08,dec=12,bass=.22)
mus=susp*gate(0,S("title"),.3)+uke*gate(S("title"),S("cctv"),.3)+spy*gate(S("cctv"),S("busted"),.3)+lull*gate(S("busted"),S("idea"),.4)*.9+uke*gate(S("idea"),S("teaser"),.4)+lull*gate(S("teaser"),S("cta"),.4)+uke*gate(S("cta"),T+1,.4)*.9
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

def meowQ(d=.55,f0=600,a=.4):
    x=tt(d);u=x/d;f=f0*(1+.15*np.sin(np.pi*np.clip(u*1.6,0,1))+.45*u**2)
    ph=2*np.pi*np.cumsum(f)/SR;op=np.clip(u*3,0,1);env=(1-np.exp(-x*60))*np.sin(np.pi*u)**.6
    return a*env*(np.sin(ph)+.5*op*np.sin(2*ph)+.22*op*np.sin(3*ph))
def vruum(d,a=.16):
    x=tt(d);f=np.minimum(120+140*(x/.3),260)*(1+.02*np.sin(2*np.pi*3*x));ph=2*np.pi*np.cumsum(f)/SR
    env=np.clip(x/.15,0,1)*np.clip((d-x)/.3,0,1)
    return a*env*(np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph)+.12*np.sin(4*ph))
def beep(f=1000,d=.12):x=tt(d);return np.sin(2*np.pi*f*x)*np.clip((d-x)/.02,0,1)*np.clip(x/.005,0,1)*.22
re=L["recap"];tc=re["start"]+kt(re,"aprontou")+.2
add(sfx,rewind(.7),0.1,1.0);tiptoe(max(.3,tc-1.6),5);add(sfx,rise(.45),tc-.45,1.0);add(sfx,crash(),tc,1.0)
ti=L["title"];add(sfx,shimmer(1.6,.3),ti["start"]+.2);add(sfx,ding(1568,.8,.3),ti["start"]+.5);add(sfx,boing(),ti["start"]+1.1,.5)
mo=L["morning"];add(sfx,boing(),mo["start"],.7);[add(sfx,pop(),mo["start"]+.5+i*.35,.7) for i in range(3)]
ci=L["camintro"];add(sfx,beep(1320),ci["start"]+.3);add(sfx,beep(1760),ci["start"]+.45);add(sfx,whoosh(.45),S("cctv")-.45,.9)
cc=L["cctv"];c0=cc["start"];k1,k2,k3=[kt(cc,w) for w in ("derrubou","correu","espalhou")]
add(sfx,beep(1000,.18),c0+.05);add(sfx,beep(1000,.18),c0+.35)
for k in (k1,k2,k3): add(sfx,pop(),c0+k,.6);add(sfx,beep(880,.08),c0+k,.6)
tiptoe(c0+k1-.4,3);add(sfx,crash(),c0+k1+.8,.7);tiptoe(c0+k2,int((k3-k2)/.22));add(sfx,whoosh(.6),c0+k3,.6);tiptoe(c0+k3+.1,6,.2)
bu=L["busted"];add(sfx,boing(),bu["start"],.6);add(sfx,meowQ(),E("busted")+.25);add(sfx,shimmer(1.2,.25),E("busted")+.35)
tr=L["tired"];add(sfx,pop(),tr["start"]+kt(tr,"caquinhos"),.7);add(sfx,ding(1320,.7,.25),tr["start"]+kt(tr,"caquinhos")+.05);add(sfx,pop(),tr["start"]+kt(tr,"terra")-.2,.6)
i_=L["idea"];add(sfx,ding(2637,1.0,.3),i_["start"]+.1);add(sfx,shimmer(1.0,.25),i_["start"]+.15)
r=L["reveal"];add(sfx,whoosh(.6),r["start"]-.2,.7);add(sfx,chime(),r["start"]);add(sfx,shimmer(1.5,.3),r["start"]+.5)
for wd in ("pequeno","leve","mão"): add(sfx,pop(),r["start"]+kt(r,wd),.7)
de=L["demo"];d0=de["start"];add(sfx,tick(),d0+.1,1.0);add(sfx,beep(1568,.1),d0+.15,.8);add(sfx,vruum(1.9),d0+.7,1.0);add(sfx,chime(),d0+2.5);add(sfx,shimmer(1.4,.3),d0+2.55)
be=L["benefits"];add(sfx,vruum(2.4,.09),be["start"]+kt(be,"aspira")-.1,1.0)
for wd in ("recarregável","terra","pelo","cantinho"): add(sfx,whoosh(.35),be["start"]+kt(be,wd),.6);add(sfx,pop(),be["start"]+kt(be,wd)+.3,.7)
add(sfx,ding(2093,.8,.25),be["start"]+kt(be,"aspira"))
hp=L["happy"];add(sfx,shimmer(1.6,.3),hp["start"]);add(sfx,meow(.5,640,.38),E("happy")+.1)
q=L["question"]; [add(sfx,pop(),q["start"]+o) for o in (0,1.0,1.3,1.6,kt(q,"conta"))]
ts=L["teaser"];add(sfx,chime(),ts["start"]+.4,.6);add(sfx,pop(),ts["start"]+.9,.5);add(sfx,stinger(),ts["start"]+ts["dur"]*.9+.2,.8)
ct=L["cta"]
for wd in ("segue","curte","comenta","link"): add(sfx,pop(),ct["start"]+kt(ct,wd)); add(sfx,ding(1568,.8,.3),ct["start"]+kt(ct,wd)+.45)
add(sfx,boing(),L["bye"]["start"],.6);add(sfx,meow(.5,640,.4),E("bye")+.15)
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
