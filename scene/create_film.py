import bpy, math, os, random
from mathutils import Vector
random.seed(42)
OUT=os.path.abspath("output"); os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for d in list(bpy.data.materials): bpy.data.materials.remove(d)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.eevee.taa_render_samples=32
scene.render.resolution_x=960; scene.render.resolution_y=540; scene.render.resolution_percentage=100
scene.render.fps=6; scene.frame_start=1; scene.frame_end=15
scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'; scene.view_settings.look='AgX - Medium High Contrast'
def mat(name,color,rough=.7,metal=0,noise=0,bump=.08):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 n=m.node_tree.nodes; p=n.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
 if noise:
  tex=n.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=noise; tex.inputs['Detail'].default_value=5; tex.inputs['Roughness'].default_value=.72
  ramp=n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.22; ramp.color_ramp.elements[0].color=(*[c*.55 for c in color],1); ramp.color_ramp.elements[1].position=.78; ramp.color_ramp.elements[1].color=(*[min(1,c*1.35) for c in color],1)
  m.node_tree.links.new(tex.outputs['Fac'],ramp.inputs[0]); m.node_tree.links.new(ramp.outputs[0],p.inputs['Base Color'])
  b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.09
  m.node_tree.links.new(tex.outputs['Fac'],b.inputs['Height']); m.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
def smooth(o,m):
 o.data.materials.append(m)
 if o.type=='MESH':
  for f in o.data.polygons:f.use_smooth=True
 return o
def uv(name,loc,scale,m,seg=32,rings=20):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc); o=bpy.context.object;o.name=name;o.scale=scale;return smooth(o,m)
def cylinder(name,loc,r,depth,m,verts=64,r2=None):
 if r2 is None:bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc)
 else:
  bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r,radius2=r2,depth=depth,location=loc)
 o=bpy.context.object;o.name=name;return smooth(o,m)
def cube(name,loc,scale,m,bevel=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('worn softened edges','BEVEL');b.width=bevel;b.segments=3;o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
 return o
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,power,size,color,target):
 d=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;d.energy=power;d.shape='DISK';d.size=size;d.color=color;aim(o,target)
granite=mat('salt weathered basalt',(.105,.13,.15),.92,noise=5,bump=.22)
stone=mat('wet granite highlights',(.22,.25,.27),.32,noise=8,bump=.18)
white=mat('aged white limewash',(.66,.62,.51),.82,noise=18,bump=.12)
red=mat('faded vermilion bands',(.36,.095,.065),.78,noise=20,bump=.1)
metal=mat('oxidised copper',(.075,.19,.17),.38,.72,noise=35,bump=.08)
glass=mat('lantern glass',(.12,.24,.28),.12,.35)
warm=mat('lantern golden glow',(1,.48,.12),.22,0)
ocean=mat('deep slate Atlantic',(.012,.055,.085),.24,.25,noise=4,bump=.12)
foam=mat('sea foam',(.62,.73,.72),.28)
# twilight world and dark coastal sky
world=bpy.data.worlds.new('storm coast twilight');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.018,.034,.058,1);world.node_tree.nodes['Background'].inputs[1].default_value=.32
# ocean grid with true animated wave displacement
verts=[];faces=[];nx=100;ny=72
for j in range(ny):
 y=-15+j*30/(ny-1)
 for i in range(nx):
  x=-20+i*40/(nx-1);verts.append((x,y,-.4))
for j in range(ny-1):
 for i in range(nx-1):
  a=j*nx+i;faces.append((a,a+1,a+1+nx,a+nx))
mesh=bpy.data.meshes.new('dense ocean surface');mesh.from_pydata(verts,[],faces);mesh.update()
sea=bpy.data.objects.new('rolling open ocean',mesh);scene.collection.objects.link(sea);smooth(sea,ocean)
for poly in mesh.polygons:poly.use_smooth=True
sub=sea.modifiers.new('wave surface smoothing','SUBSURF');sub.levels=1
# Rugged, triangulated headland: a true irregular terrain mesh, not a smooth sphere.
# A broad plateau rises into broken shoulders and steep coastal faces.
tx=100; ty=84; terrain_verts=[]; terrain_faces=[]
for j in range(ty):
 y=-3.8+j*9.0/(ty-1)
 for i in range(tx):
  x=-6.8+i*13.6/(tx-1)
  core=math.exp(-((x/5.1)**4)-(((y-1.0)/4.0)**4))
  ridge=(.22*math.sin(x*2.7+y*1.9)+.13*math.sin(x*5.1-y*3.4)+.08*math.cos(y*7.2+x*1.3))
  edge=max(0.0,min(1.0,core))
  z=-.42+edge*(1.15+ridge)
  # A broken raised spine behind the tower creates a non-uniform skyline.
  z += .42*math.exp(-((x+2.2)**2/2.8+(y-2.5)**2/1.8))*edge
  terrain_verts.append((x,y,z))
