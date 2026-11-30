# 指定した材質の物が、カットの中でカメラに映るか（0.25 秒ごとに、その物の頂点の一部へ光線を飛ばし、さえぎられずに当たるか）
#   blender -b --factory-startup --python seen_mats.py -- <カット> <材質の頭の名前,…>
#   出力：「SEEN <カット> <材質> <映るコマの数>/<見たコマの数>」
import bpy, sys, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
_a = sys.argv[sys.argv.index("--") + 1:]
name = _a[0]; MATS = _a[1].split(",")
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [name, "/tmp/seen_" + name, "--track"]
g = {"__name__": "__main__", "__file__": os.path.join(HERE, "scenes.py")}
exec(open(os.path.join(HERE, "scenes.py"), encoding="utf-8").read(), g)
sc = bpy.context.scene; FPS = sc.render.fps; cam = sc.camera
objs = {m: [o for o in bpy.data.objects if o.type == "MESH" and any(s.material and s.material.name.startswith(m) for s in o.material_slots)] for m in MATS}
cnt = {m: 0 for m in MATS}; tot = 0
for fr in range(sc.frame_start, sc.frame_end + 1, max(1, FPS // 4)):
    sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); co = cam.matrix_world.translation; tot += 1
    for m, os_ in objs.items():
        hit_any = False
        for o in os_:
            if o.hide_render: continue
            oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
            vs = [mw @ v.co for v in me.vertices]; oe.to_mesh_clear()
            for P in vs[::max(1, len(vs) // 40)]:
                q = world_to_camera_view(sc, cam, P)
                if not (0 <= q.x <= 1 and 0 <= q.y <= 1 and q.z > 0): continue
                d = P - co; h, loc, n, i, ob, mx = sc.ray_cast(dg, co, d.normalized(), distance=d.length + 0.01)
                if h and ob is not None and ob.name == o.name: hit_any = True; break
            if hit_any: break
        cnt[m] += hit_any
for m in MATS: print("SEEN %s %s %d/%d" % (name, m, cnt[m], tot))
