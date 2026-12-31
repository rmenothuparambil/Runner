import bpy, math, os, random
# Explicitly trigger the silent otter style render workflow.
# Bloodshot variant run trigger.
from mathutils import Vector
random.seed(27)
STYLE=os.environ.get("OTTER_STYLE","zach").lower()
OUT=os.path.abspath("output"); os.makedirs(OUT,exist_ok=True)
# Original character: PIP the river otter. Reusable proportions and palette.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for d in list(bpy.data.materials): bpy.data.materials.remove(d)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.eevee.taa_render_samples=12
scene.render.resolution_x=720; scene.render.resolution_y=405; scene.render.resolution_percentage=100
scene.render.fps=6; scene.frame_start=1; scene.frame_end=15
scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=False
scene.view_settings.view_transform='Standard' if STYLE in ('papercut','cel') else 'AgX'
def material(name,color,rough=.7,metal=0, emission=None, bump=False):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 n=m.node_tree.nodes; p=n.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
 if emission:
  p.inputs['Emission Color'].default_value=(*emission,1); p.inputs['Emission Strength'].default_value=1.4
 if bump:
  tex=n.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=34; tex.inputs['Detail'].default_value=3
  b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.16; b.inputs['Distance'].default_value=.035
  m.node_tree.links.new(tex.outputs['Fac'],b.inputs['Height']); m.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
def uv(name,loc,scale,ma,seg=32,rings=20):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc)
 o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.shade_smooth()
 if ma:o.data.materials.append(ma)
 return o
def cube(name,loc,scale,ma,bevel=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if ma:o.data.materials.append(ma)
 if bevel:
  mod=o.modifiers.new('soft crafted edges','BEVEL'); mod.width=bevel; mod.segments=3
  o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
 return o
def rod(name,a,b,r,ma):
 d=Vector(b)-Vector(a); mid=(Vector(a)+Vector(b))/2
 bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=d.length,location=mid)
 o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
 o.data.materials.append(ma); bpy.ops.object.shade_smooth(); return o
def line(name,pts,ma,thick=.012):
 c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=thick; c.bevel_resolution=3
 s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
 for p,co in zip(s.bezier_points,pts): p.co=co; p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.data.materials.append(ma); return o
# palette deliberately consistent in every branch
fur=material('Pip chestnut fur',(.25,.105,.052),.82,bump=True)
fur_light=material('warm fur highlights',(.42,.205,.105),.8,bump=True)
cream=material('warm cream muzzle and bib',(.88,.72,.49),.88)
inner=material('ear inner rose brown',(.48,.22,.16),.85)
nosemat=material('soft dark nose',(.045,.025,.025),.28)
eye_white=material('eye glints',(.98,.91,.73),.18)
iris=material('deep glossy eyes',(.012,.008,.006),.12)
scarf=material('Pips signature coral scarf',(.82,.16,.105),.68)
scarf_light=material('scarf stitch',(.98,.58,.28),.7)
water=material('blue river',(.035,.28,.39),.25,.12)
sand=material('riverbank',(.36,.25,.14),.95)
leaf=material('riverbank reeds',(.12,.30,.16),.85)
pebble=material('glowing lucky river pebble',(.24,.8,.88),.25,.15,(.08,.5,.7))
star=material('firefly glow',(1,.7,.22),.2,0,(1,.5,.12))
# background and ground
world=bpy.data.worlds.new('storybook twilight'); scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.025,.055,.105,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.45
cube('riverbank ground',(0,1,-.34),(15,10,.45),sand,.16)
cube('quiet river ribbon',(0,2,-.12),(15,2.1,.12),water,.05)
# layered stones and reeds, arranged as an intentional frame
for i in range(14):
 x=-6.2+i*.95; y=random.choice([-.55,2.8])+random.uniform(-.25,.25)
 uv('smooth river pebble',(x,y,-.04),(random.uniform(.16,.38),random.uniform(.12,.25),random.uniform(.08,.15)),cream if i%3==0 else sand,20,12)
for i in range(16):
 x=-6.7+i*.88; y=random.choice([-.1,2.6])
 for j in range(2):
  h=random.uniform(.45,1.05)
  reed=uv('curved river reed',(x+random.uniform(-.12,.12),y,.18+h/2),(.045,.055,h/2),leaf,16,10)
  reed.rotation_euler[1]=random.uniform(-.28,.28)
