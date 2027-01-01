from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
W,H=1920,1080
im=Image.new("RGB",(W,H)); p=im.load()
top=(9,15,29); bottom=(24,34,51)
for y in range(H):
 t=y/(H-1); c=tuple(int(top[i]*(1-t)+bottom[i]*t) for i in range(3))
 for x in range(W): p[x,y]=c
glow=Image.new("RGBA",(W,H),(0,0,0,0)); g=ImageDraw.Draw(glow)
g.ellipse((70,120,760,810),fill=(145,91,48,28))
glow=glow.filter(ImageFilter.GaussianBlur(110)); im=Image.alpha_composite(im.convert("RGBA"),glow)
d=ImageDraw.Draw(im,"RGBA")
# window, table, floor, lamp: compositional cues sampled from our 50-frame reference sequence
d.rounded_rectangle((1230,110,1770,570),radius=12,fill=(10,22,39,255),outline=(91,108,129,190),width=8)
d.line((1500,115,1500,565),fill=(82,99,120,150),width=5); d.line((1235,340,1765,340),fill=(82,99,120,150),width=5)
d.rectangle((0,850,W,H),fill=(10,14,23,255))
d.rounded_rectangle((730,660,1430,720),radius=12,fill=(65,48,42,255))
d.rectangle((790,720,835,950),fill=(39,34,34,255)); d.rectangle((1330,720,1375,950),fill=(39,34,34,255))
d.polygon([(300,480),(470,480),(520,340),(250,340)],fill=(204,157,91,180))
d.rectangle((350,475,425,500),fill=(204,157,91,210))
# subtle grain-like stars
for k in range(90):
 x=(k*197)%W; y=(k*83)%780
 d.ellipse((x,y,x+2,y+2),fill=(190,205,220,40))
Path("outputs/first-drug-charai").mkdir(parents=True,exist_ok=True)
im.convert("RGB").save("outputs/first-drug-charai/background.png")
