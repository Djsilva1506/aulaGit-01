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

def crunch():x=tt(.14);return np.sin(2*np.pi*(180+60*np.exp(-x*30))*x)*np.exp(-x*28)*.35
def heartbeat():
    s=np.zeros(int(.6*SR));a=thump();s[:len(a)]+=a*.7;o=int(.22*SR);s[o:o+len(a)]+=a[:len(s)-o]*.5;return s
def printing(d=1.4):
    s=np.zeros(int(d*SR));k=0
    while k*.07<d-.05:
        x=tt(.05);p=np.sin(2*np.pi*620*x)*np.exp(-x*60)*.12;o=int(k*.07*SR);s[o:o+len(p)]+=p[:len(s)-o];k+=1
    return s
def pew(d=.7):x=tt(d);f=300+500*(x/d);ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.sin(np.pi*x/d)*.1

lull=track([[72,76,79],[69,72,76],[65,69,72],[67,71,74]],92,0,T,oct=12,a=.06,dec=5,bass=.15)
susp=track([[57,60,64],[53,57,60],[50,53,57],[52,56,59]],104,0,T,a=.07,dec=9)
party=track([[60,64,67],[55,59,62],[57,60,64],[53,57,60]],124,0,T,oct=12,a=.075,dec=8,bass=.22)
beachT=track([[65,69,72],[60,64,67],[62,65,69],[67,71,74]],108,0,T,oct=12,a=.08,dec=6,bass=.18)
F={}
for l in TL["lines"]: F.setdefault(l["scene"],l)
ID={l["id"]:l for l in TL["lines"]}
S=lambda sc:F[sc]["start"]
# Auld Lang Syne (traditional, public domain) on bells
ALS=[(60,1),(65,1.5),(65,.5),(65,1),(69,1),(67,1.5),(65,.5),(67,1),(69,.5),(67,.5),(65,1.5),(65,.5),(69,1),(72,1),(74,3),(74,1),
     (72,1.5),(69,.5),(69,1),(65,1),(67,1.5),(65,.5),(67,1),(69,.5),(67,.5),(65,1.5),(62,.5),(62,1),(60,1),(65,4)]
ACH=[[53,57,60],[48,52,55],[53,57,60],[58,62,65],[53,57,60],[48,52,55],[50,53,57],[53,57,60]]
def bell(f,d,a):x=tt(d);return a*(np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*2*f*x)+.08*np.sin(2*np.pi*3*f*x))*np.exp(-x*3.2)*(1-np.exp(-x*400))
def auld(t0,bpm=96):
    buf=np.zeros(N,np.float32);b=60/bpm;start=t0
    while start<T:
        t=start
        for n,d in ALS:
            p=bell(nf(n+12),max(.35,d*b*1.3),.15);i=int(t*SR);k=min(len(p),N-i)
            if k>0: buf[i:i+k]+=p[:k]
            t+=d*b
        for bar,ch in enumerate(ACH):
            for beat in range(4):
                tb=start+b+(bar*4+beat)*b;i=int(tb*SR)
                p=pluck(nf(ch[0]-12),b*1.5,.2,4) if beat%2==0 else sum(pluck(nf(x),b,.05,8) for x in ch)
                k=min(len(p),N-i)
                if k>0: buf[i:i+k]+=p[:k]
        start=t+b
    return buf
NY=ID["l13"]["start"]
als=auld(NY+.6)
mus=(susp*gate(0,S("wish"),.3)*.8+lull*gate(S("wish"),S("reveal"),.4)*.9+party*gate(S("reveal"),S("count"),.3)*.85
     +als*gate(NY+.5,S("teaser"),.3)+beachT*gate(S("teaser"),S("cta"),.4)*.85+party*gate(S("cta"),T+1,.4)*.85)
def toot(f=520,d=.5):x=tt(d);ff=f*(1+.04*np.sin(2*np.pi*6*x));ph=2*np.pi*np.cumsum(ff)/SR;return (np.sin(ph)+.35*np.sin(2*ph)+.15*np.sin(3*ph))*np.clip(x/.03,0,1)*np.clip((d-x)/.1,0,1)*.2
CURT=F["idea"]["start"]+kt(F["idea"],"janela")
for i,b in enumerate(TL["booms"]):
    g=1.0 if b<S("ears") else .55 if b<S("wish") else .35
    add(sfx,pew(.6),b-.6,.7*g);add(sfx,thump(),b,1.1*g);add(sfx,thump(),b+.09,.5*g);add(sfx,shimmer(.9,.14),b+.05,g)
