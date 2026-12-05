# 20本目：17本目の zfight_check.py を写した（場面の作りは scenes18.py）。PC に頼む前に全カットで数える（SKILL §3 17本目 v10）
# 17本目 v10 のコメント「ソファの横が点滅」「ゴミ箱の上が点滅」から：同じ平面の上で重なっている面の組（重なった面は、カメラが少し動くたびに
#   どちらが前に描かれるかが入れ替わり、点滅して見える）を探す。ソファはひじかけの箱の外の面・前の面が座面の箱と同じ所にあり、
#   ゴミ箱は中を暗く見せる円板の上の面が、円筒のふたと同じ高さだった。
#   blender -b --factory-startup --python zfight_check.py -- <カット> [見る時刻(カットの頭からの秒)=0.5]
#   出力：「ZFIGHT 物 A ／ 物 B 重なった広さ(cm²) 平面」。最後に「ZFIGHT <カット> <組の数>」。0 になるまで直す
import bpy, sys, os, math, bisect
from collections import defaultdict
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
_a = sys.argv[sys.argv.index("--") + 1:]
name = _a[0]; T_AT = float(_a[1]) if len(_a) > 1 else 0.5
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [name, "/tmp/zf_" + name, "--track"]
g = {"__name__": "__main__", "__file__": os.path.join(HERE, "scenes18.py")}
exec(open(os.path.join(HERE, "scenes18.py"), encoding="utf-8").read(), g)
sc = bpy.context.scene; FPS = sc.render.fps
sc.frame_set(sc.frame_start + int(T_AT * FPS)); dg = bpy.context.evaluated_depsgraph_get()
TOL_D, TOL_N, MIN_A = 0.0006, 0.999, 1e-4          # 平面のずれ 0.6 mm 以内・向きがそろう・1 cm² 以上
groups = defaultdict(list)
for o in bpy.data.objects:
    if o.type != "MESH" or o.hide_render: continue
    oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world; nm = mw.to_3x3().inverted().transposed()
    for p in me.polygons:
        if p.area < 1e-6: continue
        n = (nm @ p.normal).normalized(); c = mw @ p.center
        vs = [mw @ me.vertices[i].co for i in p.vertices]
        a = 0.5 * sum(((vs[i] - vs[0]).cross(vs[i + 1] - vs[0])).length for i in range(1, len(vs) - 1))
        if a < 2e-5: continue
        ax = max(range(3), key=lambda k: abs(n[k]))
        if abs(n[ax]) < TOL_N: continue                                  # 軸にそろった面だけ（箱・円筒のふた。斜めの面はまず見ない）
        key = (ax, 1 if n[ax] > 0 else -1, round(c[ax] / TOL_D))
        u, v = [k for k in range(3) if k != ax]
        groups[key].append((o.name, min(x[u] for x in vs), max(x[u] for x in vs), min(x[v] for x in vs), max(x[v] for x in vs), c[ax]))
    oe.to_mesh_clear()
pairs = defaultdict(float)
for key, fs in groups.items():
    near = fs + groups.get((key[0], key[1], key[2] + 1), [])
    # 総当たりでは大きな場面（機械 1,000 台）で 40 分をこえた → 0.25 m の区画に分け、同じ区画の面どうしだけ比べる（大きすぎる面は全部と比べる）
    CS = 0.25; cells = defaultdict(list); big = []
    for j, Bf in enumerate(near):
        i0, i1, k0, k1 = int(Bf[1] // CS), int(Bf[2] // CS), int(Bf[3] // CS), int(Bf[4] // CS)
        if (i1 - i0 + 1) * (k1 - k0 + 1) > 400: big.append(j); continue
        for iu in range(i0, i1 + 1):
            for iv in range(k0, k1 + 1): cells[(iu, iv)].append(j)
    for A in fs:
        i0, i1, k0, k1 = int(A[1] // CS), int(A[2] // CS), int(A[3] // CS), int(A[4] // CS)
        cand = set(big)
        if (i1 - i0 + 1) * (k1 - k0 + 1) > 400: cand = range(len(near))
        else:
            for iu in range(i0, i1 + 1):
                for iv in range(k0, k1 + 1): cand.update(cells.get((iu, iv), ()))
        for j in cand:
            Bf = near[j]
            if A[0] >= Bf[0] or abs(A[5] - Bf[5]) > 5e-5: continue     # ちがう物どうしだけ（名前の順で 1 回）。Cycles は 0.1 mm 離れていれば点滅しない（カードの表の絵・タイルの表）ので、0.05 mm 未満だけ
            w = min(A[2], Bf[2]) - max(A[1], Bf[1]); h = min(A[4], Bf[4]) - max(A[3], Bf[3])
            if w > 0.002 and h > 0.002:
                k_ = (A[0], Bf[0], key[0], key[1], round(A[5], 4))
                pairs[k_] = pairs.get(k_, (0.0, None))
                ar, best = pairs[k_]; cu = ((max(A[1], Bf[1]) + min(A[2], Bf[2])) / 2, (max(A[3], Bf[3]) + min(A[4], Bf[4])) / 2)
                pairs[k_] = (ar + w * h, best if best and best[2] >= w * h else (cu[0], cu[1], w * h))
# カメラから見えるか：重なった所のまん中（と、少し内側の 4 点）へ、カットの頭・まん中・終わりのコマで光線を飛ばす
cam = sc.camera; frames = [sc.frame_start + 2, (sc.frame_start + sc.frame_end) // 2, sc.frame_end - 2]
def visible(a, b, ax, sg, z, cu):
    u, v = [k for k in range(3) if k != ax]
    for fr in frames:
        sc.frame_set(fr); d2 = bpy.context.evaluated_depsgraph_get(); co = cam.matrix_world.translation
        for du, dv in ((0, 0), (0.3, 0.3), (-0.3, 0.3), (0.3, -0.3), (-0.3, -0.3)):
            pt = [0.0, 0.0, 0.0]; pt[ax] = z; pt[u] = cu[0] + du * math.sqrt(cu[2]) * 0.5; pt[v] = cu[1] + dv * math.sqrt(cu[2]) * 0.5
            P = Vector(pt); dvec = P - co
            if (dvec[ax] > 0) == (sg > 0): continue                     # 面の裏から見ている
            hit, loc, nrm, idx, ob, mx = sc.ray_cast(d2, co, dvec.normalized(), distance=dvec.length + 0.01)
            if hit and ob is not None and ob.name in (a, b) and (loc - P).length < 0.01:
                # 画面の中か
                from bpy_extras.object_utils import world_to_camera_view
                q = world_to_camera_view(sc, cam, P)
                if 0 <= q.x <= 1 and 0 <= q.y <= 1 and q.z > 0: return fr
    return None
def matn(o):
    ob = bpy.data.objects[o]; return ",".join(s_.material.name for s_ in ob.material_slots if s_.material) or "-"
n = 0
for (a, b, ax, sg, z), (ar, cu) in sorted(pairs.items(), key=lambda x: -x[1][0]):
    if ar < MIN_A: continue
    fr = visible(a, b, ax, sg, z, cu)
    if fr is None: continue
    n += 1; print("ZFIGHT %s(%s) ／ %s(%s)  %.1f cm²  %s%s %.3f  見えるコマ %d" % (a, matn(a), b, matn(b), ar * 1e4, "xyz"[ax], "+" if sg > 0 else "-", z, fr))
print("ZFIGHT", name, n)
