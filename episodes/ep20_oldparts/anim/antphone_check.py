# 20本目 本番の点検：頭にのせたスマホを、まるロボのアンテナの棒が突き抜けていないかを数える
#   blender -b --factory-startup --python antphone_check.py -- <カット>
#   出力：「ANTPHONE <カット> <突き抜けたコマ数> <いちばん近い距離 m>」（棒とスマホの板の当たりを、1/8 秒ごとに BVH で調べる）
#   本物の体（PC）のアンテナの寸法は、代わりの体と同じ（2026-12-05、B06e_maru_log.json で比べた）ので、こちらで数えられる
import bpy, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
name = sys.argv[sys.argv.index("--") + 1]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [name, "/tmp/antph_" + name, "--track"]
g = {"__name__": "__main__", "__file__": os.path.join(HERE, "scenes20.py")}
exec(open(os.path.join(HERE, "scenes20.py"), encoding="utf-8").read(), g)
sc = bpy.context.scene; FPS = sc.render.fps
rods = [o for o in sc.objects if o.type == "MESH" and ("Antenna rod" in o.name or "Antenna stem" in o.name)]
phones = [o for o in sc.objects if o.type == "MESH" and any(s.material and s.material.name.startswith("ph_body") for s in o.material_slots)]
bad, dmin = 0, 99.0
for k in range(sc.frame_start, sc.frame_end + 1, max(1, FPS // 8)):
    sc.frame_set(k); dg = bpy.context.evaluated_depsgraph_get()
    for r in rods:
        if r.hide_render: continue
        re_ = r.evaluated_get(dg); rm = re_.to_mesh(); vs = [r.matrix_world @ v.co for v in rm.vertices]; re_.to_mesh_clear()
        zs = sorted(vs, key=lambda v: v.z); a, b = zs[0], zs[-1]
        for p in phones:
            if p.hide_render: continue
            pe = p.evaluated_get(dg); pm = pe.to_mesh()
            bvh = BVHTree.FromPolygons([p.matrix_world @ v.co for v in pm.vertices], [tuple(f.vertices) for f in pm.polygons]); pe.to_mesh_clear()
            if (p.matrix_world.translation - a).length > 1.5: continue
            dv = b - a; hit = bvh.ray_cast(a, dv.normalized(), dv.length)
            if hit[0] is not None: bad += 1
            for t in (i / 20 for i in range(21)):
                q = bvh.find_nearest(a + dv * t)
                if q[0] is not None: dmin = min(dmin, q[3])
print("ANTPHONE", name, bad, "%.3f" % dmin, "棒", len(rods), "スマホの板", len(phones))
