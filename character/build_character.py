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

# REBUILD: sculpted anime head, facial planes, fitted hair locks and tailored bust
# Coordinates: face looks toward -Y. Head surface is a tapered ring mesh, not an oval stack.
N=64
head_rings=[(1.78,.02,.08,.10),(1.88,.30,.36,.05),(2.05,.48,.50,0),(2.30,.63,.58,-.02),(2.62,.72,.62,-.02),(2.95,.74,.62,0),(3.25,.70,.59,.03),(3.52,.59,.52,.07),(3.72,.37,.35,.10),(3.80,.05,.08,.10)]
verts=[]
for z,rx,ry,cy in head_rings:
    for i in range(N):
        a=2*math.pi*i/N; verts.append((rx*math.cos(a),cy+ry*math.sin(a),z))
faces=[]
for j in range(len(head_rings)-1):
    for i in range(N):
        a=j*N+i; b=j*N+(i+1)%N; faces.append((a,b,b+N,a+N))
head=mesh_obj("Sculpted tapered face and jaw",verts,faces,CLAY)
sub=head.modifiers.new("Sculpt surface","SUBSURF"); sub.levels=2; sub.render_levels=2
for s in (-1,1):
    uv("Ear",(s*.72,-.015,2.68),(.16,.19,.29),CLAY)
    curve_tube("Ear inner helix",[(s*.78,-.19,2.82),(s*.84,-.20,2.70),(s*.77,-.19,2.58)],.018,DARK)
uv("Nose bridge",(0,-.565,2.72),(.095,.14,.30),CLAY)
uv("Nose tip",(0,-.68,2.51),(.13,.12,.09),CLAY)
for s in (-1,1): uv("Nostril",(s*.085,-.755,2.475),(.035,.014,.018),DARK,24,16)
for s in (-1,1):
    x=s*.315
    uv("Eye socket",(x,-.555,2.91),(.285,.085,.155),DARK)
    uv("Almond half-lidded eye",(x,-.625,2.91),(.255,.052,.105),EYE)
    uv("Iris",(x+s*.018,-.671,2.895),(.078,.025,.082),IRIS,32,20)
    uv("Pupil",(x+s*.018,-.691,2.895),(.033,.012,.048),DARK,24,16)
    curve_tube("Upper eyelid",[(x-.26,-.665,2.935),(x-.13,-.68,2.98),(x+.02,-.685,2.985),(x+.16,-.675,2.96),(x+.25,-.65,2.93)],.025,CLAY)
    curve_tube("Lower eyelid",[(x-.23,-.655,2.875),(x,-.67,2.85),(x+.23,-.655,2.875)],.012,CLAY)
    curve_tube("Fine eyebrow",[(x-.23,-.60,3.12),(x,-.64,3.16),(x+.22,-.60,3.12)],.028,HAIR)
curve_tube("Mouth seam",[(-.16,-.636,2.205),(-.07,-.65,2.19),(0,-.655,2.188),(.08,-.65,2.195),(.16,-.636,2.205)],.009,DARK)
uv("Lower lip",(0,-.61,2.155),(.12,.025,.026),CLAY)
# Neck as a smooth tapered surface
nr=[(1.05,.28,.28),(1.25,.27,.26),(1.72,.25,.25),(1.92,.30,.29)]; vv=[]; ff=[]
for z,rx,ry in nr:
    for i in range(N):
        a=2*math.pi*i/N; vv.append((rx*math.cos(a),.02+ry*math.sin(a),z))
for j in range(3):
    for i in range(N):
        a=j*N+i; b=j*N+(i+1)%N; ff.append((a,b,b+N,a+N))
mesh_obj("Tapered neck",vv,ff,CLAY)
# Rounded crown and rear hair mass
uv("Cranium hair mass",(0,.12,3.57),(.78,.67,.59),HAIR)
uv("Back hair volume",(0,.32,3.10),(.76,.54,.72),HAIR)
# Individually shaped swept locks with elliptical cross-sections and pointed tips.
def sculpt_lock(name,pts,widths):
    P=[Vector(p) for p in pts]; V=[]; F=[]; sides=12
    for k,p in enumerate(P):
        tangent=(P[min(k+1,len(P)-1)]-P[max(k-1,0)]).normalized()
        side=tangent.cross(Vector((0,1,0))).normalized()
        if side.length<.1: side=Vector((1,0,0))
        front=side.cross(tangent).normalized()
        for i in range(sides):
            a=2*math.pi*i/sides
            q=p+side*math.cos(a)*widths[k]+front*math.sin(a)*widths[k]*.58
            V.append(tuple(q))
    for k in range(len(P)-1):
        for i in range(sides):
            a=k*sides+i; b=k*sides+(i+1)%sides; F.append((a,b,b+sides,a+sides))
    F.extend([tuple(range(sides-1,-1,-1)),tuple((len(P)-1)*sides+i for i in range(sides))])
    ob=mesh_obj(name,V,F,HAIR)
    sm=ob.modifiers.new("Silky lock smoothing","SUBSURF"); sm.levels=1; sm.render_levels=1
