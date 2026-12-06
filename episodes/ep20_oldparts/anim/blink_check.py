# 20本目 v9 のコメント「一瞬変な赤い棒3本映るのやめて」から：カットの頭の 0.5 秒の間に消える物・カットの終わりの 0.5 秒の間に出る物で、
#   そのコマにカメラに映っている物を数える（映っている時間が短く「一瞬だけ映る」になる。赤い棒は、次のカットの頭に 0.15 秒だけ映った）
#   2 つ目（v9 のあとの点検で足した）：材質の値（スマホの画面の絵の替わり・光の強さ）が 2 コマ以内に大きく替わる所が、カットの頭・終わりの 0.5 秒にあり、その材質の物が映っているときも数える（「MAT」）
#   blender -b --factory-startup --python blink_check.py -- <カット>
#   出力：「BLINK 物 頭／終わり 映る秒」と、最後に「BLINK <カット> <数>」。カットの使われる範囲は clips.json の切り替わり（3 つ目の値）から次のカットの切り替わりまで
import bpy, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
name = sys.argv[sys.argv.index("--") + 1]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [name, "/tmp/blink_" + name, "--track"]
g = {"__name__": "__main__", "__file__": os.path.join(HERE, "scenes20.py")}
exec(open(os.path.join(HERE, "scenes20.py"), encoding="utf-8").read(), g)
sc = bpy.context.scene; FPS = sc.render.fps; cam = sc.camera
CL = json.load(open(os.path.join(HERE, "clips.json")))
t0c = CL[name][0]
sw = sorted(v[2] for k, v in CL.items() if not k.startswith("P"))
a = CL[name][2]; nxt = [x for x in sw if x > a + 1e-3]; b = min(nxt[0], CL[name][1]) if nxt else CL[name][1]
if name.startswith("P"): a, b = CL[name][0], CL[name][1]
fa, fb = round((a - t0c) * FPS), round((b - t0c) * FPS)
def seen(o, k):
    sc.frame_set(k)
    if o.hide_render: return False
    dg = bpy.context.evaluated_depsgraph_get(); co = cam.matrix_world.translation
    c = o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)
    q = world_to_camera_view(sc, cam, c)
    if not (0 <= q.x <= 1 and 0 <= q.y <= 1 and q.z > 0): return False
    d = c - co; hit, loc, nrm, idx, ob, mx = sc.ray_cast(dg, co, d.normalized(), distance=d.length + 0.05)
    return (not hit) or ob is None or ob.name == o.name or (loc - co).length > d.length - 0.3
n = 0
for o in sc.objects:
    if o.type not in ("MESH", "CURVE") or not o.animation_data or not o.animation_data.action: continue
    fc = o.animation_data.action.fcurves.find("hide_render")
    if not fc: continue
    for kp in fc.keyframe_points:
        k = int(round(kp.co[0])); v = kp.co[1]
        prev = fc.evaluate(k - 1)
        if v > 0.5 and prev < 0.5 and fa < k <= fa + round(0.5 * FPS) and seen(o, fa):                  # 頭のすぐあとに消える
            n += 1; print("BLINK %s 頭 %.2f秒だけ映って消える" % (o.name, (k - fa) / FPS))
        if v < 0.5 and prev > 0.5 and fb - round(0.5 * FPS) <= k < fb and seen(o, min(fb - 1, k + 1)):     # 終わりの直前に出る
            n += 1; print("BLINK %s 終わり %.2f秒だけ出て切り替わる" % (o.name, (fb - k) / FPS))
users = {}
for o in sc.objects:
    if o.type == "MESH":
        for m_ in o.data.materials:
            if m_: users.setdefault(m_.name, []).append(o)
W = round(0.5 * FPS)
for m_ in bpy.data.materials:
    ad = m_.node_tree.animation_data if m_.node_tree else None
    if not ad or not ad.action: continue
    for fc in ad.action.fcurves:
        ks = sorted((kp.co[0], kp.co[1]) for kp in fc.keyframe_points)
        vals = [v for _, v in ks]; span = (max(vals) - min(vals)) if vals else 0
        steps = [k2 for (k1, v1), (k2, v2) in zip(ks, ks[1:]) if k2 - k1 <= 2.01 and span > 0 and abs(v2 - v1) >= 0.3 * span]
        for (k1, v1), (k2, v2) in zip(ks, ks[1:]):
            if k2 - k1 > 2.01 or span <= 0 or abs(v2 - v1) < 0.3 * span: continue
            if sum(1 for x in steps if abs(x - k2) <= FPS) > 1: continue   # わざと点滅させている光（1 秒の中に何度も替わる）は数えない。1 回だけ替わる物（画面の絵など）を数える
            k = int(round(k2)); where = None
            if fa < k <= fa + W: where, fr = "頭", fa
            elif fb - W <= k < fb: where, fr = "終わり", min(fb - 1, k + 1)
            if not where: continue
            vis_ = [o.name for o in users.get(m_.name, []) if seen(o, fr)]
            if vis_:
                n += 1; print("BLINK MAT %s %s %s %.2f秒 %s" % (m_.name, fc.data_path, where, (k - fa) / FPS if where == "頭" else (fb - k) / FPS, vis_[:3]))
print("BLINK", name, n)
