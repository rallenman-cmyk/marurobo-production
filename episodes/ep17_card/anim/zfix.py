# 17本目 v10 のコメント「ソファの横が点滅」「ゴミ箱の上が点滅」から（ユーザーの選択「重なりを全部直して描き直す」、2026-11-30）：
#   止まっている物どうしで、ぴったり同じ平面に重なった面（0.05 mm 未満）を探し、小さいほうの物を面の外へ 0.5 mm ずらす。
#   重なった面は、カメラが少し動くたびに、どちらが前に描かれるかが入れ替わって点滅する。0.5 mm は見た目には分からない。
#   動く物（キーのある物・その子・まるロボ）は動かさない（手で直す）。scenes.py が舞台を組んだあとに fix() を呼ぶ。
import bpy, math
from collections import defaultdict
from mathutils import Vector, Matrix


def _moving(o):
    while o is not None:
        if o.animation_data is not None or o.constraints or o.get("maru_part") or o.name.startswith(("Maru", "maru")): return True
        o = o.parent
    return False


def find(objs, dg, tol=5e-5):
    groups = defaultdict(list)
    for o in objs:
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world; nm = mw.to_3x3().inverted().transposed()
        for p in me.polygons:
            if p.area < 1e-7: continue
            n = (nm @ p.normal); 
            if n.length < 1e-9: continue
            n.normalize(); ax = max(range(3), key=lambda k: abs(n[k]))
            if abs(n[ax]) < 0.999: continue
            vs = [mw @ me.vertices[i].co for i in p.vertices]; c = sum(vs, Vector()) / len(vs)
            u, v = [k for k in range(3) if k != ax]
            groups[(ax, 1 if n[ax] > 0 else -1, round(c[ax] / 0.0006))].append((o.name, min(x[u] for x in vs), max(x[u] for x in vs), min(x[v] for x in vs), max(x[v] for x in vs), c[ax]))
        oe.to_mesh_clear()
    pairs = {}
    for key, fs in groups.items():
        near = fs + groups.get((key[0], key[1], key[2] + 1), [])
        for A in fs:
            for B in near:
                if A[0] >= B[0] or abs(A[5] - B[5]) > tol: continue
                w = min(A[2], B[2]) - max(A[1], B[1]); h = min(A[4], B[4]) - max(A[3], B[3])
                if w > 0.002 and h > 0.002:
                    k_ = (A[0], B[0], key[0], key[1]); pairs[k_] = pairs.get(k_, 0.0) + w * h
    return pairs


def fix(passes=12, step=0.0005, log=True):
    dg = bpy.context.evaluated_depsgraph_get()
    objs = [o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and not _moving(o)]
    size = {o.name: max(o.dimensions) for o in objs}
    moved = defaultdict(lambda: Vector((0, 0, 0))); total = 0
    for it in range(passes):
        pairs = find(objs, dg)
        if not pairs: break
        done = set()
        for (a, b, ax, sg), ar in sorted(pairs.items(), key=lambda x: -x[1]):
            if ar < 1e-4: continue
            m = a if size[a] < size[b] else b                 # 小さいほうを動かす
            if (m, ax) in done: continue                     # 1 回の中では、1 つの物を 1 つの軸に 1 回だけ（両端で重なる物を +・− に動かして戻していた）
            done.add((m, ax)); o = bpy.data.objects[m]
            d = Vector((0, 0, 0)); d[ax] = (step + 0.0002 * (it % 4)) * sg     # 回ごとに量を変える（3 つ以上が同じ平面のとき、ずらした先でまた重ならない）
            o.matrix_world = Matrix.Translation(d) @ o.matrix_world; moved[m] += d; total += 1
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    left = find(objs, dg)
    if log: print("ZFIX ずらした %d 回（%d 個の物）・残った重なり %d 組" % (total, len(moved), sum(1 for v in left.values() if v >= 1e-4)), flush=True)
    return moved
