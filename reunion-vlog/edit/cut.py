"""The edit itself. Times in seconds. `in` = source time, `dur` = length on screen."""
import os,sys,subprocess,numpy as np
from engine import *
B=60/92   # one beat of the soundtrack
def say(t0,t1,s,who,**k): return dict(t=(t0,t1),s=s,who=who,**k)
def note(t0,t1,s,**k): return dict(t=(t0,t1),s=s,kind="note",**k)
def mono(t0,t1,s,**k): return dict(t=(t0,t1),s=s,kind="mono",**k)
S=[]
def shot(src,i,dur,**k): S.append(dict(src=src,dur=round(dur*FPS)/FPS,**({"in":i} if i is not None else {}),**k))
# 1. cold open: the jasmine candle (captions up top so the label stays readable) ----
TOP=dict(y=235)
shot("IMG_7367",1.03,1.42,name="ask",kf=[(0,.5,.45,1.0)],text=[say(0,1.5,"tell me what this smells like","me",**TOP)])
shot("IMG_7367",2.55,1.10,name="sniff",kf=[(0,.45,.30,1.35),(1.1,.45,.30,1.45,"lin")])
shot("IMG_7367",4.45,1.35,kf=[(0,.5,.42,1.0)],text=[say(0,1.35,"you know what this smells like?","her",**TOP)])
shot("IMG_7367",5.80,1.95,name="guess",kf=[(0,.5,.40,1.0)],text=[say(.45,1.95,"this smells like apple cinnamon","her",**TOP)])
shot("IMG_7367",7.75,0.70,name="label",gain=1.4,kf=[(0,.52,.70,2.3)],text=[say(0.05,.7,"is it?","her",**TOP)])
shot("IMG_7367",8.45,1.45,name="wait",kf=[(0,.45,.36,1.1),(1.45,.45,.33,1.42,"lin")])
shot("IMG_7367",9.90,1.35,name="itsnot",gain=0.75,kf=[(0,.45,.40,1.1)],text=[say(0.1,1.1,"it's not?","her",**TOP)])
# 2. context -----------------------------------------------------------------------
shot("IMG_7319",0.60,B*5,name="title",gain=.45,kf=[(0,.5,.5,1)],text=[note(0,B*5,"we hadn't seen each other\nin 5 years",y=1060,size=100)])
for j,(p,lab,d,z) in enumerate([("P7350.jpg","one nice photo, please",1.5,(.5,.46,1.18)),("P7326.jpg","attempt 2",1,(.45,.47,1.35)),("P7320.jpg","attempt 3",1,(.42,.55,1.25)),("P7330.jpg","there it is",2.5,(.55,.45,1.12))]):
    shot(p,None,B*d,photo=1,con=.4,name="ph%d"%j,kf=[(0,*z),(B*d,z[0],z[1],z[2]*(1.05 if j==3 else 1.0),"lin")],text=[note(0,B*d,lab,y=1560,size=76)])
