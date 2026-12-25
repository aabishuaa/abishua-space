"""The edit itself. Times in seconds. `in` = source time, `dur` = length on screen."""
import os,sys,subprocess,numpy as np
from engine import *
B=60/92   # one beat of the soundtrack
def say(t0,t1,s,who,**k): return dict(t=(t0,t1),s=s,who=who,**k)
def note(t0,t1,s,**k): return dict(t=(t0,t1),s=s,kind="note",**k)
def mono(t0,t1,s,**k): return dict(t=(t0,t1),s=s,kind="mono",**k)
S=[]
def shot(src,i,dur,**k): S.append(dict(src=src,dur=round(dur*FPS)/FPS,**({"in":i} if i is not None else {}),**k))
def mv(start,*moves):
    """camera path: hold `start`, then for each (t0,t1,(cx,cy,zoom)) glide there between t0 and t1 and stay"""
    k=[(0,*start)]; cur=start
    for t0,t1,p in moves: k+=[(t0,*cur),(t1,*p,"ease")]; cur=p
    return k
# 1. cold open: the jasmine candle, one take (captions up top so the label stays readable) ----
TOP=dict(y=235)
shot("IMG_7367",1.03,6.72,name="ask",kf=mv((.5,.45,1.0),(1.2,2.3,(.45,.36,1.22)),(2.7,3.5,(.5,.42,1.0))),
     text=[say(0,1.5,"tell me what this smells like","me",**TOP),say(3.42,4.77,"you know what this smells like?","her",**TOP),say(5.0,6.72,"this smells like apple cinnamon","her",**TOP)])
shot("IMG_7367",7.75,.80,name="label",gain=1.4,kf=[(0,.52,.70,2.3)],text=[say(0.05,.8,"is it?","her",**TOP)])
shot("IMG_7367",8.55,3.25,name="wait",genv=[(0,1),(1.3,1),(1.5,.72)],kf=[(0,.45,.36,1.1),(1.4,.45,.34,1.38,"lin"),(2.0,.45,.40,1.05,"ease")],text=[say(1.4,2.7,"it's not?","her",**TOP)])
# 2. context -----------------------------------------------------------------------
shot("IMG_7319",0.12,B*6,name="title",gain=.45,kf=[(0,.5,.5,1)],text=[note(0,B*6,"we hadn't seen each other\nin 5 years",y=1060,size=100)])
for j,(p,lab,d,z) in enumerate([("P7350.jpg","one nice photo, please",3,(.5,.46,1.18)),("P7326.jpg","attempt 2",2,(.45,.47,1.35)),("P7320.jpg","attempt 3",2,(.42,.55,1.25)),("P7330.jpg","there it is",4,(.55,.45,1.12))]):
    shot(p,None,B*d,photo=1,con=.4,name="ph%d"%j,kf=[(0,*z),(B*d,z[0],z[1],z[2]*(1.05 if j==3 else 1.02),"lin")],text=[note(0,B*d,lab,y=1560,size=76)])
# 3. "we could have gone anywhere" ---------------------------------------------------
X=dict(mode="box",bh=1080,by=350,flip=1)          # flip = un-mirror the selfie camera
CY=dict(y=1520); NY=dict(y=250,size=84)
ANY="we could have gone anywhere"
shot("IMG_7362",0.0,1.40,name="higuys",**X,kf=[(0,.70,.5,1.0)],text=[note(0,1.4,ANY,**NY,fade=0),say(0,1.4,"hi guys, it's Abishua","me",**CY)])
shot("IMG_7362",3.42,5.45,name="super",gain=.85,**X,kf=mv((.68,.5,1.0),(2.1,3.0,(.60,.72,1.45)),(4.0,4.5,(.68,.5,1.0))),
     text=[note(0,2.1,ANY,**NY,fade=0),say(0,2.1,"and we're here in the supermarket","me",**CY),say(2.2,5.45,"just trying to get some household...","me",**CY),note(2.7,4.2,"hydrated",y=250,size=84)])