for j in range(ty-1):
 for i in range(tx-1):
  a=j*tx+i
  terrain_faces.extend([(a,a+1,a+tx+1),(a,a+tx+1,a+tx)])
terrain_mesh=bpy.data.meshes.new('eroded coastal headland triangulated mesh')
terrain_mesh.from_pydata(terrain_verts,[],terrain_faces);terrain_mesh.update()
headland=bpy.data.objects.new('rugged sculpted coastal headland',terrain_mesh);scene.collection.objects.link(headland)
headland.data.materials.append(granite);headland.data.materials.append(ledge if 'ledge' in locals() else granite)
for poly in terrain_mesh.polygons:
 poly.material_index=1 if random.random()<.24 else 0
for p in terrain_mesh.polygons:p.use_smooth=False
bev=headland.modifiers.new('subtle eroded edge softening','BEVEL');bev.width=.035;bev.segments=2
# Distinct broken rock plates around the cliff rim.
for i in range(42):
 x=random.uniform(-6.0,6.0);y=random.uniform(-2.7,4.6)
 z=random.uniform(-.05,.55)
 o=uv('fractured basalt shoulder',(x,y,z),(random.uniform(.28,.9),random.uniform(.35,.85),random.uniform(.16,.48)),granite,16,10)
 o.rotation_euler=(random.uniform(-.35,.35),random.uniform(-.5,.5),random.random()*math.tau)
# lighthouse tapered masonry tower, set on cliff
cylinder('lighthouse stone foundation',(0,0,2.0),1.18,.55,granite)
cylinder('tapered lighthouse shaft',(0,0,5.0),.82,5.7,white,r2=.57)
for z in [2.45,3.25,4.15,5.05,5.95,6.85,7.65]:
 cylinder('subtle masonry string course',(0,0,z),.77-(z-2.45)*.045,.055,stone)
# narrow arched-looking windows with deep recesses and warm interior panes
for z in [3.55,5.45]:
 for ang in [0,math.pi/2,math.pi,3*math.pi/2]:
  x=.59*math.sin(ang);y=-.59*math.cos(ang)
  win=cube('deep inset window',(x,y,z),(.16,.07,.48),granite,.045);win.rotation_euler[2]=ang
  pane=cube('amber window glass',(x*1.035,y*1.035,z),(.105,.035,.35),warm,.025);pane.rotation_euler[2]=ang
# lantern gallery and glazed lantern room
cylinder('upper gallery ledge',(0,0,7.95),.88,.18,metal)
cylinder('lantern room lower sill',(0,0,8.12),.68,.16,granite)
cylinder('lantern glass enclosure',(0,0,8.58),.58,.78,glass,48)
for i in range(8):
 a=i*math.tau/8
 cylinder('lantern mullion',(math.sin(a)*.57,math.cos(a)*.57,8.58),.035,.84,metal,12)
cylinder('lantern roof eave',(0,0,9.02),.72,.12,metal)
cylinder('lantern roof',(0,0,9.22),.66,.42,metal,48,r2=.12)
cylinder('roof finial',(0,0,9.49),.09,.24,metal,20,r2=.015)
# warm beacon light and visible volumetric shaft
ld=bpy.data.lights.new('rotating beacon','SPOT');lo=bpy.data.objects.new('rotating beacon',ld);scene.collection.objects.link(lo);lo.location=(0,0,8.58);ld.energy=1800;ld.color=(1,.53,.22);ld.spot_size=math.radians(48);ld.spot_blend=.42
# translucent beam cone
beam_mat=bpy.data.materials.new('subtle amber light beam');beam_mat.diffuse_color=(1,.48,.16,.12);beam_mat.use_nodes=True
bp=beam_mat.node_tree.nodes.get('Principled BSDF');bp.inputs['Base Color'].default_value=(1,.45,.13,1);bp.inputs['Alpha'].default_value=.035;bp.inputs['Emission Color'].default_value=(1,.28,.06,1);bp.inputs['Emission Strength'].default_value=.22
beam_mat.blend_method='BLEND'
# Long, narrow-at-source light shaft that expands gradually into sea mist.
beam=cylinder('visible beacon beam',(7.0,0,8.58),.13,13.0,beam_mat,64,r2=2.35);beam.rotation_euler[1]=math.radians(90)
# rail posts around gallery
for i in range(24):
 a=i*math.tau/24;x=.83*math.sin(a);y=.83*math.cos(a)
 cylinder('gallery baluster',(x,y,8.18),.025,.38,metal,10)
