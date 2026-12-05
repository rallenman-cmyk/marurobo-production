# 20本目：1 回の組み立てで、カメラの近さ（camdist.py）とカメラが物の中に入っていないか（camcheck.py）を数える
#   blender -b --factory-startup --python check21.py -- <カット名>
#   出力：「CAMDIST <カット> <いちばん近い距離 m> <まるロボが画面の高さに占める最大の割合>」と「CAMCHECK <カット> <中に入ったコマ数>」
#   決まり（SKILL §2.6）：0.40 倍のまるロボからは 0.9 m 以上・割合 0.6 以下。CAMCHECK は 0
import bpy, sys, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
_a = sys.argv[sys.argv.index("--") + 1:]
name = _a[0]
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [name, "/tmp/check21_" + name, "--track"]
g = {"__name__": "__main__", "__file__": os.path.join(HERE, "scenes21.py")}
exec(open(os.path.join(HERE, "scenes21.py"), encoding="utf-8").read(), g)
sc = bpy.context.scene; FPS = sc.render.fps; cam = sc.camera
M = g["MARU_ALL"][0] if g["MARU_ALL"] else None
dmin, hmax, bad, seen = 99.0, 0.0, 0, set()
td = th = -1.0                                   # いちばん近い時・いちばん大きく映る時（秒。描いて確かめる時刻）
obs = [ob for ob in sc.objects if ob.type == "MESH"]
for k in range(sc.frame_start, sc.frame_end + 1, max(1, FPS // 4)):
    sc.frame_set(k)
    cp = cam.matrix_world.translation
    if M is not None and not M.torso.hide_render:
        tp = M.torso.matrix_world.translation.copy(); sz = M.torso.matrix_world.to_scale()[2]
        if sz > 0.05 * M.s:
            d = (tp - cp).length
            top = tp.copy(); top.z += 0.5 * sz; bot = tp.copy(); bot.z -= 0.5 * sz
            a = world_to_camera_view(sc, cam, top); b = world_to_camera_view(sc, cam, bot)
            if 0 < a.z and -0.2 < (a.x + b.x) / 2 < 1.2:
                if d < dmin: dmin, td = d, k / FPS
                if abs(a.y - b.y) > hmax: hmax, th = abs(a.y - b.y), k / FPS
    if k % (FPS // 2): continue
    for ob in obs:
        if ob.hide_render or not ob.visible_camera: continue
        dd = ob.dimensions
        if max(dd) > 30 or min(dd) < 0.03: continue
        lp = ob.matrix_world.inverted() @ cp
        bb = [Vector(c) for c in ob.bound_box]
        lo = Vector([min(c[i] for c in bb) for i in range(3)]); hi = Vector([max(c[i] for c in bb) for i in range(3)])
        if all(lo[i] < lp[i] < hi[i] for i in range(3)):
            ok_, loc_, nor_, _ = ob.closest_point_on_mesh(lp)
            if not ok_ or (loc_ - lp).dot(nor_) <= 0: continue
            bad += 1
            if ob.name not in seen:
                print("IN", ob.name, "%.1f秒" % (k / FPS)); seen.add(ob.name)
print("CAMDIST %s %.2f %.2f" % (name, dmin, hmax))
print("CAMWHEN %s 近い %.2f秒 大きい %.2f秒（カットの頭から）" % (name, td, th))
print("CAMCHECK", name, bad)