# 3. "we could have gone anywhere" ---------------------------------------------------
X=dict(mode="box",bh=1080,by=350,flip=1)          # flip = un-mirror the selfie camera
CY=dict(y=1520); NY=dict(y=250,size=84)
ANY="we could have gone anywhere"
shot("IMG_7362",0.0,.72,name="higuys",**X,kf=[(0,.72,.5,1.0)],text=[note(0,.8,ANY,**NY,fade=0),say(0,.8,"hi guys","me",**CY)])
shot("IMG_7362",4.25,1.27,name="super",gain=0.85,**X,kf=[(0,.72,.5,1.0)],text=[note(0,1.45,ANY,**NY,fade=0),say(0,1.45,"we're here in the supermarket","me",**CY)])
shot("IMG_7362",6.05,1.30,name="drink",**X,kf=[(0,.62,.75,1.35),(1.3,.62,.75,1.6,"lin")],text=[note(0,1.3,"hydrated",**CY,size=80)])
# 4. the monstrosity ---------------------------------------------------------------
shot("IMG_7366",4.30,2.60,kf=[(0,.5,.4,1.0)],text=[say(0,2.6,"we came across this monstrosity","me")])
shot("IMG_7366",8.36,3.70,kf=[(0,.55,.36,1.0),(2.4,.62,.33,1.45)],text=[say(0,1.9,"who in the world would put","me"),say(1.9,3.7,"something like this on their beds","me")])
shot("IMG_7366",14.18,3.24,kf=[(0,.4,.45,1.0)],text=[say(0,.95,"it's so bad","me",y=1560),say(1.0,3.24,"I want to give it a zero","me",y=1560)])
shot("IMG_7366",17.44,1.30,gain=.7,kf=[(0,.5,.55,1.0)],text=[say(0,1.3,"but that's not possible","me",y=1560)])
shot("IMG_7366",19.40,1.68,name="one",kf=[(0,.5,.55,1.15)],text=[say(0,1.7,"so I'm going to give it a one","me",y=1560)])
# 5. representation ----------------------------------------------------------------
shot("IMG_7364",33.95,2.18,name="jam",gain=0.8,kf=[(0,.5,.5,1)],text=[say(0,.95,"we're in Jamaica","me"),say(1.0,2.18,"and it's a white family","me")])
shot("IMG_7364",37.35,2.35,name="repr",hold=.62,kf=[(0,.5,.5,1),(.62,.5,.5,1),(2.35,.55,.42,1.3,"lin")],text=[say(.6,2.35,"I don't feel represented","me")])
# 6. koala ---------------------------------------------------------------------------
shot("IMG_7373",0.45,1.47,name="owala",kf=[(0,.5,.45,1)],text=[say(0,1.47,"did you know that Owala","me")])
shot("IMG_7373",2.74,3.08,name="koala",kf=[(0,.5,.45,1.0),(1.91,.48,.38,1.75)],text=[say(0,.78,"they designed it so that","me"),say(.78,1.91,"when you're drinking from it","me"),say(1.91,3.08,"you look like a koala","me")])
shot("IMG_7373",7.55,.83,kf=[(0,.45,.42,1.0)],text=[say(0,1.05,"do it again","me")])
shot("IMG_7373",9.10,2.05,name="koala2",kf=[(0,.5,.42,1.15),(1.5,.5,.42,2.3,"ease")],text=[say(0.1,2.05,"yeah, you look like a koala","me")])
# 7. bucket ------------------------------------------------------------------------
shot("IMG_7370",3.55,1.75,gain=.75,kf=[(0,.55,.45,1.05)],text=[say(0,1.75,"you can do a challenge with it","her",y=300)])
shot("IMG_7370",5.95,1.0,gain=1.6,kf=[(0,.55,.36,1.35)],text=[say(0,1.0,"what kind of challenge?","me",y=300)])
shot("IMG_7370",10.75,2.05,gain=.8,kf=[(0,.55,.45,1.05)],text=[say(0.1,2.05,"ice bucket challenge","her",y=300)])
shot("IMG_7370",12.80,1.95,name="tip",kf=[(0,.55,.42,1.1)])
# 8. the lid -------------------------------------------------------------------------
for a,tm,g in [(3,"0:03",1),(17,"0:17",1),(33,"0:33",.5),(47,"0:47",.6)]:
    shot("IMG_7375",a,1.25 if a==3 else .85,name="lid%d"%a,gain=g,kf=[(0,.5,.5,1)],text=[mono(0,2,tm,y=250,size=64,fade=0)]+[note(0,2,"she is still looking at the lid" if a>3 else "she found a lid",y=1500,size=80,fade=0)])
