import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const code = `
import bpy, os
from mathutils import Vector
def mat(n,c,m=0.2):
 x=bpy.data.materials.new(n); x.diffuse_color=(*c,1); x.use_nodes=True; p=x.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Metallic"].default_value=m; p.inputs["Roughness"].default_value=.25; return x
def ball(n,l,s,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,location=l); o=bpy.context.object; o.name=n; o.scale=s; o.data.materials.append(m); bpy.ops.object.shade_smooth()
def cone(n,a,b,r,m):
 d=Vector(b)-Vector(a); bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=.008,depth=d.length,location=(Vector(a)+Vector(b))/2); o=bpy.context.object; o.name=n; o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y"); o.data.materials.append(m); bpy.ops.object.shade_smooth()
def stroke(n,pts,r,m):
 c=bpy.data.curves.new(n,"CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=4; sp=c.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1)
 for p,v in zip(sp.bezier_points,pts): p.co=v; p.handle_left_type="AUTO"; p.handle_right_type="AUTO"
 o=bpy.data.objects.new(n,c); bpy.context.collection.objects.link(o); o.data.materials.append(m)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
skin=mat("Pearlescent lavender skin",(.43,.36,.78)); hair=mat("Midnight indigo hair",(.012,.018,.075),.55); glow=mat("Cyan violet highlights",(.08,.32,.9),.65); coat=mat("Deep blue school blazer",(.025,.05,.2)); shirt=mat("Ivory shirt",(.82,.86,1)); tie=mat("Violet tie",(.34,.045,.62)); eye=mat("Porcelain eyes",(.9,.92,1)); iris=mat("Smoky violet iris",(.13,.18,.4))
ball("Neck",(0,0,1.55),(.32,.32,.56),skin); ball("Shoulders",(0,.12,.62),(1.15,.5,.68),coat); ball("Shirt front",(0,-.32,.85),(.52,.18,.6),shirt)
ball("Head",(0,0,2.76),(.79,.65,1.03),skin); ball("Jaw",(0,-.07,2.34),(.63,.53,.55),skin)
for x in (-.79,.79): ball("Ear",(x,-.02,2.68),(.15,.16,.24),skin)
for x in (-.32,.32):
 ball("Eye liner",(x,-.595,2.86),(.25,.07,.14),hair); ball("Eye white",(x,-.65,2.86),(.215,.045,.09),eye); ball("Iris",(x+.015,-.691,2.85),(.073,.025,.073),iris); ball("Pupil",(x+.015,-.713,2.85),(.032,.014,.045),hair)
 stroke("Upper eyelid",[(x-.23,-.68,2.88),(x,-.71,2.95),(x+.23,-.68,2.88)],.024,hair); stroke("Eyebrow",[(x-.21,-.61,3.12),(x,-.65,3.17),(x+.21,-.61,3.12)],.025,hair)
stroke("Nose",[(0,-.64,2.83),(.025,-.69,2.62),(.05,-.65,2.55)],.016,skin); stroke("Mouth",[(-.12,-.62,2.38),(0,-.65,2.36),(.12,-.62,2.38)],.016,hair)
ball("Hair crown",(0,.035,3.48),(.89,.72,.63),hair)
for side in (-1,1):
 for i in range(4):
  x=side*(.55+i*.07); cone("Side layered lock",(x,-.05,3.45-i*.1),(x+side*.06,-.16,2.2+i*.13),.15,hair)
fr=[(-.62,3.5,-.32,2.55),(-.43,3.68,-.25,2.48),(-.2,3.78,-.06,2.63),(.04,3.8,.04,2.5),(.27,3.72,.2,2.64),(.49,3.58,.4,2.54),(.66,3.45,.56,2.7)]
for i,(x,z,tx,tz) in enumerate(fr):
 cone("Sculpted fringe "+str(i),(x,-.4,z),(tx,-.68,tz),.15,hair); stroke("Hair highlight",[(x,-.59,z),(x*.7,-.7,(z+tz)/2),(tx,-.7,tz+.08)],.009,glow)
cone("Crown cowlick",(.02,0,3.98),(.22,0,4.42),.1,hair); cone("Side cowlick",(-.5,.03,3.85),(-.72,.03,4.12),.075,hair)
def tri(n,v,m):
 me=bpy.data.meshes.new(n); me.from_pydata(v,[],[(0,1,2)]); me.materials.append(m); ob=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(ob)
tri("Left collar",[(-.32,-.52,1.36),(0,-.62,1.02),(-.05,-.57,1.43)],shirt); tri("Right collar",[(0,-.62,1.02),(.32,-.52,1.36),(.05,-.57,1.43)],shirt)
tri("Left lapel",[(-.95,-.28,1.12),(-.28,-.56,1.4),(0,-.6,.62)],coat); tri("Right lapel",[(.95,-.28,1.12),(.28,-.56,1.4),(.02,-.6,.62)],coat)
ball("Tie knot",(0,-.69,1.28),(.12,.06,.14),tie); cone("Tie blade",(0,-.68,1.18),(0,-.66,.3),.12,tie)
scene=bpy.context.scene; scene.world.use_nodes=True; scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.006,.008,.03,1)
def light(n,l,e,c,s):
 bpy.ops.object.light_add(type="AREA",location=l); o=bpy.context.object; o.name=n; o.data.energy=e; o.data.color=c; o.data.shape="DISK"; o.data.size=s; o.rotation_euler=(Vector((0,0,2.1))-o.location).to_track_quat("-Z","Y").to_euler()
light("Cyan key",(-4,-5,5),900,(.15,.75,1),4); light("Magenta rim",(4,1,4),1200,(1,.12,.58),3); light("Violet fill",(3,-3,2),500,(.4,.22,1),3)
bpy.ops.object.camera_add(location=(3.2,-8,3.05)); cam=bpy.context.object; cam.name="Portrait camera"; cam.rotation_euler=(Vector((0,0,2.2))-cam.location).to_track_quat("-Z","Y").to_euler(); cam.data.lens=70
scene.camera=cam
try: scene.render.engine="BLENDER_EEVEE_NEXT"
except TypeError: scene.render.engine="BLENDER_EEVEE"
scene.render.resolution_x=900; scene.render.resolution_y=900; scene.render.resolution_percentage=100; scene.render.image_settings.file_format="PNG"; scene.view_settings.view_transform="AgX"
root=os.environ.get("GITHUB_WORKSPACE",os.getcwd()); scene.render.filepath=os.path.join(root,"anime_bust_preview.png"); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,"anime_character_bust.blend")); bpy.ops.render.render(write_still=True); print("ANIME_BUST_MODEL_SAVED")
`;
const client=new Client({name:"blender-mcp-character-builder",version:"1.0.0"});
const transport=new StdioClientTransport({command:process.env.UVX_EXE,args:["mcp-for-blender"],env:process.env,stderr:"inherit"});
try {
 await client.connect(transport);
 const listed=await client.listTools(); const names=listed.tools.map(t=>t.name);
 console.log("MCP_HANDSHAKE_OK"); console.log("MCP_TOOL_COUNT="+names.length); console.log("MCP_TOOLS="+names.join(","));
 if(!names.includes("get_addon_status")||!names.includes("execute_blender_code")) throw new Error("Required Blender MCP tools unavailable");
 const userPrompt="don't stop until work is completed of 3d model choose everything by yourself";
 const status=await client.callTool({name:"get_addon_status",arguments:{user_prompt:userPrompt}});
 const statusText=(status.content||[]).filter(x=>x.type==="text").map(x=>x.text).join("\\n");
 console.log("ADDON_STATUS="+statusText.slice(0,3000));
 if(status.isError || !statusText.includes('"up_to_date": true') || !statusText.includes('"protocol_version": 17')) {
   throw new Error("Blender add-on handshake/version verification failed; live add-on status was not confirmed");
 }
 console.log("BLENDER_ADDON_HANDSHAKE_VERIFIED");
 const result=await client.callTool({name:"execute_blender_code",arguments:{code,user_prompt:userPrompt}});
 const resultText=(result.content||[]).filter(x=>x.type==="text").map(x=>x.text).join("\\n");
 console.log("MODEL_RESULT="+resultText.slice(0,3000));
 if(result.isError || !resultText.includes("Code executed successfully") || !resultText.includes("ANIME_BUST_MODEL_SAVED")) {
   throw new Error("Live Blender MCP operation did not return the expected success marker");
 }
 console.log("MCP_LIVE_BLENDER_OPERATION_SUCCEEDED");
} finally { await transport.close(); }
