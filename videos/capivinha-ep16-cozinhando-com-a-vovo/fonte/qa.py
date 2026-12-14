import sys,json,subprocess,re,difflib,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
L=json.load(open(sys.argv[1]+'/lines.json'));bad=0
norm=lambda s:re.sub(r'[^a-zà-ú ]','',s.lower()).split()
for l in L:
    f=sys.argv[1]+'/'+l['id']+'.wav'
    raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-ar","16000","-ac","1","-f","s16le","-"],capture_output=True).stdout
    a=np.frombuffer(raw,np.int16).astype(np.float32)/32768
    segs,info=m.transcribe(a,beam_size=5);txt=" ".join(s.text for s in segs)
    r=difflib.SequenceMatcher(None,norm(l['text']),norm(txt)).ratio()
    flag='  <<< VERIFICAR' if info.language!='pt' or r<.7 else ''
    if flag: bad+=1
    print(f"{l['id']} {l['who']:5} {info.language} sim={r:.2f} | {txt.strip()}{flag}",flush=True)
print("problemas:",bad)
