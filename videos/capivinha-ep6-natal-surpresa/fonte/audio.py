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
susp=track([[57,60,64],[53,57,60],[50,53,57],[52,56,59]],104,0,T,a=.07,dec=9)
JB=[(76,1),(76,1),(76,2),(76,1),(76,1),(76,2),(76,1),(79,1),(72,1.5),(74,.5),(76,4),(77,1),(77,1),(77,1.5),(77,.5),(77,1),(76,1),(76,1),(76,.5),(76,.5),(76,1),(74,1),(74,1),(76,1),(74,2),(79,2),
 (76,1),(76,1),(76,2),(76,1),(76,1),(76,2),(76,1),(79,1),(72,1.5),(74,.5),(76,4),(77,1),(77,1),(77,1),(77,1),(77,1),(76,1),(76,1),(76,.5),(76,.5),(79,1),(79,1),(77,1),(74,1),(72,4)]
CH=[[60,64,67]]*4+[[65,69,72],[60,64,67],[62,66,69],[67,71,74]]+[[60,64,67]]*4+[[65,69,72],[60,64,67],[67,71,74],[60,64,67]]
def bell(f,d,a):x=tt(d);return a*(np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*2*f*x)+.08*np.sin(2*np.pi*3*f*x))*np.exp(-x*3.2)*(1-np.exp(-x*400))
def jingle(bpm=132):
    buf=np.zeros(N,np.float32);b=60/bpm;loop=64*b;t0=0.0
    while t0<T:
        t=t0
        for n,d in JB:
            p=bell(nf(n),max(.3,d*b*1.2),.13);i=int(t*SR);k=min(len(p),N-i)
            if k>0: buf[i:i+k]+=p[:k]
            t+=d*b
        for bar,ch in enumerate(CH):
            for beat in range(4):
                tb=t0+(bar*4+beat)*b;i=int(tb*SR)
                if beat%2==0: p=pluck(nf(ch[0]-24),b*1.5,.22,4)
                else:
                    p=sum(pluck(nf(x-12),b,.06,8) for x in ch)
                k=min(len(p),N-i)
                if k>0: buf[i:i+k]+=p[:k]
                if beat in (1,3):
                    q=ding(nf(98),.15,.025);k=min(len(q),N-i-int(b*.5*SR))
                    if k>0: buf[i+int(b*.5*SR):i+int(b*.5*SR)+k]+=q[:k]
        t0+=loop
    return buf
jb=jingle()
mus=lull*gate(0,S("title"),.3)*.8+jb*gate(S("title"),S("worry"),.4)*.85+susp*gate(S("worry"),S("reveal"),.3)*.8+jb*gate(S("reveal"),S("arrive"),.4)+susp*gate(S("arrive"),S("surprise"),.3)*.35+jb*gate(S("surprise"),S("teaser"),.2)+lull*gate(S("teaser"),S("cta"),.4)+jb*gate(S("cta"),T+1,.4)*.9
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

def creakT(d=.8):x=tt(d);f=160+50*np.sin(x*8)+20*np.sin(x*21);ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.sin(np.pi*x/d)*.2
def lightsOn():
    s=np.zeros(int(1.6*SR))
    for i,n in enumerate([72,76,79,84,88,91,96]):
        p=ding(nf(n),1.0,.22);o=int(i*.05*SR);s[o:o+len(p)]+=p[:len(s)-o]
    return s
def chordHit():
    s=np.zeros(int(2.2*SR))
    for n in (48,60,64,67,72,76): s+=pluck(nf(n),2.2,.16,2.2)
    return s
re=L["recap"];add(sfx,rewind(.7),0.1,1.0);add(sfx,pop(),re["start"]+.2+1,.5)
ti=L["title"];add(sfx,shimmer(1.6,.3),ti["start"]+.1);add(sfx,ding(1568,.8,.3),ti["start"]+.5);add(sfx,pop(),ti["start"]+1.1,.6)
pl=L["plan"];add(sfx,thump(),pl["start"]+.75,.5);add(sfx,pop(),pl["start"]+kt(pl,"festa"),.7);add(sfx,shimmer(1.0,.25),pl["start"]+kt(pl,"festa"))
tg=L["tangle"];add(sfx,pop(),tg["start"]+kt(tg,"velho"),.6);add(sfx,whoosh(.4),tg["start"]+kt(tg,"pipoca")-.3,.7);add(sfx,boing(),tg["start"]+kt(tg,"pipoca")+.2,.8);add(sfx,meowQ(.5,680,.38),E("tangle")+.1)
wo=L["worry"];[add(sfx,tick(),wo["start"]+k*.25,.6) for k in range(int((S("reveal")-wo["start"])/.25))]
r=L["reveal"];add(sfx,whoosh(.6),r["start"]-.2,.7);add(sfx,chime(),r["start"]);add(sfx,whoosh(.9),r["start"]+kt(r,"desenrolar"),.6);add(sfx,pop(),r["start"]+kt(r,"desenrolar"),.6);add(sfx,lightsOn(),r["start"]+kt(r,"ligar"))
de=L["decorate"]
for w in ("árvore","janela"): add(sfx,whoosh(.5),de["start"]+kt(de,w)-.2,.6);add(sfx,shimmer(1.0,.2),de["start"]+kt(de,w))
add(sfx,lightsOn(),de["start"]+kt(de,"prontinho"))
be=L["benefits"];km=kt(be,"modos")
for i in range(4): add(sfx,tick(),be["start"]+km+i*.7,1.0);add(sfx,ding(nf(84+i*2),.5,.18),be["start"]+km+i*.7+.02)
for wd in ("colorida","modos","natal"): add(sfx,whoosh(.35),be["start"]+kt(be,wd),.6);add(sfx,pop(),be["start"]+kt(be,wd)+.3,.7)
add(sfx,whoosh(.35),be["start"]+be["dur"]*.92,.6);add(sfx,pop(),be["start"]+be["dur"]*.92+.3,.7)
ar=L["arrive"];a0=ar["start"];add(sfx,tick(),a0+kt(ar,"apaga"),1.0);add(sfx,creakT(),a0+kt(ar,"três")-.2,.8)
for w,f in (("três",880),("dois",880),("dois, um",1320)): add(sfx,beep(f,.15),a0+kt(ar,w)+(.3 if w=="dois, um" else 0),1.0)
su=L["surprise"];add(sfx,chordHit(),su["start"]);add(sfx,lightsOn(),su["start"]);add(sfx,shimmer(2.0,.35),su["start"]+.1);[add(sfx,pop(),su["start"]+.1+k*.12,.5) for k in range(5)]
hp=L["happy"];add(sfx,chime(),hp["start"],.7);add(sfx,meow(.5,640,.38),E("happy")+.1)
q=L["question"]; [add(sfx,pop(),q["start"]+o) for o in (0,1.0,1.3,1.6,kt(q,"comenta"))]
ts=L["teaser"]
for k in range(2): add(sfx,ding(nf(91),.6,.25),ts["start"]+.9+k*.25);add(sfx,ding(nf(96),.5,.18),ts["start"]+1.0+k*.25)
add(sfx,stinger(),ts["start"]+ts["dur"]*.9+.2,.8)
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
