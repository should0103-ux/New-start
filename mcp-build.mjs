import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const code = `
import bpy, os, math
from mathutils import Vector
# Clean scene
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
def mat(n,c,metal=0.0,rough=.38):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
 return m
skin=mat("Soft porcelain skin",(.72,.55,.49),0,.42)
hair=mat("Deep graphite blue hair",(.018,.027,.065),.18,.27)
hair2=mat("Hair strand highlights",(.075,.12,.22),.28,.3)
white=mat("Warm ivory sclera",(.88,.84,.79),0,.3)
iris=mat("Muted slate iris",(.24,.31,.39),.05,.25)
pupil=mat("Deep pupils",(.012,.018,.028),0,.2)
brow=mat("Brows and lash line",(.035,.035,.05),0,.4)
blazer=mat("Midnight navy blazer",(.035,.055,.105),.05,.48)
shirt=mat("White shirt",(.82,.83,.8),0,.5)
tie=mat("Dark charcoal tie",(.10,.13,.19),.08,.35)
def uv(name,loc,scale,material,seg=64,rings=40):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material); bpy.ops.object.shade_smooth(); return o
def curve(name,pts,bevel,material):
 c=bpy.data.curves.new(name,"CURVE"); c.dimensions="3D"; c.resolution_u=24; c.bevel_depth=bevel; c.bevel_resolution=4
 sp=c.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1)
 for p,v in zip(sp.bezier_points,pts): p.co=v; p.handle_left_type="AUTO"; p.handle_right_type="AUTO"
 ob=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(ob); ob.data.materials.append(material); return ob
def tapered_lock(name,points,radii,material):
 # smooth tapered hair strand mesh, front/back surface thickness
 verts=[]; faces=[]; sides=10
 for i,(x,y,z) in enumerate(points):
  r=radii[i]
  for j in range(sides):
   a=2*math.pi*j/sides
   verts.append((x+math.cos(a)*r,y+math.sin(a)*r*.55,z))
 for i in range(len(points)-1):
  for j in range(sides):
   a=i*sides+j; b=i*sides+(j+1)%sides
   faces.append((a,b,b+sides,a+sides))
 faces.append(tuple(range(sides-1,-1,-1))); faces.append(tuple((len(points)-1)*sides+j for j in range(sides)))
 me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(material); ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
 for p in me.polygons:p.use_smooth=True
 return ob
# Bust, shoulders, neck and tailored school uniform
uv("Neck",(0,.0,1.55),(.29,.29,.56),skin)
uv("Torso jacket",(0,.12,.63),(.98,.48,.67),blazer)
uv("Shirt bib",(0,-.285,.91),(.43,.13,.48),shirt)
# Head: slightly elongated anime face with tapered lower jaw
head=uv("Sculpted anime head",(0,0,2.62),(.72,.61,1.02),skin)
for v in head.data.vertices:
 z=v.co.z
 if z < -.15:
  fac=1.0-0.32*min(1,(-z-.15)/.85)
  v.co.x*=fac
  v.co.y*=1.0-0.08*min(1,(-z-.15)/.85)
head.data.update()
# Ears
for x in (-.71,.71): uv("Ear",(x,-.005,2.56),(.13,.12,.22),skin)
# Hair cap sits above forehead, rounded silhouette
uv("Hair crown",(0,.075,3.38),(.83,.69,.62),hair)
# Side/back layered hair locks framing cheek and neck
for side in (-1,1):
 for i in range(5):
  x=side*(.59+i*.035)
  z0=3.42-i*.11
  endz=2.02+i*.12
  tapered_lock("Layered side hair",[(x,.0,z0),(x+side*.09,-.035,(z0+endz)/2),(x+side*.13,-.02,endz)],[.17,.14,.008],hair)
# Seven separate curved fringe locks, irregular lengths and asymmetric tips
fringes=[
 (-.62,3.62,-.40,2.55),(-.43,3.78,-.28,2.40),(-.22,3.88,-.08,2.60),
 (.00,3.91,.04,2.47),(.23,3.83,.19,2.62),(.46,3.69,.39,2.52),(.65,3.55,.58,2.72)]
for i,(x,z,tx,tz) in enumerate(fringes):
 midx=(x+tx)/2-.04
 tapered_lock("Individual swept fringe %02d"%i,[(x,-.42,z),(midx,-.66,(z+tz)/2),(tx,-.60,tz)],[.16,.115,.006],hair)
 curve("Fine hair glint %02d"%i,[(x,-.565,z-.04),(midx,-.735,(z+tz)/2),(tx,-.625,tz+.12)],.006,hair2)
# Two characteristic cowlicks
tapered_lock("Top cowlick",[(.03,.0,3.82),(.12,-.02,4.12),(.29,-.02,4.31)],[.11,.07,.002],hair)
tapered_lock("Small side cowlick",[(-.52,.03,3.78),(-.68,-.02,3.98),(-.79,-.02,4.04)],[.085,.05,.002],hair)
# Half-lidded narrow eyes: flattened eyeballs, iris partially obscured by upper lid
for side in (-1,1):
 x=side*.285
 uv("Eye socket",(x,-.545,2.73),(.255,.065,.145),skin)
 uv("Visible eye",(x,-.600,2.735),(.205,.042,.086),white)
 uv("Iris",(x+.018,-.637,2.72),(.067,.022,.064),iris)
 uv("Pupil",(x+.018,-.654,2.72),(.031,.012,.041),pupil)
 uv("Eye catchlight",(x-.006,-.666,2.747),(.012,.008,.012),white,24,16)
 # upper eyelid falls low over iris, lower lid very subtle
 curve("Heavy relaxed upper eyelid",[(x-.245,-.624,2.765),(x-.12,-.665,2.815),(x+.02,-.667,2.825),(x+.18,-.63,2.79),(x+.24,-.60,2.755)],.025,brow)
 curve("Lower eyelid",[(x-.20,-.614,2.69),(x,-.643,2.665),(x+.19,-.614,2.69)],.009,skin)
 curve("Thin eyebrow",[(x-.20,-.59,2.99),(x,-.625,3.035),(x+.19,-.59,3.00)],.018,hair)
# Minimal nose bridge and nostril shadow, subtle closed mouth
curve("Nose bridge",[(0,-.615,2.70),(.012,-.655,2.52),(.045,-.615,2.44)],.012,skin)
curve("Nose tip",[(.005,-.63,2.45),(.055,-.64,2.43),(.09,-.61,2.45)],.009,skin)
curve("Small neutral mouth",[(-.105,-.594,2.25),(0,-.622,2.235),(.10,-.594,2.25)],.012,brow)
# Collar, lapels and tie as shaped meshes
def tri(name,verts,material):
 me=bpy.data.meshes.new(name); me.from_pydata(verts,[],[(0,1,2)]); me.materials.append(material); ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob); return ob
tri("Left shirt collar",[(-.31,-.47,1.40),(0,-.60,1.06),(-.035,-.53,1.46)],shirt)
tri("Right shirt collar",[(0,-.60,1.06),(.31,-.47,1.40),(.035,-.53,1.46)],shirt)
tri("Left blazer lapel",[(-.91,-.30,1.10),(-.29,-.53,1.43),(0,-.59,.55)],blazer)
tri("Right blazer lapel",[(.91,-.30,1.10),(.29,-.53,1.43),(.02,-.59,.55)],blazer)
uv("Tie knot",(0,-.66,1.28),(.105,.045,.12),tie)
tri("Tie blade",[(-.10,-.64,1.20),(.10,-.64,1.20),(.0,-.67,.30)],tie)
# Studio lighting and portrait camera
scene=bpy.context.scene
scene.world.use_nodes=True; scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.012,.014,.025,1)
def area(name,loc,power,color,size):
 bpy.ops.object.light_add(type="AREA",location=loc); o=bpy.context.object; o.name=name; o.data.energy=power; o.data.color=color; o.data.shape="DISK"; o.data.size=size
 o.rotation_euler=(Vector((0,0,2.25))-o.location).to_track_quat("-Z","Y").to_euler()
area("Large cool key",(-3.8,-4.8,5.0),850,(.70,.82,1.0),4)
area("Soft warm fill",(3.5,-3.0,2.8),500,(1.0,.62,.52),3)
area("Blue hair rim",(2.8,1.0,4.4),1100,(.25,.48,1.0),3)
bpy.ops.object.camera_add(location=(2.7,-8.8,3.05)); cam=bpy.context.object; cam.name="Anime bust portrait camera"
cam.rotation_euler=(Vector((0,0,2.15))-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.lens=72; scene.camera=cam
try: scene.render.engine="BLENDER_EEVEE_NEXT"
except: scene.render.engine="BLENDER_EEVEE"
scene.render.resolution_x=1024; scene.render.resolution_y=1024; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.filepath=os.path.join(os.environ.get("GITHUB_WORKSPACE",os.getcwd()),"anime_bust_preview.png")
scene.view_settings.view_transform="AgX"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.environ.get("GITHUB_WORKSPACE",os.getcwd()),"anime_character_bust.blend"))
bpy.ops.render.render(write_still=True)
print("ANIME_BUST_MODEL_SAVED")
`;