hk=F["hook"];add(sfx,heartbeat(),hk["start"]+.2,.6);add(sfx,heartbeat(),hk["start"]+3.2,.6)
ti=F["title"];add(sfx,shimmer(1.6,.3),ti["start"]+.1);add(sfx,ding(1568,.8,.3),ti["start"]+.5);add(sfx,toot(),ti["start"]+1.2,.8)
bo=F["boom"];add(sfx,swish(True,.5),bo["start"]+.1,.6)
ea=F["ears"];add(sfx,pop(),ea["start"]+.4,.6);add(sfx,rise(.8),ea["start"]+1.3,.5)
wi=F["wish"];add(sfx,shimmer(1.8,.3),wi["start"]+.4);add(sfx,chime(),wi["start"]+kt(wi,"virada"),.7)
idl=F["idea"];add(sfx,ding(nf(88),.8,.3),idl["start"]);add(sfx,swish(False,.8),CURT,.8)
rv=F["reveal"];add(sfx,whoosh(.6),rv["start"]-.2,.7);add(sfx,chime(),rv["start"]);add(sfx,boing(),rv["start"]+.1,.5)
dm=F["demo"];kl=dm["start"]+kt(dm,"líquido");kb=dm["start"]+kt(dm,"botão");ku=dm["start"]+kt(dm,"uau")
for k in range(5): add(sfx,plink(nf(70+k*2)),kl+k*.12,4.0)
add(sfx,tick(),kb,1.0);add(sfx,beep(1320,.1),kb+.05,.8);add(sfx,lightsOn(),kb+.2,.8);add(sfx,vruum(1.2,.1),kb+.1,.6);add(sfx,shimmer(1.4,.3),ku)
bn=F["benefits"]
for w in ("botão","montão","luz"): add(sfx,whoosh(.35),bn["start"]+kt(bn,w),.6);add(sfx,pop(),bn["start"]+kt(bn,w)+.3,.7)
pp=F["pipoca"];add(sfx,boing(),pp["start"]+kt(pp,"saiu"),.6)
# ambient bubble pops while bubbles fly
for a,b2,dens in ((kb+.6,dm["start"]+dm["dur"]+1,4),(bn["start"],bn["start"]+bn["dur"]+.3,3),(pp["start"],pp["start"]+pp["dur"]+.5,5),(S("count"),NY,2.5),(NY,ID["l14"]["start"]+ID["l14"]["dur"],6)):
    t0=a
    while t0<b2:
        add(sfx,pop(),t0,.25+.2*rng.random());t0+=rng.exponential(1/dens)
co=F["count"];add(sfx,rise(1.2),co["start"]+.3,.5)
for i,k in enumerate("abcde"):
    l=ID["l12"+k];add(sfx,ding(nf(72+i*2),.7,.3),l["start"]);add(sfx,thump(),l["start"],.5);add(sfx,tick(),l["start"]+.5,.4)
add(sfx,rise(1.0),ID["l12e"]["start"]+.1,.8)
add(sfx,chordHit(),NY);add(sfx,crash(),NY,.9);add(sfx,shimmer(2.0,.4),NY+.1);add(sfx,toot(523,.45),NY+.25,.9);add(sfx,toot(659,.45),NY+.5,.9);add(sfx,toot(784,.7),NY+.75,.9)
for m in (pp["start"]+pp["dur"]+.1,ID["l14"]["start"]+ID["l14"]["dur"]+.15): add(sfx,meow(.5,660,.38),m)
q=F["question"]; [add(sfx,pop(),q["start"]+o) for o in (0,1.0,1.3,1.6,2.2)]
sh=F["share"];[add(sfx,pop(),sh["start"]+.3+i*.25,.7) for i in range(3)];add(sfx,whoosh(.6),sh["start"]+.2,.6);[add(sfx,ding(nf(91),.4,.15),sh["start"]+.9+i*.35) for i in range(3)]
ts=F["teaser"]
for k in range(4): add(sfx,boing(),ts["start"]+k*1.6,.45)
add(sfx,meowQ(.55,600,.38),ts["start"]+3.3);add(sfx,stinger(),ts["start"]+ts["dur"]*.88+.2,.8)
ct=F["cta"]
for wd in ("segue","curte","comenta","link"): add(sfx,pop(),ct["start"]+kt(ct,wd)); add(sfx,ding(1568,.8,.3),ct["start"]+kt(ct,wd)+.45)
lst=TL["lines"][-1];add(sfx,boing(),lst["start"],.6);add(sfx,toot(659,.4),lst["start"]+.3,.6);add(sfx,meow(.5,640,.4),lst["start"]+lst["dur"]+.2)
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