locks=[
([(-.67,-.36,3.83),(-.63,-.55,3.58),(-.52,-.63,3.25),(-.38,-.62,3.02)],[.20,.18,.12,.004]),
([(-.42,-.48,4.00),(-.40,-.64,3.72),(-.28,-.69,3.40),(-.18,-.67,3.13)],[.19,.17,.115,.004]),
([(-.12,-.50,4.07),(-.13,-.66,3.80),(-.04,-.70,3.50),(.04,-.68,3.22)],[.18,.17,.11,.004]),
([(.16,-.48,4.04),(.28,-.64,3.78),(.36,-.67,3.48),(.31,-.64,3.22)],[.18,.16,.105,.004]),
([(.43,-.40,3.94),(.55,-.56,3.70),(.57,-.61,3.43),(.48,-.59,3.20)],[.17,.15,.10,.004]),
([(.66,-.24,3.78),(.70,-.47,3.56),(.66,-.54,3.30),(.58,-.51,3.12)],[.14,.13,.085,.003]),
([(-.78,-.12,3.65),(-.82,-.32,3.40),(-.76,-.42,3.08),(-.68,-.38,2.86)],[.13,.12,.08,.003]),
([(.77,-.08,3.67),(.82,-.28,3.42),(.78,-.39,3.12),(.72,-.34,2.91)],[.13,.12,.08,.003]),
([(-.55,0,3.98),(-.72,-.10,3.80),(-.82,-.16,3.62)],[.14,.11,.003]),
([(.18,0,4.12),(.02,-.12,4.22),(-.18,-.18,4.15)],[.13,.09,.003])]
for i,(p,w) in enumerate(locks): sculpt_lock("Sculpted hair lock %02d"%i,p,w)
# Bust with softer shoulder silhouette and layered clothing
uv("Upper torso jacket",(0,.12,.62),(1.02,.48,.76),HAIR)
for s in (-1,1): uv("Shoulder tailoring",(s*.70,.04,.92),(.53,.46,.40),HAIR)
mesh_obj("Shirt bib",[(-.34,-.37,1.30),(.34,-.37,1.30),(.24,-.43,.35),(-.24,-.43,.35)],[(0,1,2,3)],SHIRT)
mesh_obj("Left pointed collar",[(-.37,-.40,1.34),(-.05,-.46,1.26),(-.20,-.50,.91)],[(0,1,2)],SHIRT,.01)
mesh_obj("Right pointed collar",[(.37,-.40,1.34),(.05,-.46,1.26),(.20,-.50,.91)],[(0,1,2)],SHIRT,.01)
mesh_obj("Tie knot",[(-.085,-.49,1.23),(.085,-.49,1.23),(0,-.53,1.05)],[(0,1,2)],TIE,.01)
mesh_obj("Tie blade",[(-.07,-.50,1.08),(.07,-.50,1.08),(.14,-.49,.27),(-.14,-.49,.27)],[(0,1,2,3)],TIE,.01)
mesh_obj("Left tailored lapel",[(-.90,-.30,1.25),(-.37,-.43,1.36),(-.10,-.52,.76),(-.44,-.51,.95)],[(0,1,2,3)],HAIR,.015)
mesh_obj("Right tailored lapel",[(.90,-.30,1.25),(.37,-.43,1.36),(.10,-.52,.76),(.44,-.51,.95)],[(0,1,2,3)],HAIR,.015)
for s in (-1,1): curve_tube("Lapel piping",[(s*.66,-.43,1.20),(s*.39,-.55,.96),(s*.18,-.55,.72)],.009,SHIRT)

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
cam.location=(2.2,-9,3.05); target=Vector((0,0,2.35))
cam.rotation_euler=(target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler()
cam_data.type="ORTHO"; cam_data.ortho_scale=4.55
scene=bpy.context.scene; scene.camera=cam
scene.render.engine="BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples=64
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
