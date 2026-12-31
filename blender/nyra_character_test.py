import bpy, math, os
from mathutils import Vector

# Nyra & Dad — reusable procedural 3D character consistency test.
# No generated images, no audio. All geometry is authored in Blender Python.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.meshes, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, color, rough=0.55, emission=None, strength=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough
    if emission:
        if 'Emission Color' in bs.inputs:
            bs.inputs['Emission Color'].default_value=(*emission,1); bs.inputs['Emission Strength'].default_value=strength
    return m

skin=mat('warm brown skin',(0.48,0.235,0.13)); skin_hi=mat('soft warm highlights',(0.62,0.34,0.22))
hair=mat('deep espresso hair',(0.035,0.019,0.015)); eye=mat('deep dark eyes',(0.008,0.006,0.01),.12)
white=mat('eye highlights',(1,.92,.78),.15); yellow=mat('Nyra yellow star pajamas',(1,.66,.08)); teal=mat('Dad teal shirt',(.025,.34,.34))
navy=mat('night sky',(.012,.025,.09)); roof=mat('rooftop slate',(.055,.075,.13)); gold=mat('warm lantern',(1,.46,.08),.25,(1,.23,.025),2.0)
star=mat('starlight',(1,.78,.34),.2,(1,.62,.2),4.0); moonmat=mat('moon',(1,.87,.61),.3,(1,.72,.35),1.5)

def uv(name, loc, scale, material, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.shade_smooth()
    if material:o.data.materials.append(material)
    return o

def cube(name, loc, scale, material, bevel=.12):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material:o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new('soft rounded edges','BEVEL'); mod.width=bevel; mod.segments=3
        o.modifiers.new('weighted corner normals','WEIGHTED_NORMAL')
    return o

def rod(name,a,b,r,material):
    d=Vector(b)-Vector(a); mid=(Vector(a)+Vector(b))/2
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d.length, location=mid)
    o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
    o.data.materials.append(material); bpy.ops.object.shade_smooth(); return o

def curve_line(name, pts, material, bevel=.025):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=bevel; c.bevel_resolution=3
    s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,co in zip(s.points,pts): p.co=(*co,1)
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.data.materials.append(material); return o

# Environment
cube('Rooftop terrace',(0,0,-.28),(18,12,.5),roof,.2)
cube('Parapet back',(0,4.6,.45),(18,.35,1.2),roof,.12)
# deep indigo world
world=bpy.data.worlds.new('indigo night'); bpy.context.scene.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.012,.025,.085,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.35

# Moon and stars
uv('soft moon',(4.7,3.5,6.2),(.62,.62,.12),moonmat)
for i in range(75):
    x=((i*37)%101)/10-5; z=3.0+((i*19)%61)/10
    y=3.8+((i*13)%17)/20
    uv('distant star %02d'%i,(x,y,z),(.025,.025,.025),star,12,8)

# A lantern at left, warm practical light
uv('lantern glow',(-4.2,-.2,2.15),(.25,.25,.34),gold)
cube('lantern base',(-4.2,-.2,1.78),(.48,.48,.12),hair,.04)
ld=bpy.data.lights.new('lantern warm pool','POINT'); lo=bpy.data.objects.new('lantern warm pool',ld); bpy.context.collection.objects.link(lo); lo.location=(-4.2,-.2,2.2); ld.energy=180; ld.color=(1,.38,.12); ld.shadow_soft_size=1.4

# Nyra, toddler character. Fixed proportions/palette for reuse in later shots.
# Character center x=-1.25, facing camera at y=-.
nx=-1.35; ny=-.5
# pajama torso and legs
uv('Nyra pajama torso',(nx,ny,1.18),(.47,.32,.57),yellow)
uv('Nyra left leg',(nx-.22,ny,0.63),(.19,.22,.42),yellow)
uv('Nyra right leg',(nx+.22,ny,0.63),(.19,.22,.42),yellow)
uv('Nyra left foot',(nx-.23,ny-.08,.25),(.22,.3,.13),skin)
uv('Nyra right foot',(nx+.23,ny-.08,.25),(.22,.3,.13),skin)
# arms, slightly lifted
rod('Nyra left sleeve',(nx-.35,ny,1.48),(nx-.78,ny-.02,1.78),.16,yellow)
rod('Nyra right sleeve',(nx+.35,ny,1.48),(nx+.72,ny-.02,1.75),.16,yellow)
uv('Nyra left hand',(nx-.79,ny-.02,1.8),(.14,.14,.14),skin)
uv('Nyra right hand',(nx+.73,ny-.02,1.77),(.14,.14,.14),skin)
# neck and oversized toddler head
uv('Nyra neck',(nx,ny,1.72),(.18,.18,.2),skin)
head=uv('Nyra head',(nx,ny-.02,2.25),(.63,.52,.66),skin,48,32)
# ears
uv('Nyra ear L',(nx-.61,ny-.01,2.24),(.16,.12,.2),skin)
uv('Nyra ear R',(nx+.61,ny-.01,2.24),(.16,.12,.2),skin)
# hair cap + fringe
uv('Nyra hair cap',(nx,ny+.015,2.64),(.64,.53,.34),hair)
for j in range(7):
    x=nx-.42+j*.14
    uv('Nyra fringe %d'%j,(x,ny-.48,2.56+0.06*math.sin(j)),(.13,.09,.15),hair,20,12)
# two tiny side ponytails
for side in (-1,1):
    uv('Nyra ponytail tie',(nx+side*.56,ny+.01,2.58),(.11,.11,.11),yellow)
    uv('Nyra side ponytail',(nx+side*.72,ny+.02,2.48),(.17,.16,.22),hair)
