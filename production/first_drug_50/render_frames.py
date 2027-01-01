from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
import math, random, json
W,H=1920,1080
OUT=Path("outputs/first-drug-50"); OUT.mkdir(parents=True,exist_ok=True)
SCENES=[
("Quiet bedroom at night; protagonist sits alone.","Imagine this."),
("Wide dim room, protagonist on bed, looking down.","You are alone in a dark room."),
("Three friends gather in a warm living room with protagonist.","You are sitting with friends."),
("Friends chat in a loose circle; protagonist listens.","Friends talk together."),
("Friend gestures toward an indistinct object on table; no identifiable substance.","Someone introduces an unfamiliar choice."),
("One friend turns toward protagonist, waiting.","A friend looks toward you."),
("Friend gives a reassuring shrug; protagonist remains unsure.","They say it is no big deal."),
("Close view of protagonist's hesitant posture.","You hesitate."),
("Protagonist glances around the room.","You look around."),
("Close-up of expressive eyes with reflected light.","Uncertainty shows in your eyes."),
("Clasped hands in foreground, friends blurred behind.","Your hands tense up."),
("Friends laugh in background; protagonist quiet in foreground.","Everyone else seems relaxed."),
("Protagonist pauses in profile by a window.","You start thinking."),
("Overhead view of room and small group around table.","You take in the whole room."),
("Protagonist looks toward table from a distance; object abstract.","Your attention returns to the choice."),
("Long shadows stretch across table.","The moment feels bigger."),
("Close-up of furrowed brow and thoughtful expression.","Part of you is unsure."),
("Friend waits without pressure while protagonist thinks.","No one can make the decision for you."),
("Protagonist looks toward doorway and night outside.","You consider walking away."),
("Extreme close-up of protagonist's thoughtful expression.","This is a turning point."),
("Warm room lights fall away into cool darkness.","Now the story moves inside your brain."),
("Protagonist silhouette with faint neural light behind.","A decision can begin a chain of events."),
("Room dissolves into floating abstract particles.","To understand why, look at the brain."),
("Glowing anatomical brain silhouette emerges in darkness.","Your brain is not one simple switch."),
("Brain floats in deep navy space, softly illuminated.","It is a network of connected systems."),
("Neural pathways illuminate across brain surface.","Billions of cells communicate."),
("Camera-like close view moves toward glowing brain region.","Some circuits help you learn what matters."),
("Branching neurons appear like a living forest.","Those circuits are always adapting."),
("Single neuron in scientific illustration.","A neuron receives and sends signals."),
("Several neurons connect through fine branches.","Connections strengthen with experience."),
("Electrical pulses travel along a neuron.","Signals move through these pathways."),
("Close-up of synapse gap between two neurons.","Communication happens across tiny gaps."),
("Glowing neurotransmitter particles cross synapse.","Chemical messengers help pass the signal."),
("Large neural network lights up in a repeating pattern.","The brain notices patterns that may matter."),
("Brain silhouette linked to walking human figure.","Your brain helps guide action."),
("Brain with gentle pulse at its centre.","It also shapes emotion and motivation."),
("Sound waves travel toward a head silhouette.","It connects sounds with meaning."),
("Light and shapes flow toward a head silhouette.","It connects sights with memory."),
("A room appears as faint overlapping memory frames.","Context can become part of a memory."),
("Protagonist remembers the earlier room as a reflection.","The first experience can leave a trace."),
("Brain network highlights one pathway among many.","The brain learns from what happens next."),
("Repeated pulses move along the same neural route.","Repetition can make a pathway easier to activate."),
("Balanced scientific illustration of reward circuitry.","Reward learning helps repeat useful behaviours."),
("Person silhouette and brain connected by lines of light.","But drugs can disrupt this learning system."),
("Chemical signal pattern becomes unusually bright, then settles.","Different substances affect the brain differently."),
("Brain network with several pathways highlighted.","Dopamine is not simply a pleasure chemical."),
("Protagonist stands before a complex web of connections.","It helps the brain learn what to pursue."),
("Neural pathway beside a sequence of changing light.","Repeated exposure can change how the brain responds."),
("Protagonist walks toward sunrise with supportive friend.","Change and recovery are possible."),
("Wide final image of balanced, connected brain network.","Your brain is always learning.")
]
P={"navy":(9,15,29),"cream":(242,235,219),"red":(155,65,68),"gold":(226,174,94),"cyan":(92,185,204)}
def bg(seed):
 r=random.Random(seed); im=Image.new("RGB",(W,H)); pix=im.load()
 a=P["navy"]; b=(27+seed%12,38+seed%17,58+seed%21)
 for y in range(H):
  t=y/(H-1); c=tuple(int(a[k]*(1-t)+b[k]*t) for k in range(3))
  for x in range(W): pix[x,y]=c
 lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
 for _ in range(6):
  x=r.randrange(W); y=r.randrange(H); q=r.randrange(130,350)
  d.ellipse((x-q,y-q,x+q,y+q),fill=(75,130,160,16))
 return Image.alpha_composite(im.convert("RGBA"),lay.filter(ImageFilter.GaussianBlur(80)))
