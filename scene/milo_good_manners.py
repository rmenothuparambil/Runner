import bpy, math, os, random, wave, struct
from mathutils import Vector
random.seed(44)
OUT=os.path.abspath("output"); os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.eevee.taa_render_samples=8
scene.render.resolution_x=960; scene.render.resolution_y=540; scene.render.resolution_percentage=100
scene.render.fps=12; scene.frame_start=1; scene.frame_end=2160
scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=False
scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def material(name,c,rough=.7,metal=0,emission=None):
 m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
 if emission:
  p.inputs['Emission Color'].default_value=(*emission,1); p.inputs['Emission Strength'].default_value=1.5
 return m
green=material('Velvet grass',(0.10,.34,.13)); darkgreen=material('Forest green',(.025,.16,.075))
leaf=material('Bright leaves',(.18,.48,.12)); bark=material('Warm tree bark',(.25,.105,.045))
gold=material('Golden sunshine',(.98,.62,.12)); sky=material('Sky blue',(.20,.53,.78))
water=material('Pond turquoise',(.015,.35,.48),.18,.12)
brown=material('Milo warm chestnut fur',(.40,.16,.065)); cream=material('Milo face and tummy',(.92,.69,.43))
pink=material('Milo ears',(.88,.35,.32)); black=material('Glossy eyes',(.012,.016,.018),.12)
white=material('Eye glints',(1,.98,.86),.2); red=material('Berry red',(.82,.055,.07),.3)
teal=material('Turtle shell',(.08,.38,.29)); turtleSkin=material('Turtle mint skin',(.32,.68,.42))
rabbitFur=material('Rabbit ivory fur',(.94,.88,.75)); flowerMats=[material('Petal coral',(.98,.22,.28)),material('Petal yellow',(1,.72,.08)),material('Petal lavender',(.62,.35,.9))]
def assign(o,m): o.data.materials.append(m); return o
def uv(name,loc,scale,ma,seg=16,rings=12):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.shade_smooth(); return assign(o,ma)
def cyl(name,loc,r,depth,ma,verts=12):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc); o=bpy.context.object; o.name=name; return assign(o,ma)
def cone(name,loc,r1,r2,depth,ma,verts=12):
 bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r1,radius2=r2,depth=depth,location=loc); o=bpy.context.object; o.name=name; return assign(o,ma)
def curve(name,pts,bevel,ma):
 cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=bevel; cu.bevel_resolution=3
 sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
 for p,co in zip(sp.bezier_points,pts): p.co=co; p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
 ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob); assign(ob,ma); return ob
# bright garden clearing
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.18)); assign(bpy.context.object,green)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,4,-.12)); pond=bpy.context.object; pond.scale=(8,2.2,1); assign(pond,water)
# distant hills
for i in range(12):
 x=-13+i*2.4
 uv('Soft distant hill',(x,8,1.1+random.random()),(3.2,1.0,2.0),darkgreen,12,8)
# forest trees around clearing
for i in range(34):
 x=random.uniform(-13,13); y=random.choice([random.uniform(3,9),random.uniform(-8,-5)])
 h=random.uniform(3.5,6)
 cyl('Tree trunk',(x,y,h/2-.1),.22,h,bark,10)
 for j in range(3):
  uv('Lush canopy',(x+random.uniform(-.5,.5),y,h*.65+j*.5),(random.uniform(1.0,1.6),.9,1.15),random.choice([darkgreen,leaf,green]),14,10)
# little flowers around path
for i in range(90):
 x=random.uniform(-10,10); y=random.uniform(-4,3)
 if -1<y<1: continue
 cyl('Flower stem',(x,y,.13),.018,.28,darkgreen,6)
 for k in range(5):
  a=k*math.tau/5
  uv('Flower petal',(x+math.cos(a)*.11,y+math.sin(a)*.11,.31),(.09,.07,.055),random.choice(flowerMats),10,8)
 uv('Flower heart',(x,y,.34),(.055,.055,.04),gold,10,8)
