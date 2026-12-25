"""Transcribe the finished mix under every caption and compare."""
import sys,re,os,difflib,numpy as np,soundfile as sf,librosa
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); part,of=int(sys.argv[1]),int(sys.argv[2])
from cut import S,ROOT
from faster_whisper import WhisperModel
m=WhisperModel(ROOT+"/whisper_small",device="cpu",compute_type="int8",cpu_threads=2)
x,sr=sf.read(ROOT+"/out/mix.wav"); x=librosa.resample(x.mean(1).astype(np.float32),orig_sr=sr,target_sr=16000)
n=lambda s:re.sub(r"[^a-z' ]","",s.lower())
rows=[(s["t0"]+c["t"][0],s["t0"]+min(c["t"][1],s["dur"]),c["s"]) for s in S for c in s.get("text",[]) if c.get("who")]
for t0,t1,w in rows[part::of]:
    w=w.replace("\n"," "); a=x[int(max(0,t0-.1)*16000):int((t1+.1)*16000)]
    seg,_=m.transcribe(np.pad(a,(4000,4000)),language="en",beam_size=3,condition_on_previous_text=False,without_timestamps=True)
    got=" ".join(q.text.strip() for q in seg); r=difflib.SequenceMatcher(None,n(w).split(),n(got).split()).ratio()
    print(f"{t0:6.1f} {r:.2f} {'  ' if r>.7 else '<<'} {w} | {got}",flush=True)
