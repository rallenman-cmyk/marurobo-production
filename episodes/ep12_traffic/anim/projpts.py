# 12本目 v5 の点検：世界の点（x,y,z）が、そのカットの画面のどこに映るかを出す（札を付ける印の置き場所を決めるため。左下 0,0〜右上 1,1）
#   blender -b --factory-startup --python projpts.py -- <カット> <秒> "x,y,z;x,y,z;..."
import bpy, sys, os
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
_a = sys.argv[sys.argv.index("--") + 1:]
name, tt, raw = _a[0], float(_a[1]), _a[2].split(";")   # 「own」と書くと、その秒の自分の点（舞台の STAGE["own_pt"]。6章の b_side は車の真上）
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [name, "/tmp/projpts_" + name, "--track"]
g = {"__name__": "__main__", "__file__": os.path.join(HERE, "scenes.py")}
exec(open(os.path.join(HERE, "scenes.py"), encoding="utf-8").read(), g)
sc = bpy.context.scene; t0 = g["CLIPS"][name][1]
sc.frame_set(max(sc.frame_start, round((tt - t0) * sc.render.fps)))
pts = [list(g["STAGE"].get("own_pt", g["own_pt3"])(tt)) if r.strip() == "own" else [float(v) for v in r.split(",")] for r in raw]
for p in pts:
    q = world_to_camera_view(sc, sc.camera, Vector(p))
    print("PROJ %s → 画面 %.2f %.2f 距離 %.1f" % (p, q.x, q.y, q.z))
