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
camp=track([[55,59,62],[60,64,67],[62,66,69],[55,59,62]],96,0,T,oct=0,a=.08,dec=6,bass=.2)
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
CAMPM=[(67,1),(71,.5),(74,.5),(72,1),(71,1),(69,1),(72,.5),(76,.5),(74,2),(71,1),(74,.5),(79,.5),(78,1),(76,.5),(74,.5),(72,1),(71,.5),(69,.5),(67,2)]
campfire=camp+melody(CAMPM,96,.08)
def hoot(f=380):x=tt(.5);return np.sin(2*np.pi*f*(1-.08*x)*x)*np.sin(np.pi*x/.5)**2*.18
def rustle(t0,n=4,g=.5):
    for j in range(n): add(sfx,boop(j%2==0,.12),t0+j*.15,g)
lpT=TL["lines"][-1]["start"]+TL["lines"][-1]["dur"]+.9
mus=(susp*gate(0,S("title"),.2)*.75+campfire*gate(S("title"),S("night"),.3)*.9+lull*gate(S("night"),S("scared"),.3)*.8+susp*gate(S("scared"),S("reveal"),.3)*.8
     +party*gate(S("reveal"),S("tatu"),.3)*.8+sweet*gate(S("tatu"),S("search"),.3)*.9+camp*gate(S("search"),S("found"),.3)*.7+sweet*gate(S("found"),S("roll"),.3)
     +party*gate(S("roll"),S("question"),.3)*.75+campfire*gate(S("question"),S("teaser"),.3)*.8+party*gate(S("teaser"),S("cta"),.3)*.6+campfire*gate(S("cta"),lpT,.3)*.9+susp*gate(lpT,T+1,.2)*.75)
hk=F["hook"];add(sfx,whoosh(.5),0,.6);rustle(.3,5,.6);rustle(2.1,5,.5);rustle(4.0,4,.5);add(sfx,hoot(),1.2,.7);add(sfx,pop(),hk["start"]+kt(hk,"chuta"),.9);add(sfx,ding(nf(84),.6,.22),hk["start"]+kt(hk,"chuta")+.1)
ti=F["title"];add(sfx,shimmer(1.6,.3),ti["start"]+.2);add(sfx,chime(),ti["start"]+.1,.6)
se=F["setup"];[add(sfx,boing(),se["start"]+k*.63,.25) for k in range(6)]
vv=F["vovo"];add(sfx,chime(),vv["start"]+kt(vv,"marshmallow"),.6);add(sfx,ding(nf(88),.5,.2),vv["start"]+kt(vv,"chocolate"))
ni=F["night"];add(sfx,hoot(),ni["start"]+.3,.8);add(sfx,hoot(330),ni["start"]+.7,.7);km=ni["start"]+kt(ni,"moita");rustle(km,6,.8);add(sfx,pop(),km,.6);add(sfx,pop(),km+.35,.6)
sc_=F["scared"];add(sfx,chordHit(),sc_["start"]+.1,.6);rustle(sc_["start"]+.8,5,.6);[add(sfx,heartbeat(),sc_["start"]+k*.7,.6) for k in range(4)]
dk=F["dark"];kp=dk["start"]+kt(dk,"piscou");ko=dk["start"]+kt(dk,"apagou")
for k in range(int((ko-kp)*6)): add(sfx,tick(),kp+k/6,.5)
add(sfx,boop(False,.6),ko,.9);add(sfx,thump(),ko,.5);add(sfx,pop(),ko+.1,.7)
ca=F["calm"];add(sfx,chime(),ca["start"]+.2,.6)
rv=F["reveal"];kc=rv["start"]+kt(rv,"clique");kq=rv["start"]+kt(rv,"quintal");add(sfx,whoosh(.6),rv["start"]-.2,.6);add(sfx,tick(),kc,1.0);add(sfx,lightsOn(),kc+.02,.9);add(sfx,chordHit(),kc+.05,.8);add(sfx,shimmer(1.8,.35),kc+.1);add(sfx,pop(),kq,.7);add(sfx,ding(nf(91),.6,.25),kq+.1)
ta=F["tatu"];add(sfx,boing(),ta["start"]+.85,.8);add(sfx,chordHit(),ta["start"]+.9,.7);add(sfx,shimmer(1.4,.3),ta["start"]+.95);add(sfx,ding(nf(96),.8,.25),ta["start"]+1.0)
he=F["help"];[add(sfx,ding(nf(n),.6,.18),he["start"]+1.2+i*.2) for i,n in enumerate((84,88,91))]
sr=F["search"];tiptoe(sr["start"]+.1,12,.27)
fo=F["found"];add(sfx,rise(.8),fo["start"]+.3,.6);add(sfx,boing(),fo["start"]+1.2,.6);add(sfx,shimmer(1.8,.35),fo["start"]+1.6);[add(sfx,ding(nf(n),.6,.2),fo["start"]+1.6+i*.18) for i,n in enumerate((79,84,88,91))]
ro=F["roll"];[add(sfx,boop(True,.2),ro["start"]+k*.25,.4) for k in range(6)];add(sfx,boop(False,.5),ro["start"]+1.6,.6)
for k in range(8): add(sfx,swish(k%2==0,.15),ro["start"]+2.2+k*.15,.4)
add(sfx,thump(),ro["start"]+3.4,.9);add(sfx,boing(),ro["start"]+3.42,.7);[add(sfx,ding(nf(96+(k%2)*3),.25,.12),ro["start"]+3.6+k*.2) for k in range(6)];add(sfx,meowQ(.55,500,.35),ro["start"]+ro["dur"]+.25)
bn=F["benefits"]
for w in ("usb","alça","falta"): add(sfx,whoosh(.35),bn["start"]+kt(bn,w),.6);add(sfx,pop(),bn["start"]+kt(bn,w)+.3,.7)
q=F["question"];add(sfx,pop(),q["start"]);add(sfx,pop(),q["start"]+1.0);add(sfx,pop(),q["start"]+kt(q,"comenta"),1.0);add(sfx,ding(nf(88),.5,.2),q["start"]+kt(q,"comenta")+.1)
ts=F["teaser"];add(sfx,whoosh(.6),ts["start"]-.2,.6);[add(sfx,plink(nf(n)) if False else ding(nf(n),.3,.15),ts["start"]+.5+k*.5) for k,n in enumerate((84,86,88,91))]
add(sfx,stinger(),ts["start"]+ts["dur"]*.86+.2,.8)
ct=F["cta"]
for wd in ("segue","curte","comenta","link"): add(sfx,pop(),ct["start"]+kt(ct,wd)); add(sfx,ding(1568,.8,.3),ct["start"]+kt(ct,wd)+.45)
add(sfx,pop(),ct["start"]+kt(ct,"link")+.9);add(sfx,ding(1760,.8,.25),ct["start"]+kt(ct,"link")+1.3)
lst=TL["lines"][-1];add(sfx,chime(),lst["start"],.5);add(sfx,meow(.5,640,.4),lst["start"]+lst["dur"]+.2);add(sfx,whoosh(.45),lpT-.25,.7);rustle(lpT+.1,5,.6)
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
