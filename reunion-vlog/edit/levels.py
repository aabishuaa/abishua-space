"""Loudness per shot: voices alone vs. full mix, to spot buried lines and level jumps."""
from cut import *
a=load(f"{ROOT}/out/mix.wav"); b=load(f"{ROOT}/out/nomusic.wav")
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-6)
for i,s in enumerate(S):
    p,q=int(s["t0"]*SR),int((s["t0"]+s["dur"])*SR); said=" / ".join(c["s"] for c in s.get("text",[]) if c.get("who"))
    print(f"{i:2d} {s['t0']:6.2f} {s['dur']:.2f} {s.get('name',''):9s} voice {db(b[p:q]):6.1f}  mix {db(a[p:q]):6.1f}  peak {np.abs(a[p:q]).max():.2f}  {said[:48]}")
