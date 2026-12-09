import json, numpy as np, wave
SR=44100; TL=json.load(open("timeline.json")); T=TL["total"]; N=int(T*SR)+SR
def rd(p):
    w=wave.open(p);return np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
def add(buf,sig,t,g=1.0):
    i=int(t*SR)
    if i<0 or i>=len(buf): return
    n=min(len(sig),len(buf)-i); buf[i:i+n]+=sig[:n]*g
tt=lambda d:np.arange(int(d*SR))/SR
voice=np.zeros(N,np.float32); sfx=np.zeros(N,np.float32); mus=np.zeros(N,np.float32)
for l in TL["lines"]: add(voice,rd(l["id"]+".wav"),l["start"],1.0)
# --- music: cheerful ukulele-ish loop, 112 bpm
bpm=112; b=60/bpm
def pluck(f,d,a=0.25):
    x=tt(d); env=np.exp(-x*6)*(1-np.exp(-x*400))
    return a*env*(np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x)+.15*np.sin(6*np.pi*f*x))
def nf(n): return 440*2**((n-69)/12)
chords=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]]  # C Am F G
mel=[76,74,72,74,76,76,76,None, 74,74,74,None,76,79,79,None, 76,74,72,74,76,76,76,72, 74,74,76,74,72,None,None,None]
t=0;bar=0
while t<T:
    ch=chords[bar%4]
    for k in range(8):  # strum pattern eighths
        if k in (0,3,4,6):
            for j,n in enumerate(ch): add(mus,pluck(nf(n),b*1.5,.07),t+k*b/2+j*.012)
    add(mus,pluck(nf(ch[0]-24),b*2,.22),t); add(mus,pluck(nf(ch[0]-24+7),b*2,.18),t+2*b)
    for k in range(8):
        n=mel[(bar%4)*8+k]
        if n and bar%8>=4: add(mus,pluck(nf(n),b*.9,.09),t+k*b/2)
    # light percussion
    for k in range(4):
        hat=np.random.RandomState(k).randn(int(.04*SR))*np.exp(-tt(.04)*120)*.05; add(mus,hat,t+k*b+b/2)
        kick=np.sin(2*np.pi*(60+80*np.exp(-tt(.15)*30))*tt(.15))*np.exp(-tt(.15)*20)*.35
        if k%2==0: add(mus,kick,t+k*b)
    t+=4*b;bar+=1
# --- sfx
def pop(): x=tt(.12);return np.sin(2*np.pi*(300+900*x/.12)*x)*np.exp(-x*30)*.5
def whoosh(d=.45):
    x=tt(d);n=np.random.RandomState(1).randn(len(x));
    k=np.linspace(0.02,.3,len(x));y=np.zeros_like(n);acc=0
    for i in range(len(n)): acc+=k[i]*(n[i]-acc);y[i]=acc
    return y*np.sin(np.pi*x/d)*1.2
def ding(f=1320):x=tt(1.2);return (np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*2.01*x))*np.exp(-x*4)*.35
def zip_(d=.35):x=tt(d);return np.sign(np.sin(2*np.pi*(40+20*np.sin(x*30))*x*6))*np.exp(-x*3)*.08*np.sin(np.pi*x/d)
def chime():
    s=np.zeros(int(1.5*SR))
    for i,n in enumerate([72,76,79,84]):
        p=ding(nf(n)); s[int(i*.09*SR):int(i*.09*SR)+len(p)]+=p[:len(s)-int(i*.09*SR)]*.6
    return s
def boing():x=tt(.4);return np.sin(2*np.pi*(200+150*np.sin(x*40)*np.exp(-x*5))*x)*np.exp(-x*6)*.4
def chop():x=tt(.08);return np.random.RandomState(3).randn(len(x))*np.exp(-x*60)*.4
L={l["scene"]:l for l in TL["lines"]}
def kt(l,w):
    i=l["text"].lower().find(w.lower()); return 0 if i<0 else i/len(l["text"])*l["dur"]*.95