# make monkey Milo at origin
parts=[]
def part(o): parts.append(o); return o
body=part(uv('Milo body',(0,0,1.05),(.58,.42,.72),brown,24,16))
tummy=part(uv('Milo tummy',(0,-.365,1.0),(.37,.09,.48),cream))
head=part(uv('Milo head',(0,-.05,2.0),(.66,.52,.62),brown,24,16))
muzzle=part(uv('Milo muzzle',(0,-.51,1.82),(.39,.16,.27),cream))
for x in [-.48,.48]:
 part(uv('Round monkey ear',(x,-.06,2.12),(.22,.16,.25),brown))
 part(uv('Pink ear',(x,-.205,2.12),(.12,.045,.15),pink))
for x in [-.25,.25]:
 part(uv('Milo eye white',(x,-.515,2.15),(.13,.055,.16),white))
 part(uv('Milo pupil',(x,-.565,2.15),(.065,.035,.09),black))
 part(uv('Eye sparkle',(x-.02,-.598,2.20),(.025,.018,.03),white,10,8))
part(uv('Little nose',(0,-.675,1.88),(.07,.035,.05),brown))
# smile
part(curve('Milo happy smile',[(-.14,-.66,1.75),(0,-.69,1.70),(.14,-.66,1.75)],.018,black))
arms=[]
for x in [-.62,.62]:
 arm=part(uv('Milo arm',(x,-.02,1.28),(.17,.19,.48),brown)); arms.append(arm)
 part(uv('Milo hand',(x*1.12,-.08,.93),(.17,.16,.16),cream))
for x in [-.32,.32]:
 part(uv('Milo leg',(x,.05,.48),(.20,.24,.38),brown))
 part(uv('Milo foot',(x,-.13,.22),(.25,.30,.14),cream))
tail=part(curve('Milo long curly tail',[(0,.34,.75),(.55,.62,.72),(.9,.8,1.0),(1.05,.78,1.35)],.075,brown))
# friendly turtle and rabbit, placed on right and left
turtle=uv('Toby turtle body',(2.1,.1,.55),(.55,.42,.30),turtleSkin)
shell=uv('Toby patterned shell',(2.1,.12,.78),(.58,.47,.34),teal)
turtlehead=uv('Toby turtle head',(2.1,-.42,.68),(.30,.27,.27),turtleSkin)
for x in [1.82,2.38]:
 uv('Turtle foot',(x,.25,.28),(.18,.22,.18),turtleSkin)
 uv('Turtle eye',(x if x==2.1 else 2.1+(x-2.1)*.35,-.65,.77),(.045,.035,.055),black,10,8)
rabbit=uv('Luna rabbit body',(-2.1,.05,.65),(.42,.34,.50),rabbitFur)
rhead=uv('Luna rabbit head',(-2.1,-.18,1.25),(.42,.36,.40),rabbitFur)
for x in [-2.3,-1.9]:
 ear=uv('Long rabbit ear',(x,-.18,1.72),(.13,.12,.43),rabbitFur); ear.rotation_euler[1]=-.18 if x<-2.1 else .18
 uv('Rabbit eye',(x+.12,-.50,1.30),(.045,.035,.06),black,10,8)
uv('Rabbit nose',(-2.1,-.53,1.18),(.07,.04,.05),pink,10,8)
# berry basket
basket=cyl('Basket',(3.6,-.1,.28),.42,.42,bark,16)
for i in range(9):
 a=i*math.tau/9
 uv('Shiny red berries',(3.6+math.cos(a)*.23,-.1+math.sin(a)*.23,.55),(.13,.13,.12),red,12,8)
# lights and world
world=bpy.data.worlds.new('Sunny storybook sky'); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.32,.48,1); world.node_tree.nodes['Background'].inputs[1].default_value=.65
bpy.ops.object.light_add(type='SUN',location=(-5,-6,9)); sun=bpy.context.object; sun.data.energy=2.1; sun.rotation_euler=(math.radians(25),math.radians(-28),math.radians(-25))
bpy.ops.object.light_add(type='AREA',location=(0,-5,7)); key=bpy.context.object; key.data.energy=850; key.data.shape='DISK'; key.data.size=8; key.rotation_euler=(math.radians(25),0,0)
# camera and six story beats
bpy.ops.object.camera_add(location=(5,-10,4.6)); cam=bpy.context.object; scene.camera=cam; cam.data.lens=42
def aim(target): cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
def camera_key(frame,loc,target):
 cam.location=loc; aim(target); cam.keyframe_insert(data_path='location',frame=frame); cam.keyframe_insert(data_path='rotation_euler',frame=frame)
