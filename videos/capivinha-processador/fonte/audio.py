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
add(sfx,pop(),0.3);add(sfx,pop(),0.55)
s=L["cry"]["start"]
for k in range(int(L["cry"]["dur"]*12/np.pi)): add(sfx,chop(),s+k*np.pi/12)
add(sfx,boing(),L["cut"]["start"]); add(sfx,pop(),L["cut"]["start"]+.05,1.2)
add(sfx,ding(1760),L["idea"]["start"]+.05,.8)
add(sfx,chime(),L["reveal"]["start"]); add(sfx,whoosh(.6),L["reveal"]["start"]-.2,.7)
h=L["howto"]["start"]; [add(sfx,pop(),h+d) for d in (0,1.1,1.9)]
p=L["pull"]; 
for f in (.05,.27,.50):
    t0=p["start"]+f*p["dur"]; add(sfx,zip_(),t0,1.0); add(sfx,whoosh(.5),t0+.05,.8)
add(sfx,chime(),p["start"]+.72*p["dur"])
add(sfx,chime(),L["wow"]["start"]+.6,.8)
b_=L["benefits"]
for f in (0,.32,.62,.82): add(sfx,whoosh(.35),b_["start"]+f*b_["dur"]*.95,.6); add(sfx,pop(),b_["start"]+f*b_["dur"]*.95+.3,.7)
add(sfx,pop(),L["question"]["start"]);add(sfx,pop(),L["question"]["start"]+1.2);add(sfx,pop(),L["question"]["start"]+1.6)
c=L["cta"]
for f in (0,.13,.32,.62): add(sfx,pop(),c["start"]+f*c["dur"]); add(sfx,ding(1568),c["start"]+f*c["dur"]+.45,.4)
add(sfx,boing(),L["bye"]["start"])
# duck music under voice
env=np.abs(voice); k=int(.25*SR); sm=np.convolve(env,np.ones(k)/k,mode='same')
duck=1-0.55*np.clip(sm*12,0,1)
mix=voice*1.0+mus*duck*0.55+sfx*0.55
fade=np.ones(N);fl=int(1.5*SR);fade[-fl:]=np.linspace(1,0,fl);mix*=fade
mix=mix[:int(T*SR)]; mix=mix/max(1e-6,np.max(np.abs(mix)))*0.92
w=wave.open("mix.wav","wb");w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close()
print("ok",T)