def splash():
    x=tt(.5);n=np.random.RandomState(7).randn(len(x));y=np.zeros_like(n);a=0
    for i in range(len(n)): a+=.25*(n[i]-a);y[i]=a
    return y*np.exp(-x*7)*1.6
def spray(d=.35):
    x=tt(d);n=np.random.RandomState(5).randn(len(x));return (n-np.concatenate([[0],n[:-1]]))*.12*np.sin(np.pi*x/d)
def squeak():x=tt(.5);return np.sin(2*np.pi*(900+500*np.sin(x*18))*x)*np.exp(-x*3)*.25
def step():x=tt(.06);return np.sin(2*np.pi*120*x)*np.exp(-x*60)*.4
add(sfx,pop(),0.3)
for k in range(8): add(sfx,step(),0.2+k*.23,.6)
add(sfx,whoosh(.4),1.9,.8); add(sfx,splash(),2.6,1.0); add(sfx,boing(),2.65,.6)
b=L["bucket"]
for k in range(6): add(sfx,step(),b["start"]+k*.45,.7); add(sfx,splash()*.25,b["start"]+k*.45+.1)
k_=L["back"]; add(sfx,boing(),k_["start"]+.2,1.0)
for k in range(int(k_["dur"]*3)): add(sfx,whoosh(.15),k_["start"]+k/3*1.0,.35)
s_=L["slip"]; add(sfx,squeak(),s_["start"]); add(sfx,squeak(),s_["start"]+.4); add(sfx,splash(),s_["start"]+.25,.8); add(sfx,boing(),s_["start"]+.9)
add(sfx,ding(1760),L["idea"]["start"]+.05,.8)
add(sfx,chime(),L["reveal"]["start"]); add(sfx,whoosh(.6),L["reveal"]["start"]-.2,.7)
for k in range(3): add(sfx,spray(),L["reveal"]["start"]+1.6+k*.55,.8)
d=L["demo"]; [add(sfx,pop(),d["start"]+kt(d,w)) for w in ("encher","apertar","passar","sem balde")]
p=2*np.pi/3.2; t0=d["start"]+kt(d,"apertar")
while t0<d["start"]+d["dur"]+.4: add(sfx,spray(.5),t0,1.0); t0+=p
add(sfx,chime(),L["wow"]["start"]+.4,.8)
ba=L["beforeafter"]; add(sfx,whoosh(.5),ba["start"],.7); add(sfx,whoosh(.6),ba["start"]+kt(ba,"depois")-.2,.9); add(sfx,chime(),ba["start"]+kt(ba,"depois")+.2,.6)
be=L["benefits"]
for w in ("refil","gira","alcança"): add(sfx,whoosh(.35),be["start"]+kt(be,w),.6); add(sfx,pop(),be["start"]+kt(be,w)+.3,.7)
add(sfx,whoosh(.35),be["start"]+be["dur"]*.88,.6)
add(sfx,chime(),L["happy"]["start"],.6)
q=L["question"]; [add(sfx,pop(),q["start"]+o) for o in (0,1.2,1.6,kt(q,"responde"))]
c=L["cta"]
for w in ("curte","comenta","segue","link"): add(sfx,pop(),c["start"]+kt(c,w)); add(sfx,ding(1568),c["start"]+kt(c,w)+.45,.4)
add(sfx,boing(),L["bye"]["start"])
# duck music under voice
env=np.abs(voice); k=int(.25*SR); sm=np.convolve(env,np.ones(k)/k,mode='same')
duck=1-0.55*np.clip(sm*12,0,1)
mix=voice*1.0+mus*duck*0.55+sfx*0.55
fade=np.ones(N);fl=int(1.5*SR);fade[-fl:]=np.linspace(1,0,fl);mix*=fade
mix=mix[:int(T*SR)]; mix=mix/max(1e-6,np.max(np.abs(mix)))*0.92
w=wave.open("mix.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close()
print("ok",T)
