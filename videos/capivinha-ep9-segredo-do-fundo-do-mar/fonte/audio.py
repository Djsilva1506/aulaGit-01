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
susp=track([[57,60,64],[53,57,60],[50,53,57],[52,56,59]],112,0,T,a=.07,dec=9)
calyp=track([[65,69,72],[60,64,67],[67,71,74],[60,64,67]],118,0,T,oct=12,a=.08,dec=7,bass=.22)
party=track([[60,64,67],[55,59,62],[57,60,64],[53,57,60]],124,0,T,oct=12,a=.075,dec=8,bass=.22)
deep=track([[57,60,64],[53,57,60],[55,59,62],[52,55,59]],80,0,T,oct=0,a=.07,dec=3,bass=.16)
F={}
for l in TL["lines"]: F.setdefault(l["scene"],l)
S=lambda sc:F[sc]["start"]
def steel(f,d,a):x=tt(d);return a*(np.sin(2*np.pi*f*x)+.45*np.sin(2*np.pi*2*f*x)+.12*np.sin(2*np.pi*3.01*f*x))*np.exp(-x*5)*(1-np.exp(-x*300))
RIFF=[(77,.5),(76,.5),(74,.5),(72,1),(72,.5),(74,.5),(76,1),(79,.5),(77,.5),(76,1.5),(72,.5),(74,.5),(76,.5),(77,1),(76,.5),(74,.5),(72,2)]
def riff(t0,t1,bpm=118):
    buf=np.zeros(N,np.float32);b=60/bpm;t=t0
    while t<t1:
        for n,d in RIFF:
            if t>=t1: break
            p=steel(nf(n),max(.3,d*b*1.5),.09);i=int(t*SR);k=min(len(p),N-i)
            if k>0: buf[i:i+k]+=p[:k]
            t+=d*b
        t+=2*b
    return buf
beachM=calyp+riff(0,T)
mus=(beachM*gate(0,S("warn"),.3)*.85+susp*gate(S("warn"),S("vovo"),.3)*.85+lull*gate(S("vovo"),S("reveal"),.3)
     +party*gate(S("reveal"),S("under"),.3)*.85+deep*gate(S("under"),S("pipoca"),.4)*1.1+beachM*gate(S("pipoca"),S("challenge"),.3)*.8
     +lull*gate(S("challenge"),S("teaser"),.3)*.7+susp*gate(S("teaser"),S("cta"),.4)*.7+beachM*gate(S("cta"),T+1,.4)*.85)
def notif():return np.concatenate([ding(nf(84),.12,.25)[:int(.1*SR)],ding(nf(91),.6,.25)])
def splash(n=16,t0=0.0,g=1.0):
    for i in range(n): add(sfx,plink(nf(int(rng.integers(72,94)))),t0+rng.uniform(0,.6),g*3)
def blub(t0,g=1.0):
    for i in range(3):
        x=tt(.12);f=180+260*x/.12+i*40;add(sfx,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*20)*.3,t0+i*.09,g)
for k in range(4):
    t0=k*1.1
    if t0<S("pop"): add(sfx,thump(),t0+.05,.35);add(sfx,boing(),t0+.1,.4)