shot("IMG_7375",62.05,2.27,name="lid62",gain=.24,kf=[(0,.5,.5,1)],text=[mono(0,3,"1:02",y=250,size=64,fade=0),say(.6,2.27,"whoa, okay","me",y=1500)])
# 9. apple cinnamon ----------------------------------------------------------------
LOW=dict(y=1555)
shot("IMG_7368",0.75,1.20,name="turn",gain=0.85,kf=[(0,.5,.5,1)],text=[say(0,1.2,"tell me what this smells like","her",**LOW)])
shot("IMG_7368",12.1,1.0,kf=[(0,.42,.32,1.25)])
shot("IMG_7368",14.2,1.15,kf=[(0,.45,.42,1.05)],text=[say(0,1.15,"this smells like...","me",**LOW)])
shot("IMG_7368",16.55,2.70,kf=[(0,.45,.40,1.1)],text=[say(0,2.7,"maybe I'm getting a hint of tomato","me",y=1505)])
shot("IMG_7368",19.25,2.65,name="nut",kf=[(0,.45,.36,1.3)],text=[say(0,2.65,"with a hint of nutmeg","me",y=1565)])
shot("IMG_7368",22.9,1.75,name="label2",kf=[(0,.45,.385,1.45),(1.75,.45,.41,1.6,"lin")],text=[say(0.0,1.75,"tomato... nutmeg","me",y=1565)])
shot("IMG_7368",25.0,.85,name="laugh",gain=0.8,kf=[(0,.45,.42,1.05)])
shot("IMG_7368",27.15,1.90,name="actually",gain=0.7,kf=[(0,.5,.5,1)],text=[say(0,1.9,"it's actually apple cinnamon","her",**LOW)])
shot("IMG_7368",29.05,1.35,name="knew",kf=[(0,.3,.22,1.2)],text=[say(.35,1.35,"I knew that","me",**LOW)])
# 10. pizza --------------------------------------------------------------------------
shot("IMG_7383",1.70,1.60,name="pizza",**X,kf=[(0,.28,.5,1.0)],text=[say(0,1.6,"so we're at Pizza Please","her",**CY)])
shot("IMG_7383",4.80,1.70,**X,kf=[(0,.74,.55,1.12)],text=[say(0,1.7,"what he's having is very good","her",**CY,fade=0)])
shot("IMG_7383",6.50,1.20,gain=.8,**X,kf=[(0,.70,.5,1.0)],text=[say(0,1.25,"tell them what it's named","her",**CY)])
shot("IMG_7383",8.15,.98,name="deli",**X,kf=[(0,.75,.42,1.6)],text=[say(0,1.15,"delicioso","me",**CY)])
shot("IMG_7383",9.13,1.32,name="name",**X,kf=[(0,.70,.5,1.0)],text=[say(0,1.32,"no, the name","her",**CY)])
shot("IMG_7383",12.3,1.85,**X,kf=[(0,.75,.5,1.0)],text=[say(0,1.85,"this is the pork shoulder","me",**CY)])
shot("IMG_7383",20.2,1.97,name="pep",**X,kf=[(0,.70,.5,1.0)],text=[say(0,1.97,"you know, a pizza classic. pepperoni","me",**CY)])
shot("IMG_7383",26.9,3.55,name="cannot",gain=0.75,**X,kf=[(0,.22,.5,1.0),(2.5,.22,.4,1.0),(3.0,.22,.4,1.3)],text=[say(0,2.6,"I cannot go out and get","her",**CY),say(2.6,3.55,"pepperoni pizza","her",**CY)])
# 11. goodbye ------------------------------------------------------------------------
shot("P7382.jpg",None,B*2,photo=1,con=.4,name="end0",kf=[(0,.5,.42,1.1),(B*2,.5,.42,1.16,"lin")])
shot("IMG_7383",45.8,B*2,name="end1",**X,kf=[(0,.2,.5,1.0)])
shot("P7359.jpg",None,B*2,photo=1,con=.4,kf=[(0,.5,.5,1.05)])
shot("IMG_7362",18.0,B*2,name="lol",**X,kf=[(0,.72,.5,1.0)])
shot("Pselfie.jpg",None,B*6,photo=1,con=.4,name="last",**X,kf=[(0,.67,.5,1.0),(B*6,.67,.5,1.05,"lin")],fadeout=.8,text=[note(.4,B*6,"not waiting another 5 years",y=1540,size=92,fade=.3)])
t=0; T={}
for s in S:
    s["t0"]=t; t+=s["dur"]
    if "name" in s: T[s["name"]]=s
TOTAL=t
# music cues: (cue, start, end, offset into cue, gain, fade-out)
q=lambda n:T[n]["t0"]
CUES=[("walk",q("sniff"),q("label"),0,.8,.03),
 ("main",q("title"),q("higuys"),0,1.15,.03),
 ("main",q("drink"),q("one"),B*16,.85,.03),
 ("main",q("owala"),q("lid3"),B*32,.85,.03),
 ("walk",q("turn"),q("label2"),0,.85,.03),
 ("main",q("pizza"),q("deli"),B*16,.8,.03),("main",q("name")+1.1,q("cannot"),B*24,.8,.03),
 ("warm",q("end0"),TOTAL,0,1.15,1.6)]
