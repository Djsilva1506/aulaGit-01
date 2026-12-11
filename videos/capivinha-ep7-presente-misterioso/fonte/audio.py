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
spy=track([[45,48,52],[45,48,52],[41,45,48],[43,47,50]],120,0,T,oct=12,a=.07,dec=12,bass=.2)
mus=lull*gate(0,S("title"),.3)*.8+jb*gate(S("title"),S("detective"),.4)*.8+spy*gate(S("detective"),S("vovo"),.3)*.85+jb*gate(S("vovo"),S("album"),.3)+lull*gate(S("album"),S("question"),.4)+jb*gate(S("question"),S("teaser"),.3)*.8+lull*gate(S("teaser"),S("cta"),.4)*.8+jb*gate(S("cta"),T+1,.4)*.85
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
B=lambda sc:L[sc]["start"]
Ls=[l for l in TL["lines"]]
re=Ls[0];add(sfx,rewind(.7),0.1,1.0);add(sfx,pop(),0.2,.6);add(sfx,ding(nf(91),.6,.2),1.0);add(sfx,ding(nf(96),.5,.15),1.12)
ti=L["title"];add(sfx,shimmer(1.6,.3),ti["start"]+.1);add(sfx,ding(1568,.8,.3),ti["start"]+.5);add(sfx,boing(),ti["start"]+1.2,.5)
do=L["door"];add(sfx,thump(),do["start"]-.1,.4);add(sfx,pop(),do["start"]+kt(do,"pegadas"),.7);add(sfx,boing(),do["start"]+kt(do,"gigantes"),.5)
ca=L["card"];add(sfx,whoosh(.4),ca["start"]-.1,.6);add(sfx,chime(),ca["start"]+.1,.6)
de=L["detective"];[add(sfx,crunch(),de["start"]+k*.32,1.0) for k in range(12)];add(sfx,ding(2093,.7,.2),de["start"]+.3)
cl=L["clues"]
for w in ("pegadas","farelo","lã"): add(sfx,whoosh(.35),cl["start"]+kt(cl,w)-.1,.6);add(sfx,pop(),cl["start"]+kt(cl,w)+.2,.8);add(sfx,tick(),cl["start"]+kt(cl,w)+.3,.8)
add(sfx,rise(.6),cl["start"]+cl["dur"]-.4,.8)
be_=L["behind"];[add(sfx,crunch(),be_["start"]+k*.5,.7) for k in range(4)];[add(sfx,heartbeat(),be_["start"]+1.2+k*.7,.9) for k in range(4)];add(sfx,rise(1.0),be_["start"]+be_["dur"]-.3,.9)
vv=L["vovo"];add(sfx,chordHit(),vv["start"]);add(sfx,shimmer(1.8,.35),vv["start"]+.05);[add(sfx,pop(),vv["start"]+.1+k*.12,.5) for k in range(5)]
for i in range(3): add(sfx,pop(),vv["start"]+vv["dur"]+.1+i*.35,.7)
add(sfx,meow(.5,640,.36),vv["start"]+vv["dur"]+.6)
op=L["open"];ka=op["start"]+kt(op,"abrir");add(sfx,rise(.4),ka-.1,.8);add(sfx,lightsOn(),ka+.35);add(sfx,shimmer(1.6,.3),ka+.4)
rv=L["reveal"];add(sfx,whoosh(.6),rv["start"]-.2,.7);add(sfx,chime(),rv["start"]);add(sfx,printing(1.2),rv["start"]+kt(rv,"imprime")+.2,.8)
for w in ("celular","tinta"): add(sfx,pop(),rv["start"]+kt(rv,w),.7)
dm=L["demo"];ki=dm["start"]+kt(dm,"imprimir");add(sfx,pop(),dm["start"]+.5,.6);add(sfx,tick(),ki,1.0);add(sfx,beep(1320,.1),ki+.05,.8);add(sfx,beep(1760,.1),ki+.2,.8);add(sfx,printing(1.4),ki+.5,1.0);add(sfx,chime(),dm["start"]+kt(dm,"olha"));add(sfx,shimmer(1.4,.3),dm["start"]+kt(dm,"olha")+.1)
bn=L["benefits"]
for w in ("bolso","conecta","fotos","listinha"): add(sfx,whoosh(.35),bn["start"]+kt(bn,w),.6);add(sfx,pop(),bn["start"]+kt(bn,w)+.3,.7)
for w in ("etiquetas","listinha"): add(sfx,printing(.9),bn["start"]+kt(bn,w),.7)
al=L["album"];add(sfx,shimmer(1.6,.3),al["start"]);add(sfx,meow(.5,660,.36),al["start"]+al["dur"]+.15)
q=L["question"]; [add(sfx,pop(),q["start"]+o) for o in (0,.9,1.2,1.5,1.9)]
ts=L["teaser"]
for t0 in (.4,1.0,1.6,2.3,2.9,3.5,4.1,4.6): add(sfx,pew(.7),ts["start"]+t0-.7,.8);add(sfx,thump(),ts["start"]+t0,.45);add(sfx,shimmer(.9,.12),ts["start"]+t0+.05)
add(sfx,ding(nf(96),1.0,.2),ts["start"]+2.0);add(sfx,stinger(),ts["start"]+ts["dur"]*.9+.2,.8)
ct=L["cta"]
for wd in ("segue","curte","comenta","link"): add(sfx,pop(),ct["start"]+kt(ct,wd)); add(sfx,ding(1568,.8,.3),ct["start"]+kt(ct,wd)+.45)
by=Ls[-2];lst=Ls[-1];add(sfx,boing(),by["start"],.6);add(sfx,pop(),lst["start"],.7);add(sfx,ding(2093,.6,.2),lst["start"]+.1);add(sfx,meow(.5,640,.4),lst["start"]+lst["dur"]+.2)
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
