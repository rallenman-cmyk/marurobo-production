# 20本目 v1 の点検：まるロボの体の前と、昔のスイッチ（筒）の前の面のすき間を、コマごとに測る（「そっとさわる」が 2 cm 足りなかった）
#   TEX20=<絵> blender -b --factory-startup --python probe_touch.py --
import bpy, sys, os
from mathutils import Vector
HERE = "/home/user/marurobo-production/episodes/ep20_oldparts/anim"
sys.argv = sys.argv[:sys.argv.index("--") + 1] + ["B04f", "/tmp/x", "--track"]
g = {"__name__": "__main__", "__file__": os.path.join(HERE, "scenes20.py")}
exec(open(os.path.join(HERE, "scenes20.py"), encoding="utf-8").read(), g)
sc = bpy.context.scene; PL = g["PL"]
tb = bpy.data.objects["tube1"]
M = g["MARU_ALL"][0]; top = M.h.parent
fps = sc.render.fps; t0 = g.get("CLIP_T0", None)
print("frame_start", sc.frame_start, sc.frame_end, "T_TOUCH", PL.T_TOUCH)
for f in range(sc.frame_start, sc.frame_end + 1, 3):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    tys = []
    for o in [tb] + list(tb.children_recursive):
        if o.type != "MESH": continue
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        tys += [(oe.matrix_world @ v.co) for v in me.vertices]; oe.to_mesh_clear()
    tymin = min(v.y for v in tys); tztop = max(v.z for v in tys)
    best = -9; bz = 0
    for o in [top] + list(top.children_recursive):
        if o.type != "MESH" or o.hide_render: continue
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            if w.z < tztop and abs(w.x) < 0.06 and w.y > best: best, bz = w.y, w.z
        oe.to_mesh_clear()
    print("F %d  maru_front %.3f (z %.2f)  tube_front %.3f  top %.3f  gap %.3f" % (f, best, bz, tymin, tztop, tymin - best))