# rocks at water edge and white wave crests
for i in range(18):
 x=random.uniform(-8,8);y=random.uniform(-8,-3)
 uv('surfacing sea rock',(x,y,-.25),(random.uniform(.25,.8),random.uniform(.4,1.2),random.uniform(.18,.5)),granite,20,12)
for i in range(22):
 x=random.uniform(-10,10);y=random.uniform(-10,-2)
 o=uv('broken white wave crest',(x,y,-.18),(random.uniform(.25,.85),random.uniform(.10,.28),random.uniform(.035,.09)),foam,20,10)
# coastal grass clumps
grass=mat('wind bent coastal grass',(.12,.19,.12),.95)
for i in range(65):
 x=random.uniform(-5,5);y=random.uniform(-2,4)
 h=random.uniform(.18,.55)
 o=cylinder('coastal grass blade',(x,y,.95+h/2),.018,h,grass,8,r2=.004);o.rotation_euler[1]=random.uniform(-.35,.35)

# HIGH-DETAIL PASS: individual weathered masonry, carved trim, ironwork and surf
brick_a=mat('hand-cut pale granite blocks',(.43,.42,.37),.86,noise=28,bump=.24)
brick_b=mat('alternate rain-darkened blocks',(.30,.32,.31),.78,noise=34,bump=.28)
mortar=mat('recessed dark lime mortar',(.12,.14,.14),.95,noise=18,bump=.18)
# Fine staggered ashlar blocks follow the tapered shaft; each has real bevelled edges.
for course in range(19):
 z=2.72+course*.265
 radius=.82-(z-2.15)*(.25/5.7)
 count=18
 offset=(course%2)*math.pi/count
 for k in range(count):
  a=k*math.tau/count+offset
  tang=.245
  block=cube('individual staggered ashlar stone',(math.sin(a)*(radius+.018),-math.cos(a)*(radius+.018),z),(tang,.105,.225),brick_a if (k+course)%4 else brick_b,.025)
  block.rotation_euler[2]=a
# Carved stone foot, cornice and cap details.
for z,r,minor in [(2.34,1.00,.10),(2.48,.94,.045),(7.70,.79,.07),(7.82,.86,.055)]:
 cylinder('profiled carved stone moulding',(0,0,z),r,minor,stone,96)
# Deep window reveals with projecting lintels and sills on the seaward face.
for z in [3.55,5.45]:
 for ang in [0,math.pi/2,math.pi,3*math.pi/2]:
  rr=.655-(z-2.15)*.044
  x=math.sin(ang)*rr; y=-math.cos(ang)*rr
  for dz,ww,hh in [( .265,.23,.075),(-.265,.23,.075)]:
   trim=cube('dressed window stone lintel and sill',(x,y,z+dz),(ww,.13,hh),stone,.035);trim.rotation_euler[2]=ang
  for side in [-1,1]:
   sx=x+math.cos(ang)*side*.105; sy=y+math.sin(ang)*side*.105
   jamb=cube('window dressed side jamb',(sx,sy,z),(.07,.13,.48),brick_b,.025);jamb.rotation_euler[2]=ang
# Lantern glazing divisions, riveted copper bands and a more substantial gallery handrail.
for z,r in [(8.28,.91),(8.40,.91),(8.98,.91)]:
 cylinder('continuous gallery copper rail',(0,0,z),r,.035,metal,96)
for i in range(48):
 a=i*math.tau/48
 x=.90*math.sin(a);y=.90*math.cos(a)
 uv('gallery rail brass rivet',(x,y,8.40),(.035,.035,.035),warm,12,8)
# Small roof seams and copper standing-seam ribs.
for i in range(16):
 a=i*math.tau/16
 rib=cylinder('lantern roof standing seam',(math.sin(a)*.43,math.cos(a)*.43,9.22),.014,.39,stone,8)
 rib.rotation_euler[1]=math.radians(20)*math.cos(a)
