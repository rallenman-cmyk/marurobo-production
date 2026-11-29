# 仮のまるロボ（白い球・青緑の目・足2つ）が5秒歩く場面。Blender で描く
import bpy, sys, math, time
a = sys.argv[sys.argv.index("--")+1:]
out, eng, W, H, spp, fr = a[0], a[1], int(a[2]), int(a[3]), int(a[4]), a[5]
f0, f1 = map(int, fr.split(":"))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24
def mat(n, c, emit=0, rough=0.35):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = emit
    return m
bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.object; fl.data.materials.append(mat("floor", (0.55, 0.6, 0.66), rough=0.8))
bpy.ops.object.empty_add(); root = bpy.context.object
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=64, ring_count=32); body = bpy.context.object
body.data.materials.append(mat("white", (0.92, 0.92, 0.9))); bpy.ops.object.shade_smooth(); body.parent = root; body.location = (0, 0, 0.62)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, segments=48, ring_count=24); lens = bpy.context.object
lens.data.materials.append(mat("lens", (0.05, 0.75, 0.7), emit=3, rough=0.1)); bpy.ops.object.shade_smooth()
lens.parent = body; lens.location = (0, -0.42, 0.05); lens.scale = (1, 0.45, 1)
feet = []
for s in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13); ft = bpy.context.object; ft.scale = (1, 1.5, 0.6)
    ft.data.materials.append(mat("shoe", (0.2, 0.22, 0.26))); bpy.ops.object.shade_smooth(); ft.parent = root; feet.append((s, ft))
bpy.ops.object.light_add(type="SUN"); sun = bpy.context.object; sun.data.energy = 3.5; sun.data.angle = 0.1
sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(30))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.68, 0.76, 0.84, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
bpy.ops.object.camera_add(location=(2.6, -3.6, 1.5)); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 35
tr = cam.constraints.new("TRACK_TO"); bpy.ops.object.empty_add(location=(0, 0.3, 0.55)); tgt = bpy.context.object; tr.target = tgt
for f in range(1, 121):   # 歩く：前へ・上下・左右の揺れ・足を交互に上げる
    t = (f-1)/24; ph = t*2*math.pi*1.6
    root.location = (0, -t*0.35, 0); root.keyframe_insert("location", frame=f)
    body.location = (0, 0, 0.62+0.045*abs(math.sin(ph))); body.rotation_euler = (0, math.radians(5)*math.sin(ph), 0)
    body.keyframe_insert("location", frame=f); body.keyframe_insert("rotation_euler", frame=f)
    for s, ft in feet:
        lift = max(0, math.sin(ph + (0 if s < 0 else math.pi)))*0.07
        ft.location = (0.2*s, 0.08*math.sin(ph+(0 if s<0 else math.pi)), 0.08+lift); ft.keyframe_insert("location", frame=f)
r = sc.render; r.resolution_x, r.resolution_y = W, H; r.resolution_percentage = 100
if eng == "eevee":
    r.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = spp; sc.eevee.use_shadows = True
elif eng == "cycles":
    r.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.device = "CPU"; sc.cycles.use_denoising = True
else:
    r.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"; sc.display.shading.show_shadows = True
sc.frame_start, sc.frame_end = f0, f1; r.filepath = out + "/f_"; r.image_settings.file_format = "PNG"
if eng == "gltf":
    bpy.ops.export_scene.gltf(filepath=out + "/scene.glb", export_animations=True, export_force_sampling=True, export_lights=True, export_cameras=True); sys.exit(0)
t0 = time.time(); bpy.ops.render.render(animation=True)
print("TIME_PER_FRAME %.3f" % ((time.time()-t0)/(f1-f0+1)))
