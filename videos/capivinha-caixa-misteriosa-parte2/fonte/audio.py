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
R=TL["lines"][0];kf=R["start"]+kt(R,"finalmente")
# suspense (0..kf)
b=60/104;prog=[[57,60,64],[53,57,60],[50,53,57],[52,56,59]];t=0;bar=0
while t<kf:
    ch=prog[bar%4]
    for k in range(8):
        n=ch[[0,1,2,1,0,2,1,2][k]]+12; add(mus,pluck(nf(n),b,.08,9),t+k*b/2)
    add(mus,pluck(nf(ch[0]-12),b*2,.25,3),t)
    t+=4*b;bar+=1
mus[int(kf*SR):]=0
# happy ukulele (kf..end), 116 bpm C Am F G
b=60/116;chords=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]];mel=[76,74,72,74,76,76,76,None,74,74,74,None,76,79,79,None,76,74,72,74,76,76,76,72,74,74,76,74,72,None,None,None]
t=kf+.2;bar=0
while t<T:
    ch=chords[bar%4]
    for k in range(8):
        if k in (0,3,4,6):
            for j,n in enumerate(ch): add(mus,pluck(nf(n),b*1.5,.07),t+k*b/2+j*.012)
    add(mus,pluck(nf(ch[0]-24),b*2,.22),t);add(mus,pluck(nf(ch[0]-17),b*2,.18),t+2*b)
    for k in range(8):
        n=mel[(bar%4)*8+k]
        if n and bar%8>=4: add(mus,pluck(nf(n),b*.9,.08),t+k*b/2)
    for k in (0,2): add(mus,thump()*.25,t+k*b)
    t+=4*b;bar+=1
# ---- sfx
add(sfx,rewind(.7),R["start"]-.6,1.0)
for tt_ in (R["start"]+.3,R["start"]+.9): add(sfx,thump(),tt_,.8)
for i in range(3): add(sfx,tick(),R["start"]+1.6+i*.45)
add(sfx,stinger()*.5,R["start"]+3.0)
add(sfx,shimmer(2.0,.35),kf); add(sfx,whoosh(.7),kf-.1,.8)
L_=L
r=L_["reveal"]; add(sfx,chime(),r["start"]+.9); [add(sfx,pop(),r["start"]+.9+k*.12,.6) for k in range(4)]
se=L_["secret"]; add(sfx,ding(2637,.9,.35),se["start"]+1.0); add(sfx,chime(),se["start"]+1.9,.7)
d=L_["demo"]; ta=d["start"]+kt(d,"apertar")
for i in range(3): add(sfx,pop(),ta+i*.7); add(sfx,breeze(1.0,.08+.03*i),ta+i*.7+.05)
add(sfx,pop(),L_["leave"]["start"])
p=L_["places"]
for w in ("escola","parque","praia"): add(sfx,whoosh(.35),p["start"]+kt(p,w)-.1,.7); add(sfx,pop(),p["start"]+kt(p,w))
be=L_["benefits"]
for w in ("levinho","bolsa","recarregável","velocidades"): add(sfx,whoosh(.35),be["start"]+kt(be,w),.6); add(sfx,pop(),be["start"]+kt(be,w)+.3,.7)
add(sfx,boing(),L_["steal"]["start"]+.1,.8)
s2=L_["steal2"]; add(sfx,ding(1568,.9,.35),s2["start"]+kt(s2,"link")); add(sfx,pop(),s2["start"]+kt(s2,"link"))
q=L_["question"]; [add(sfx,pop(),q["start"]+o) for o in (0,1.0,1.3,1.6,kt(q,"comenta"))]
ct=L_["cta"]
for wd in ("curte","comenta","segue","link"): add(sfx,pop(),ct["start"]+kt(ct,wd)); add(sfx,ding(1568,.8,.3),ct["start"]+kt(ct,wd)+.45)
add(sfx,boing(),L_["bye"]["start"],.6)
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
