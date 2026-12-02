#!/usr/bin/env python3
"""
Anime male bust generator for Blender 4.2+.
Run: blender --background --python character/build_character.py
Outputs: output/anime_bust.blend and output/anime_bust.png
This is a procedural first pass; tune against the supplied reference image.
"""
import bpy, math, os
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "output")
os.makedirs(OUT, exist_ok=True)

# Reset scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.curves, bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, color, rough=0.72, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metallic
    return m

CLAY = mat("Warm graphite clay", (0.34, 0.35, 0.36))
HAIR = mat("Hair graphite", (0.19, 0.20, 0.21))
DARK = mat("Deep shadow", (0.075, 0.08, 0.09))
SHIRT = mat("Shirt clay", (0.62, 0.63, 0.64))
TIE = mat("Tie charcoal", (0.23, 0.24, 0.25))
EYE = mat("Eye ivory", (0.72, 0.73, 0.74))
IRIS = mat("Iris graphite", (0.12, 0.13, 0.14))
BG = mat("Backdrop", (0.075, 0.085, 0.10))

def smooth(obj, material=None):
    if material: obj.data.materials.append(material)
    if obj.type == "MESH":
        for p in obj.data.polygons: p.use_smooth = True
    return obj

def uv(name, loc, scale, material, segments=48, rings=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    return smooth(o, material)

def bevel_cube(name, loc, scale, material, bevel=0.12):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mod=o.modifiers.new("Soft tailored edges","BEVEL"); mod.width=bevel; mod.segments=4
    o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return smooth(o, material)

def curve_tube(name, points, radius, material, resolution=16):
    c=bpy.data.curves.new(name, "CURVE"); c.dimensions="3D"; c.resolution_u=24
    c.bevel_depth=radius; c.bevel_resolution=resolution
    s=c.splines.new("BEZIER"); s.bezier_points.add(len(points)-1)
    for p,co in zip(s.bezier_points, points):
        p.co=co; p.handle_left_type="AUTO"; p.handle_right_type="AUTO"
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    return o

def mesh_obj(name, verts, faces, material, bevel=0):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); smooth(ob,material)
    if bevel:
        mod=ob.modifiers.new("Micro bevel","BEVEL"); mod.width=bevel; mod.segments=3
        ob.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    return ob

# Neck and head
uv("Neck",(0,0.02,1.55),(0.43,0.40,0.78),CLAY)
head=uv("Face - tapered anime silhouette",(0,-0.04,2.75),(0.88,0.72,1.22),CLAY)
# Narrow lower jaw and chin gives a more angular face
uv("Jaw volume",(0,-0.19,2.22),(0.72,0.61,0.62),CLAY)
uv("Chin",(0,-0.28,1.99),(0.42,0.43,0.25),CLAY)
# Cheek planes
for s in (-1,1):
    uv("Cheek plane",(s*0.57,-0.48,2.48),(0.28,0.22,0.36),CLAY)
    uv("Ear",(s*0.88,-0.02,2.70),(0.19,0.20,0.34),CLAY)
    curve_tube("Ear inner fold",[(s*0.91,-0.205,2.84),(s*0.98,-0.22,2.73),(s*0.91,-0.21,2.61)],0.025,DARK)

# Nose bridge and tip
uv("Nose bridge",(0,-0.70,2.66),(0.105,0.16,0.34),CLAY)
uv("Nose tip",(0,-0.78,2.48),(0.15,0.13,0.105),CLAY)
for s in (-1,1):
    uv("Nostril",(s*0.09,-0.855,2.445),(0.045,0.018,0.025),DARK,24,16)

# Half-lidded eyes with iris and upper lid
for s in (-1,1):
    x=s*0.36
    uv("Eye socket",(x,-0.635,2.91),(0.30,0.12,0.19),DARK)
    uv("Eye",(x,-0.724,2.91),(0.255,0.065,0.125),EYE)
    uv("Iris",(x+s*0.018,-0.785,2.895),(0.086,0.035,0.105),IRIS)
    uv("Pupil",(x+s*0.018,-0.815,2.895),(0.038,0.018,0.067),DARK,24,16)
    curve_tube("Heavy upper eyelid",[(x-0.26,-0.80,2.96),(x,-0.82,3.015),(x+0.26,-0.80,2.96)],0.035,HAIR)
    curve_tube("Lower eyelid",[(x-0.22,-0.79,2.85),(x,-0.80,2.82),(x+0.22,-0.79,2.85)],0.012,CLAY)
    curve_tube("Angular eyebrow",[(x-0.25,-0.73,3.19),(x,-0.78,3.24),(x+0.22,-0.73,3.18)],0.055,HAIR)

# Mouth: restrained neutral expression
curve_tube("Mouth line",[(-0.18,-0.69,2.22),(0,-0.73,2.205),(0.18,-0.69,2.22)],0.014,DARK)
curve_tube("Lower lip highlight",[(-0.10,-0.70,2.16),(0,-0.72,2.15),(0.10,-0.70,2.16)],0.012,CLAY)

# Hair cap
uv("Hair cap",(0,0.04,3.62),(0.94,0.77,0.62),HAIR)
# Back hair volume
uv("Rear hair",(0,0.25,3.02),(0.94,0.62,0.88),HAIR)
# Side locks framing face
for s in (-1,1):
    curve_tube("Long side lock",[(s*0.78,-0.48,3.54),(s*0.86,-0.59,3.10),(s*0.76,-0.62,2.72),(s*0.68,-0.52,2.47)],0.12,HAIR)
    curve_tube("Side swept strand",[(s*0.70,-0.55,3.48),(s*0.82,-0.60,3.22),(s*0.74,-0.63,3.02)],0.075,CLAY)
