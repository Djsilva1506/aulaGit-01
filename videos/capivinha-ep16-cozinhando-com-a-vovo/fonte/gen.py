import json, subprocess
V={"narr":("pt-BR-AntonioNeural","+8%","+0Hz"),"mom":("pt-BR-FranciscaNeural","+5%","+0Hz"),"cap":("pt-BR-ThalitaMultilingualNeural","+8%","+45Hz"),"vovo":("pt-BR-FranciscaNeural","-6%","-22Hz"),"prof":("pt-BR-ThalitaMultilingualNeural","-2%","-4Hz")}
L=json.load(open("lines.json"))
for l in L:
    v,r,p=V[l["who"]]
    subprocess.run(["python3","../tts.py",v,l["text"],l["id"]+".mp3",r,p],check=True)
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",l["id"]+".mp3","-ar","44100","-ac","1",l["id"]+".wav"],check=True)
    d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",l["id"]+".wav"]))
    l["dur"]=round(d,3); print(l["id"],d)
json.dump(L,open("lines_d.json","w"),ensure_ascii=False,indent=1)