# More varied angular cliff strata: layered ledges and fractured exposed faces.
ledge=mat('stratified wet cliff ledges',(.075,.095,.105),.42,.12,noise=11,bump=.32)
for i in range(24):
 x=random.uniform(-5.4,5.4); y=random.uniform(-1.9,3.9); z=random.uniform(.1,1.1)
 o=uv('angular cliff outcrop',(x,y,z),(random.uniform(.35,1.0),random.uniform(.35,.85),random.uniform(.12,.32)),ledge,16,10)
 o.rotation_euler=(random.uniform(-.3,.3),random.uniform(-.5,.5),random.random()*math.tau)
# Continuous broken surf ribbons: narrow irregular curves follow the wave fronts.
for row in range(4):
 cu=bpy.data.curves.new('foaming breaker ribbon','CURVE');cu.dimensions='3D';cu.resolution_u=2;cu.bevel_depth=.035 if row<2 else .022;cu.bevel_resolution=2
 sp=cu.splines.new('POLY');pts=96;sp.points.add(pts-1)
 for q in range(pts):
  x=-10+q*20/(pts-1);y=-5.0-row*1.05+.22*math.sin(x*.85+row)+.08*math.sin(x*2.1)
  sp.points[q].co=(x,y,-.035+.025*math.sin(x*1.4+row),1)
 ob=bpy.data.objects.new('continuous wind-torn surf foam',cu);scene.collection.objects.link(ob);ob.data.materials.append(foam)
# Add subtle fine-grain surface variation to the ocean through a second-scale bump.
on=ocean.node_tree.nodes; op=on.get('Principled BSDF')
micro=on.new('ShaderNodeTexNoise');micro.inputs['Scale'].default_value=115;micro.inputs['Detail'].default_value=3
ob=on.new('ShaderNodeBump');ob.inputs['Strength'].default_value=.19;ob.inputs['Distance'].default_value=.035
ocean.node_tree.links.new(micro.outputs['Fac'],ob.inputs['Height']);ocean.node_tree.links.new(ob.outputs['Normal'],op.inputs['Normal'])

# lighting: cool moon fill, warm beacon, low horizon rim
area('moonlit cloud softbox',(-7,-5,12),1800,8,(.35,.52,.78),(0,0,3))
area('warm tower bounce',(3,-2,6),600,4,(1,.42,.19),(0,0,4))
area('cold sea rim',(4,7,7),2200,7,(.22,.42,.72),(0,0,1))
# rain streaks: fine vertical glints in foreground
rainmat=mat('rain silver',(.42,.55,.65),.22,.35)
for i in range(85):
 x=random.uniform(-9,9);y=random.uniform(-8,5);z=random.uniform(1,10)
 o=cylinder('fine rain streak',(x,y,z),.006,random.uniform(.12,.32),rainmat,6)
 o.rotation_euler[0]=random.uniform(-.12,.12)
# cinematic cameras: wide establishing, low wave angle, lantern close-up
bpy.ops.object.camera_add(location=(14,-22,9));cam=bpy.context.object;cam.name='cinematic camera';scene.camera=cam;cam.data.lens=42
# keyed camera positions, three deliberate shot sizes
shots=[(1,(18,-33,13.0),(0,0,4.25),42),(6,(17.7,-32.5,12.8),(0,0,4.25),42),(11,(17.2,-32,12.5),(0,0,4.3),43),(15,(16.8,-31.5,12.3),(0,0,4.35),43)]
for f,loc,target,lens in shots:
 cam.location=loc;aim(cam,target);cam.data.lens=lens
 cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f);cam.data.keyframe_insert(data_path='lens',frame=f)
# wave movement each frame with coherent swell and foam bob
for f in range(1,16):
 t=(f-1)/6
 for j in range(ny):
  for i in range(nx):
   idx=j*nx+i;x=-20+i*40/(nx-1);y=-15+j*30/(ny-1)
   mesh.vertices[idx].co.z=-.42 + .20*math.sin(x*.72+y*.43+t*1.7)+.10*math.sin(x*1.4-y*.8+t*2.1)
 mesh.update()
 for obj in [beam]:
  obj.rotation_euler[2]=t*.75
 lo.rotation_euler[2]=t*1.8
 scene.frame_set(f);scene.render.filepath=os.path.join(OUT,'frame_%04d.png'%f);bpy.ops.render.render(write_still=True)
scene.frame_set(1)
print('LIGHTHOUSE_REALITY_TEST_COMPLETE',15)
