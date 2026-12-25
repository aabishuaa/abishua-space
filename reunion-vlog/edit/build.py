import sys,time
from cut import *
ver=sys.argv[1] if len(sys.argv)>1 else "x"; OUT=f"{ROOT}/out"; os.makedirs(OUT,exist_ok=True)
AF="highpass=f=85,afftdn=nr=10:nf=-32:tn=1,equalizer=f=3200:t=q:w=1.1:g=2.5,equalizer=f=350:t=q:w=1:g=-1.5"
def voice(src):
    p=f"{ROOT}/cache/v_{src}.npy"
    if not os.path.exists(p):
        x=load(f"{ROOT}/norm/{src}.mkv",af=AF); hop=4800
        r=np.sqrt((x[:len(x)//hop*hop].mean(1).reshape(-1,hop)**2).mean(1)); lvl=np.percentile(r,85)
        x=x*(10**(-19/20)/max(lvl,1e-4)); np.save(p,x.astype(np.float32))
    return np.load(p,mmap_mode="r")
def soft(x,th=.5):  # gentle peak control
    a=np.abs(x); return np.where(a>th,np.sign(x)*(th+(1-th)*np.tanh((a-th)/(1-th))),x)
def audio():
    N=int(TOTAL*SR)+SR; v=np.zeros((N,2),np.float32); m=np.zeros_like(v); fx=np.zeros_like(v)
    for s in S:
        if "in" not in s or s.get("mute"): continue
        x=voice(s["src"]); lead,tail=s.get("alead",0),s.get("atail",0); sp=s.get("speed",1)
        a=int((s.get("ain",s["in"])-lead)*SR); n=int((s["dur"]*sp+lead+tail)*SR); c=np.array(x[max(0,a):a+n]); c=soft(c*(np.interp(np.arange(len(c))/SR,*zip(*s["genv"]))[:,None] if "genv" in s else s.get("gain",1)))
        if len(c)<200: continue
        c=fade(c,.012,.018); o=int((s["t0"]-lead)*SR); o=max(0,o); c=c[:N-o]; v[o:o+len(c)]+=c
    def stem(c,parts): 
        L=[load(f"{ROOT}/music/{c}_{p}.wav")*g for p,g in parts.items()]; n=min(map(len,L)); return sum(l[:n] for l in L)
    cue={"main":stem("main",dict(ep=.9,bass=1.0,drums=.75,gtr=.85)),"walk":stem("walk",dict(bass=1.5,snap=1.0)),"warm":stem("warm",dict(ep=.8,gtr=1.1,bass=.9,drums=.6))}
    for k in cue: cue[k]=cue[k]/np.sqrt((cue[k][:SR*20]**2).mean())*10**(-21/20)
    for c,t0,t1,off,g,fo in CUES:
        a,b=int(t0*SR),int(t1*SR); x=np.array(cue[c][int(off*SR):int(off*SR)+b-a])*g; x=fade(x,.004,fo); m[a:a+len(x)]+=x
    rng=np.random.default_rng(3)
    def burst(d,f0): 
        n=int(d*SR); w=rng.normal(size=n)*np.exp(-np.linspace(0,7,n)); w=np.convolve(w,np.ones(f0)/f0,"same"); return w/np.abs(w).max()
    for s in S:
        if s.get("photo"):
            o=int(s["t0"]*SR); k=np.zeros(int(.12*SR)); q=burst(.022,3); k[:len(q)]+=q; q=burst(.03,5); k[int(.055*SR):int(.055*SR)+len(q)]+=q*.7; fx[o:o+len(k)]+=(k*.085)[:,None]
    e=env(v); duck=1-0.74*np.clip((e-.012)/.05,0,1); m*=duck[:,None]; mix=v+m+fx
    db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-6)
    for s in S:
        if any(c.get("who") for c in s.get("text",[])):
            a,b=int(s["t0"]*SR),int((s["t0"]+s["dur"])*SR); g=db(v[a:b])-db(m[a:b])
            if g<11: print(f"  voice only {g:.0f} dB over music at {s['t0']:.1f}s",[c['s'] for c in s['text'] if c.get('who')])
    n=int(TOTAL*SR); mix=mix[:n]; stems={"mix":mix,"nomusic":(v+fx)[:n]}
    for k,x in stems.items():
        raw=f"{OUT}/{k}.f32"; x.astype(np.float32).tofile(raw)
        r=subprocess.run(["ffmpeg","-hide_banner","-f","f32le","-ac","2","-ar",str(SR),"-i",raw,"-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr
        I=float(r[r.rindex("I:")+2:].split("LUFS")[0]); g=-14.5-I
        subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ac","2","-ar",str(SR),"-i",raw,"-af",f"volume={g:.2f}dB,alimiter=limit=0.84:level=0:attack=4:release=80","-c:a","pcm_s16le",f"{OUT}/{k}.wav"],check=True); os.remove(raw)
        print(k,"LUFS in",round(I,1),"gain",round(g,1))
if __name__=="__main__":
    t=time.time(); audio(); print("audio",round(time.time()-t,1)); render_video(S,f"{OUT}/v_{ver}.mp4"); print("video",round(time.time()-t,1))
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{OUT}/v_{ver}.mp4","-i",f"{OUT}/mix.wav","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",f"{OUT}/draft_{ver}.mp4"],check=True); print("done",round(TOTAL,2))
