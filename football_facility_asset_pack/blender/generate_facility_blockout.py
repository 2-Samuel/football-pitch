# Mini Soccer Facility - Blender starter scene generator
# Run from Blender: Scripting > Open > Run Script.
# Creates a proportioned architectural BLOCKOUT with real geometry.
# This is a starting scene, not a finished photorealistic asset pack.
import bpy, math
from mathutils import Vector

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials,):
    pass

def mat(name, color, metallic=0.0, rough=0.7):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = rough
    return m

grass = mat("PBR_Grass_Base", (0.025,0.22,0.045))
stripe = mat("Pitch_Line_White", (0.92,0.94,0.88))
dark = mat("Charcoal_Painted_Metal", (0.035,0.045,0.055), 0.55)
concrete = mat("Warm_Concrete", (0.48,0.46,0.40))
glass = mat("Blue_Tinted_Glass", (0.12,0.32,0.39), 0.25, 0.18)
blue = mat("Stadium_Seat_Blue", (0.015,0.12,0.8), 0.1, 0.35)
roofmat = mat("Roof_Metal", (0.12,0.15,0.18), 0.65, 0.32)
wood = mat("Warm_Wood", (0.32,0.14,0.055))
white = mat("Off_White", (0.85,0.84,0.78))
yellow = mat("Safety_Yellow", (0.95,0.58,0.02))
roadmat = mat("Asphalt", (0.075,0.08,0.085))

