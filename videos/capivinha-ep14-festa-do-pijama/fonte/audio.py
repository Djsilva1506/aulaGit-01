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

lull=track([[72,76,79],[69,72,76],[65,69,72],[67,71,74]],88,0,T,oct=12,a=.06,dec=5,bass=.15)
susp=track([[57,60,64],[53,57,60],[50,53,57],[52,56,59]],112,0,T,a=.065,dec=9)
party=track([[60,64,67],[55,59,62],[57,60,64],[53,57,60]],126,0,T,oct=12,a=.075,dec=8,bass=.22)
sweet=track([[65,69,72],[60,64,67],[62,65,69],[60,64,67]],84,0,T,oct=12,a=.06,dec=4,bass=.14)
F={}
for l in TL["lines"]: F.setdefault(l["scene"],l)
S=lambda sc:F[sc]["start"]
def steel(f,d,a):x=tt(d);return a*(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*4*f*x)*np.exp(-x*30)+.15*np.sin(2*np.pi*2*f*x))*np.exp(-x*6)*(1-np.exp(-x*300))
def melody(seq,bpm,amp=.1,tr=0):
    buf=np.zeros(N,np.float32);b=60/bpm;t0=0.0;tot=sum(d for _,d in seq)
    while t0<T:
        t=t0
        for n,d in seq:
            p=steel(nf(n+tr),max(.3,d*b*1.5),amp);i=int(t*SR);k=min(len(p),N-i)
            if k>0: buf[i:i+k]+=p[:k]
            t+=d*b
        t0+=tot*b
    return buf
NIGHTM=[(76,1),(79,.5),(76,.5),(74,1),(72,1),(74,.5),(76,.5),(72,1),(69,2),(72,1),(74,.5),(76,.5),(79,1),(77,.5),(76,.5),(74,1),(72,.5),(71,.5),(72,2)]
cozy=sweet+melody(NIGHTM,84,.07)
PARTYM=[(72,.5),(72,.5),(76,.5),(79,.5),(77,.5),(76,.5),(74,1),(74,.5),(77,.5),(81,.5),(79,.5),(77,.5),(76,.5),(72,1)]
fiesta=party+melody(PARTYM,126,.07)
def popc(g=.5,f0=700):
    x=tt(.09);f=f0*np.exp(-x*25)+220;ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*np.exp(-x*45)*g
def popping(t0,t1,rate=6,g=.25,seed=1):
    rng=np.random.RandomState(seed);t=t0
    while t<t1: add(sfx,popc(g*(.6+.4*rng.rand()),550+rng.rand()*400),t);t+=rng.exponential(1/rate)
lpT=TL["lines"][-1]["start"]+TL["lines"][-1]["dur"]+.9
mus=(susp*gate(0,S("title"),.2)*.75+cozy*gate(S("title"),S("night"),.3)*.9+susp*gate(S("night"),S("surprise"),.2)*.85
     +fiesta*gate(S("surprise"),S("benefits"),.3)*.85+cozy*gate(S("benefits"),S("teaser"),.3)*.9+fiesta*gate(S("teaser"),S("cta"),.3)*.7+cozy*gate(S("cta"),lpT,.3)*.9+susp*gate(lpT,T+1,.2)*.75)
HP=[0,.9,1.4,2.6,3.2,4.4,5.0]
hk=F["hook"];add(sfx,whoosh(.5),0,.6)
for base in (0,5.6):
    for k in HP:
        if base+k<S("title")-.3: add(sfx,popc(.8,650),base+k);add(sfx,thump(),base+k,.25)
for base in (lpT-3,):
    pass
add(sfx,pop(),hk["start"]+kt(hk,"chuta"),.9);add(sfx,ding(nf(84),.6,.22),hk["start"]+kt(hk,"chuta")+.1);add(sfx,pop(),hk["start"]+kt(hk,"assiste"),.7)
ti=F["title"];add(sfx,shimmer(1.6,.3),ti["start"]+.2);add(sfx,chime(),ti["start"]+.1,.6)
ar=F["arrive"];[add(sfx,boing(),ar["start"]+k*.63,.22) for k in range(6)];add(sfx,pop(),ar["start"]+kt(ar,"travesseiro"),.7);add(sfx,ding(nf(88),.5,.2),ar["start"]+kt(ar,"travesseiro")+.1)
fo=F["fort"];add(sfx,shimmer(1.4,.25),fo["start"]+.2);add(sfx,pop(),fo["start"]+kt(fo,"surpresa"),.7);tiptoe(fo["start"]+kt(fo,"volta")+.6,6,.25)
ni=F["night"]
for k in [ni["start"]+x for x in __import__("builtins").list(map(lambda w:w,[]))]: pass
txt_=ni["text"].lower();i=-1
while True:
    i=txt_.find("poc",i+1)
    if i<0: break
    tk=ni["start"]+i/len(ni["text"])*ni["dur"]*.95;add(sfx,popc(.9,600),tk);add(sfx,thump(),tk,.45);add(sfx,pop(),tk+.02,.4)