def person(d,x,y,s=1,pose=0,friend=False):
 h=54*s
 d.ellipse((x-h,y-2.2*h,x+h,y),fill=P["cream"],outline=(13,17,24),width=max(3,int(5*s)))
 d.ellipse((x-18*s,y-31*s,x-8*s,y-21*s),fill=(20,23,29)); d.ellipse((x+8*s,y-31*s,x+18*s,y-21*s),fill=(20,23,29))
 d.arc((x-20*s,y-27*s,x+20*s,y-2*s),10,165,fill=(45,45,48),width=max(2,int(3*s)))
 yy=y+24*s
 d.rounded_rectangle((x-55*s,yy,x+55*s,y+185*s),radius=int(22*s),fill=(48,54,65) if friend else (28,34,45),outline=(8,11,18),width=max(3,int(5*s)))
 ends=[(-112,130,110,145),(-125,85,120,110),(-100,160,85,165),(-130,145,125,65)][pose%4]
 for x2,y2 in ((ends[0],ends[1]),(ends[2],ends[3])):
  d.line((x-48*s,yy+18*s,x+x2*s,y+y2*s),fill=(8,11,18),width=max(7,int(13*s)))
  d.ellipse((x+(x2-10)*s,y+(y2-10)*s,x+(x2+10)*s,y+(y2+10)*s),fill=P["cream"])
 hip=y+180*s
 for xa,xb in ((-25,-48),(25,55)):
  d.line((x+xa*s,hip,x+xb*s,y+330*s),fill=(9,12,19),width=max(8,int(17*s)))
  d.line((x+xb*s,y+330*s,x+(xb-40)*s,y+337*s),fill=(7,9,14),width=max(7,int(15*s)))
def room(d,idx):
 d.rectangle((0,700,W,H),fill=(12,17,27,255))
 d.rounded_rectangle((1240,100,1750,565),radius=10,fill=(13,25,43,255),outline=(100,118,140,170),width=8)
 d.line((1495,105,1495,560),fill=(85,100,120,150),width=5); d.line((1245,335,1745,335),fill=(85,100,120,150),width=5)
 d.polygon([(420,480),(510,480),(555,350),(375,350)],fill=(226,174,94,175))
 d.ellipse((250,180,720,650),fill=(226,174,94,13))
 d.rounded_rectangle((760,620,1390,680),radius=10,fill=(72,53,44,255))
 d.rectangle((800,680,840,900),fill=(40,35,34,255)); d.rectangle((1300,680,1340,900),fill=(40,35,34,255))
 d.ellipse((1030,590,1110,620),fill=(145,135,125,130))
 for k in range(25):
  x=(idx*97+k*173)%W; y=(k*71+90)%590
  d.ellipse((x,y,x+3,y+3),fill=(190,200,215,30))
