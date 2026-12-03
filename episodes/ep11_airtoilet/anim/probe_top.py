# 11本目：まるロボのいちばん高い点（アンテナの先まで）を時刻ごとに測る（天井にこつんと当たる高さを決める）
#   blender -b --factory-startup --python probe_top.py -- <カット> <track の名前> <秒の始め> <秒の終わり>
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
_a = sys.argv[sys.argv.index("--") + 1:]
name, tr, ta, tb = _a[0], _a[1], float(_a[2]), float(_a[3])
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [name, "/tmp/probe_" + name, "--track"]
g = {"__name__": "__main__", "__file__": os.path.join(HERE, "scenes11.py")}
exec(open(os.path.join(HERE, "scenes11.py"), encoding="utf-8").read(), g)
sc = bpy.context.scene; T0 = g["CLIPS"][name][1]
top = g["TRACK"][tr][0]
while top.parent is not None: top = top.parent
ms = [o for o in [top] + list(top.children_recursive) if o.type == "MESH"]
best = (-1, 0)
for k in range(int((ta - T0) * 24), int((tb - T0) * 24)):
    sc.frame_set(k)
    z = max((o.matrix_world @ o.data.vertices[i].co).z for o in ms for i in range(0, len(o.data.vertices), 5))
    if z > best[0]: best = (z, T0 + k / 24)
print("PROBE_TOP %.3f m  %.2f 秒" % best)