# large dark eyes, white glints, nose and gentle smile
for side in (-1,1):
    uv('Nyra eye white',(nx+side*.235,ny-.492,2.31),(.115,.055,.145),white)
    uv('Nyra dark iris',(nx+side*.235,ny-.54,2.30),(.075,.04,.105),eye)
    uv('Nyra eye glint',(nx+side*.26,ny-.575,2.35),(.025,.018,.03),white,16,8)
uv('Nyra nose',(nx,ny-.55,2.18),(.07,.055,.055),skin_hi,20,12)
curve_line('Nyra small smile',[(nx-.13,ny-.523,2.08),(nx,ny-.56,2.04),(nx+.13,ny-.523,2.08)],hair,.018)
# pajama star motifs
for dx,dz in [(-.2,1.35),(.12,1.5),(.27,1.15),(-.08,.92)]:
    uv('pajama star motif',(nx+dx,ny-.306,dz),(.045,.025,.045),star,12,8)

# Dad, fixed teal shirt and short dark hair, taller proportions.
dx=1.0; dy=.0
uv('Dad teal torso',(dx,dy,1.58),(.64,.36,.78),teal)
uv('Dad left leg',(dx-.28,dy,.58),(.23,.27,.58),navy)
uv('Dad right leg',(dx+.28,dy,.58),(.23,.27,.58),navy)
uv('Dad left foot',(dx-.28,dy-.1,.17),(.27,.34,.14),hair)
uv('Dad right foot',(dx+.28,dy-.1,.17),(.27,.34,.14),hair)
rod('Dad left arm',(dx-.5,dy,1.95),(dx-.76,dy-.03,1.34),.19,teal)
rod('Dad right arm',(dx+.5,dy,1.95),(dx+.7,dy-.03,1.5),.19,teal)
uv('Dad left hand',(dx-.76,dy-.04,1.32),(.16,.16,.16),skin)
uv('Dad right hand',(dx+.7,dy-.04,1.49),(.16,.16,.16),skin)
uv('Dad neck',(dx,dy,2.28),(.22,.22,.24),skin)
uv('Dad head',(dx,dy-.02,2.92),(.62,.52,.68),skin,48,32)
uv('Dad hair',(dx,dy+.02,3.35),(.63,.53,.32),hair)
# short neat hairline
for j in range(5):
    uv('Dad hairline %d'%j,(dx-.32+j*.16,dy-.48,3.23),(.12,.08,.12),hair,20,12)
for side in (-1,1):
    uv('Dad eye white',(dx+side*.22,dy-.495,2.98),(.09,.05,.11),white)
    uv('Dad iris',(dx+side*.22,dy-.535,2.97),(.055,.035,.075),eye)
uv('Dad nose',(dx,dy-.55,2.82),(.07,.06,.07),skin_hi)
curve_line('Dad smile',[(dx-.12,dy-.52,2.68),(dx,dy-.56,2.64),(dx+.12,dy-.52,2.68)],hair,.018)

# Imaginary elephant constellation: clearly luminous dots connected by thin lines.
elephant=[(-3.2,3.65,5.3),(-2.65,3.65,5.6),(-2.05,3.65,5.35),(-1.55,3.65,5.55),(-1.25,3.65,5.05),(-1.55,3.65,4.7),(-2.1,3.65,4.75),(-2.65,3.65,4.85),(-3.1,3.65,4.55),(-3.35,3.65,4.95)]
for p in elephant: uv('elephant constellation star',p,(.07,.07,.07),star,16,10)
for a,b in zip(elephant,elephant[1:]): curve_line('imaginary constellation line',[a,b],star,.012)

# Camera and lighting
bpy.ops.object.camera_add(location=(0,-13,5.1)); cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,2.35))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=42; bpy.context.scene.camera=cam
for name,loc,power,size,color in [
 ('soft key',(-3,-5,7),850,5,(1,.72,.52)),
 ('cool moon fill',(4,2,7),1100,4,(.28,.42,1)),
 ('gentle front fill',(2,-6,4),350,3,(1,.82,.68))]:
    d=bpy.data.lights.new(name,'AREA'); o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc; d.energy=power; d.shape='DISK'; d.size=size; d.color=color
    o.rotation_euler=(Vector((0,0,2))-o.location).to_track_quat('-Z','Y').to_euler()

scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.eevee.taa_render_samples=24
scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
scene.render.fps=24; scene.frame_start=1; scene.frame_end=96
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='Standard'
scene.camera.data.dof.use_dof=False
# Gentle camera drift + Nyra/Dad breathing bob for a real animated test.
cam.location.x=-.08
for f,x in [(1,-.08),(96,.12)]:
    cam.location.x=x; cam.keyframe_insert(data_path='location',frame=f)
for obj in [head]:
    for f,z in [(1,2.25),(24,2.29),(48,2.25),(72,2.29),(96,2.25)]:
        obj.location.z=z; obj.keyframe_insert(data_path='location',frame=f)
for f in range(1,97):
    scene.frame_set(f)
    # Tiny star shimmer by scaling constellation point objects only.
    for ob in bpy.data.objects:
        if ob.name.startswith('elephant constellation star'):
            base=0.07; ob.scale=(base*(1+0.12*math.sin(f*.18)),)*3
            if f in (1,96): ob.keyframe_insert(data_path='scale',frame=f)
scene.frame_set(1)
# Output frames
out=os.environ.get('OUTPUT_DIR','render/nyra_test')
os.makedirs(out,exist_ok=True)
scene.render.filepath=os.path.join(out,'frame_')
bpy.ops.render.render(animation=True)