def cube(name, loc, scale, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new("Edge_Bevel","BEVEL"); mod.width=bevel; mod.segments=2
        o.modifiers.new("Weighted_Normals","WEIGHTED_NORMAL")
    return o

def cyl(name, loc, radius, depth, material, vertices=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name
    if material: o.data.materials.append(material)
    return o

def line(name, a, b, radius, material):
    d=Vector(b)-Vector(a)
    o=cyl(name,(Vector(a)+Vector(b))/2,radius,d.length,material,8)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
    return o

# Site ground and access road
cube("Site_Podium",(0,0,-0.35),(82,62,0.7),concrete,0.25)
cube("Perimeter_Road",(0,-33,-0.18),(100,12,0.3),roadmat)
cube("Parking_Asphalt",(0,-19,0.02),(67,15,0.12),roadmat)

# Main pitch, approximately 40 x 24 m
cube("Artificial_Turf_Pitch",(0,7,0.12),(40,24,0.22),grass,0.08)
# Pitch boundary and markings as narrow raised strips
for x in (-19.5,19.5):
    cube("Pitch_Side_Line",(x,7,0.245),(0.12,23,0.025),stripe)
for y in (-4.5,18.5):
    cube("Pitch_End_Line",(0,y,0.245),(39,0.12,0.025),stripe)
cube("Halfway_Line",(0,7,0.25),(0.12,23,0.025),stripe)
# Centre circle
bpy.ops.mesh.primitive_torus_add(major_radius=3.2, minor_radius=0.055, major_segments=64, minor_segments=8, location=(0,7,0.27))
bpy.context.object.name="Centre_Circle"; bpy.context.object.data.materials.append(stripe)
cyl("Centre_Spot",(0,7,0.28),0.10,0.025,stripe,16)

# Goals, frames and nets represented with fine structural lines
for gy in (-4.2,18.2):
    sign=1 if gy<0 else -1
    y=gy + sign*0.65
    for x in (-3.2,3.2):
        line("Goal_Post",(x,y,0.3),(x,y,2.3),0.07,white)
    line("Goal_Crossbar",(-3.2,y,2.3),(3.2,y,2.3),0.07,white)
    for x in (-3.2,3.2):
        line("Goal_Depth",(x,y,0.3),(x,y+sign*1.1,0.3),0.035,white)
        line("Goal_Back",(x,y+sign*1.1,0.3),(x,y+sign*1.1,2.3),0.035,white)
    line("Goal_Backbar",(-3.2,y+sign*1.1,2.3),(3.2,y+sign*1.1,2.3),0.035,white)

# Boundary fence: posts + rails + mesh-like vertical wires
for x in [i*2 for i in range(-21,22)]:
    for y in (-6,20):
        line("Fence_Post",(x,y,0.25),(x,y,3.3),0.055,dark)
for y in [i*2-6 for i in range(14)]:
    for x in (-21,21):
        line("Fence_Post",(x,y,0.25),(x,y,3.3),0.055,dark)
for z in (1.0,2.0,3.0):
    line("Fence_Rail",(-21,-6,z),(21,-6,z),0.035,dark)
    line("Fence_Rail",(-21,20,z),(21,20,z),0.035,dark)
    line("Fence_Rail",(-21,-6,z),(-21,20,z),0.035,dark)
    line("Fence_Rail",(21,-6,z),(21,20,z),0.035,dark)

# Covered spectator stand on west side
cube("Stand_Concrete_Base",(-25,7,0.55),(7,23,1.0),concrete,0.12)
for row in range(5):
    for col in range(18):
        cube("Individual_Blue_Seat",(-27.5+row*0.82,-3.0+col*1.18,1.2+row*0.22),(0.72,0.78,0.38),blue,0.08)
# stand roof and supports
cube("Grandstand_Roof",(-25,7,4.5),(10,25,0.28),roofmat,0.12)
for y in (-4,18):
    line("Stand_Roof_Support",(-29,y,0.8),(-29,y,4.5),0.13,dark)
    line("Stand_Roof_Support",(-21,y,0.8),(-21,y,4.5),0.13,dark)

# Floodlight masts
for x,y in [(-23,-5),(-23,19),(23,-5),(23,19),(0,21)]:
    line("Floodlight_Mast",(x,y,0.3),(x,y,10.5),0.12,dark)
    cube("Floodlight_Bank",(x,y,10.4),(1.8,0.35,0.65),white,0.06)

# Front row service buildings: canteen, toilets, lounge, rental
def shop(name, x, width, depth, height, facade_mat):
    y=-12.3
    cube(name+"_Building",(x,y,height/2+0.1),(width,depth,height),white,0.10)
    # dark fascia
    cube(name+"_Sign_Fascia",(x,y-depth/2-0.04,height-0.25),(width,0.16,0.65),dark,0.04)
    # glazed front panels with mullions
    front=y-depth/2-0.13
    cube(name+"_Glazing",(x,front,height*0.43),(width*0.82,0.08,height*0.62),glass,0.02)
    for dx in (-width*0.38,-width*0.13,width*0.13,width*0.38):
        cube(name+"_Mullion",(x+dx,front-0.06,height*0.43),(0.07,0.12,height*0.65),dark)
    cube(name+"_Roof",(x,y,height+0.18),(width+0.35,depth+0.35,0.32),roofmat,0.06)
    return front

shop("CANTEEN",-23,13,5.4,3.4,wood)
shop("TOILET_AND_SHOWER",-9,10,5.4,3.4,glass)
shop("WAITING_LOUNGE",5,16,5.4,3.4,glass)
shop("RENTAL_SHOP",20,10,5.4,3.4,wood)

# Main entrance gate and security booth
cube("Entrance_Left_Pillar",(-13,-25,2.2),(1.0,1.0,4.4),concrete,0.12)
cube("Entrance_Right_Pillar",(13,-25,2.2),(1.0,1.0,4.4),concrete,0.12)
cube("Entrance_Sign_Beam",(0,-25,4.1),(26,1.1,1.25),dark,0.12)
cube("Security_Booth",(-21,-22,1.6),(7,5,3.2),white,0.1)
cube("Security_Glass_Front",(-21,-24.56,1.65),(5.8,0.08,1.9),glass)
cube("Barrier_Arm",(0,-27,1.05),(8,0.16,0.16),white,0.04)

# Parking bay lines
for x in range(-29,31,6):
    cube("Parking_Bay_Line",(x,-19,0.11),(0.08,13,0.025),stripe)

# Simple low-detail tree placeholders, clearly named for replacement by detailed assets
leafmat=mat("Tree_Foliage_Green",(0.035,0.24,0.055))
bark=mat("Tree_Trunk",(0.18,0.085,0.035))
for x,y in [(-36,-20),(-34,-5),(-35,15),(35,-18),(35,0),(35,18),(-32,27),(30,28),(-15,28),(15,28)]:
    cyl("Tree_Trunk",(x,y,2.0),0.22,4.0,bark,10)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=2.1,location=(x,y,4.4))
    bpy.context.object.name="Tree_Canopy_REPLACE_WITH_DETAILED_ASSET"
    bpy.context.object.data.materials.append(leafmat)

# Context mosque-like landmark blockout at rear-right; replace/refine to match reference
cube("Mushola_Main_Building",(28,24,2.0),(9,7,4),white,0.12)
cube("Mushola_Roof_Base",(28,24,4.15),(9.4,7.4,0.35),roofmat,0.08)
# dome
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.8, location=(28,24,5.1))
bpy.context.object.name="Mushola_Dome"; bpy.context.object.scale=(1.0,1.0,0.65)
bpy.context.object.data.materials.append(mat("Dome_Green",(0.025,0.28,0.12),0.45,0.25))
# minaret
cyl("Minaret_Base",(33,27,3.0),0.65,6.0,white,24)
cyl("Minaret_Gold_Cap",(33,27,6.2),0.78,0.35,yellow,24)

# Basic camera and lighting
bpy.ops.object.light_add(type='AREA', location=(0,-10,35))
key=bpy.context.object; key.name="Large_Softbox_Sun"; key.data.energy=4500; key.data.shape='DISK'; key.data.size=30
key.rotation_euler=(math.radians(25),0,math.radians(20))
bpy.ops.object.camera_add(location=(65,-78,62))
cam=bpy.context.object; cam.name="Reference_Aerial_Camera"
target=Vector((0,0,1))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=42
bpy.context.scene.camera=cam

# World
world=bpy.context.scene.world
world.color=(0.22,0.22,0.22)
world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(0.32,0.48,0.72,1)
world.node_tree.nodes["Background"].inputs[1].default_value=0.65

scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.render.resolution_x=1600
scene.render.resolution_y=1000
scene.render.resolution_percentage=60
scene.view_settings.view_transform='AgX'
scene.render.image_settings.file_format='PNG'

# Select pitch for easy inspection
bpy.ops.object.select_all(action='DESELECT')
pitch=bpy.data.objects.get("Artificial_Turf_Pitch")
if pitch:
    pitch.select_set(True); bpy.context.view_layer.objects.active=pitch

print("Starter facility blockout created. Refine named placeholder assets before final export.")