def brain(d,idx):
 rng=random.Random(idx*31); cx,cy=1000,520
 for j in range(5):
  rr=145+j*110
  d.arc((cx-rr,cy-rr*.7,cx+rr,cy+rr*.7),185,535,fill=(75,160,190,55),width=6)
 nodes=[]
 for _ in range(44):
  a=rng.random()*math.tau; rr=rng.randint(100,640); nodes.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr*.55))
 for x,y in nodes:
  near=sorted(nodes,key=lambda p:(p[0]-x)**2+(p[1]-y)**2)[1:4]
  for nx,ny in near: d.line((x,y,nx,ny),fill=(76,160,190,48),width=3)
  d.ellipse((x-8,y-8,x+8,y+8),fill=(100,200,214,160))
 d.ellipse((cx-300,cy-175,cx+15,cy+190),fill=(114,79,91,120),outline=(221,164,143,210),width=8)
 d.ellipse((cx-15,cy-175,cx+300,cy+190),fill=(114,79,91,120),outline=(221,164,143,210),width=8)
 for k in range(10):
  yy=cy-125+k*27
  d.arc((cx-270,yy-35,cx+10,yy+65),190,345,fill=(238,184,155,160),width=5)
  d.arc((cx-5,yy-35,cx+270,yy+65),190,345,fill=(238,184,155,160),width=5)
positions={1:(620,520,.88),2:(620,520,.92),3:(830,450,.78),4:(760,470,.72),5:(670,470,.88),6:(700,470,.88),7:(680,470,.88),8:(900,470,1.05),9:(900,470,.95),10:(950,450,1.55),11:(950,520,1),12:(700,480,1),13:(850,470,1),14:(930,430,.68),15:(700,470,.9),16:(900,460,.95),17:(960,440,1.4),18:(760,470,.95),19:(850,470,.92),20:(960,430,1.65),21:(960,450,1),22:(930,430,1.05),23:(960,420,1.2)}
for i,(visual,caption) in enumerate(SCENES,1):
 im=bg(i); d=ImageDraw.Draw(im,"RGBA")
 if i<=23:
  room(d,i)
  if i in (3,4,6,7,11,12,18):
   person(d,1320,520,.72,i,True); person(d,1540,520,.68,i+1,True); person(d,1690,540,.58,i+2,True)
  x,y,s=positions[i]; person(d,x,y,s,i)
  if i in (21,22,23):
   for k in range(60):
    xx=(k*137+i*53)%W; yy=(k*83+i*29)%H
    d.ellipse((xx,yy,xx+5,yy+5),fill=(92,185,204,120))
 else:
  brain(d,i)
  if i in (39,45,46,48): person(d,350,610,.78,i)
  if i in (41,42,43,44,47):
   for k in range(6): d.arc((120,210+k*90,540,340+k*90),190,350,fill=(226,174,94,130),width=5)
 # subtle vignette
 mask=Image.new("L",(W,H),0); md=ImageDraw.Draw(mask); md.ellipse((-250,-180,W+250,H+300),fill=190); mask=mask.filter(ImageFilter.GaussianBlur(160))
 shade=Image.new("RGBA",(W,H),(0,0,0,80)); shade.putalpha(Image.eval(mask,lambda p:80-p//4)); im=Image.alpha_composite(im,shade)
 im.convert("RGB").save(OUT/f"frame_{i:02d}.png",optimize=True)
 print(f"Rendered {i:02d}/50")
(OUT/"captions.txt").write_text("\n".join(f"{i:02d}. {c}\n    VISUAL: {v}" for i,(v,c) in enumerate(SCENES,1)),encoding="utf-8")
(OUT/"manifest.json").write_text(json.dumps([{"frame":i,"file":f"frame_{i:02d}.png","visual":v,"caption":c,"width":W,"height":H,"aspect_ratio":"16:9"} for i,(v,c) in enumerate(SCENES,1)],indent=2),encoding="utf-8")
print("COMPLETE: 50 original 1920x1080 PNG frames")