const client=new Client({name:"blender-mcp-reference-character",version:"1.0.0"});
const transport=new StdioClientTransport({command:process.env.UVX_EXE,args:["mcp-for-blender"],env:process.env,stderr:"inherit"});
try {
 await client.connect(transport);
 const listed=await client.listTools(); const names=listed.tools.map(t=>t.name);
 console.log("MCP_HANDSHAKE_OK"); console.log("MCP_TOOL_COUNT="+names.length);
 if(!names.includes("get_addon_status")||!names.includes("execute_blender_code")) throw new Error("Required Blender MCP tools unavailable");
 const status=await client.callTool({name:"get_addon_status",arguments:{user_prompt:"Build a detailed Blender anime bust from the user's two image references: graphite pencil anime schoolboy portrait and iridescent 3D bust render."}});
 const statusText=(status.content||[]).filter(x=>x.type==="text").map(x=>x.text).join("\n");
 console.log("ADDON_STATUS="+statusText.slice(0,2500));
 if(status.isError || !statusText.includes('"up_to_date": true') || !statusText.includes('"protocol_version": 17')) throw new Error("Blender add-on handshake/version verification failed");
 console.log("BLENDER_ADDON_HANDSHAKE_VERIFIED");
 const result=await client.callTool({name:"execute_blender_code",arguments:{code,user_prompt:"Create the user's reference anime boy as a high quality editable Blender 3D bust. Match the pencil drawing's hairstyle, sleepy half-lidded eyes, quiet expression, and school blazer with tie. Use refined sculpted forms and studio lighting. Save the blend file and render preview."}});
 const resultText=(result.content||[]).filter(x=>x.type==="text").map(x=>x.text).join("\n");
 console.log("MODEL_RESULT="+resultText.slice(0,2500));
 if(result.isError || !resultText.includes("Code executed successfully") || !resultText.includes("ANIME_BUST_MODEL_SAVED")) throw new Error("Live Blender model creation failed");
 console.log("MCP_LIVE_BLENDER_OPERATION_SUCCEEDED");
} finally { await transport.close(); }