# 4. the monstrosity: two takes ------------------------------------------------------
shot("IMG_7366",4.30,7.90,name="bed",kf=mv((.5,.42,1.0),(3.2,7.2,(.62,.34,1.32))),
     text=[say(0,2.75,"we came across this monstrosity","me"),say(3.1,4.05,"now tell me","me"),say(4.05,5.95,"who in the world would put","me"),say(5.95,7.9,"something like this on their beds","me")])
MID=dict(y=1560)
shot("IMG_7366",14.18,6.87,name="bed2",genv=[(0,1),(3.1,1),(3.3,.75),(4.6,.75),(4.8,1)],kf=mv((.45,.5,1.0),(4.4,5.6,(.5,.55,1.12))),
     text=[say(0,.95,"it's so bad","me",**MID),say(1.0,3.24,"I want to give it a zero","me",**MID),say(3.26,4.6,"but that's not possible","me",**MID),say(5.1,6.9,"so I'm going to give it a one","me",**MID)])
shot("IMG_7366",21.05,1.30,name="one",ain=12.65,kf=[(0,.5,.55,1.12)],text=[say(0,1.3,"so I'm going to give it a one","me",**MID)])   # let it sit in room sound
# 5. representation ----------------------------------------------------------------
shot("IMG_7364",33.50,2.62,name="jam",gain=.8,kf=[(0,.5,.5,1)],text=[say(.45,1.5,"we're in Jamaica","me"),say(1.5,2.62,"and it's a white family","me")])
shot("IMG_7364",37.35,3.50,name="repr",hold=.62,kf=[(0,.5,.5,1),(.62,.5,.5,1),(3.5,.55,.42,1.32,"lin")],text=[say(.6,3.5,"I don't feel represented","me")])
# 6. koala: one take -------------------------------------------------------------------
shot("IMG_7373",0.45,11.35,name="owala",kf=mv((.5,.45,1.0),(3.7,4.7,(.48,.42,1.5)),(5.7,6.5,(.5,.45,1.0)),(8.7,10.3,(.5,.43,2.1))),
     text=[say(0,1.55,"did you know that Owala","me"),say(2.29,3.07,"they designed it so that","me"),say(3.07,4.2,"when you're drinking from it","me"),say(4.2,5.3,"you look like a koala","me"),say(5.35,6.3,"oh, the nose","her"),say(7.05,7.95,"do it again","me"),say(8.7,11.35,"yeah, you look like a koala","me")])
# 7. bucket: one take ------------------------------------------------------------------
shot("IMG_7370",3.55,11.25,name="bucket",genv=[(0,.75),(1.9,.75),(2.1,1.6),(3.3,1.6),(3.5,.7),(4.6,.7),(4.9,1),(7.0,1),(7.3,.8)],kf=mv((.55,.45,1.03),(1.9,2.9,(.55,.40,1.15)),(4.3,5.0,(.5,.48,1.0))),
     text=[say(.1,1.8,"you can do a challenge with it","her",y=300),say(2.1,3.4,"what kind of challenge?","me",y=300),say(7.35,9.2,"ice bucket challenge","her",y=300)])
# 8. the lid -------------------------------------------------------------------------
for a,tm,g,d in [(3,"0:03",1,2.4),(17,"0:17",1,1.7),(33,"0:33",.5,1.7),(47,"0:47",.6,1.7)]:
    shot("IMG_7375",a,d,name="lid%d"%a,gain=g,kf=[(0,.5,.5,1)],text=[mono(0,3,tm,y=250,size=64,fade=0)]+[note(0,3,"she is still looking at the lid" if a>3 else "she found a lid",y=1500,size=80,fade=0)])
shot("IMG_7375",61.75,2.57,name="lid62",gain=.24,kf=[(0,.5,.5,1)],text=[mono(0,3,"1:02",y=250,size=64,fade=0),say(.9,2.57,"whoa, okay","me",y=1500)])
# 9. apple cinnamon ----------------------------------------------------------------
LOW=dict(y=1555)
shot("IMG_7368",0.75,2.55,name="turn",gain=.85,kf=[(0,.5,.5,1)],text=[say(0,1.2,"tell me what this smells like","her",**LOW)])
shot("IMG_7368",12.0,12.65,name="nut",kf=[(0,.42,.32,1.25),(1.2,.42,.32,1.25),(2.0,.45,.42,1.05,"ease"),(4.4,.45,.42,1.05),(10.3,.45,.40,1.22,"lin"),(11.1,.45,.395,1.5,"ease"),(12.65,.45,.41,1.58,"lin")],
     text=[say(1.6,3.4,"this smells like...","me",**LOW),say(4.55,7.25,"maybe I'm getting a hint of tomato","me",y=1505),say(7.25,9.95,"with a hint of nutmeg","me",y=1565),say(10.8,12.65,"tomato... nutmeg","me",y=1565)])
