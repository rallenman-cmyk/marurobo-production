# 20本目 7章（確認役 v8 の 4）：抱えるスマホの場所を数で見る。まるロボの胴のまん中・体の前のはし・スマホのいちばん低い所・体とのすき間を、時刻ごとに出す
#   blender -b --factory-startup --python probe7.py -- <カット> <秒,秒,…>
import bpy, sys, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
_a = sys.argv[sys.argv.index("--") + 1:]
name = _a[0]; TS = [float(x) for x in _a[1].split(",")]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [name, "/tmp/probe_" + name, "--track"]
g = {"__name__": "__main__", "__file__": os.path.join(HERE, "scenes20.py")}
exec(open(os.path.join(HERE, "scenes20.py"), encoding="utf-8").read(), g)
sc = bpy.context.scene; TR = g["TRACK"]; FPS = sc.render.fps; T0 = g["CLOCK"]["T0"]
top = TR["maru"][0]
while top.parent is not None: top = top.parent
ms = [o for o in [top] + list(top.children_recursive) if o.type == "MESH"]
_ph = TR["phone7_scr"][0]
ph = [o for o in [_ph] + list(_ph.children_recursive) if o.type == "MESH" and any(sl.material and sl.material.name.startswith("ph_body") for sl in o.material_slots)]   # 抱えるスマホだけ
tor = g["_M_"][0].torso
for t in TS:
    sc.frame_set(round((t - T0) * FPS))
    c = tor.matrix_world.translation
    pts = [m.matrix_world @ v.co for m in ms if not m.hide_render for v in m.data.vertices]
    pp = [o.matrix_world @ Vector(b) for o in ph for b in o.bound_box]
    pc = sum(pp, Vector()) / max(1, len(pp))
    ins = 0; gap = 9.0
    for o in ph:
        inv = o.matrix_world.inverted(); sz = o.matrix_world.to_scale()
        lo = Vector([min(q[i] for q in o.bound_box) for i in range(3)]); hi = Vector([max(q[i] for q in o.bound_box) for i in range(3)])
        for p in pts:
            lp = inv @ p
            if all(lo[i] < lp[i] < hi[i] for i in range(3)): ins += 1; continue
            gap = min(gap, Vector([max(lo[i] - lp[i], 0, lp[i] - hi[i]) * sz[i] for i in range(3)]).length)
    print("PROBE t%.2f torso(%.3f %.3f %.3f) body_z(%.3f..%.3f) body_y(%.3f..%.3f) phone_c(%.3f %.3f %.3f) phone_z(%.3f..%.3f) in=%d gap=%.3f" % (
        t, c.x, c.y, c.z, min(p.z for p in pts), max(p.z for p in pts), min(p.y for p in pts), max(p.y for p in pts), pc.x, pc.y, pc.z, min(p.z for p in pp), max(p.z for p in pp), ins, gap))
