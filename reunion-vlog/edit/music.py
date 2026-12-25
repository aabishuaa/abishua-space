"""Original soundtrack: three short cues written as MIDI, rendered with FluidSynth.
main  - laid-back electric piano groove
walk  - upright bass and finger snaps only (candle test / suspense)
warm  - guitar + electric piano for the ending"""
import mido, subprocess, sys, random, os
out=sys.argv[1]; SF="/usr/share/sounds/sf2/FluidR3_GM.sf2"; TPB=480; BPM=92
random.seed(7)
def swing(b):  # swing the off-beat 16ths a little
    f=b%0.5
    return b+(0.045 if abs(f-0.25)<1e-6 else 0)
def write(name,tracks,bars):
    for tname,(prog,ch,notes) in tracks.items():
        mf=mido.MidiFile(ticks_per_beat=TPB); t=mido.MidiTrack(); mf.tracks.append(t)
        t.append(mido.MetaMessage("set_tempo",tempo=mido.bpm2tempo(BPM)))
        t.append(mido.Message("program_change",program=prog,channel=ch))
        ev=[]
        for b,d,p,v in notes:
            s=swing(b)+random.uniform(-.008,.008); s=max(0,s)
            ev.append((s,1,p,max(1,min(127,int(v+random.uniform(-5,5)))))); ev.append((s+d,0,p,0))
        ev.sort(key=lambda e:(e[0],e[1])); last=0
        for s,on,p,v in ev:
            tk=int(s*TPB); t.append(mido.Message("note_on" if on else "note_off",note=p,velocity=v,channel=ch,time=max(0,tk-last))); last=max(last,tk)
        m=f"{out}/{name}_{tname}.mid"; mf.save(m)
        subprocess.run(["fluidsynth","-ni","-q","-g","0.7","-r","48000","-F",f"{out}/{name}_{tname}.wav",SF,m],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
# Dmaj9 | Bm9 | Em9 | A13
CH=[([54,57,61,64],38),([50,54,57,61],35),([55,59,62,66],40),([55,59,61,66],33)]
def main(bars):
    ep,ba,dr,gt=[],[],[],[]
    for b in range(bars):
        c,r=CH[b%4]; o=b*4
        for n in c:
            ep+= [(o+0,1.3,n,58),(o+1.75,.35,n,46),(o+2.5,1.2,n,52)]
        ba+=[(o,1.1,r,88),(o+1.75,.4,r+7,70),(o+2.5,.7,r+12 if b%2 else r,78),(o+3.5,.4,r+(5 if b%4==1 else 7),66)]
        for q in range(4):
            dr+=[(o+q,.1,42,40),(o+q+.5,.1,42,54)]
            if q in(1,3): dr.append((o+q,.1,37,72))
        dr+=[(o,.1,36,84),(o+1.75,.1,36,52),(o+2.5,.1,36,74),(o+3.75,.1,42,30)]
        if b>=4:
            m=[(0.5,69),(0.75,71),(1.5,74),(3.0,73),(3.5,69)] if b%2==0 else [(0.5,66),(1.0,69),(1.75,71),(2.5,69)]
            gt+=[(o+x,.45,p,60) for x,p in m]
    return dict(ep=(4,0,ep),bass=(32,1,ba),drums=(25,9,dr),gtr=(24,2,gt))
def walk(bars):
    ba,dr=[],[]
    line=[[38,42,45,47],[48,47,45,42],[40,43,47,49],[45,43,42,40]]
    for b in range(bars):
        for q,n in enumerate(line[b%4]): ba.append((b*4+q,.8,n,92))
        ba.append((b*4+3.5,.35,line[b%4][3]-1,66))
        dr+=[(b*4+1,.1,37,60),(b*4+3,.1,37,64)]
    return dict(bass=(32,1,ba),snap=(25,9,dr))
def warm(bars):
    ep,gt,ba,dr=[],[],[],[]
    P=[([62,66,69,73],38),([62,66,69,71],35),([62,67,71,74],43),([61,64,69,73],33)]
    for b in range(bars):
        c,r=P[b%4]; o=b*4
        for i,x in enumerate([0,.5,1,1.5,2,2.5,3,3.5]): gt.append((o+x,1.2,c[[0,1,2,3,2,1,2,3][i]],62))
        for n in c: ep.append((o,3.8,n-12,44))
        ba+=[(o,2.2,r,76),(o+2.5,1.2,r+7,60)]
        if b>=2:
            for q in range(4): dr+=[(o+q+.5,.1,42,38)]
            dr+=[(o,.1,36,64),(o+2.5,.1,36,50),(o+1,.1,37,52),(o+3,.1,37,52)]
    return dict(ep=(4,0,ep),gtr=(24,2,gt),bass=(32,1,ba),drums=(25,9,dr))
write("main",main(16),16); write("walk",walk(16),16); write("warm",warm(12),12)
