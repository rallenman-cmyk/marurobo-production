# 17本目 v10 のコメント「カードが頭貫通してる」から：まるロボの頭にのせたカード（胴の子）と、まるロボの体のすき間を、0.125 秒ごとに出す。
#   カードは体の子なので、hitcheck.py（動く物どうし）でも maru_gap.py（まるロボと材質）でも、体と同じ物として数えられていなかった。
#   blender -b --factory-startup --python card_head.py -- <カット>
#   行ごとに「時刻 体の中に入ったカードの下の面の点の数（21×13 の格子） カードの下の面と、その真下の体のすき間(m)」。中の点 0・すき間 0〜5 mm が、のって見える置き方
import bpy, sys, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
_a = sys.argv[sys.argv.index("--") + 1:]
name = _a[0]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [name, "/tmp/cardhead_" + name, "--track"]
g = {"__name__": "__main__", "__file__": os.path.join(HERE, "scenes.py")}
exec(open(os.path.join(HERE, "scenes.py"), encoding="utf-8").read(), g)
sc = bpy.context.scene; TR = g["TRACK"]; FPS = sc.render.fps
top = TR["maru"][0]
while top.parent is not None: top = top.parent
allm = [o for o in [top] + list(top.children_recursive) if o.type == "MESH"]
iscard = lambda o: any(s.material and s.material.name.startswith(("cardedge", "cardface")) for s in o.material_slots)
cards = [o for o in allm if iscard(o)]; body = [o for o in allm if not iscard(o)]
print("CARDHEAD 体の形", len(body), "カードの形", len(cards))
dg = bpy.context.evaluated_depsgraph_get()
def bvh(objs):
    vs, fs = [], []
    for o in objs:
        if o.hide_render or o.hide_get(): continue
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world; n0 = len(vs)
        vs += [mw @ v.co for v in me.vertices]; fs += [[n0 + i for i in p.vertices] for p in me.polygons]; oe.to_mesh_clear()
    return BVHTree.FromPolygons(vs, fs) if fs else None
t0, t1 = sc.frame_start / FPS, sc.frame_end / FPS; t = t0; worst = 0
while t <= t1:
    sc.frame_set(int(round(t * FPS))); dg = bpy.context.evaluated_depsgraph_get()
    vis = [c for c in cards if not c.hide_render]
    if vis:
        B = bvh(body); n_in = 0; gaps = []
        for c in vis:
            # カードは角の 8 点しかない平たい箱なので、点だけ見ると、丸い頭が板のまん中を突き抜けても数えられない（最初の作りで 0 と出た）。
            #   下の面に 21×13 の格子を置き、上から下へ光を当てて、いちばん上の体の面とくらべる
            ce = c.evaluated_get(dg); mw = ce.matrix_world; bb = [Vector(v) for v in ce.bound_box]
            x0, x1 = min(v.x for v in bb), max(v.x for v in bb); y0, y1 = min(v.y for v in bb), max(v.y for v in bb); z0 = min(v.z for v in bb)
            for i in range(21):
                for j in range(13):
                    p = mw @ Vector((x0 + (x1 - x0) * i / 20, y0 + (y1 - y0) * j / 12, z0))
                    r = B.ray_cast(p + Vector((0, 0, 0.5)), Vector((0, 0, -1)), 1.0)
                    if r[0] is None: continue
                    gap = p.z - r[0].z; gaps.append(gap)
                    if gap < -0.0005: n_in += 1
        if gaps: print("CARDHEAD %.3f 中の点 %d すき間 %.4f" % (t, n_in, min(gaps)), flush=True); worst = max(worst, n_in)
    t += 0.125
print("CARDHEAD", name, "中の点の最大", worst)