# Character body and belly
body=uv('PIP body',(0,0,1.03),(.72,.55,.82),fur,40,28)
belly=uv('cream chest bib',(0,-.49,1.02),(.47,.11,.62),cream,32,20)
# legs and little paws
legs=[]
for x in [-.39,.39]:
 leg=uv('short otter leg',(x,-.03,.48),(.23,.26,.43),fur)
 paw=uv('rounded paw',(x,-.18,.20),(.28,.31,.17),fur_light)
 for t in [-.12,0,.12]:
  uv('tiny toe',(x+t,-.43,.19),(.055,.065,.065),cream,16,10)
# Head with otter-like silhouette
head=uv('PIP head',(0,-.20,2.12),(.69,.56,.68),fur,48,32)
# forehead and cheeks have layered fur tufts
for side in [-1,1]:
 ear=uv('small rounded ear',(side*.53,-.19,2.58),(.19,.14,.20),fur_light,24,16)
 uv('ear inset',(side*.54,-.315,2.58),(.105,.035,.115),inner,20,12)
 # cheek puffs
 uv('soft cheek',(side*.34,-.625,1.98),(.26,.13,.22),fur_light,28,16)
 # eye sockets, large warm eyes with layered glints
 uv('eye cream rim',(side*.245,-.681,2.27),(.145,.065,.17),cream,28,18)
 uv('large dark eye',(side*.245,-.735,2.27),(.105,.052,.132),iris,28,18)
 uv('eye catchlight',(side*.275,-.779,2.32),(.035,.018,.042),eye_white,16,10)
 uv('small lower eye glint',(side*.205,-.779,2.23),(.015,.012,.018),eye_white,12,8)
# broad otter muzzle: two soft cream lobes, heart-ish nose, smile
uv('left cream muzzle',( -.12,-.72,1.91),(.23,.17,.16),cream,32,20)
uv('right cream muzzle',(.12,-.72,1.91),(.23,.17,.16),cream,32,20)
uv('small rounded nose',(0,-.887,1.98),(.105,.065,.075),nosemat,24,16)
line('tiny otter smile',[(0,-.884,1.93),(0,-.89,1.87),(-.105,-.86,1.84)],nosemat,.012)
line('smile other side',[(0,-.89,1.87),(.105,-.86,1.84)],nosemat,.012)
# whisker freckles and fine whiskers
for side in [-1,1]:
 for i in range(3):
  uv('whisker pore',(side*(.18+i*.055),-.858,1.91-i*.045),(.018,.012,.018),nosemat,12,8)
 line('fine whiskers',[(side*.24,-.82,1.92),(side*.48,-.83,1.99),(side*.62,-.79,2.02)],cream,.009)
 line('fine whiskers lower',[(side*.24,-.82,1.89),(side*.48,-.83,1.84),(side*.61,-.79,1.82)],cream,.008)
# signature scarf: neck wrap, front knot and short fluttering end
uv('coral scarf wrap',(0,-.12,1.55),(.56,.39,.16),scarf,32,20)
uv('scarf knot',(0,-.50,1.53),(.16,.12,.15),scarf_light,24,16)
scarf_tail=uv('scarf flutter',( .30,-.47,1.47),(.34,.075,.11),scarf,24,12); scarf_tail.rotation_euler[1]=-.3
# arms and a wave, right arm animated; paw pads and fingers
arm=rod('left little arm',(-.50,-.03,1.38),(-.67,-.26,1.05),.16,fur)
wavearm=uv('right raised arm',(.53,-.02,1.39),(.18,.19,.42),fur)
wavearm.rotation_euler[1]=-.55
hand=uv('right waving paw',(.70,-.18,1.68),(.19,.16,.18),fur_light)
for i in [-1,0,1]:
 uv('waving paw toe',(.70+i*.085,-.32,1.79),(.045,.05,.07),cream,14,8)
# tail curved behind and curling around on right
tail=line('Pips long tapering otter tail',[(.40,.22,.65),(.80,.40,.48),(1.12,.28,.42),(1.30,-.02,.58)],fur,.13)
tail.data.bevel_resolution=5
# lucky pebble held by the paw
stone=uv('glowing pebble',( .92,-.42,1.17),(.16,.12,.17),pebble,24,16)
# micro-fur details: fine sculpted tufts along crown, temples and shoulders
for i in range(44):
 side=-1 if i%2 else 1
 x=side*random.uniform(.18,.60); z=random.uniform(1.95,2.66)
 y=-.20-random.uniform(.30,.48)
 tuft=uv('individual fur tuft',(x,y,z),(.035,.025,.075),fur_light if i%4==0 else fur,12,8)
 tuft.rotation_euler[1]=side*random.uniform(-.25,.25)