shot("IMG_7368",24.75,5.75,name="actually",genv=[(0,.8),(2.2,.8),(2.4,.7),(4.1,.7),(4.3,1)],kf=mv((.45,.42,1.05),(3.6,4.4,(.32,.24,1.18))),
     text=[say(2.4,4.25,"it's actually apple cinnamon","her",**LOW),say(4.4,5.75,"I knew that","me",**LOW)])
# 10. pizza: two takes ----------------------------------------------------------------
shot("IMG_7383",1.60,12.65,name="pizza",**X,genv=[(0,1),(4.8,1),(4.95,.8),(6.2,.8),(6.4,1)],kf=mv((.28,.5,1.0),(2.0,3.0,(.72,.5,1.0)),(6.1,6.7,(.75,.44,1.45)),(7.5,8.3,(.72,.5,1.0))),
     text=[say(.1,1.75,"so we're at Pizza Please","her",**CY),say(3.2,4.88,"what he's having is very good","her",**CY),say(4.9,6.2,"tell them what it's named","her",**CY),say(6.55,7.5,"delicioso","me",**CY),say(7.53,8.95,"no, the name","her",**CY),say(10.4,12.65,"this is the pork shoulder","me",**CY)])
shot("IMG_7383",20.10,10.40,name="pep",**X,genv=[(0,1),(6.2,1),(6.8,.75)],kf=mv((.72,.5,1.0),(5.45,6.05,(.22,.5,1.0))),
     text=[say(.1,2.1,"you know, a pizza classic. pepperoni","me",**CY),say(2.12,4.75,"you can imagine\nhow beautiful this guy is","me",**CY),say(6.8,9.35,"I cannot go out and get","her",**CY),say(9.35,10.4,"pepperoni pizza","her",**CY)])
# 11. goodbye ------------------------------------------------------------------------
shot("P7382.jpg",None,B*4,photo=1,con=.4,name="end0",kf=[(0,.5,.42,1.1),(B*4,.5,.42,1.17,"lin")])
shot("IMG_7383",45.12,B*3,name="end1",**X,kf=[(0,.2,.5,1.0)])
shot("P7359.jpg",None,B*4,photo=1,con=.4,kf=[(0,.5,.5,1.05),(B*4,.5,.48,1.10,"lin")])
shot("IMG_7362",17.33,B*3,name="lol",gain=.5,**X,kf=[(0,.70,.5,1.0)])
shot("Pselfie.jpg",None,B*10,photo=1,con=.4,name="last",**X,kf=[(0,.67,.5,1.0),(B*10,.67,.5,1.07,"lin")],fadeout=1.2,text=[note(B*2,B*10,"not waiting another 5 years",y=1540,size=92,fade=.5)])
t=0; T={}
for s in S:
    s["t0"]=t; t+=s["dur"]
    if "name" in s: T[s["name"]]=s
TOTAL=t
# music cues: (cue, start, end, offset into cue, gain, fade-out)
q=lambda n:T[n]["t0"]
CUES=[("walk",q("ask")+1.4,q("label"),0,.8,.03),
 ("main",q("title"),q("higuys"),0,1.15,.03),
 ("main",q("super")+2.7,q("bed2")+5.1,B*16,.85,.03),
 ("main",q("owala"),q("bucket")+3.4,B*24,.85,.03),
 ("main",q("bucket")+8.9,q("lid3"),B*48,.85,.03),
 ("walk",q("turn"),q("nut")+10.75,0,.85,.03),
 ("main",q("pizza"),q("pizza")+6.5,B*16,.8,.03),("main",q("pizza")+8.9,q("pep")+6.6,B*24,.8,.03),
 ("warm",q("end0"),TOTAL,0,1.15,2.2)]