add(sfx,meowQ(.55,560,.25),1.7)
pp=F["pop"];add(sfx,rise(.3),pp["start"]-.1,.6);add(sfx,pop(),pp["start"]+.15,1.0);add(sfx,chordHit(),pp["start"]+.2,.9);add(sfx,shimmer(1.6,.3),pp["start"]+.25);add(sfx,whoosh(.5),pp["start"]+.2,.6)
add(sfx,meow(.5,660,.38),pp["start"]+.75)
for i in range(3): add(sfx,notif(),pp["start"]+.85+i*.45,.8)
ti=F["title"];add(sfx,shimmer(1.6,.3),ti["start"]+.1);add(sfx,ding(1568,.8,.3),ti["start"]+.5);blub(ti["start"]+1.0,.8)
fi=F["film"];add(sfx,beep(1320,.1),fi["start"]+.1,.8);add(sfx,beep(1760,.12),fi["start"]+.25,.8);add(sfx,pop(),fi["start"]+.8,.6)
wa=F["warn"];add(sfx,boop(False,.4),wa["start"]+.05,.8);add(sfx,pop(),wa["start"]+kt(wa,"celular"),.7)
wv=F["wave"];add(sfx,swish(True,1.4),wv["start"],1.0);add(sfx,rise(1.3),wv["start"]+.1,.8);add(sfx,thump(),wv["start"]+1.4,1.2);add(sfx,thunder(1.2,.5),wv["start"]+1.4);splash(22,wv["start"]+1.4,1.0)
add(sfx,whoosh(.7),wv["start"]+1.5,.7);add(sfx,stinger(),wv["start"]+kt(wv,"quase"),.5);add(sfx,boing(),wv["start"]+3.6,.6);add(sfx,ding(nf(88),.8,.3),wv["start"]+3.7)
vv=F["vovo"];add(sfx,lightsOn(),vv["start"]+.3,.8);add(sfx,shimmer(1.4,.25),vv["start"]+.4)
rv=F["reveal"];add(sfx,whoosh(.6),rv["start"]-.2,.7);add(sfx,chime(),rv["start"]);splash(10,rv["start"]+.3,.6)
dm=F["demo"];kc=dm["start"]+kt(dm,"celular");kf=dm["start"]+kt(dm,"fecha");km=dm["start"]+kt(dm,"mergulhar")
add(sfx,swish(False,.6),kc-.1,.7);add(sfx,tick(),kf+.25,1.0);add(sfx,tick(),kf+.38,1.0);add(sfx,beep(1320,.1),kf+.5,.6);add(sfx,thump(),km,.5);splash(12,km,.8);blub(km+.3);blub(km+.8,.7);add(sfx,ding(nf(91),.6,.25),km+.7)
bn=F["benefits"]
for w in ("tela","cordinha","água","areia"): add(sfx,whoosh(.35),bn["start"]+kt(bn,w),.6);add(sfx,pop(),bn["start"]+kt(bn,w)+.3,.7)
for k in range(3): add(sfx,tick(),bn["start"]+kt(bn,"tela")+.2+k*.33,.5)
un=F["under"];L12=[l for l in TL["lines"] if l["id"]=="l12"][0]
add(sfx,swish(False,.8),un["start"],.6);t0=un["start"]
while t0<L12["start"]+L12["dur"]+.6:
    blub(t0,.5);t0+=rng.uniform(.7,1.3)
add(sfx,chime(),L12["start"],.7)
pi=F["pipoca"];add(sfx,boing(),pi["start"]+.3,.5);add(sfx,pop(),pi["start"]+kt(pi,"vigiando"),.6);add(sfx,meow(.5,660,.38),pi["start"]+pi["dur"]+.15)
ch=F["challenge"];add(sfx,chordHit(),ch["start"],.6)
for k in range(int((ch["dur"]+1)/.5)): add(sfx,tick(),ch["start"]+.5+k*.5,.35 if k%2 else .5)
for o in (1.3,1.6,1.9): add(sfx,pop(),ch["start"]+o)
for w in ("comenta","marca"): add(sfx,pop(),ch["start"]+kt(ch,w),.8)
ts=F["teaser"];add(sfx,shimmer(1.8,.3),ts["start"]+.2);blub(ts["start"]+.5,.6);add(sfx,lightsOn(),ts["start"]+2.4,.6);add(sfx,stinger(),ts["start"]+ts["dur"]*.86+.2,.8)
ct=F["cta"]
for wd in ("segue","curte","comenta","link"): add(sfx,pop(),ct["start"]+kt(ct,wd)); add(sfx,ding(1568,.8,.3),ct["start"]+kt(ct,wd)+.45)
lst=TL["lines"][-1];add(sfx,boing(),lst["start"],.6);add(sfx,meow(.5,640,.4),lst["start"]+lst["dur"]+.2)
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