shots=[
 (1,(5,-10,4.5),(0,0,1.1)),(360,(3,-9,3.7),(0,-.1,1.2)),
 (361,(1,-8,3.4),(0,0,1.35)),(720,(-1,-7,3.2),(0,0,1.35)),
 (721,(-4,-8,3.5),(-1.2,0,1.2)),(1080,(-2,-7,3.1),(-.4,0,1.25)),
 (1081,(4,-9,3.7),(1.3,0,1.15)),(1440,(2,-7,3.1),(1.2,0,1.2)),
 (1441,(-1,-9,3.6),(0,0,1.25)),(1800,(0,-7,3.0),(0,0,1.35)),
 (1801,(0,-10,4.2),(0,0,1.1)),(2160,(0,-8,3.5),(0,0,1.2))]
for f,l,t in shots: camera_key(f,l,t)
for fc in cam.animation_data.action.fcurves:
 for kp in fc.keyframe_points: kp.interpolation='BEZIER'
# Milo bounces and waves; companions gently bob
for f,z in [(1,1.05),(90,1.16),(180,1.05),(270,1.13),(360,1.05),(720,1.05),(1080,1.05),(1440,1.05),(1800,1.05),(2160,1.05)]:
 body.location.z=z; body.keyframe_insert(data_path='location',frame=f)
 head.location.z=2+(z-1.05)*.8; head.keyframe_insert(data_path='location',frame=f)
for f,ang in [(1,0),(60,-.8),(120,.15),(180,-.8),(240,0),(360,0),(720,0),(1080,0),(1440,0),(1800,0),(2160,0)]:
 arms[1].rotation_euler[1]=ang; arms[1].keyframe_insert(data_path='rotation_euler',frame=f)
for obj in [turtle,shell,turtlehead,rabbit,rhead]:
 for f,z in [(1,obj.location.z),(180,obj.location.z+.06),(360,obj.location.z),(720,obj.location.z),(1080,obj.location.z),(1440,obj.location.z),(1800,obj.location.z),(2160,obj.location.z)]:
  obj.location.z=z; obj.keyframe_insert(data_path='location',frame=f)
# small glowing fireflies in background
glow=material('Firefly glow',(1,.8,.25),.25,emission=(1,.55,.12))
for i in range(22):
 x=random.uniform(-5,5); y=random.uniform(1,4); z=random.uniform(1,3.4)
 uv('Tiny glowing firefly',(x,y,z),(.035,.035,.035),glow,8,6)
# branded discreet watermark
font=bpy.data.curves.new('NyraPi signature','FONT'); font.body='NyraPi'; font.size=.22
mark=bpy.data.objects.new('NyraPi signature',font); bpy.context.collection.objects.link(mark); assign(mark,material('Warm white signature',(1,.94,.8)))
mark.parent=cam; mark.location=(1.55,-.95,-4.0)
scene.render.filepath=os.path.join(OUT,'frame_')
scene.frame_set(1)
bpy.ops.render.render(animation=True)
# create original instrumental garden ambience, stereo, exactly 180 sec
sr=22050; nframes=sr*180
with wave.open(os.path.join(OUT,'garden_music.wav'),'wb') as wf:
 wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
 block=[]
 for n in range(nframes):
  t=n/sr
  # gentle original arpeggio and warm airy bed; no sampled/copyright music
  fade=min(1,t/2,(180-t)/3)
  notes=[261.63,329.63,392.0,523.25]
  chord=0
  for k,freq in enumerate(notes):
   chord+=.018*math.sin(2*math.pi*freq*t + .08*math.sin(2*math.pi*.12*t)+k*.7)
  pad=.018*math.sin(2*math.pi*110*t)+.012*math.sin(2*math.pi*164.81*t)
  birds=0
  for start in [7,18,31,46,62,78,94,111,128,146,164,174]:
   dt=t-start
   if 0<dt<.35: birds+=.025*math.sin(2*math.pi*(1600+600*dt)*dt)*math.sin(math.pi*dt/.35)
  v=(chord+pad+birds)*fade
  block.append(struct.pack('<hh',int(max(-.8,min(.8,v))*32767),int(max(-.8,min(.8,v*.97))*32767)))
  if len(block)>=4096: wf.writeframes(b''.join(block)); block=[]
 if block: wf.writeframes(b''.join(block))
print('MILO_3MIN_RENDER_COMPLETE')