sc_=F["scared"];add(sfx,chordHit(),sc_["start"]+.05,.6);[add(sfx,heartbeat(),sc_["start"]+k*.7,.6) for k in range(3)]
br=F["brave"];add(sfx,chime(),br["start"]+kt(br,"mãos"),.6);[add(sfx,ding(nf(n),.4,.15),br["start"]+kt(br,"mãos")+.2+i*.15) for i,n in enumerate((79,84,88))]
cl=F["climb"];tiptoe(cl["start"]+.1,12,.26);add(sfx,creakT(.9),cl["start"]+kt(cl,"rangeu"),.8);add(sfx,rise(1.0),cl["start"]+cl["dur"]-.8,.6);[add(sfx,heartbeat(),cl["start"]+1.4+k*.6,.45) for k in range(3)]
su=F["surprise"];add(sfx,chordHit(),su["start"]+.02,.9);add(sfx,lightsOn(),su["start"]+.05,.8);add(sfx,shimmer(1.8,.35),su["start"]+.1);add(sfx,pop(),su["start"]+kt(su,"cineminha"),.7);popping(su["start"]+.5,su["start"]+su["dur"],5,.22,2)
pr=F["product"];add(sfx,whoosh(.6),pr["start"]-.2,.6);add(sfx,boing(),pr["start"]+.15,.7);add(sfx,chordHit(),pr["start"]+1.7,.6);add(sfx,shimmer(1.6,.3),pr["start"]+1.75);popping(pr["start"]+.6,pr["start"]+pr["dur"]+.4,7,.25,3)
for w in ("óleo","rapidinho"): add(sfx,pop(),pr["start"]+kt(pr,w),.7);add(sfx,ding(nf(88),.4,.18),pr["start"]+kt(pr,w)+.08)
ga=F["gag"];add(sfx,boing(),ga["start"]+.2,.7);[add(sfx,ding(nf(n),.3,.15),ga["start"]+.3+i*.12) for i,n in enumerate((84,88,91))];add(sfx,meowQ(.5,520,.32),ga["start"]+ga["dur"]+.1)
ch=F["chase"];popping(ch["start"],ch["start"]+ch["dur"]+1.2,6,.2,4)
import math
k0=math.ceil(ch["start"]*4.2/math.pi)
for n in range(k0,k0+40):
    tj=n*math.pi/4.2
    if tj>ch["start"]+ch["dur"]+1.2: break
    add(sfx,boing(),tj,.35)
for n in range(1,13):
    tc=ch["start"]+n/2.6
    if tc<ch["start"]+ch["dur"]+1.2: add(sfx,ding(nf(84+(n%4)*2),.25,.12),tc)
bn=F["benefits"]
for w in ("milho","óleo","tigela"): add(sfx,whoosh(.35),bn["start"]+kt(bn,w),.6);add(sfx,pop(),bn["start"]+kt(bn,w)+.3,.7)
q=F["question"];add(sfx,pop(),q["start"]);add(sfx,pop(),q["start"]+kt(q,"doce"),.8);add(sfx,pop(),q["start"]+kt(q,"salgada"),.8);add(sfx,pop(),q["start"]+kt(q,"comenta"),1.0);add(sfx,ding(nf(88),.5,.2),q["start"]+kt(q,"comenta")+.1);add(sfx,pop(),q["start"]+kt(q,"manda"),.9);add(sfx,chime(),q["start"]+kt(q,"manda")+.05,.4)
ts=F["teaser"];add(sfx,whoosh(.6),ts["start"]-.2,.6);[add(sfx,ding(nf(n),.3,.15),ts["start"]+.4+k*.35) for k,n in enumerate((79,84,88,91))];add(sfx,boop(False,.4),ts["start"]+kt(ts,"bolo"),.6)
add(sfx,stinger(),ts["start"]+ts["dur"]*.8+.2,.8)
ct=F["cta"]
for wd in ("segue","curte","comenta","link"): add(sfx,pop(),ct["start"]+kt(ct,wd)); add(sfx,ding(1568,.8,.3),ct["start"]+kt(ct,wd)+.45)
for dt in (.8,1.5): add(sfx,pop(),ct["start"]+kt(ct,"link")+dt);add(sfx,ding(1760,.8,.22),ct["start"]+kt(ct,"link")+dt+.4)
lst=TL["lines"][-1];add(sfx,chime(),lst["start"],.5);add(sfx,meow(.5,640,.4),lst["start"]+lst["dur"]+.2);add(sfx,whoosh(.45),lpT-.25,.7)
for k in HP:
    if lpT+.2+k<T: add(sfx,popc(.7,650),lpT+.2+k);add(sfx,thump(),lpT+.2+k,.22)
def lp(x,a):
    y=np.empty_like(x);acc=0.0
    for i in range(len(x)): acc+=a*(x[i]-acc);y[i]=acc
    return y
mus=lp(mus,.3);sfx=lp(sfx,.55)
ev=np.abs(voice);k=int(.25*SR);sm=np.convolve(ev,np.ones(k)/k,mode='same');duck=1-0.65*np.clip(sm*12,0,1)
mix=voice+mus*duck*.45+sfx*.4
fade=np.ones(N);fl=int(.12*SR);fade[-fl:]=np.linspace(1,0,fl);mix*=fade
mix=mix[:int(T*SR)];mix=mix/max(1e-6,np.max(np.abs(mix)))*0.75
wv=wave.open("mix.wav","wb");wv.setnchannels(1);wv.setsampwidth(2);wv.setframerate(SR);wv.writeframes((mix*32767).astype(np.int16).tobytes());wv.close()
P=np.abs(np.fft.rfft(mix))**2;fr=np.fft.rfftfreq(len(mix),1/SR);print("ok",T,"HF%%=%.2f"%(100*P[fr>6000].sum()/P.sum()))