# Layered fringe as tapered curves with varied lengths
fringes=[
 [(-0.76,-0.58,3.77),(-0.56,-0.77,3.54),(-0.36,-0.81,3.24),(-0.28,-0.80,3.05)],
 [(-0.48,-0.68,3.98),(-0.30,-0.82,3.68),(-0.16,-0.84,3.37),(-0.08,-0.83,3.18)],
 [(-0.12,-0.70,4.05),(0.02,-0.84,3.76),(0.12,-0.86,3.45),(0.20,-0.82,3.23)],
 [(0.20,-0.68,4.02),(0.38,-0.82,3.72),(0.48,-0.82,3.42),(0.44,-0.79,3.20)],
 [(0.52,-0.58,3.88),(0.68,-0.74,3.62),(0.70,-0.77,3.37),(0.62,-0.72,3.18)],
 [(-0.86,-0.36,3.83),(-0.70,-0.63,3.65),(-0.58,-0.72,3.43)],
 [(0.82,-0.34,3.82),(0.72,-0.62,3.62),(0.58,-0.73,3.40)]
]
for i,pts in enumerate(fringes):
    curve_tube("Fringe layered lock %02d"%i,pts,0.105 if i<5 else 0.075,HAIR)
# Crown swept strands
for i in range(5):
    x=-0.65+i*0.32
    curve_tube("Crown strand",[(x,0.0,4.06),(x+0.12,-0.18,4.16),(x+0.25,-0.38,4.03)],0.045,CLAY)

# Bust torso, blazer shoulders and lapels
bevel_cube("Torso jacket",(0,0.08,0.65),(2.05,0.86,1.55),HAIR,0.22)
for s in (-1,1):
    uv("Shoulder",(s*0.91,0.02,1.12),(0.62,0.49,0.48),HAIR)
# Shirt front
mesh_obj("Shirt front",[(-0.47,-0.405,1.38),(0.47,-0.405,1.38),(0.34,-0.45,0.20),(-0.34,-0.45,0.20)],[(0,1,2,3)],SHIRT)
# Collar triangles
mesh_obj("Left collar",[(-0.43,-0.47,1.46),(-0.08,-0.50,1.39),(-0.25,-0.55,0.99)],[(0,1,2)],SHIRT,0.025)
mesh_obj("Right collar",[(0.43,-0.47,1.46),(0.08,-0.50,1.39),(0.25,-0.55,0.99)],[(0,1,2)],SHIRT,0.025)
# Tie knot and tapered tie blade
uv("Tie knot",(0,-0.56,1.30),(0.13,0.10,0.16),TIE)
mesh_obj("Tie blade",[(-0.11,-0.54,1.20),(0.11,-0.54,1.20),(0.18,-0.55,0.25),(-0.18,-0.55,0.25)],[(0,1,2,3)],TIE,0.025)
# Jacket lapels
mesh_obj("Left blazer lapel",[(-0.88,-0.46,1.48),(-0.43,-0.48,1.49),(-0.08,-0.57,0.84),(-0.44,-0.55,1.02)],[(0,1,2,3)],HAIR,0.035)
mesh_obj("Right blazer lapel",[(0.88,-0.46,1.48),(0.43,-0.48,1.49),(0.08,-0.57,0.84),(0.44,-0.55,1.02)],[(0,1,2,3)],HAIR,0.035)
# Lapel seams and buttons
for s in (-1,1):
    curve_tube("Lapel seam",[(s*0.62,-0.57,1.36),(s*0.39,-0.61,1.05),(s*0.20,-0.60,0.80)],0.012,CLAY)
uv("Jacket button",(0.54,-0.49,0.54),(0.045,0.025,0.045),TIE,24,16)

# Studio background and lighting
bevel_cube("Backdrop",(0,1.3,2.1),(200,0.2,200),BG,0.0)
world=bpy.context.scene.world or bpy.data.worlds.new("World")
bpy.context.scene.world=world; world.color=(0.12,0.12,0.12)
def area(name, loc, power, size, color, target=(0,0,2.2)):
    d=bpy.data.lights.new(name,"AREA"); d.energy=power; d.shape="DISK"; d.size=size; d.color=color
    o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
area("Key softbox",(-4,-5,6),850,4.0,(1.0,0.88,0.78))
area("Fill softbox",(4,-4,3.5),500,3.5,(0.72,0.82,1.0))
area("Hair rim",(1,2,5.5),1000,3.0,(0.85,0.90,1.0))

cam_data=bpy.data.cameras.new("Portrait camera")
cam=bpy.data.objects.new("Portrait camera",cam_data); bpy.context.collection.objects.link(cam)
cam.location=(0,-9.5,2.35); target=Vector((0,-0.05,2.25))
cam.rotation_euler=(target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler()
cam_data.type="ORTHO"; cam_data.ortho_scale=5.05
scene=bpy.context.scene; scene.camera=cam
scene.render.engine="CYCLES"
scene.cycles.samples=24
scene.cycles.use_denoising=False
scene.cycles.device="CPU"
scene.render.resolution_x=1200; scene.render.resolution_y=1200; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.filepath=os.path.join(OUT,"anime_bust.png")
scene.view_settings.view_transform="AgX"
scene.render.film_transparent=False
# Select character and save
bpy.ops.object.select_all(action="DESELECT")
head.select_set(True); bpy.context.view_layer.objects.active=head
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"anime_bust.blend"))
bpy.ops.render.render(write_still=True)
print("BUILD_COMPLETE", os.path.join(OUT,"anime_bust.blend"), os.path.join(OUT,"anime_bust.png"))
