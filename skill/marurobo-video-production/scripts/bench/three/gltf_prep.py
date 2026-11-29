# Three.js へ移す前の下ごしらえ（pc_out.py の MARU_PEEK から呼ぶ。sc・_os・_bpy は呼ぶ側のもの）
#  1. 模様を計算で作っている材質（木目・壁紙など）は、物ごとに絵へ焼いて、その絵を貼った材質に替える（glTF に模様が入るように）
#  2. glTF に入らない動き（見える・見えない、材質の値、スマホの画面の切り替え、ピントの位置）を、コマごとの表 extra.json に書く
#  3. 光（面の光は glTF に入らない）と空の色を lights.json に書く
import bpy, json, os, shutil, mathutils
OUTD = os.path.dirname(_os.environ["MARU_GLTF"]); os.makedirs(OUTD, exist_ok=True)
F0, F1 = sc.frame_start, sc.frame_end
vis = [o for o in sc.objects if o.type == "MESH"]


def is_proc(m):
    return m and m.use_nodes and any(n.type.startswith("TEX_") and n.type != "TEX_IMAGE" for n in m.node_tree.nodes)


# ---- 1. 模様を絵に焼く
sc.cycles.samples = 8; sc.cycles.device = "CPU"
done = 0
for o in vis:
    slots = [s for s in o.material_slots if is_proc(s.material)]
    if not slots or o.hide_render: continue
    if not o.data.uv_layers:
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode="OBJECT")
    img = bpy.data.images.new("bake_" + o.name, 1024, 1024)
    for s in slots:
        m = s.material.copy(); s.material = m
        nt = m.node_tree; tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img
        for n in nt.nodes: n.select = False
        tn.select = True; nt.nodes.active = tn
    for x in sc.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=4)
    for s in slots:
        nt = s.material.node_tree; tn = [n for n in nt.nodes if n.type == "TEX_IMAGE" and n.image == img][0]
        b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]
        if b:
            for l in list(b[0].inputs["Base Color"].links): nt.links.remove(l)
            for l in list(b[0].inputs["Normal"].links): nt.links.remove(l)
            nt.links.new(tn.outputs["Color"], b[0].inputs["Base Color"])
    img.filepath_raw = os.path.join(OUTD, img.name + ".png"); img.file_format = "PNG"; img.save()
    done += 1
print("BAKED", done)

# ---- 2. glTF に入らない動き
ex = dict(f0=F0, f1=F1, fps=sc.render.fps, hide={}, mat={}, screens=[], focus=None)
anim_hide = [o for o in sc.objects if o.animation_data and o.animation_data.action and any(fc.data_path == "hide_render" for fc in o.animation_data.action.fcurves)]
anim_mats = [m for m in bpy.data.materials if m.use_nodes and m.node_tree.animation_data and m.node_tree.animation_data.action]
cam = sc.camera; fo = cam.data.dof.focus_object
for m in anim_mats:
    if m.name.startswith("ph_seq"):
        nt = m.node_tree; imgs = []
        for n in nt.nodes:
            if n.type == "TEX_IMAGE" and n.image:
                src = bpy.path.abspath(n.image.filepath); dst = os.path.join(OUTD, os.path.basename(src))
                if os.path.exists(src): shutil.copy(src, dst)
                imgs.append(os.path.basename(src))
        users = [o.name for o in vis if any(s.material == m for s in o.material_slots)]
        mixes = [n for n in nt.nodes if n.type == "MIX"]
        ex["screens"].append(dict(mat=m.name, objects=users, images=imgs, n_mix=len(mixes), fac=[]))
    else:
        ex["mat"][m.name] = dict(emit=[], alpha=[])
for fr in range(F0, F1 + 1):
    sc.frame_set(fr)
    for o in anim_hide: ex["hide"].setdefault(o.name, []).append(1 if o.hide_render else 0)
    for m in anim_mats:
        nt = m.node_tree
        if m.name.startswith("ph_seq"):
            e_ = [x for x in ex["screens"] if x["mat"] == m.name][0]
            e_["fac"].append([round(n.inputs["Factor"].default_value, 3) for n in nt.nodes if n.type == "MIX"])
        else:
            b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]
            if b:
                ex["mat"][m.name]["emit"].append(round(b[0].inputs["Emission Strength"].default_value, 3))
                ex["mat"][m.name]["alpha"].append(round(b[0].inputs["Alpha"].default_value, 3))
    if fo:
        p = fo.matrix_world.translation; c = cam.matrix_world.translation
        ex.setdefault("focus_d", []).append(round((p - c).length, 4))
ex["fstop"] = cam.data.dof.aperture_fstop if cam.data.dof.use_dof else 0
ex["sensor"] = cam.data.sensor_width
json.dump(ex, open(os.path.join(OUTD, "extra.json"), "w"))
print("EXTRA hide=%d mats=%d screens=%d" % (len(ex["hide"]), len(ex["mat"]), len(ex["screens"])))
sc.frame_set(F0)

# ---- 3. 光と空
L = []
for o in sc.objects:
    if o.type == "LIGHT" and not o.hide_render:
        m = o.matrix_world; p = m.translation; d = m.to_3x3() @ mathutils.Vector((0, 0, -1))
        L.append(dict(name=o.name, type=o.data.type, energy=o.data.energy, color=list(o.data.color), size=getattr(o.data, "size", 0), shadow_soft=getattr(o.data, "shadow_soft_size", 0), angle=getattr(o.data, "angle", 0), pos=[p.x, p.z, -p.y], dir=[d.x, d.z, -d.y]))
bg = [n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"][0]
json.dump(dict(lights=L, world=list(bg.inputs[0].default_value)[:3], world_strength=bg.inputs[1].default_value), open(os.path.join(OUTD, "lights.json"), "w"))
for o in sc.objects: o.select_set(False)
