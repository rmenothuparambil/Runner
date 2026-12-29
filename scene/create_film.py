import bpy, math, os, random, wave, struct
from mathutils import Vector
random.seed(19)
OUT=os.path.abspath("output")
os.makedirs(OUT,exist_ok=True)
# Clean scene
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for d in bpy.data.materials: bpy.data.materials.remove(d)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples=16
scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
scene.render.fps=12; scene.frame_start=1; scene.frame_end=96
scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def mat(name,color,rough=0.7,metal=0):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
 return m
earth=mat('Mossy forest floor',(0.075,.17,.085))
bark=mat('Warm bark',(.16,.075,.035))
leaf1=mat('Deep emerald leaves',(.025,.19,.075))
leaf2=mat('Sunlit leaves',(.12,.32,.10))
water=mat('Turquoise river',(.018,.24,.32),.22,.12)
skin=mat('Elephant soft slate grey',(.28,.34,.35),.83)
inner=mat('Ear warm grey',(.42,.28,.25))
ivory=mat('Ivory tusks',(.95,.82,.58),.35)
white=mat('Eye whites',(.92,.88,.74),.35)
black=mat('Pupils',(.012,.018,.014),.15)
flower=mat('Wild flowers',(.95,.55,.12))
def assign(o,m): o.data.materials.append(m); return o
def uv(name,loc,scale,ma,seg=24,rings=16):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.shade_smooth(); return assign(o,ma)
def cone(name,loc,r1,r2,depth,ma,verts=12):
 bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1,radius2=r2,depth=depth,location=loc); o=bpy.context.object; o.name=name; return assign(o,ma)
def cylinder(name,loc,r,depth,ma,verts=12):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc); o=bpy.context.object; o.name=name; return assign(o,ma)
# rolling ground and river
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.22)); assign(bpy.context.object,earth)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-1.9,-.10)); river=bpy.context.object; river.name='A winding ribbon of river'; river.scale=(18,1.35,1); assign(river,water)
# river bank rocks
for i in range(46):
 x=random.uniform(-9,9); y=random.choice([-3.25,-.55])+random.uniform(-.22,.22)
 o=uv('Smooth river stone',(x,y,-.06),(random.uniform(.12,.32),random.uniform(.12,.25),random.uniform(.07,.16)),mat('Stone '+str(i),(.22+random.random()*.12,.25+random.random()*.12,.22)))
# trees in layers
for i in range(44):
 x=random.uniform(-12,12); y=random.choice([random.uniform(3,10),random.uniform(-8,-4)])
 h=random.uniform(3.2,6.5); rad=random.uniform(.16,.3)
 cylinder('Forest tree trunk',(x,y,h/2-.2),rad,h,bark,10)
 for j in range(3):
  z=h*.62+j*.62
  uv('Rounded forest canopy',(x+random.uniform(-.35,.35),y,z),(random.uniform(1.0,1.65),random.uniform(.85,1.35),random.uniform(1.0,1.55)),random.choice([leaf1,leaf1,leaf2]),20,12)
# foreground grass tufts
for i in range(130):
 x=random.uniform(-10,10); y=random.uniform(-5,4)
 if -.55<y<-.1: continue
 for k in range(3):
  o=cone('Grass blade',(x+random.uniform(-.12,.12),y,.16),.055,0,random.uniform(.3,.65),leaf2,5); o.rotation_euler[1]=random.uniform(-.25,.25)
# elephant body and limbs
body=uv('Little elephant body',(0,.35,1.15),(1.0,.67,.82),skin,32,20)
head=uv('Little elephant head',(0,-.28,2.0),(.72,.66,.78),skin,32,20)
for x in [-.72,.72]:
 ear=uv('Big floppy ear',(x,-.25,2.05),(.55,.18,.66),skin,28,18); ear.rotation_euler[1]=(-.25 if x<0 else .25)
 ear2=uv('Ear inner',(x,-.43,2.05),(.38,.045,.48),inner,24,16); ear2.rotation_euler[1]=(-.25 if x<0 else .25)
for x in [-.58,.58]:
 leg=uv('Sturdy little leg',(x,.25,.55),(.25,.28,.58),skin)
 uv('Rounded foot',(x,.08,.20),(.29,.32,.20),skin)
