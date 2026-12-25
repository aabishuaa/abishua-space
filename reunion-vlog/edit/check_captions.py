"""Transcribe each spoken shot from the finished mix and compare with its caption."""
import sys,re,difflib,numpy as np,soundfile as sf,librosa
part,of=int(sys.argv[1]),int(sys.argv[2])   # e.g. 0 2 and 1 2 to run two halves at once
from cut import S,ROOT
from faster_whisper import WhisperModel
m=WhisperModel(ROOT+"/whisper_small",device="cpu",compute_type="int8",cpu_threads=2)
x,sr=sf.read(ROOT+"/out/mix.wav"); x=librosa.resample(x.mean(1).astype(np.float32),orig_sr=sr,target_sr=16000)
n=lambda s:re.sub(r"[^a-z' ]","",s.lower())
rows=[(i,s) for i,s in enumerate(S) if any(c.get("who") for c in s.get("text",[]))]
for i,s in rows[part::of]:
    a=x[int(max(0,s["t0"]-.05)*16000):int((s["t0"]+s["dur"]+.05)*16000)]; want=" ".join(c["s"] for c in s["text"] if c.get("who"))
    seg,_=m.transcribe(np.pad(a,(4000,4000)),language="en",beam_size=3,condition_on_previous_text=False,without_timestamps=True)
    got=" ".join(q.text.strip() for q in seg); r=difflib.SequenceMatcher(None,n(want).split(),n(got).split()).ratio()
    print(f"{s['t0']:6.1f} {r:.2f} {'  ' if r>.7 else '<<'} want: {want} | heard: {got}",flush=True)