# set design-specific rendering language
if STYLE=='papercut':
 scene.render.resolution_x=720; scene.render.resolution_y=405
 scene.view_settings.view_transform='Standard'
 # graphic layered paper look: orthographic, matte materials, distinct edge layers
 for m in [fur,fur_light,cream,inner,scarf,scarf_light]:
  p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Roughness'].default_value=1
 bpy.ops.object.camera_add(location=(0,-10,3.0)); cam=bpy.context.object; cam.data.type='ORTHO'; cam.data.ortho_scale=7.9
 # paper disc backplates as layered cutout shapes
 for i in range(5):
  uv('layered paper halo',(0,1.4+i*.035,2.0), (2.15-i*.12,.035,2.15-i*.12), [scarf_light,cream,leaf,water,sand][i],48,24)
elif STYLE=='cel':
 scene.render.resolution_x=720; scene.render.resolution_y=405
 scene.view_settings.view_transform='Standard'
 # graphic saturated palette and firm shadow bands
 for m in [fur,fur_light,cream,inner,scarf]:
  p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Roughness'].default_value=1
 bpy.ops.object.camera_add(location=(0,-9,3.0)); cam=bpy.context.object; cam.data.lens=48
elif STYLE=='bloodshot':
 scene.render.resolution_x=720; scene.render.resolution_y=405
 # dramatic nocturnal color contrast, rich rim light and cinematic shadows
 world.node_tree.nodes['Background'].inputs[0].default_value=(.012,.008,.035,1)
 bpy.ops.object.camera_add(location=(0,-8.5,2.9)); cam=bpy.context.object; cam.data.lens=52
elif STYLE=='zach':
 scene.render.resolution_x=720; scene.render.resolution_y=405
 # warm cinematic lighting, tactile materials and close lens depth
 bpy.ops.object.camera_add(location=(0,-8.2,2.85)); cam=bpy.context.object; cam.data.lens=55
cam.rotation_euler=(Vector((0,.15,1.55))-cam.location).to_track_quat('-Z','Y').to_euler()
scene.camera=cam
# Lighting
def area(name,loc,power,size,color):
 d=bpy.data.lights.new(name,'AREA'); o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc; d.energy=power; d.shape='DISK'; d.size=size; d.color=color
 o.rotation_euler=(Vector((0,0,1.5))-o.location).to_track_quat('-Z','Y').to_euler()
area('soft warm key',(-3,-4,6),750,4,(1,.72,.48))
area('cool river fill',(4,1,5),950,3,(.35,.62,1))
area('gentle front bounce',(0,-5,3),280,3,(1,.86,.68))
if STYLE=='bloodshot':
 area('dramatic coral rim',(-3,2,4),1200,2,(1,.08,.16))
 area('blue edge',(3,2,4),1400,2,(.08,.22,1))
elif STYLE=='papercut':
 area('soft paperbox',(-2,-4,5),500,5,(1,.9,.7))
elif STYLE=='zach':
 area('warm cinematic rim',(2,2,4),1000,2,(1,.48,.22))
# Background moon and fireflies
moon=uv('soft storybook moon',(3.8,3.1,4.4),(.46,.46,.08),cream,32,20)
for i in range(9):
 x=random.uniform(-3.2,3.2); z=random.uniform(2.9,4.6)
 uv('tiny firefly',(x,2.3,z),(.035,.035,.035),star,12,8)
# camera focus
if STYLE=='zach':
 cam.data.dof.use_dof=True; cam.data.dof.focus_object=head; cam.data.dof.aperture_fstop=5.6
# subtle animated acting: wave, blink, breathing and pebble shimmer
for f in range(1,16):
 scene.frame_set(f)
 t=(f-1)/14
 body.location.z=1.03+.035*math.sin(t*math.pi*2)
 head.rotation_euler[1]=.035*math.sin(t*math.pi*2)
 wavearm.rotation_euler[1]=-.55+.22*math.sin(t*math.pi*2)
 hand.location.z=1.68+.08*math.sin(t*math.pi*2)
 stone.scale=(.16*(1+.06*math.sin(t*math.pi*4)),.12,.17*(1+.06*math.sin(t*math.pi*4)))
 cam.location.x=.06*math.sin(t*math.pi)
 scene.render.filepath=os.path.join(OUT,'frame_')
 scene.render.image_settings.file_format='PNG'
 scene.render.image_settings.color_mode='RGBA'
 # render each frame to fixed four-digit filenames
 scene.render.filepath=os.path.join(OUT,'frame_%04d.png'%f)
 bpy.ops.render.render(write_still=True)
scene.frame_set(1)
print('PIP_OTTER_RENDER_COMPLETE',STYLE,15)