# trunk curved using bevel curve
cu=bpy.data.curves.new('Curving trunk','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.19; cu.bevel_resolution=4
sp=cu.splines.new('BEZIER'); sp.bezier_points.add(3)
pts=[(0,-.75,1.78),(0,-1.02,1.40),(0,-1.12,.95),(0,-.88,.80)]
for p,co in zip(sp.bezier_points,pts): p.co=co; p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
tr=bpy.data.objects.new('Little elephant curved trunk',cu); bpy.context.collection.objects.link(tr); assign(tr,skin)
for x in [-.35,.35]:
 # eyes on front
 uv('Eye surround',(x,-.84,2.23),(.16,.075,.18),white)
 uv('Bright curious pupil',(x,-.91,2.23),(.075,.045,.09),black)
 # tiny highlight
 uv('Eye sparkle',(x-.025,-.95,2.27),(.025,.018,.025),white,12,8)
 # tusks
 tusk=cone('Small ivory tusk',(x,-.85,1.76),.12,.015,.42,ivory,16); tusk.rotation_euler[0]=-.9
# tail
tail=uv('Tiny tail',(0,1.08,1.38),(.10,.32,.10),skin); tail.rotation_euler[0]=-.4
# flowers
for i in range(24):
 x=random.uniform(-7,7); y=random.uniform(-4,3)
 if -.6<y<-.05: continue
 cylinder('Flower stem',(x,y,.22),.018,.42,leaf1,6)
 uv('Golden wildflower',(x,y,.45),(.10,.10,.07),flower,12,8)
# lighting and world
world=bpy.data.worlds.new('Soft blue forest atmosphere'); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.20,.29,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.45
bpy.ops.object.light_add(type='SUN',location=(0,-5,9)); sun=bpy.context.object; sun.data.energy=2.0; sun.rotation_euler=(math.radians(28),math.radians(-22),math.radians(-25))
bpy.ops.object.light_add(type='AREA',location=(-4,-5,7)); key=bpy.context.object; key.data.energy=1000; key.data.shape='DISK'; key.data.size=7; key.rotation_euler=(math.radians(25),0,math.radians(-25))
bpy.ops.object.light_add(type='AREA',location=(5,3,5)); fill=bpy.context.object; fill.data.energy=700; fill.data.size=6; fill.rotation_euler=(math.radians(20),0,math.radians(145))
# camera animated three gentle moves
bpy.ops.object.camera_add(location=(5,-10,4.6)); cam=bpy.context.object; scene.camera=cam; cam.data.lens=42
def aim(obj,target): obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def camkey(frame,loc,target):
 cam.location=loc; aim(cam,target); cam.keyframe_insert(data_path='location',frame=frame); cam.keyframe_insert(data_path='rotation_euler',frame=frame)
camkey(1,(5,-10,4.6),(0,0,1.3))
camkey(32,(3.6,-8,3.8),(0,-.1,1.45))
camkey(33,(2.8,-7,3.3),(0,-.2,1.5))
camkey(64,(-2.5,-6,3.0),(0,-.1,1.55))
camkey(65,(-3.5,-6,3.1),(0,-.1,1.55))
camkey(96,(-1.5,-5.2,2.7),(0,-.2,1.6))
for fc in cam.animation_data.action.fcurves:
 for kp in fc.keyframe_points: kp.interpolation='BEZIER'
# elephant gentle breathing/bobbing
for frame,z in [(1,1.15),(24,1.23),(48,1.15),(72,1.22),(96,1.15)]:
 body.location.z=z; body.keyframe_insert(data_path='location',frame=frame)
 head.location.z=2+(z-1.15)*.65; head.keyframe_insert(data_path='location',frame=frame)
# floating sparkle motes
glow=mat('Firefly glow',(1,.72,.25),.3)
p=glow.node_tree.nodes.get('Principled BSDF'); p.inputs['Emission Color'].default_value=(1,.42,.08,1); p.inputs['Emission Strength'].default_value=2
for i in range(18):
 x=random.uniform(-4,4); y=random.uniform(-3,2); z=random.uniform(.7,3.2)
 uv('Soft golden firefly',(x,y,z),(.035,.035,.035),glow,12,8)
# camera-facing title watermark
txt=bpy.data.curves.new('NyraPi watermark','FONT'); txt.body='NyraPi'; txt.size=.28; txt.extrude=.001
ob=bpy.data.objects.new('NyraPi watermark',txt); bpy.context.collection.objects.link(ob); assign(ob,mat('Watermark ivory',(.98,.92,.74)))
ob.parent=cam; ob.location=(1.45,-.95,-4.0); ob.rotation_euler=(0,0,0)
# subtle depth of field
cam.data.dof.use_dof=True; cam.data.dof.focus_object=head; cam.data.dof.aperture_fstop=5.6
# render
scene.render.filepath=os.path.join(OUT,'frame_')
scene.frame_set(1)
bpy.ops.render.render(animation=True)
# audio: generated soft water/wind ambience and light bird chirps
sr=44100; duration=8; samples=int(sr*duration)
with wave.open(os.path.join(OUT,'ambience.wav'),'wb') as wf:
 wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
 frames=[]
 for n in range(samples):
  t=n/sr
  base=.045*math.sin(2*math.pi*110*t)+.018*math.sin(2*math.pi*174*t)
  noise=(random.random()-.5)*.035
  chirp=0
  for start in [1.2,3.8,6.1,7.1]:
   dt=t-start
   if 0<dt<.22: chirp+=.10*math.sin(2*math.pi*(1800+900*dt)*dt)*math.sin(math.pi*dt/.22)
  v=max(-.8,min(.8,base+noise+chirp))
  frames.append(struct.pack('<hh',int(v*32767),int((v*.96)*32767)))
 wf.writeframes(b''.join(frames))
print('BLENDER_RENDER_COMPLETE')
