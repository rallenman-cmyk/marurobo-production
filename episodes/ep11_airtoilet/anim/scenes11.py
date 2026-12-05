# 11本目（飛行機のトイレ）：3D の場面を声の時刻に合わせて動かして描く（20本目の scenes20.py と同じ作り方）
# blender -b --factory-startup --python scenes11.py -- <クリップ> <出力フォルダ> [--samples 4] [--res 480 270] [--step 3] [--stills 秒,秒] [--track]
#   舞台：A1＝機内（座席・窓）／A2＝トイレ（便器・底のふた・ボタン）／X＝外の機体と雲／B1＝管の中／B2＝タンクの中／C＝透かした機体
#   舞台の組み立て（b_*）は、その舞台の動きを全部作り、カメラだけをクリップごとに選ぶ。絵コンテ表：../絵コンテ_v1.md
#   決まり：3D の中に字を書かない／まるロボは喋らない・本物の体を marumotion の予定で動かす（maru17.py）／動きは言い終えてから
#   ウンチはポップな見た目（丸い 3 段・キャラメル色・つや・きらきら・顔なし）。よごれ・においの絵は出さない
#   時刻・置き場所は plan11.py（2D の札 overlays11.py と同じ物を読む）。この版は冒頭〜2章（S01〜S11）
import os, sys, math, json, random
KIT_HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv[sys.argv.index("--") + 1:]
import bpy
import mathutils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
TEX = os.environ.get("TEX17") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex17")
TEX11 = os.environ.get("TEX11") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex11")
_K11 = KIT_HERE
KIT_HERE = os.path.join(_K11, "..", "..", "ep06_haizen", "anim")
exec(open(os.path.join(KIT_HERE, "kit.py"), encoding="utf-8").read())      # 材質・形・光・カメラ（3本目 → 6本目の部品）
KIT_HERE = _K11
_K7 = KIT_HERE
exec(open(os.path.join(KIT_HERE, "..", "..", "ep06_haizen", "anim", "core.py"), encoding="utf-8").read().replace(
    'VO = os.path.join(KIT_HERE, "..", "voice")', 'VO = os.path.join(_K7, "..", "voice")'))
exec(open(os.path.join(KIT_HERE, "timing.py"), encoding="utf-8").read())
sys.path.insert(0, KIT_HERE)
import plan11 as PL
CLIPNAME = _argv[0]; OUTDIR = _argv[1] if len(_argv) > 1 else "/tmp/x"
_SRC_DEFAULT = {"step": "maru_c", "jump": "maru_c", "land": "maru_c", "takeoff": "maru_c", "step_turn": "maru_c"}


def ev(t, kind, gain=1.0, src=None):
    EVENTS.append((round(t, 3), kind, gain, src if src is not None else _SRC_DEFAULT.get(kind, "")))


def _opt(name, n=1, default=None):
    if name in _argv:
        i = _argv.index(name); v = _argv[i + 1:i + 1 + n]
        return v if n > 1 else v[0]
    return default


SAMPLES = int(_opt("--samples", 1, 4)); RES = tuple(int(x) for x in _opt("--res", 2, ("480", "270"))); STEP = int(_opt("--step", 1, 3))
STILLS = [float(x) for x in _opt("--stills", 1, "").split(",") if x]
TRACK_ONLY = "--track" in _argv
FAST_TRANSP = 16   # 本番の速い設定でも、透ける物を 16 枚まで通す（11-08：透かした機体・透けた管・輪・床が重なり、4 枚では暗い青緑のかたまりになった）
_M_ = [None]
exec(open(os.path.join(_K7, "maru17.py"), encoding="utf-8").read())


def _m(name, col, **kw): return mat(name, col, **kw)


def cam(loc, target, lens=35, t0=None, t1=None, loc1=None, target1=None, lens1=None):
    c, tg = cam_rig(loc, target, lens)
    c.data.clip_end = 20000.0; c.data.clip_start = 0.01; c.data.dof.use_dof = True; c.data.dof.focus_object = tg; c.data.dof.aperture_fstop = 22.0   # 11本目：小さい舞台（便器の中）でぼけすぎないよう f22
    if t0 is not None:
        cam_move(c, tg, t0, t1, loc, loc1 or loc, target, target1 or target, lens, lens1 or lens)
    return c, tg


def C(loc, tgt, lens=35, loc1=None, tgt1=None, lens1=None, d=8.0):
    """決まったカメラ（d 秒かけて loc → loc1 へゆっくり動く）"""
    def mk(t0):
        return cam(loc, tgt, lens, t0, t0 + d, loc1 or loc, tgt1 or tgt, lens1 or lens)
    return mk


def CA(t0_, t1_, loc, tgt, lens, loc1, tgt1, lens1=None):
    """決まった時刻（場面の時刻）に動くカメラ"""
    def mk(t0):
        c, tg = cam(loc, tgt, lens)
        cam_move(c, tg, -100.0, t0_, loc, loc, tgt, tgt, lens, lens)
        cam_move(c, tg, t0_, t1_, loc, loc1, tgt, tgt1, lens, lens1 or lens)
        return c, tg
    return mk


def CA3(ts, locs, tgts, lens0, lens1):
    """3 つの時刻で動くカメラ（20本目 3章 09-10：まず上がってから回る）"""
    def mk(t0):
        c, tg = cam(locs[0], tgts[0], lens0)
        cam_move(c, tg, -100.0, ts[0], locs[0], locs[0], tgts[0], tgts[0], lens0, lens0)
        cam_move(c, tg, ts[0], ts[1], locs[0], locs[1], tgts[0], tgts[1], lens0, lens0)
        cam_move(c, tg, ts[1], ts[2], locs[1], locs[2], tgts[1], tgts[2], lens0, lens1)
        return c, tg
    return mk


def vis(ob, t_show=None, t_hide=None):
    """見える・見えない。最初に -100 秒のキーを打ってから（SKILL：消す時刻だけ打つと、その前もずっと消える）"""
    if ob.get("keep_hidden"):   # 11本目 v4 のコメント：隠したまるロボの荷台のふちを、まるロボを見せる命令がまた見せていた → いつも隠す
        hide_key(ob, -100.0, True); return
    hide_key(ob, -100.0, t_show is not None and t_show > -100)
    if t_show is not None and t_show > -100: hide_key(ob, t_show, False)
    if t_hide is not None: hide_key(ob, t_hide, True)


def glow_obj_mat(name, col, base=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(col); b.inputs["Emission Color"].default_value = srgb(col)
    b.inputs["Emission Strength"].default_value = base; b.inputs["Roughness"].default_value = 0.4
    emit_key(m, -100.0, base)
    return m


def emit_set(m, t, v):
    """光の強さを t に替える（0.04 秒前に前の値の印も打つ。SKILL：印が 2 つだけだとゆっくり変わる）"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; inp = b.inputs["Emission Strength"]
    fc = None
    if nt.animation_data and nt.animation_data.action:
        fc = next((c for c in nt.animation_data.action.fcurves if "Emission Strength" in c.data_path), None)
    prev = fc.evaluate(f(t - 0.05)) if fc else inp.default_value
    inp.default_value = prev; inp.keyframe_insert("default_value", frame=f(t - 0.05))
    inp.default_value = v; inp.keyframe_insert("default_value", frame=f(t))



# ======================================================================== 共通の材質・形
def alpha_mat(name, col, a, emit=0.0, rough=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(col); b.inputs["Alpha"].default_value = a; b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = srgb(col); b.inputs["Emission Strength"].default_value = emit
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    return m


def alpha_set(m, t, a):
    """透明さを t に替える（0.05 秒前に前の値の印も打つ）"""
    inp = m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
    nt = m.node_tree; fc = None
    if nt.animation_data and nt.animation_data.action:
        fc = next((c for c in nt.animation_data.action.fcurves if "Alpha" in c.data_path or "inputs[4]" in c.data_path), None)
    prev = fc.evaluate(f(t - 0.05)) if fc else inp.default_value
    inp.default_value = prev; inp.keyframe_insert("default_value", frame=f(t - 0.05))
    inp.default_value = a; inp.keyframe_insert("default_value", frame=f(t))


def noise_tex_mat(name, c1, c2, scale=4.0, rough=0.6, detail=6.0):
    """2 色をノイズでまぜた材質（雲・床の模様）"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); cr = nt.nodes.new("ShaderNodeValToRGB")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    cr.color_ramp.elements[0].color = srgb(c1); cr.color_ramp.elements[1].color = srgb(c2)
    cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[1].position = 0.62
    nt.links.new(cr.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    return m


def bridge_rings(name, rings, m, close_bottom=False):
    """輪（[(中心 Vector, rx, ry)] を上から順に）をつないだ形（便器の内側・管のふくらみ）"""
    import bmesh
    me = bpy.data.meshes.new(name); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new(); N = 48; vs = []
    for (c, rx, ry) in rings:
        vs.append([bm.verts.new((c[0] + rx * math.cos(2 * math.pi * k / N), c[1] + ry * math.sin(2 * math.pi * k / N), c[2])) for k in range(N)])
    for a, b in zip(vs, vs[1:]):
        for k in range(N):
            bm.faces.new((a[k], a[(k + 1) % N], b[(k + 1) % N], b[k]))
    if close_bottom: bm.faces.new(list(reversed(vs[-1])))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    return ob


# ======================================================================== ポップなウンチ（顔なし）
POO_MAT = []


def poo(loc, s_=1.0, name="poo", sparkle=True):
    """丸い 3 段のソフトクリーム形（高さ 0.12 m × s_）。キャラメル色・つや・白いハイライト。まわりに小さな星のきらきら。戻り値：根（足もと）"""
    if not POO_MAT:
        POO_MAT.append(mat("poo_body", "#C98538", rough=0.2, coat=0.9))
        POO_MAT.append(glow_obj_mat("poo_spark", "#FFC23A", 2.5))   # 確認役：白いきらきらが、空気の白い点に見えた → 黄色
        POO_MAT.append(mat("poo_hi", "#FFF6E8", rough=0.1, emit=1.2))
    pm, sm, hm = POO_MAT
    root = empty(loc); root.name = name; root.scale = (s_, s_, s_)
    tiers = [(0.052, 0.024, 0.032), (0.040, 0.058, 0.026), (0.027, 0.086, 0.020)]
    for k, (r, z, hz) in enumerate(tiers):
        o = sphere(pm, (0, 0, z), r, scale=(1, 1, hz / r), parent=root, seg=32)
    tip = add(bpy.ops.mesh.primitive_cone_add, pm, (0.004, 0, 0.108), rot=(0, R(14), 0), scale=(1, 1, 1), parent=root, radius1=0.016, radius2=0.002, depth=0.028, vertices=24)
    sphere(hm, (-0.016, -0.034, 0.068), 0.007, scale=(1.6, 0.6, 0.8), parent=root, seg=12)   # ハイライト（つや）
    sphere(hm, (-0.024, -0.042, 0.034), 0.008, scale=(1.8, 0.6, 0.8), parent=root, seg=12)
    if sparkle:
        for k in range(5):
            a = 2 * math.pi * k / 5 + 0.4; rr = 0.085; z = 0.03 + 0.022 * (k % 3)
            st = sphere(sm, (rr * math.cos(a), rr * math.sin(a), z), 1.0, scale=(0.0035, 0.0035, 0.0035), parent=root, seg=10)   # 試しの絵：細長い板では、大きいウンチで白い葉っぱに見えた → 小さな光の粒
            for j in range(0, 400):
                t = -2.0 + j * 0.25
                sc = 0.3 + 0.7 * (0.5 + 0.5 * math.sin(t * 5.0 + k * 1.3))
                key(st, "scale", t, (0.0035 * sc,) * 3)
    return root


def poo_vis(o, t_show=None, t_hide=None):
    """ウンチと子の物（きらきら・つや）を一緒に出す・消す（子の物は親の見えない設定を引き継がない）"""
    for ob in [o] + list(o.children_recursive):
        if ob.type == "MESH" or ob is o: vis(ob, t_show, t_hide)


def poo_suck(o, t0, t1, hole, s0=1.0):
    """ウンチが穴へ吸いこまれる（t0〜t1。まわりながら縮んで穴の下へ）"""
    p0 = Vector(o.location); h = Vector(hole)
    key(o, "location", t0, tuple(p0)); key(o, "scale", t0, (s0,) * 3); key(o, "rotation_euler", t0, (0, 0, 0))
    key(o, "location", t0 + (t1 - t0) * 0.45, tuple(h + Vector((0, 0, 0.01)))); key(o, "scale", t0 + (t1 - t0) * 0.45, (s0 * 0.8,) * 3)
    key(o, "location", t1, tuple(h - Vector((0, 0, 0.12)))); key(o, "scale", t1, (s0 * 0.25,) * 3); key(o, "rotation_euler", t1, (0, 0, R(320)))


# ======================================================================== 空と雲・外の機体
def sky_world(strength=1.0):
    w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes["Background"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], cr.inputs["Fac"])
    cr.color_ramp.elements[0].color = srgb("#A9CDEB"); cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[1].color = srgb("#2F6FB8"); cr.color_ramp.elements[1].position = 0.55
    nt.links.new(cr.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    bpy.ops.object.light_add(type='SUN', rotation=(R(55), 0, R(160))); sn = bpy.context.object; sn.data.energy = 3.2; sn.data.angle = R(4); sn.data.color = (1.0, 0.97, 0.9)
    return sn


def cloud_sea(z=-60.0):
    # 確認役（窓の外に雲が見えない）で調べた：模様の細かさ 0.02 は物の大きさ（6 km）に対してなので、ほぼ一色だった → 約 12 m の模様（30 km に 2500）
    m = noise_tex_mat("clouds", "#5F86B4", "#FFFFFF", scale=2500.0, rough=1.0, detail=6.0)
    return plane(m, (0, 0, z), (30000, 30000))


def airliner(parent=None, glass=False, y=0.0):
    """どこの会社とも言えない旅客機（白い機体・窓の列・つばさ・尾）。glass=True は透かした絵（C）"""
    if glass:
        mw = alpha_mat("x_skin", "#FFFFFF", 0.42, rough=0.2, emit=0.25); mwin = alpha_mat("x_win", "#3E6688", 0.7)
        mg = alpha_mat("x_wing", "#E6EDF4", 0.25, rough=0.3)
    else:
        mw = mat("skin", "#F3F5F8", rough=0.28, coat=0.3); mwin = mat("win", "#203448", rough=0.1)
        mg = mat("wing", "#DDE2E8", rough=0.35)
    L = PL.FUS_X1 - PL.FUS_X0; xm = (PL.FUS_X0 + PL.FUS_X1) / 2
    body = cyl(mw, (xm, y, 1.0), 2.0, L, rot=(0, R(90), 0), verts=64)
    nose = sphere(mw, (PL.FUS_X0, y, 1.0), 2.0, scale=(1.6, 1.0, 1.0), seg=48)
    tail = add(bpy.ops.mesh.primitive_cone_add, mw, (PL.FUS_X1 + 3.0, y, 1.35), rot=(0, R(90), 0), radius1=2.0, radius2=0.45, depth=6.0, vertices=48)
    parts = [body, nose, tail]
    for sg in (-1, 1):
        w = cube(mg, (2.0, y + sg * 7.5, 0.2), (5.0, 12.0, 0.25), rot=(0, 0, R(-sg * 22)), bevel=0.08); parts.append(w)
        en = cyl(mg if glass else mat("eng", "#B9C1CB", rough=0.3, metal=0.4), (0.4, y + sg * 5.2, -0.9), 0.75, 3.2, rot=(0, R(90), 0)); parts.append(en)
        hs = cube(mg, (PL.FUS_X1 + 3.5, y + sg * 3.2, 1.6), (2.4, 5.0, 0.18), rot=(0, 0, R(-sg * 25)), bevel=0.05); parts.append(hs)
        for k in range(26):
            x = PL.FUS_X0 + 4.0 + k * 1.15
            if -1.0 < x - 2.0 < 3.6: continue
            o = cube(mwin, (x, y + sg * 1.985, 1.15), (0.28, 0.06, 0.38), bevel=0.1); parts.append(o)
    vt = cube(mg, (PL.FUS_X1 + 3.6, y, 4.2), (3.2, 0.22, 4.4), rot=(0, R(-28), 0), bevel=0.06); parts.append(vt)
    if parent is not None:
        for o in parts: o.parent = parent
    return parts


# ======================================================================== A1：機内
INSIDE_CLIPS = ("F01b", "F03", "F04a", "F04c")   # 機内のカット（外の機体を隠す）


def cabin():
    """通路・座席 3 列ずつ・窓・天井の明かり・荷物入れ・乗客の後ろ姿。前＝−x"""
    fl = plane(noise_tex_mat("cab_floor", "#5E6670", "#6E7782", scale=18.0), (2.0, 0, 0.0), (12.0, 3.6))
    carpet = plane(mat("aisle", "#3D4A63", rough=0.9), (2.0, 0, 0.003), (12.0, 0.5))
    wm = mat("cab_wall", "#EEECE6", rough=0.6); trim = mat("cab_trim", "#C9CED4", rough=0.4)
    for sg in (-1, 1):
        yw = sg * PL.WIN_Y
        # 窓の穴をあけた壁（窓の下・上・窓の間）
        cube(wm, (2.0, yw, PL.WIN_Z0 / 2), (12.0, 0.08, PL.WIN_Z0))
        cube(wm, (2.0, yw, (PL.WIN_Z1 + 2.15) / 2), (12.0, 0.08, 2.15 - PL.WIN_Z1))
        xs = [-4.0] + sum([[x - 0.2, x + 0.2] for x in PL.ROWS_X], []) + [8.0]
        for a, b in zip(xs[0::2], xs[1::2]):
            cube(wm, ((a + b) / 2, yw, (PL.WIN_Z0 + PL.WIN_Z1) / 2), (b - a, 0.08, PL.WIN_Z1 - PL.WIN_Z0))
        for x in PL.ROWS_X:   # 窓のふち（角の丸い枠）
            add(bpy.ops.mesh.primitive_torus_add, trim, (x, yw - sg * 0.045, (PL.WIN_Z0 + PL.WIN_Z1) / 2), rot=(R(90), 0, 0), scale=(0.8, 1.25, 1), major_radius=0.2, minor_radius=0.018)
        cube(mat("bin", "#F7F6F2", rough=0.45), (2.0, sg * 1.35, 1.85), (12.0, 0.75, 0.42), bevel=0.06)   # 荷物入れ
    cube(mat("cab_ceil", "#F4F3EF", rough=0.6), (2.0, 0, 2.18), (12.0, 3.6, 0.06))
    plane(mat("ceil_light", "#FFF6E2", emit=2.5), (2.0, 0, 2.145), (10.0, 0.22), rot=(R(180), 0, 0))
    bpy.ops.object.light_add(type='AREA', location=(2.0, 0, 2.05)); a1 = bpy.context.object; a1.data.energy = 220; a1.data.shape = 'RECTANGLE'; a1.data.size = 8.0; a1.data.size_y = 0.6
    sm = mat("seat", "#8E99A6", rough=0.7); sb = mat("seat_back", "#26385C", rough=0.85)
    for x in PL.ROWS_X:
        for sg in (-1, 1):
            y0, y1 = PL.SEAT_W
            yc = sg * (y0 + y1) / 2; wy = (y1 - y0)
            cube(sm, (x, yc, PL.SEAT_Z - 0.06), (0.5, wy, 0.12), bevel=0.04)
            cube(sb, (x + 0.27, yc, 0.86), (0.12, wy, 0.75), rot=(0, R(-8), 0), bevel=0.05)
            cube(mat("leg", "#5A616B", metal=0.5), (x, yc, 0.2), (0.35, wy * 0.9, 0.04))
            for yy in (sg * y0, sg * y1, yc):
                if x == 2.0 and sg == 1 and yy == y0:   # まるロボが跳び乗る列：通路側のひじかけは上げてある（当たりの点検：跳ぶ道で通り抜けた）
                    cube(sm, (x + 0.2, yy, 0.82), (0.05, 0.05, 0.4), bevel=0.02); continue
                cube(sm, (x + 0.02, yy, 0.6), (0.4, 0.05, 0.05), bevel=0.02)
    # 乗客（後ろ姿。頭と肩。−y の側の 3 列と、+y の 1 列目と 3 列目の通路側）
    rnd = random.Random(11)
    for (x, y) in [(1.0, -0.8), (2.0, -1.25), (3.0, -0.8), (1.0, 0.8), (3.0, 1.25)]:
        sk = mat("skin%d" % len(bpy.data.materials), rnd.choice(["#F1C7A5", "#E3B48E", "#C99572"]), rough=0.6)
        hr = mat("hair%d" % len(bpy.data.materials), rnd.choice(["#2B2220", "#4A3426", "#1E1E22", "#7A6A5A"]), rough=0.7)
        sh = mat("shirt%d" % len(bpy.data.materials), rnd.choice(["#3E7CB1", "#B5502F", "#5E8C5A", "#8A6FB0"]), rough=0.8)
        sphere(sh, (x + 0.08, y, 0.78), 0.21, scale=(0.8, 1.0, 0.6), seg=24)
        sphere(sk, (x + 0.06, y, 1.05), 0.1, scale=(1, 0.95, 1.12), seg=24)
        sphere(hr, (x + 0.08, y, 1.09), 0.105, scale=(1, 0.98, 1.0), seg=24)
    return fl


def lav(front_wall=True):
    """A2：トイレの部屋（幅 1 m・天井 1.5 m の作り物の大きさ）。戻り値：dict（便器・底のふた・ボタン など）"""
    X0, X1, Y0, Y1 = PL.LAV_X0, PL.LAV_X1, PL.LAV_Y0, PL.LAV_Y1
    wm = mat("lav_wall", "#E4D9C6", rough=0.55); fm = noise_tex_mat("lav_floor", "#8E959C", "#A3A9B0", scale=30.0)
    plane(fm, ((X0 + X1) / 2, 0, 0.004), (X1 - X0, Y1 - Y0))
    bwm = alpha_mat("lav_back", "#E4D9C6", 1.0, rough=0.55)                           # 後ろの壁（5章 18-04 でうすく透ける）
    cube(bwm, (X1 + 0.04, 0, 0.9), (0.08, Y1 - Y0 + 0.16, 1.8))                        # 後ろの壁
    for sg, yy in ((-1, Y0), (1, Y1)):
        cube(wm, ((X0 + X1) / 2, yy + sg * 0.04, 0.9), (X1 - X0 + 0.08, 0.08, 1.8))  # 横の壁
    cube(wm, ((X0 + X1) / 2, 0, PL.LAV_CEIL + 0.03), (X1 - X0 + 0.16, Y1 - Y0 + 0.16, 0.06))   # 天井
    plane(mat("lav_lamp", "#FFF8EA", emit=1.2), ((X0 + X1) / 2, 0.05, PL.LAV_CEIL - 0.001), (0.5, 0.12), rot=(R(180), 0, 0))
    bpy.ops.object.light_add(type='AREA', location=((X0 + X1) / 2, 0.0, PL.LAV_CEIL - 0.05)); a = bpy.context.object; a.data.energy = 9; a.data.size = 0.7; a.data.color = (1.0, 0.94, 0.85)
    a.rotation_euler = (0, 0, 0)
    bpy.ops.object.light_add(type='AREA', location=(X0 - 0.6, -0.2, 1.1)); a2 = bpy.context.object; a2.data.energy = 8; a2.data.size = 1.2
    a2.rotation_euler = (0, R(-70), 0)
    # 小物：手すり（銀）・紙タオルの口・洗面の上の暗い板（鏡の代わり。映りこみを出さない）・腰の線
    cyl(mat("rail", "#C3C9D1", metal=0.9, rough=0.2), (X0 + 0.5, Y0 + 0.03, 0.85), 0.015, 0.5, rot=(0, R(90), 0))
    cube(mat("towel", "#D8D2C4", rough=0.5), (X0 + 0.25, Y1 - 0.01, 0.95), (0.22, 0.03, 0.14), bevel=0.01)
    cube(mat("panel", "#3B4652", rough=0.25), (5.55, Y1 - 0.005, 0.95), (0.42, 0.012, 0.32), bevel=0.01)
    cube(mat("lav_band", "#B9AE98", rough=0.5), (X1 + 0.005, 0, 0.55), (0.012, Y1 - Y0, 0.04))
    parts = {}
    if front_wall:
        fw = []
        fw.append(cube(wm, (X0 - 0.04, Y0 + 0.1, 0.9), (0.08, 0.2, 1.8)))
        fw.append(cube(wm, (X0 - 0.04, Y1 - 0.1, 0.9), (0.08, 0.2, 1.8)))
        fw.append(cube(wm, (X0 - 0.04, 0, 1.65), (0.08, 0.6, 0.3)))
        dr = cube(mat("lav_door", "#E3DED2", rough=0.5), (X0 - 0.3, Y0 + 0.18 - 0.3, 0.75), (0.04, 0.6, 1.5))   # 開いた扉（手前へ開く）
        dr.rotation_euler = (0, 0, R(90)); dr.location = (X0 - 0.31, Y0 + 0.2, 0.75)
        fw.append(dr); parts["front"] = fw
    # 台（洗面台の天板の続き）と洗面のくぼみ
    cx0, cx1, cy0, cy1, cz = PL.COUNTER
    cube(mat("counter", "#E9E4D8", rough=0.35, coat=0.3), ((cx0 + cx1) / 2, (cy0 + cy1) / 2, cz - 0.03), (cx1 - cx0, cy1 - cy0, 0.06), bevel=0.01)
    cube(mat("cabinet", "#DCD6C8", rough=0.6), ((cx0 + cx1) / 2, (cy0 + cy1) / 2 + 0.02, (cz - 0.06) / 2), (cx1 - cx0, cy1 - cy0 - 0.04, cz - 0.06))
    sphere(mat("basin", "#F7F7F7", rough=0.15), (5.52, 0.30, cz + 0.005), 0.13, scale=(1, 0.9, 0.25), seg=32)
    cyl(mat("faucet", "#B8BEC6", metal=0.9, rough=0.2), (5.52, 0.47, cz + 0.08), 0.012, 0.16)
    # 流すボタン（後ろの壁。四角・青緑のふち。字なし）
    bx, by, bz = PL.BUTTON
    cube(mat("btn_frame", "#2FD9C8", rough=0.3, emit=0.6), (bx + 0.005, by, bz), (0.012, 0.11, 0.08), bevel=0.01)
    bm = glow_obj_mat("btn", "#DDF6F3", 0.2)
    btn = cube(bm, (bx - 0.004, by, bz), (0.012, 0.085, 0.058), bevel=0.008)
    parts["button"] = btn; parts["btn_mat"] = bm
    # 便器：外の白い囲い（上の口は開いた筒）＋内側のステンレスのすり鉢＋便座の輪＋立てたふた
    bxc, byc, _ = PL.BOWL; hx, hy, hz = PL.BOWL_HOLE; top = PL.BOWL_TOP
    sh = add(bpy.ops.mesh.primitive_cylinder_add, mat("bowl_shroud", "#FBFBFA", rough=0.25, coat=0.4), (bxc, byc, (top - 0.02) / 2), scale=(1.0, 1.0, 1.0), radius=0.2, depth=top - 0.02, vertices=48, end_fill_type='NOTHING')
    sh.scale = (1.15, 0.95, 1.0); sh["hollow"] = 1    # 中が空の入れ物（hitcheck が内側を「中」と数えない）
    inner = mat("bowl_steel", "#D4D9E0", rough=0.36, metal=0.85)   # 確認役：ウンチが映りこんで便器の中が茶色く汚れて見えた → ざらつきを上げる
    rings = [(Vector((bxc, byc, top - 0.02)), 0.2 * 1.15, 0.2 * 0.95), (Vector((bxc + 0.01, byc, 0.33)), 0.19, 0.155),
             (Vector((bxc + 0.035, byc, 0.22)), 0.16, 0.14), (Vector((hx, hy, hz + 0.02)), 0.165, 0.15), (Vector((hx, hy, hz)), 0.155, 0.145), (Vector((hx, hy, hz)), 0.046, 0.046)]
    bowl = bridge_rings("bowl_in", rings, inner); bowl["hollow"] = 1
    ho_ = cyl(mat("hole", "#07080A", rough=1.0), (hx, hy, hz - 0.3), 0.046, 0.6, verts=32); ho_["hollow"] = 1   # 穴の下の暗がり（2章でまるロボが入っていく所）。描いた絵：0.1 m では、穴へ入ったカメラ（F08c、z 0.0）が筒の下へ抜けて灰色の床が見えた → 0.6 m に
    seat = add(bpy.ops.mesh.primitive_torus_add, mat("seat_ring", "#F4F4F2", rough=0.3, coat=0.4), (bxc, byc, top), scale=(1.15, 0.95, 1.0), major_radius=0.185, minor_radius=0.022)
    lid = cube(mat("lid", "#F4F4F2", rough=0.3), (bxc + 0.21, byc, top + 0.22), (0.03, 0.36, 0.42), bevel=0.04)
    # 底のふた（銀の円板。奥（+x）のちょうつがいで、下へ回って開く）
    hinge = empty((hx + 0.046, hy, hz)); hinge.name = "flap_hinge"
    flap = cyl(mat("flap", "#AEB5BE", rough=0.2, metal=0.95), (hx, hy, hz + 0.002), 0.047, 0.006, verts=32)
    flap.parent = hinge; flap.matrix_parent_inverse = hinge.matrix_world.inverted()
    parts.update(hinge=hinge, flap=flap, bowl=bowl, seat=seat)
    hole_pt = empty((hx, hy, hz)); hole_pt.name = "hole_pt"
    track("button", btn, 0.0); track("hole", hole_pt, 0.0); track("bowl", seat, 0.0)   # 文ごとの点検：ふた（flap）の印は、ふたが開くと上へ動き、05-05 の輪が時計の帯の所に出た → 動かない穴のまん中の点
    return parts


def flap_open(hinge, t_open, t_close, d=0.2):
    # v1 のコメント「蓋開く時にウンチ貫通してる」（05-06・08-02）：上へ開くと、ふたの上のウンチを突き抜けた → 下（穴の中）へ開く
    key(hinge, "rotation_euler", t_open - 0.01, (0, 0, 0), "LINEAR"); key(hinge, "rotation_euler", t_open + d, (0, R(-100), 0))
    key(hinge, "rotation_euler", t_close, (0, R(-100), 0)); key(hinge, "rotation_euler", t_close + d, (0, 0, 0))
    ev(t_open, "kakon", 0.5, "hole"); ev(t_close + d, "kakon", 0.35, "hole")


def btn_press(parts, t):
    b = parts["button"]; p = Vector(b.location)
    key(b, "location", t - 0.01, tuple(p), "LINEAR"); key(b, "location", t + 0.06, tuple(p + Vector((0.006, 0, 0)))); key(b, "location", t + 0.3, tuple(p))
    emit_set(parts["btn_mat"], t, 4.0); emit_set(parts["btn_mat"], t + 0.9, 0.2)
    ev(t, "pipo", 0.35, "button")


WATER = []


def rinse(t0, t1, gain=1.0):
    """便器のふちの内側から、青く透ける少しの水（t0〜t1）。すり鉢の内側に沿ってうすい膜がすべり落ちる"""
    bxc, byc, _ = PL.BOWL; hx, hy, hz = PL.BOWL_HOLE
    m = alpha_mat("water%d" % len(WATER), "#7CC8F2", 0.0, emit=0.4, rough=0.05)
    rings = [(Vector((bxc + 0.005, byc, 0.385)), 0.192, 0.158), (Vector((bxc + 0.012, byc, 0.345)), 0.184, 0.152)]   # 確認役：便器の半分が青くなり「ほとんど出ていない」と逆に見えた → ふちの細い帯だけ
    sheet = bridge_rings("water_sheet%d" % len(WATER), rings, m)
    alpha_set(m, -100.0, 0.0); alpha_set(m, t0, 0.0); alpha_set(m, t0 + 0.25 * (t1 - t0), 0.35 * gain); alpha_set(m, t1, 0.0)
    key(sheet, "location", t0, (0, 0, 0.0)); key(sheet, "location", t1, (0, 0, -0.06))
    ev(t0, "choro", 0.35, "hole"); WATER.append(sheet)   # 下書き：便器のふちの印は、便器の中のカメラ（F08a）では後ろになり鳴らなかった → 底の穴の印で見る
    return sheet


def air_streaks(t0, t1, n=14, slow=1.0, name="air"):
    """白く光る線（空気の流れ）：便器のふちから、うずを巻いて底の穴へ流れこむ短い光の筋。t0〜t1 のあいだ流れ続ける"""
    bxc, byc, _ = PL.BOWL; hx, hy, hz = PL.BOWL_HOLE
    am = glow_obj_mat(name + "_m", "#FFFFFF", 0.0)
    emit_set(am, t0, 6.0); emit_set(am, t1, 0.0)
    T = 0.7 * slow
    for k in range(n):
        o = sphere(am, (0, 0, 0), 0.0016, scale=(1, 1, 7.0), seg=10); o.name = "%s%d" % (name, k)   # 描いた絵：0.006・0.0032 でも、寄りのカメラ（F08a）では大きな白い楕円に見えた → 細い線に
        ph = k / n
        tt = t0 - T
        while tt < t1 + T:
            for j in range(9):
                u = j / 8.0; t = tt + u * T + ph * T
                a = 2 * math.pi * (ph + 0.55 * u); r = 0.19 * (1 - u) + 0.04 * u
                cx = bxc + (hx - bxc) * u; cy = byc + (hy - byc) * u
                z = 0.40 * (1 - u * u) + (hz + 0.005) * u * u
                key(o, "location", t, (cx + r * math.cos(a) * 1.1, cy + r * math.sin(a) * 0.9, z), "LINEAR")
            tt += T
        vis(o, t0, t1 + 0.1)
    return am


# ======================================================================== A：機内＋トイレの舞台（冒頭・1章・2章の頭）
def b_plane(cl):
    sky_world(1.0); cloud_sea(-60.0)
    inside = any(CLIPNAME.startswith(p) for p in INSIDE_CLIPS) or CLIPNAME[0] in "FRMA"
    ext = CLIPNAME in ("F01a", "F03d", "F04d", "F30g")
    if ext:
        airliner(); _clouds_move()
        return None
    cabin()
    in_lav = CLIPNAME not in ("F01b", "F13m") and not CLIPNAME.startswith(("F03", "F04a", "F04c", "A"))   # A：6章からの機内のカット   # F13m：3章の小窓（座席のまるロボ）
    P = lav(front_wall=not in_lav)
    hinge = P["hinge"]
    vis(hinge, None, None)
    # ---- 冒頭のウンチ（01-03 から便器の中 → 01-05 で吸いこまれる）
    p1 = poo(PL.POO, 1.0, "poo1"); track("poo", p1, 0.06)
    poo_suck(p1, PL.T_FLUSH1 + 0.05, PL.T_FLUSH1 + 0.4, PL.BOWL_HOLE)
    poo_vis(p1, None, PL.T_FLUSH1 + 0.42)
    btn_press(P, PL.T_PUSH1)
    rinse(PL.T_WATER1, PL.T_FLUSH1 + 0.9)
    air_streaks(PL.T_FLUSH1, PL.T_FLUSH1 + 0.6, name="air1")
    flap_open(hinge, PL.T_FLUSH1, PL.T_CLOSE1)
    ev(PL.T_FLUSH1, "gooo", 0.85, "hole")
    # ---- もう一度の絵（04-02 の少しの水・05 のゆっくり）：別のウンチ（R のカットだけ見える）
    pr = poo((PL.POO[0] - 0.065, PL.POO[1] - 0.01, PL.POO[2]), 1.0, "poo_r")   # 確認役（05-05）：ふたの真上のウンチがふたを隠し、「ぱかっと開いた」が見えなかった → もう一度の絵では、ふたの手前にずらす
    poo_suck(pr, PL.T_R_SUCK0, PL.T_R_SUCK1, PL.BOWL_HOLE)
    poo_vis(pr, None, PL.T_R_SUCK1 + 0.02 if CLIPNAME.startswith("R") else -99.0)
    rinse(PL.T_R4_WATER, s("04-04") - 0.3)
    btn_press(P, PL.T_R_PUSH)
    rinse(PL.T_R_WATER, PL.T_R_WATER1)
    flap_open(hinge, PL.T_R_OPEN, PL.T_R_CLOSE, d=0.6)
    air_streaks(PL.T_R_SUCK0 - 0.3, PL.T_R_SUCK1, slow=3.0, name="air_r")
    ev(PL.T_R_SUCK0, "gooo_slow", 0.6, "hole")
    # ---- もしもの絵（06-02：たっぷりの水がウンチを押し流す）
    if CLIPNAME.startswith("M"):
        pm_ = poo(PL.POO, 1.0, "poo_if")
        wm_ = alpha_mat("flood", "#4FA8E8", 0.0, emit=0.3, rough=0.05)
        # v1 のコメント「水が便器の外側にも貫通してる」：横に 0.20 m の玉が、便器の内側（0.17 × 0.14 m）より大きかった
        #   → 便器の内側の形に合わせた、うすい水の面（上の輪より小さい楕円）。はじめ高く、穴へ向かって小さく下がる
        cx_w = PL.BOWL[0] + 0.02
        fl_ = sphere(wm_, (cx_w, PL.BOWL[1], 0.33), 0.15, scale=(1.0, 0.8, 0.35), seg=32)
        alpha_set(wm_, PL.T_IF0, 0.0); alpha_set(wm_, PL.T_IF0 + 0.5, 0.7)
        key(fl_, "location", PL.T_IF0 + 0.3, (cx_w, PL.BOWL[1], 0.33)); key(fl_, "location", PL.T_IF1, (PL.BOWL_HOLE[0], PL.BOWL_HOLE[1], 0.15))
        key(fl_, "scale", PL.T_IF0 + 0.3, (1.0, 0.8, 0.35)); key(fl_, "scale", PL.T_IF1, (0.3, 0.3, 0.15))
        poo_suck(pm_, PL.T_IF0 + 1.4, PL.T_IF1, PL.BOWL_HOLE); poo_vis(pm_, None, PL.T_IF1 + 0.02)
        ev(PL.T_IF0 + 0.2, "flush_home", 0.35, "bowl")
    # ---- 実験用のウンチ（06-07 でぽん → 2章で吸いこまれる）
    p2 = poo(PL.POO, 1.0, "poo2")
    key(p2, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(p2, "scale", PL.T_NEWPOO, (0.001,) * 3); key(p2, "scale", PL.T_NEWPOO + 0.3, (1.12,) * 3); key(p2, "scale", PL.T_NEWPOO + 0.45, (1, 1, 1))
    ev(PL.T_NEWPOO, "pop_ui", 0.35, "poo")
    # 2章：外からボタン → 2 秒 → ゴォッ。08-01〜08-05 は引っぱられる様子をゆっくり（ふたは T_INTO まで開いたまま）
    btn_press(P, PL.T_PUSH2)
    rinse(PL.T_PUSH2 + 1.8, PL.T_FLUSH2 + 0.9)
    flap_open(hinge, PL.T_FLUSH2, PL.T_INTO + 1.2, d=0.3)
    ev(PL.T_FLUSH2, "gooo", 0.85, "hole")
    air_streaks(PL.T_FLUSH2, PL.T_INTO + 0.6, n=18, slow=2.5, name="air2")
    # v5 のコメント（08-04）「矢印の先が便器に付いてて空気を指してない」：矢印は底の穴（F08b ではふちの向こうに隠れる）を指していた
    #   → 白い線のうずの上の方（ふちの内の奥、白い線がいちばん見える所）に印を置き、矢印はそこを指す（記録の点を 24 か所測って選んだ）
    _bx, _by, _ = PL.BOWL; _u = 0.35; _a = 2 * math.pi * 8.5 / 12; _r = 0.19 * (1 - _u) + 0.04 * _u; _z = 0.40 * (1 - _u * _u) + (PL.BOWL_HOLE[2] + 0.005) * _u * _u
    track("air_pt", empty((_bx + (PL.BOWL_HOLE[0] - _bx) * _u + _r * math.cos(_a) * 1.1, _by + (PL.BOWL_HOLE[1] - _by) * _u + _r * math.sin(_a) * 0.9, _z)), 0.0)
    key(p2, "location", PL.T_FLUSH2, PL.POO); key(p2, "rotation_euler", PL.T_FLUSH2, (0, 0, 0))
    for k in range(1, 12):   # 吸われて小さくゆれる（ゆっくりの絵）
        t = PL.T_FLUSH2 + k * (PL.T_INTO - PL.T_FLUSH2) / 12
        key(p2, "rotation_euler", t, (R(4 * math.sin(k * 2.1)), R(5 * math.cos(k * 1.7)), R(8 * k)))
    poo_suck(p2, PL.T_INTO - 0.1, PL.T_INTO + 0.5, PL.BOWL_HOLE)
    poo_vis(p2, PL.T_NEWPOO - 0.05, PL.T_INTO + 0.52)
    # ---- 3章 15-02：ボタンを押すと底のふたが開く（ウンチなし。便器の寄り）
    flap_open(hinge, PL.T_FLAP15, e("15-02") + 0.6, d=0.25)
    # ---- 4章・5章（絵コンテ ../絵コンテ_3to5.md）
    ch45(P, hinge)
    ch6_lav(P, hinge)   # 6章〜9章（scenes11_6.py）
    if CLIPNAME.startswith("A25"): queue25()
    if CLIPNAME in ("A28g", "A30a", "A30d"):   # 確認役：窓の外から見ると、後ろの乗客の頭がまるロボの頭にのって見えた → このカットだけ隠す
        for o in bpy.data.objects:
            if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(("skin", "hair", "shirt")): o.hide_render = True
    # ---- まるロボ（台の上。0.35 倍）
    M = MaruR(PL.M_STAND, face=0.0, s=PL.M_S); track("maru", M.body, 0.06); track("maru_top", M.body, 0.09)
    M.at(-100.0, look=-12)
    M.at(s("01-04") + 0.1, face=90.0, look=0)                 # ボタンの方へ向く
    M.push(PL.T_PUSH1 - 0.25, d=0.05)                          # 体で押す
    M.at(PL.T_PUSH1 + 0.4, face=30.0, look=-15)                # 便器の方へ 60 度向き直る（何も起きない……きょとん）
    M.jump(PL.T_FLUSH1 + 1.5, PL.M_STAND, apex=JUMP_APEX)      # 驚いて跳ねる（天井にこつん）。予定の遅れ：首をかしげる動きを入れると 2.6 秒おくれた。高さは当たりの点検で決める（0.62 は天井を突き抜けた）
    ev(PL.T_FLUSH1 + 0.9, "bonk", 0.4, "maru_top")             # いちばん高い時刻（probe_top.py で測った）
    M.wobble(PL.T_FLUSH1 + 1.6, s("02-01"), deg=9, period=0.35)   # くらくら
    M.walk(PL.T_PEEK, PL.T_PEEK + 1.6, PL.M_PEEK)               # 歩く向きのまま便器の方を向く（向き直すと 1 秒おくれた）
    M.at(PL.T_PEEK + 1.7, look=-28)                            # 便器をのぞきこむ
    M.confused(PL.T_CONF2)
    # 1章 06：首をかしげる → のぞきこむ → うなずく
    M.at(s("06-01") - 0.5, loc=PL.M_STAND, face=20.0, look=-10, interp="CONSTANT")   # 題のあとの新しい場面（置き直しは題の間）
    M.confused(s("06-01") + 0.3)
    M.at(s("06-05") + 0.1, face=25.0, look=-30)
    M.nod(PL.T_NEWPOO + 0.5, n=1)
    # 2章 07-01：縮む（焼いたあとに打つ。体のまん中を中心に）→ 小さいまるロボに入れかえ
    SHRINK.append(M)
    Ms = MaruR(PL.M_STAND, face=20.0, s=PL.M_SMALL); track("maru_s", Ms.body, 0.02)
    Ms.at(-100.0, look=-10)
    Ms.path([(5.93, -0.065, PL.BOWL_TOP + 0.04), PL.RIM], [PL.T_HOP_RIM - 0.7, PL.T_HOP_RIM], silent=False)
    Ms.at(PL.T_HOP_RIM + 0.4, look=-8)
    Ms.lean(PL.T_PULL, PL.T_INTO, 18.0, hold=1.0)            # 08-02：穴の方へ引っぱられる
    Ms.lean(PL.T_ANT, PL.T_INTO, 28.0, hold=1.0)             # 08-03：アンテナも穴の方へ
    Ms.carry(PL.T_INTO, PL.T_INTO + 0.55, lambda t: _into_hole(t))
    SMALL.append(Ms)
    # ---- 座席のまるロボ（03〜04。画面の外の通路から跳んで入る。それより前は見せない）
    Mw = MaruR((2.0, 0.2, 0.0), face=180.0, s=PL.M_S); track("maru_w", Mw.body, 0.06); track("maru_w_top", Mw.body, 0.09)
    Mw.jump(PL.T_SEAT_ON, PL.M_SEAT, apex=0.85)                 # 当たりの点検：2 回の小さい跳びでは、ひじかけを通り抜けた → 1 回で高く跳び越える
    Mw.at(PL.T_SEAT_ON + 0.3, face=180.0, look=-8)
    Mw.at(s("03-03") + 0.2, look=-25)
    Mw.surprise(PL.T_GYO)
    Mw.at(PL.T_TURN4, face=270.0, look=0)                     # 振り返る：前（−x）へ 90 度だけ（半回転は 3 秒おくれる。カメラを斜め前に）
    Mw.at(PL.T_TURN4B, face=180.0, look=-10)
    # 13-07 の小窓：窓の外を見て、息苦しそう。確認役：gakkuri は大きく前へ倒れ、小窓では顔が下へ隠れて後ろ向きに見えた
    #   → 顔を窓に向けたまま、目を細め、少し沈んでアンテナが垂れる（maru17 の tired）
    Mw.tired(s("13-07") + 0.3, e("13-07"))
    mw_more(Mw)
    SEATM.append(Mw)
    # ---- 4章から：元の大きさのまるロボ（台の上に戻る）
    M4 = MaruR(PL.M_STAND, face=20.0, s=PL.M_S); track("maru4", M4.body, 0.06); track("maru4_top", M4.body, 0.09)
    m4_moves(M4); m4_more(M4); M4S.append(M4)                                 # 見せる時刻は焼いたあと（after_plane）
    ev(PL.T_M4, "shimmer", 0.35, "maru4")
    _clouds_move()
    return M


SEATM = []
M4S = []
M8S = []   # 11-08：透かした機体の道を進む小さなまるロボ（その文だけ見せる）


def line_tube(name, pts, m, r=0.006):
    """折れ線の細い光の管（青緑の線）"""
    obs_ = []
    for i in range(len(pts) - 1):
        a_, b_ = Vector(pts[i]), Vector(pts[i + 1]); d_ = b_ - a_
        o = cyl(m, tuple((a_ + b_) / 2), r, d_.length + r, verts=12); o.name = "%s%d" % (name, i)
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d_.normalized()); obs_.append(o)
    return obs_


def ch45(P, hinge):
    """4章・5章のトイレ（A2）の出来事：ゴォッの音・少しの水・壁の中のコンピューター・青緑の線・時計と一緒・センサー"""
    # 16-01：元の大きさのまるロボが光に包まれて戻る（確認役 2 回目：見せ場の光がなく、急に入れかわった）
    gm_ = alpha_mat("return_glow", "#E8FBF8", 0.0, emit=2.5)   # 文ごとの点検：光 6.0・0.26 m・1.5 倍では、画面の半分が白い円になった
    gl_ = sphere(gm_, (PL.M_STAND[0], PL.M_STAND[1], PL.M_STAND[2] + 0.2), 0.2, seg=24); gl_["hollow"] = 1
    vis(gl_, -100.0, -99.0)   # v7 のコメント（7:02）「まるロボが光る意味わかんない」：白い玉が光るだけで、元の大きさに戻ったと分からなかった → 光る玉はやめ、2章の「縮む」の逆に、小さい体から大きくなる（after_plane）
    alpha_set(gm_, PL.T_M4 - 0.3, 0.0); alpha_set(gm_, PL.T_M4 - 0.05, 0.55); alpha_set(gm_, PL.T_M4 + 0.25, 0.55); alpha_set(gm_, PL.T_M4 + 0.9, 0.0)
    key(gl_, "scale", PL.T_M4 - 0.3, (0.4, 0.4, 0.4)); key(gl_, "scale", PL.T_M4, (1.0, 1.0, 1.0)); key(gl_, "scale", PL.T_M4 + 0.9, (1.2, 1.2, 1.2))
    # 4章 16：「ゴォッ」の音（ウンチなし）。白い線が穴へ
    flap_open(hinge, PL.T_FLUSH16, PL.T_CLOSE16, d=0.2); ev(PL.T_FLUSH16, "gooo", 0.85, "hole")
    air_streaks(PL.T_FLUSH16, PL.T_CLOSE16, n=16, slow=1.6, name="air16")
    # 17：家のトイレと比べる（少しの水）・空気で運ぶ（白い線と少しの水）
    rinse(PL.T_WATER17, PL.T_WATER17 + 1.6)
    flap_open(hinge, PL.T_FLUSH17 + 0.3, e("17-07") + 0.2, d=0.2); air_streaks(PL.T_FLUSH17 + 0.3, e("17-07"), n=14, slow=1.6, name="air17")
    rinse(PL.T_FLUSH17, PL.T_FLUSH17 + 1.6)
    # 5章 18：後ろの壁がうすく透けて、壁の中の小さなコンピューター
    bwm = bpy.data.materials["lav_back"]
    alpha_set(bwm, PL.T_WALL18, 1.0); alpha_set(bwm, PL.T_WALL18 + 1.0, 0.15)   # 試しの絵：0.3 では緑の板がかすんだ
    bk = cube(mat("wall_in", "#2B3138", rough=0.8), (PL.LAV_X1 + 0.26, 0, 0.9), (0.02, 1.0, 1.8)); vis(bk, PL.T_WALL18 - 0.1, None)
    px, py, pz = PL.PCB
    brd = cube(mat("pcb", "#2E8B57", rough=0.4), (px, py, pz), (0.012, 0.18, 0.13), bevel=0.003)
    parts_ = [brd]
    for dy, dz, sz in ((-0.05, 0.02, (0.012, 0.05, 0.04)), (0.03, 0.03, (0.012, 0.035, 0.03)), (0.04, -0.035, (0.012, 0.05, 0.025))):
        parts_.append(cube(mat("chip", "#15181C", rough=0.3), (px - 0.01, py + dy, pz + dz), sz, bevel=0.002))
    led_m = glow_obj_mat("pcb_led", "#2FD9C8", 3.0)
    parts_.append(sphere(led_m, (px - 0.012, py - 0.065, pz - 0.04), 0.006, seg=10))
    for o in parts_: vis(o, PL.T_WALL18 - 0.1, None)
    track("pcb", brd, 0.0)
    for t_ in (s("18-06") + 0.1, s("19-04") + 0.5, s("20-20") + 0.4):
        emit_set(led_m, t_, 9.0); emit_set(led_m, t_ + 0.25, 3.0); emit_set(led_m, t_ + 0.5, 9.0); emit_set(led_m, t_ + 0.75, 3.0)
        ev(t_, "chichi", 0.3, "pcb")
    # 19：青緑の線（ボタン → 板、板 → 水の口・底のふた）
    bx, by, bz = PL.BUTTON; hx, hy, hz = PL.BOWL_HOLE
    lm_b = glow_obj_mat("line_btn", "#2FD9C8", 0.0); lm_w = glow_obj_mat("line_water", "#2FD9C8", 0.0); lm_f = glow_obj_mat("line_flap", "#2FD9C8", 0.0)
    Lb = line_tube("line_btn", [(bx + 0.01, by, bz), (px - 0.006, by, bz), (px - 0.006, py, pz + 0.05)], lm_b)
    Lw = line_tube("line_water", [(px - 0.006, py - 0.08, pz), (px - 0.006, -0.24, pz), (px - 0.006, -0.24, 0.40), (6.13, -0.24, 0.40)], lm_w)
    Lf = line_tube("line_flap", [(px - 0.006, py - 0.08, pz - 0.05), (px - 0.03, -0.20, pz - 0.05), (px - 0.03, -0.20, 0.08), (hx + 0.05, hy, 0.08), (hx + 0.05, hy, hz - 0.02)], lm_f)
    for o in Lb + Lw + Lf: vis(o, s("19-01") - 0.1, None)
    track("water_port", empty((6.12, -0.24, 0.40)), 0.0); track("flap_port", empty((hx, hy, hz)), 0.0)
    def pulse(m_, t_, base=0.8):
        emit_set(m_, t_, 6.0); emit_set(m_, t_ + 0.5, base)
    emit_set(lm_b, s("19-01"), 0.8); pulse(lm_b, PL.T_SIG19 + 0.05); ev(PL.T_SIG19 + 0.05, "zoom", 0.25, "pcb")
    emit_set(lm_w, PL.T_LINES19, 0.0); emit_set(lm_w, PL.T_LINES19 + 0.5, 4.0); emit_set(lm_w, e("19-05") + 0.5, 0.8)
    emit_set(lm_f, PL.T_LINES19 + 0.4, 0.0); emit_set(lm_f, PL.T_LINES19 + 0.9, 4.0); emit_set(lm_f, e("19-05") + 0.5, 0.8)
    btn_press(P, PL.T_SIG19)
    # 20：時計と一緒に（ウンチを 1 つ置く → 0 秒 押す → 1.8 秒 水 → 2 秒 ふた・ゴォッ → 6 秒 閉じる）
    p3 = poo(PL.POO, 1.0, "poo3")
    key(p3, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(p3, "scale", s("20-01") + 0.2, (0.001,) * 3); key(p3, "scale", s("20-01") + 0.5, (1.12,) * 3); key(p3, "scale", s("20-01") + 0.65, (1, 1, 1))
    ev(s("20-01") + 0.2, "pop_ui", 0.3, "poo")
    btn_press(P, PL.T_PUSH20); pulse(lm_b, PL.T_PUSH20 + 0.05)
    pulse(lm_w, PL.T_W20 - 0.15); rinse(PL.T_W20, PL.T_OPEN20 + 0.6)
    pulse(lm_f, wp("20-13", "底のふたを") - 0.2, 2.5); ev(wp("20-13", "底のふたを") - 0.2, "pi", 0.2, "pcb")
    flap_open(hinge, PL.T_OPEN20, PL.T_CLOSE20, d=0.2); ev(PL.T_OPEN20, "gooo", 0.85, "hole")
    air_streaks(PL.T_OPEN20, PL.T_CLOSE20, n=16, slow=1.4, name="air20")
    key(p3, "location", PL.T_OPEN20, PL.POO); poo_suck(p3, PL.T_OPEN20 + 0.05, PL.T_OPEN20 + 0.5, PL.BOWL_HOLE); poo_vis(p3, s("20-01") + 0.15, PL.T_OPEN20 + 0.52)
    # 21：センサー（ボタンの左の小さな黒い丸い窓）→ 近づくと ゴォッ
    sx, sy, sz = PL.SENSOR
    sen = cyl(mat("sensor", "#14181D", rough=0.15, coat=0.6), (sx - 0.002, sy, sz), 0.035, 0.012, rot=(0, R(90), 0), verts=32)
    sring = add(bpy.ops.mesh.primitive_torus_add, mat("sensor_ring", "#9AA5B1", metal=0.6, rough=0.3), (sx - 0.006, sy, sz), rot=(0, R(90), 0), major_radius=0.038, minor_radius=0.006)
    for o in (sen, sring): vis(o, PL.T_SENSOR21 - 0.05, None)
    track("sensor", empty((sx - 0.01, sy, sz)), 0.0)
    ev(PL.T_SENSOR21, "pop_ui", 0.25, "sensor")
    flap_open(hinge, PL.T_FLUSH21, e("21-04") + 0.4, d=0.2); ev(PL.T_FLUSH21, "gooo", 0.85, "hole")
    air_streaks(PL.T_FLUSH21, e("21-04") + 0.2, n=14, slow=1.2, name="air21")
    for o in Lb + Lw + Lf: pass
    lm_s = glow_obj_mat("line_sensor", "#2FD9C8", 0.0)
    Ls = line_tube("line_sensor", [(sx + 0.01, sy, sz), (px - 0.006, sy, sz), (px - 0.006, py - 0.05, pz + 0.05)], lm_s)
    for o in Ls: vis(o, s("21-07") - 0.1, None)
    for m_ in (lm_b, lm_w, lm_f, lm_s): emit_set(m_, s("21-07") + 0.3, 0.8); emit_set(m_, s("21-07") + 0.8, 5.0)


def m4_moves(M4):
    """4章から戻った元の大きさのまるロボの動き"""
    M4.at(-100.0, look=-10)
    M4.surprise(PL.T_FLUSH16 + 0.1)                              # 16-01：体をすくめる
    M4.at(s("16-04") + 0.1, face=-55.0, look=0)                   # 寄りのカット（F16d など）では、顔をカメラの方へ（試しの絵：壁の方を向いて顔が見えなかった）
    M4.nod(s("16-05") + 0.4, n=2)                                 # 16-05：うんうん
    M4.confused(s("17-01") + 0.3)                                 # 17-01：なぜ？
    M4.at(s("17-02") + 0.3, face=10.0, look=-25)                  # 17-02〜04：便器を見る
    M4.at(s("17-05") - 0.2, face=-55.0, look=0)
    M4.wobble(s("17-05") + 0.5, s("17-05") + 2.2, deg=10, period=0.45)   # 17-05：重い……おっとっと
    M4.nod(s("17-10") + 0.3, n=1)
    M4.at(s("18-03") - 0.3, face=-55.0, look=0)
    M4.confused(s("18-03") + 0.3)                                 # 18-03：あの間は？
    M4.walk(s("18-04") + 0.1, s("18-04") + 2.9, (6.03, 0.28, 0.45))   # 18-04：壁に体を近づけて、のぞく（壁の方へ歩くので、向きは壁のまま）
    # 19-01「ボタンは、ただの合図」：文ごとの点検：壁にくっついたまるロボの目がボタンを隠した → 一歩さがってボタンを見せ、19-02 で寄って押す
    #   試しの絵：backstep と walk では 1.3 秒おくれ、ふり向いて歩いた → 向きを変えずに、すべるように 0.14 m さがって、押す前に戻る（carry）
    _c0, _c1 = s("19-01") + 0.1, PL.T_SIG19 - 0.35
    M4.carry(_c0, _c1, lambda t_, a_=_c0, b_=_c1: (-0.14 * min(1.0, max(0.0, (t_ - a_) / 0.5), max(0.0, min(1.0, (b_ - t_) / 0.5))), 0.0, 0.0))
    M4.push(PL.T_SIG19 - 0.25, d=0.05)                            # 19-02：体でボタンを押す
    M4.at(PL.T_SIG19 + 0.5, face=60.0, look=-15)                  # 19-02〜05：線を目で追う
    M4.at(s("19-03") + 0.1, face=-55.0, look=0)
    M4.at(PL.T_LINES19 + 0.3, face=20.0, look=-30)
    M4.at(s("20-01") - 0.4, loc=(6.0, 0.28, 0.45), face=90.0, look=0)
    M4.push(PL.T_PUSH20 - 0.25, d=0.05)                           # 20-02：押した瞬間が 0 秒
    M4.at(PL.T_PUSH20 + 0.4, face=30.0, look=-20)
    M4.at(s("20-05") - 0.3, face=-55.0, look=0)
    M4.lean(s("20-05") + 0.3, s("20-05") + 0.9, 8.0, hold=e("20-06") - s("20-05") - 0.9)   # 20-05：じっと待つ。文ごとの点検：gakkuri では上から頭のてっぺんしか見えず、目が下のはしに → 少しだけ傾けて顔を見せる
    M4.crouch(s("20-08") + 0.5, d=0.7); M4.hop(s("20-08") + 1.2, h=0.3)   # 20-08 の小窓：体を縮めてためて、ぴょん（確認役 2 回目：上下するだけ）
    M4.nod(s("20-15") + 0.2, n=2)                                 # 20-14〜15：こんどは跳ねずに、うんうん（確認役 2 回目：20-14 は便器の中を見せるので、うなずきは 20-15 の頭に）
    M4.at(e("20-20") + 0.3, face=60.0, look=0)
    # 確認役（2 回目）：21-01 でセンサーがまるロボの体の裏に隠れた → 20-20 のあと、センサーから少し離れて（向きを変えずにすべる）、21-02 で歩いて寄る
    _s0, _s1 = e("20-20") + 0.4, s("21-01") + 0.1
    M4.carry(_s0, _s1, lambda t_, a_=_s0, b_=_s1: (0.0, -0.22 * min(1.0, max(0.0, (t_ - a_) / (b_ - a_))), 0.0))
    M4.walk(PL.T_WALK21, PL.T_WALK21 + 1.8, PL.M_SENSOR)          # 21-02：センサーへそっと近づく
    M4.jump(PL.T_FLUSH21 + 1.7, PL.M_SENSOR, apex=JUMP_APEX)      # 21-04：またびっくりして跳ねる（冒頭と同じ。天井にこつん）
    ev(PL.T_FLUSH21 + 1.1, "bonk", 0.4, "maru4_top")
    M4.at(s("21-05") + 1.2, face=-55.0, look=0)
    M4.nod(s("21-07") + 0.6, n=2)




def _clouds_move():
    cl_ = next(o for o in bpy.data.objects if o.data and getattr(o.data, "materials", None) and o.data.materials and o.data.materials[0].name.startswith("clouds"))
    # 確認役で調べた：前の打ち方では、0 秒で雲の海が x 3.4 km 先にずれ、機体の下に雲がなかった（どのカットにも雲が映っていなかった）
    #   → 機体は −x へ進むので、雲は +x へ 40 m/秒。150 秒でまん中（30 km の海が、カメラのいる所をいつもおおう）
    # 確認役（30-07）：16 分のころには雲の海が 34 km 先へ流れ去り、雲が映らなかった → 10 分より後のカットは、カットの頭をまん中に（前のカットは前と同じ）
    c0 = 150.0 if CLOCK.get("T0", 0.0) < 600 else CLOCK["T0"] + 3.0
    key(cl_, "location", -100.0, (40.0 * (-100.0 - c0), 0, cl_.location[2]), "LINEAR"); key(cl_, "location", 2000.0, (40.0 * (2000.0 - c0), 0, cl_.location[2]), "LINEAR")


SHRINK = []; SMALL = []; MOVES_T = []
JUMP_APEX = float(os.environ.get("JUMP_APEX", "0.49"))   # probe_top.py で測った：0.49 で頭の先が 1.49 m（天井 1.50 m にこつん）


def _into_hole(t):
    u = max(0.0, min(1.0, (t - PL.T_INTO) / 0.55)); uu = u * u
    hx, hy, hz = PL.BOWL_HOLE; rx, ry, rz = PL.RIM
    return ((hx - rx) * min(1, 2 * u), (hy - ry) * min(1, 2 * u), -(0.25 * uu))


def after_plane(M):
    """焼いたあと：07-01 で大きいまるロボが縮んで消え、小さいまるロボが現れる"""
    if M is None: return
    for Mb in SHRINK:
        par = Mb.h.parent
        bpy.context.scene.frame_set(int(round(f(PL.T_SHRINK0)))); bpy.context.view_layer.update()
        O = par.matrix_world.translation.copy(); c = Vector((PL.M_STAND[0], PL.M_STAND[1], PL.M_STAND[2] + 0.2))
        n = 12; k1 = PL.M_SMALL / PL.M_S
        for i in range(n + 1):
            u = i / n; uu = u * u * (3 - 2 * u); k = 1.0 - (1.0 - k1) * uu
            d = (c - O) * (1 - k) - Vector((0, 0, 0.2 * (1 - k)))
            key(par, "scale", PL.T_SHRINK0 + (PL.T_SHRINK1 - PL.T_SHRINK0) * u, (Mb.s * k,) * 3, "LINEAR")
            key(par, "delta_location", PL.T_SHRINK0 + (PL.T_SHRINK1 - PL.T_SHRINK0) * u, tuple(d), "LINEAR")
        for o in [par] + list(par.children_recursive):
            if o.type in ("MESH", "CURVE"): vis(o, None, PL.T_SHRINK1)
        ev(PL.T_SHRINK0, "shimmer", 0.35, "maru_c")
    for Ms in SMALL:
        par = Ms.h.parent
        for o in [par] + list(par.children_recursive):
            if o.type in ("MESH", "CURVE"): vis(o, PL.T_SHRINK1, PL.T_INTO + 0.55)
        if CLIPNAME.startswith(("R", "M")) or (CLIPNAME < "F07"): pass
    for M4 in M4S:
        for o in [M4.h.parent] + list(M4.h.parent.children_recursive):
            if o.type in ("MESH", "CURVE"): vis(o, PL.T_M4, None)
        # v7 のコメント：16-01 で、2章で縮んだ大きさから元の大きさへ、体のまん中を中心に大きくなる（07-01 の逆）
        par = M4.h.parent; T0g, T1g = PL.T_M4, PL.T_M4 + 1.1
        bpy.context.scene.frame_set(int(round(f(T1g + 0.1)))); bpy.context.view_layer.update()
        O = par.matrix_world.translation.copy(); c = Vector((PL.M_STAND[0], PL.M_STAND[1], PL.M_STAND[2] + 0.2))
        k1 = PL.M_SMALL / PL.M_S
        for i in range(13):
            u = i / 12; uu = u * u * (3 - 2 * u); k = k1 + (1.0 - k1) * uu
            d = (c - O) * (1 - k) - Vector((0, 0, 0.2 * (1 - k)))
            key(par, "scale", T0g + (T1g - T0g) * u, (M4.s * k,) * 3, "LINEAR")
            key(par, "delta_location", T0g + (T1g - T0g) * u, tuple(d), "LINEAR")
    for Mw in SEATM:
        par = Mw.h.parent
        for o in [par] + list(par.children_recursive):
            if o.type in ("MESH", "CURVE"): vis(o, s("03-01") - 0.2, None)
    if CLIPNAME.startswith("F29") and M4S: hankie_after(M4S[0])   # 29-03〜：ハンカチ（まるロボの頭の場所から）
    if CLIPNAME.startswith(("R", "M")):   # もう一度の絵・もしもの絵：まるロボは映さない
        for Mb in SHRINK + SMALL + SEATM:
            for o in [Mb.h.parent] + list(Mb.h.parent.children_recursive):
                if o.type in ("MESH", "CURVE"): vis(o, None, -99.0)
    return None


# ======================================================================== B1：管の中（まるロボ 0.35 倍と同じ比の大きな舞台。+x へ流れる）
B_TA = s("09-01") - 1.0           # ゆっくりの流れの始まり
B_V = 0.9                         # ゆっくりの速さ（m/秒）
B_JUMP = 30.0                     # 本当の速さ（ビュンッ）で進む長さ
B_T1 = s("10-02") + 1.0           # 管の中の動きの終わり（10-01 のカットの終わりまで。近さの点検：前は 10-01 の途中で止まり、カメラが追いこした）


def b_x(t):
    """管の中でのウンチの先の x（時刻 t）"""
    if t <= PL.T_BIG: return 2.0 + B_V * (t - B_TA)
    u = min(1.0, (t - PL.T_BIG) / 0.45); x_b = 2.0 + B_V * (PL.T_BIG - B_TA)
    if u < 1.0: return x_b + B_JUMP * u * u * (3 - 2 * u)
    return x_b + B_JUMP + B_V * (t - PL.T_BIG - 0.45)


PIPE_END = None


def b_pipe(cl):
    global PIPE_END
    world("#05070A", 0.0)
    y0, z0, R_ = PL.PIPE_Y, PL.PIPE_Z, PL.PIPE_R
    PIPE_END = b_x(s("10-01")) + 3.2
    L = PIPE_END + 6.0
    pm = mat("pipe_in", "#E9EEF3", rough=0.35, emit=0.12)
    pp = add(bpy.ops.mesh.primitive_cylinder_add, pm, ((PIPE_END - 6.0) / 2, y0, z0), rot=(0, R(90), 0), radius=R_, depth=L, vertices=64, end_fill_type='NOTHING'); pp["hollow"] = 1
    rm = mat("pipe_ring", "#B9C2CC", rough=0.4)
    for k in range(int(-6), int(PIPE_END) + 1):
        rg_ = add(bpy.ops.mesh.primitive_torus_add, rm, (k, y0, z0), rot=(0, R(90), 0), major_radius=R_ - 0.002, minor_radius=0.009, major_segments=48, minor_segments=8)   # 当たりの点検：太い輪（2.2 cm 出る）に足が入った → 細く（1 cm）
        rg_["hollow"] = 1   # 輪の内わくは管の床から 2.1 cm 上・まるロボの足は 3 cm 上（計算で確かめた）。hitcheck は輪を「うすい物」として外わくの箱全体を数えるので外す
    # 管の先（タンクの明るい中）
    em = glow_obj_mat("pipe_exit", "#DFF3FF", 0.0)
    plane(em, (PIPE_END + 0.05, y0, z0), (1.4, 1.4), rot=(0, R(90), 0))
    emit_set(em, PL.T_TANK_OPEN, 0.0); emit_set(em, PL.T_TANK_OPEN + 0.8, 4.0)
    for k in range(6):   # やわらかい明かり（管の中を進む）
        bpy.ops.object.light_add(type='POINT', location=(k * 6.0, y0, z0 + 0.3)); lt = bpy.context.object; lt.data.energy = 14; lt.data.shadow_soft_size = 0.3
    floor_z = z0 - R_ + 0.03     # 継ぎ目の輪（1 cm）より上（空気に運ばれて少し浮いている）
    po = poo((b_x(B_TA), y0 + 0.05, floor_z), PL.M_S / PL.M_SMALL * 1.0 * 0.95, "poo_big"); track("poo", po, 0.18)
    for k in range(0, int((B_T1 - B_TA) / 0.1)):
        t = B_TA + k * 0.1
        key(po, "location", t, (b_x(t), y0 + 0.05 + 0.03 * math.sin(t * 2.3), floor_z + 0.03 * abs(math.sin(t * 3.1))), "LINEAR")
        key(po, "rotation_euler", t, (R(3 * math.sin(t * 2.0)), 0, R(6 * math.sin(t * 1.3))), "LINEAR")
    # 空気の流れの白い線（管の中を先へ流れる）
    am = glow_obj_mat("pipe_air", "#FFFFFF", 3.5)
    rnd = random.Random(7)
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.15, R_ - 0.12); off = rnd.uniform(0, 6.0)
        o = sphere(am, (0, 0, 0), 0.01, scale=(9, 1, 1), seg=8)
        for j in range(0, int((B_T1 - B_TA) / 0.1)):
            t = B_TA + j * 0.1
            x = b_x(t) - 2.0 + ((off + 2.6 * (t - B_TA)) % 6.0)
            key(o, "location", t, (x, y0 + r * math.cos(a), z0 + r * math.sin(a)), "LINEAR")
    M = MaruR((b_x(B_TA) - PL.P_POO_GAP, y0, floor_z), face=90.0, s=PL.M_S); track("maru", M.body, 0.06); track("maru_top", M.body, 0.09)
    x0m = b_x(B_TA) - PL.P_POO_GAP
    M.carry(B_TA, B_T1, lambda t: (b_x(t) - PL.P_POO_GAP - x0m, 0.0, 0.0))
    M.at(-100.0, look=0)
    M.lean(s("09-04") + 0.1, e("09-04"), 14.0, hold=0.8)         # ふんばる
    M.dizzy(s("09-08"), e("09-08") + 0.3)                        # 目がぐるぐる（確認役：wobble ではゆれるだけで目が回らなかった → 目が円を描く dizzy）
    ev(PL.T_BIG, "byun", 0.8, "")
    ev(s("09-01") - 0.3, "low_wind", 0.25, "")
    return M


# ======================================================================== B2：タンクの中
def b_tank(cl):
    world("#0A0F14", 0.0)
    cx, cy, cz = PL.TANK; R_, H = PL.TANK_R, PL.TANK_H
    tm = mat("tank_in", "#D3E8F4", rough=0.45, emit=0.18)
    tw_ = add(bpy.ops.mesh.primitive_cylinder_add, tm, (cx, cy, cz + H / 2), radius=R_, depth=H, vertices=64, end_fill_type='NOTHING'); tw_["hollow"] = 1
    dome = sphere(tm, (cx, cy, cz + H), R_, scale=(1, 1, 0.45), seg=64); dome["hollow"] = 1
    # 文ごとの点検：つぶした球の下半分が、タンクの中の 2 m の高さにふたをして、入口の管と上の出口を隠していた（どのカットにも映らなかった）
    #   → 上半分だけ残す（丸い天井）
    import bmesh
    bm_ = bmesh.new(); bm_.from_mesh(dome.data)
    bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if v.co.z < -1e-4], context='VERTS')
    bm_.to_mesh(dome.data); bm_.free()
    plane(noise_tex_mat("tank_floor", "#C4DCEB", "#D6E9F4", scale=2.0), (cx, cy, cz + 0.002), (2 * R_ + 0.2, 2 * R_ + 0.2))
    for z in (0.9, 1.9, 2.9):
        rb_ = add(bpy.ops.mesh.primitive_torus_add, mat("tank_rib", "#B6CEDD", rough=0.4), (cx, cy, cz + z), major_radius=R_ - 0.01, minor_radius=0.03); rb_["hollow"] = 1   # かべの輪（まるロボから 1.4 m 以上はなれている）
    # 入ってくる管（上の方から下へ曲がる）と、上の空気の出口
    IN = (cx + 1.7, cy, cz)
    i1 = add(bpy.ops.mesh.primitive_cylinder_add, mat("tank_inlet", "#E9EEF2", rough=0.3), (IN[0], IN[1], cz + 3.65), radius=0.42, depth=2.1, vertices=40, end_fill_type='NOTHING'); i1["hollow"] = 1   # 文ごとの点検：天井を直したら、短い管が宙に浮いて見えた → 丸い天井までのばす
    i2 = add(bpy.ops.mesh.primitive_cylinder_add, mat("inlet_dark", "#2A3138", rough=0.8), (IN[0], IN[1], cz + 3.67), radius=0.40, depth=2.06, vertices=40, end_fill_type='NOTHING'); i2["hollow"] = 1   # 当たりの点検：入口の暗い板をまるロボが通り抜けた → 穴のあいた筒（中が暗い）
    add(bpy.ops.mesh.primitive_torus_add, mat("outlet_ring", "#7FA0B4", rough=0.3), (cx, cy, cz + H + R_ * 0.45 - 0.02), major_radius=0.35, minor_radius=0.05)
    cyl(mat("outlet_dark", "#1B2228", rough=0.9), (cx, cy, cz + H + R_ * 0.45 - 0.01), 0.33, 0.05, verts=40)
    op_ = empty((cx, cy, cz + H + R_ * 0.45)); op_.name = "outlet_pt"; track("outlet", op_, 0.0)   # 文ごとの点検：丸い天井の印は天井の下のふち（3.4 m）で、「上の出口」の輪が出口の下にずれた → 出口の点
    bpy.ops.object.light_add(type='AREA', location=(cx, cy, cz + 3.4)); a = bpy.context.object; a.data.energy = 120; a.data.size = 3.0   # 天井を上半分にしたら、前は球の中に閉じこめられていた明かりが出て、白くとんだ → 600 から下げる
    # ウンチ：入口から落ちて、ころん → 少し転がる
    land = (cx + 1.35, cy - 0.45, cz)
    po = poo((IN[0], IN[1], cz + 2.5), PL.M_S / PL.M_SMALL * 0.95, "poo_t"); track("poo", po, 0.2)
    key(po, "location", -100.0, (IN[0], IN[1], cz + 2.7), "CONSTANT")
    key(po, "location", PL.T_LAND_POO - 0.55, (IN[0], IN[1], cz + 2.55))
    key(po, "location", PL.T_LAND_POO, (IN[0] - 0.15, IN[1] - 0.25, cz), "LINEAR")
    key(po, "location", PL.T_LAND_POO + 0.6, land); key(po, "rotation_euler", PL.T_LAND_POO, (0, 0, 0)); key(po, "rotation_euler", PL.T_LAND_POO + 0.6, (0, R(10), R(40)))
    key(po, "rotation_euler", PL.T_LAND_POO + 1.0, (0, 0, R(40)))
    ev(PL.T_LAND_POO, "koron", 0.45, "poo")
    M = MaruR((IN[0], IN[1] + 0.05, cz), face=200.0, s=PL.M_S); track("maru", M.body, 0.06); track("maru_top", M.body, 0.09)
    M.drop(PL.T_LAND_MARU - 0.55, PL.T_LAND_MARU, 2.5)
    MOVES_T.append((M, PL.T_LAND_MARU - 0.56))                 # 落ちてくる前（入口の管の中）は見せない
    ev(PL.T_LAND_MARU, "koron", 0.4, "maru")
    M.at(PL.T_LAND_MARU + 0.8, face=325.0, look=-10)               # 横のウンチを見る（face＝atan2(−dx, dy)−180。試しの絵：215 では反対を向いて顔が見えなかった）
    M.relief(PL.T_RELIEF)                                        # ほっとする（確認役：sigh のあとのまばたきで目が点になり、驚いた顔に見えた）
    M.at(PL.T_LOOKUP, look=15)                                   # 上を見上げる（15 度まで）
    M.at(e("11-06") + 0.3, look=0)
    M.confused(PL.T_CONF12)                                      # 12-01：冒頭のもう 1 つの不思議（首をかしげる）
    M.at(s("12-03") + 0.2, look=12)                              # 12-03：窓の外（上）を思う
    M.at(s("15-06") - 0.3, look=0)
    M.nod(s("15-06") + 0.5, n=2)                                 # 15-06 の小窓：うなずく（確認役：台本の「まるロボの小窓でうなずく」がなかった）
    # 白い線：タンクの中をうずまいて（11-02）上の出口へ（11-03〜）
    am = glow_obj_mat("tank_air", "#FFFFFF", 0.0)
    emit_set(am, s("11-02") - 0.2, 4.0); emit_set(am, e("11-06") + 0.5, 0.0)
    for k in range(20):
        o = sphere(am, (0, 0, 0), 0.025, scale=(1, 1, 4), seg=8); ph = k / 20.0
        vis(o, s("11-02") - 0.3, e("11-06") + 0.6)   # 光らない間も白い玉が見えた（10-02 から）→ 出す間だけ見せる
        for j in range(0, int((e("11-06") + 1.0 - s("11-02") + 1.0) / 0.1)):
            t = s("11-02") - 0.5 + j * 0.1
            up = max(0.0, min(1.0, (t - PL.T_AIR_UP) / 2.0))
            cyc = ((t * 0.45 + ph) % 1.0)
            a = 2 * math.pi * (ph + t * 0.35); r = (2.2 * (1 - up) + 0.25 * up) * (0.7 + 0.3 * math.sin(ph * 9))
            z = cz + 0.6 + (1.8 * (1 - up) + (H + R_ * 0.45 - 0.6) * cyc * up)
            key(o, "location", t, (cx + r * math.cos(a), cy + r * math.sin(a), z), "LINEAR")
    poo_vis(po, None, s("16-01"))   # 4章からは、タンクの中の小さいまるロボとウンチは映さない（元の大きさに戻った）
    ch6_tank()   # 7章 26：音で測るセンサー（scenes11_6.py）
    return M


# ======================================================================== C：真横から透かした機体
def b_xray(cl):
    sky_world(0.5)   # 描いた絵：明るい空と雲で、透かした機体が見えなかった → 空を濃く・雲は出さない
    y = PL.X_Y
    airliner(glass=True, y=y)
    plane(alpha_mat("x_floor", "#A9B6C2", 0.35), ((PL.FUS_X0 + PL.FUS_X1) / 2, y, 0.0), (PL.FUS_X1 - PL.FUS_X0, 3.4))
    lx, _ = PL.X_LAV
    lv = cube(alpha_mat("x_lav", "#F4EEDF", 0.55), (lx, y, 0.75), (0.95, 1.0, 1.5))
    bw = cyl(mat("x_bowl", "#FFFFFF", rough=0.3), (lx + 0.1, y, 0.2), 0.2, 0.4)
    tx, _, tz = PL.X_TANK
    # 管（床の下。青緑のふち）：トイレ → 下へ → 後ろへ → タンク
    pmat = glow_obj_mat("x_pipe", "#2FD9C8", 2.5)
    _p1 = cyl(pmat, (lx + 0.1, y, -0.15), 0.07, 0.4)
    _p2 = cyl(pmat, ((lx + 0.1 + tx - 1.0) / 2, y, -0.35), 0.07, tx - 1.0 - lx - 0.1, rot=(0, R(90), 0))
    for _o in (_p1, _p2): vis(_o, None, s("12-01") - 0.3)   # 確認役（3章）：この青緑の管がずっと見えていて、15-03 の「順に光る道」が最初から光って見えた → 3章からは道の線（光る時刻に出る）だけ
    tank = add(bpy.ops.mesh.primitive_cylinder_add, glow_obj_mat("x_tank", "#9FD4EC", 0.3), (tx, y, tz), rot=(0, R(90), 0), radius=0.55, depth=1.8, vertices=40)
    for sg in (-1, 1): sphere(glow_obj_mat("x_tank_end", "#9FD4EC", 0.3), (tx + sg * 0.9, y, tz), 0.55, scale=(0.45, 1, 1), seg=24)
    om = glow_obj_mat("x_out", "#E6EEF4", 0.3)
    # v1 のコメント「外に出てるのが分かりにくい」（11-04）：出口の管がカメラの方（−y）へのびて、真横からは点にしか見えなかった
    #   → タンクの上から後ろへのび、機体の腹を抜けて下の外へ（真横から道が見える）。X_OUT の折れ線
    line_tube("x_outp", X_OUT_PTS(y)[:4], om, r=0.06)
    track("x_tank", tank, 0.0); track("x_lav", lv, 0.0); track("x_pipe_mid", bw, -0.5)
    track("x_nose", empty((PL.FUS_X0 - 3.0, y, 1.0)), 0.0); track("x_tail", empty((PL.FUS_X1 + 5.5, y, 1.0)), 0.0)   # 09-09 の物さし（機体の前と後ろ）
    track("x_front", empty((PL.FUS_X0 + 1.0, y, 1.0)), 0.0); track("x_back", empty((PL.FUS_X1 - 1.0, y, 1.0)), 0.0)   # 札「前」「後ろ」（物さしの印は機体の外で、09-02 の画面の外だった）
    # 光る順：09-02 管 → 10-06 タンク → 11-04 出口から外へ白い線 → 11-08 便器・管・タンクの順に
    emit_set(pmat, PL.T_X_PIPE0, 0.4); emit_set(pmat, PL.T_X_PIPE0 + 0.8, 5.0); emit_set(pmat, PL.T_X_PIPE1 + 1.0, 0.6)
    tm = tank.data.materials[0]
    emit_set(tm, PL.T_X_TANK, 0.3); emit_set(tm, PL.T_X_TANK + 0.6, 4.0); emit_set(tm, e("10-06") + 1.0, 0.4)
    am = glow_obj_mat("x_air", "#FFFFFF", 0.0)
    emit_set(am, PL.T_X_AIR, 6.0); emit_set(am, e("11-04") + 0.8, 0.0)
    pts_ = [Vector(p_) for p_ in X_OUT_PTS(y)]
    Ls_ = [0.0]
    for i in range(len(pts_) - 1): Ls_.append(Ls_[-1] + (pts_[i + 1] - pts_[i]).length)
    def along_o(u):
        d_ = u * Ls_[-1]
        for i in range(len(pts_) - 1):
            if d_ <= Ls_[i + 1] or i == len(pts_) - 2:
                return pts_[i].lerp(pts_[i + 1], max(0.0, min(1.0, (d_ - Ls_[i]) / max(1e-6, Ls_[i + 1] - Ls_[i]))))
    for k in range(16):
        o = sphere(am, (0, 0, 0), 0.09, seg=8)
        vis(o, PL.T_X_AIR - 0.5, e("11-04") + 0.8)   # v2 の点検：11-08 で皮を消すと、光らない白い玉が出口の道に並んで見えた
        for j in range(0, 80):
            t = PL.T_X_AIR - 0.5 + j * 0.1; u = ((t - PL.T_X_AIR) * 0.45 + k / 16.0) % 1.0
            key(o, "location", t, tuple(along_o(u) + Vector((0.25 * u * math.sin(k * 2.1), 0, 0))), "LINEAR")
    track("x_exit_in", empty(tuple(pts_[2])), 0.0); track("x_exit_out", empty(tuple(pts_[-1])), 0.0)
    # v1 のコメント（11-08）「小さなウンチとまるロボ映してセリフに合わせて動かして」：便器の底の穴 → 細い管 → 後ろのタンクへ、言葉の時刻に
    px8 = poo((0, 0, 0), 3.2, "poo_x8"); poo_vis(px8, s("11-08") - 0.3, e("11-08") + 0.8)
    rt_ = ROUTE8(y); at_route = route8; T_d = e("11-08") + 0.2
    # 確認役（11-08）：ウンチとまるロボが青緑の線の前のもやの中を動き、管の「中」を進むように見えなかった → その文の間だけ、道に太い透けた管をかぶせる
    sm_ = alpha_mat("route8_sleeve", "#8FE3DA", 0.12)   # v2 の点検：0.22＋光で、白いもやになった → 薄く・光なし
    # v2 の点検（11-08）：カメラが機体の皮（半径 2 m）の外で、白い皮と窓ごしに見て、もやで何も見えなかった
    #   → その文の間だけ、皮と窓を消し・トイレの箱を薄くする（便器・管・タンク・床は残す）
    for nm_, a0_, a1_ in (("x_skin", 0.42, 0.0), ("x_win", 0.7, 0.0), ("x_lav", 0.55, 0.12)):
        m_ = bpy.data.materials.get(nm_)
        if m_: alpha_set(m_, s("11-08") - 0.40, a0_); alpha_set(m_, s("11-08") - 0.31, a1_); alpha_set(m_, e("11-08") + 0.8, a1_); alpha_set(m_, e("11-08") + 1.0, a0_)
    for o in line_tube("route8_sleeve", [tuple(p_ + Vector((0, 0.25, -0.1))) for p_ in rt_], sm_, r=0.42): vis(o, s("11-08") - 0.3, e("11-08") + 0.8); o["hollow"] = 1
    # v2 の点検：管の中をカメラが追うと、まわりが一色で、進んでいるのが分からなかった → 透けた管に 0.7 m ごとの輪（流れていく目印）
    rm_ = alpha_mat("route8_ring", "#BFF3EC", 0.3, emit=0.3)   # 試しの絵：0.55・太さ 0.018 では、輪がまるロボを横切って目立った → 細く薄く
    for i_ in range(len(rt_) - 1):
        a_, b_ = rt_[i_] + Vector((0, 0.25, -0.1)), rt_[i_ + 1] + Vector((0, 0.25, -0.1)); d_ = b_ - a_
        for j_ in range(1, max(1, int(d_.length / 0.7)) + 1):
            o = add(bpy.ops.mesh.primitive_torus_add, rm_, tuple(a_.lerp(b_, j_ / (int(d_.length / 0.7) + 1))), major_radius=0.42, minor_radius=0.008)
            o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d_.normalized()); o["hollow"] = 1
            vis(o, s("11-08") - 0.3, e("11-08") + 0.8)
    fl_m = bpy.data.materials.get("x_floor")
    if fl_m: alpha_set(fl_m, s("11-08") - 0.4, 0.35); alpha_set(fl_m, s("11-08") - 0.2, 0.08); alpha_set(fl_m, e("11-08") + 0.8, 0.08); alpha_set(fl_m, e("11-08") + 1.0, 0.35)
    M8 = MaruR(tuple(rt_[0]), face=0.0, s=0.42); track("maru8", M8.body, 0.06)
    M8S.append(M8)
    for j in range(0, 70):
        t_ = s("11-08") - 0.5 + j * 0.1
        key(px8, "location", t_, tuple(at_route(t_) + Vector((0, 0.25, -0.18))), "LINEAR")
    x80 = at_route(s("11-08") - 0.5, -1.0) + Vector((0, 0.25, -0.18))
    M8.at(-100.0, loc=tuple(x80), face=90.0)
    M8.carry(s("11-08") - 0.5, T_d + 0.5, lambda t_: tuple(at_route(t_, -1.0) + Vector((0, 0.25, -0.18)) - x80))
    track("poo_x8", px8, 0.4)
    bm_ = bw.data.materials[0]
    for k, (m_, t_) in enumerate([(bm_, PL.T_X_ROUTE), (pmat, PL.T_X_ROUTE + 1.0), (tm, PL.T_X_ROUTE + 2.0)]):
        if m_ is bm_:
            continue
        emit_set(m_, t_, 5.0 if m_ is not tm else 1.2)   # v2 の点検：タンクが 5.0 で白くとんで、形が見えなかった
    return None


# ======================================================================== 3章：空気のつぶ・管の実験・トイレへの道（C の舞台に足す）
def dot_cloud(name, pts, r, m):
    """たくさんの小さな玉を 1 つの物にまとめる（1 万個を別々の物にすると重い）"""
    import bmesh
    bm_ = bmesh.new()
    for p_ in pts:
        bmesh.ops.create_icosphere(bm_, subdivisions=1, radius=r, matrix=mathutils.Matrix.Translation(p_))
    me_ = bpy.data.meshes.new(name); bm_.to_mesh(me_); bm_.free()
    ob_ = bpy.data.objects.new(name, me_); bpy.context.collection.objects.link(ob_); me_.materials.append(m)
    return ob_


def jiggle(ob_, t0, t1, amp=0.03, per=1.7, ph=0.0):
    """まとめた玉の物を、ゆっくり小さく動かす（つぶがふるえて見える）"""
    k = 0; t = t0
    while t <= t1:
        a = 2 * math.pi * (t / per) + ph
        key(ob_, "location", t, (amp * math.sin(a), amp * math.cos(a * 1.3), amp * 0.6 * math.sin(a * 0.7)), "LINEAR"); t += 0.25


def b_air(cl):
    """3章の C：透かした機体に、空気のつぶ（中はぎっしり・外はまばら）・実験の管・トイレへの道"""
    b_xray(cl)
    y = PL.X_Y; rnd = random.Random(3)
    sk = bpy.data.materials.get("x_skin")
    if sk: alpha_set(sk, PL.T_SKIN3 - 0.05, 0.42); alpha_set(sk, PL.T_SKIN3, 0.18)   # つぶが見えるよう、皮をうすく（確認役：0.3 では引きの絵で機内のつぶが白い皮にまぎれた）
    dm = alpha_mat("dots", "#FFFFFF", 0.0, emit=2.2)
    dmo = alpha_mat("dots_o", "#E8EEF4", 0.0, emit=0.7)   # 確認役（2 回目）：外のつぶが画面いっぱいで、機内の帯より「ぎっしり」に見えた → 外は小さく暗く
    for m_ in (dm, dmo): alpha_set(m_, PL.T_DOTS, 0.0)
    alpha_set(dm, PL.T_DOTS + 0.4, 1.0); alpha_set(dmo, PL.T_DOTS + 0.4, 0.6)
    # 試しの絵：機体の太さ全部につぶを入れると、奥まで重なって機内も外も同じ濃さの白い霧に見えた
    #   → 機体のまん中を切った「うすい板」（厚さ 0.5 m）だけに並べる。機内は 0.42 m ごと、外はその 4 分の 1（面の濃さで比べる）
    ins, outs = [], []
    xs = PL.FUS_X0 + 0.5
    while xs < PL.FUS_X1 - 0.3:
        for zz in [1.0 + i * 0.42 for i in range(-4, 5)]:
            if abs(zz - 1.0) < 1.75 and not (PL.X_TANK[0] - 1.6 < xs < PL.X_TANK[0] + 1.6 and zz < 0.15):   # タンクの中は別に（5章 20-09）
                ins.append(Vector((xs + rnd.uniform(-0.1, 0.1), y + rnd.uniform(-0.25, 0.25), zz + rnd.uniform(-0.1, 0.1))))
        xs += 0.42
    area_in = (PL.FUS_X1 - PL.FUS_X0) * 3.5
    # 確認役：外のつぶを機体のまわり（高さ −5〜7.5 m）だけに置くと、引きの絵で機体を包む帯に見え、「外が濃い」と逆に読めた
    #   → 引きの絵の画面全体（横 −40〜52 m・高さ −16〜18 m）に、同じまばらさで散らす
    OX0, OX1, OZ0, OZ1 = -40.0, 52.0, -16.0, 18.0
    n_out = int(len(ins) / area_in * 0.25 * ((OX1 - OX0) * (OZ1 - OZ0) - area_in))
    while len(outs) < n_out:
        p_ = Vector((rnd.uniform(OX0, OX1), y + rnd.uniform(-0.25, 0.25), rnd.uniform(OZ0, OZ1)))
        if not (PL.FUS_X0 - 1.0 < p_.x < PL.FUS_X1 + 4.0 and abs(p_.z - 1.0) < 2.15): outs.append(p_)
    obs = []
    for k in range(3):
        obs.append(dot_cloud("dots_in%d" % k, ins[k::3], 0.11, dm)); obs.append(dot_cloud("dots_out%d" % k, outs[k::3], 0.075, dmo))   # 確認役：0.075 では引きの絵（45 m 先）で 1 点にもならなかった
    # 試しの絵：0.11 m のつぶは、実験の寄り（4 m 先）で大きな六角に見え、管とまるロボを埋めた → 寄りの間だけ、同じ並びの小さなつぶ（0.04 m）に入れかえる
    T14a, T14b = s("14-01") - 0.25, s("14-05") + 0.15   # 寄りのカット（E14a は 14-01 の 0.1 秒前から、E14b は 14-05 の重ねまで）の全部
    dms = alpha_mat("dots_s", "#FFFFFF", 0.7, emit=1.2)
    for k in range(3):
        o_ = dot_cloud("dots_s%d" % k, [p_ for p_ in ins[k::3] if p_.x < 2.0] + [p_ for p_ in outs[k::3] if -12 < p_.x < 2.0 and -6 < p_.z < 5], 0.04, dms)
        vis(o_, T14a, T14b); jiggle(o_, T14a - 0.5, T14b + 0.5, ph=k * 1.1)
    for o_ in obs: vis(o_, PL.T_DOTS - 0.05, None); hide_key(o_, T14a, True); hide_key(o_, T14b, False)
    fl_ = bpy.data.materials.get("x_floor")
    if fl_: alpha_set(fl_, T14a, 0.35); alpha_set(fl_, T14a + 0.05, 0.85); alpha_set(fl_, T14b, 0.85); alpha_set(fl_, T14b + 0.05, 0.35)   # 確認役（2 回目）：うすい床ではまるロボが細い線の上に立って見えた
    wn_ = bpy.data.materials.get("x_win")
    if wn_: alpha_set(wn_, T14a, 0.7); alpha_set(wn_, T14a + 0.05, 0.0); alpha_set(wn_, T14b, 0.0); alpha_set(wn_, T14b + 0.05, 0.7)   # 寄りで窓が大きな紺の板に見えた   # 試しの絵：寄りの実験の絵では、板のつぶが大きく前に出て、管とまるロボが見えなかった → その間だけうすく
    if sk: alpha_set(sk, s("14-01") - 0.2, 0.18); alpha_set(sk, s("14-01") + 0.3, 0.1); alpha_set(sk, e("14-04") + 0.3, 0.1); alpha_set(sk, e("14-04") + 0.8, 0.18)
    bpy.ops.object.light_add(type='POINT', location=(PL.M_X[0] + 0.6, y + 1.2, 1.0)); lt_ = bpy.context.object; lt_.data.energy = 90; lt_.data.shadow_soft_size = 0.6
    vis(lt_, s("14-01") - 0.3, e("14-04") + 0.8)   # 確認役：皮のすぐ内（2.0 m）の明かりが、窓の列の白い光・13-02 の大きなにじみになった → 皮から離し、実験の間だけ点ける
    for k, o in enumerate(obs):
        jiggle(o, PL.T_DOTS - 0.5, CLOCK.get("T1", PL.T_DOTS + 120) + 0.5, ph=k * 1.1)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("x_wing") and abs(o.dimensions.x - 3.2) < 0.05 and o.location.z < -0.5:
            vis(o, None, s("12-01") - 0.3)   # 確認役：エンジンが機体の下の灰色の四角いかたまりに見えた → 3章から消す（前半は同じ）
    wg = bpy.data.materials.get("x_wing")
    if wg: alpha_set(wg, s("12-04") - 0.05, 0.25); alpha_set(wg, s("12-04"), 0.4)   # 確認役：尾翼がほぼ見えず、どちらが前か分かりにくい → 3章は濃く
    track("x_in", empty((-2.0, y, 1.0)), 0.0); track("x_out", empty((-2.0, y, 5.0)), 0.0)
    track("x_intake", empty((-0.8, y, -4.0)), 0.0); track("x_cabin", empty((-1.0, y, 1.3)), 0.0); track("x_cabin8", empty((-0.8, y, 0.9)), 0.0)   # 矢印は 3D のつぶの流れ（x 1.6）のすぐ横（重ねると流れが隠れる）
    # 13-08「空気を送りこんで」：確認役：小さな矢印 1 本だけで、どこから入るか・つぶが増える様子が見えなかった
    #   → つばさの付け根の下から、白いつぶの流れを機内へ入れ、機内で左右に広げる（矢印は 2D で太く）
    T8a, T8b = wp("13-08", "空気を") - 0.2, e("13-08") + 0.3
    sm8 = glow_obj_mat("send_flow", "#FFFFFF", 0.0); emit_set(sm8, T8a - 0.1, 0.0); emit_set(sm8, T8a + 0.2, 3.5)
    for k in range(30):
        o = sphere(sm8, (0, 0, 0), 0.2, seg=8); vis(o, T8a, T8b)
        xe = 1.6 + rnd.uniform(-5.0, 5.0); ze = rnd.uniform(0.2, 1.9); T_ = 1.4; t = T8a - T_ * k / 30.0
        while t < T8b + 0.1:
            for u_, pp in ((0.0, (1.6 + rnd.uniform(-0.3, 0.3), y, -4.6)), (0.45, (1.6, y, -1.0)), (0.6, (1.6, y, 0.2)), (1.0, (xe, y, ze))):
                key(o, "location", t + u_ * T_, (pp[0], pp[1] + rnd.uniform(-0.2, 0.2), pp[2]), "LINEAR")
            t += T_   # 390px の点検：機体の全体の引きでは、つばさの付け根からの矢印が短くて見えなかった → 外の下から機内へ
    # ---- 14 実験の管（機内の床の口 → 腹を抜けて下の外へ。つぶの板と同じ面）
    #   試しの絵：横の壁からカメラの方へ出すと、管が手前に向いて何か分からず、つぶの板とも別の面だった → 床から下へ
    tx_, ty_, tz_ = PL.X_TUBE
    tm_ = alpha_mat("x_tube", "#3F86B0", 0.55, rough=0.3)   # 試しの絵：白い管は白い機体とつぶにまぎれて見えなかった → 青。中を流れるつぶが見えるよう少し透かす
    # 確認役：管（2.6 m）の外の端が画面の下・字幕のすぐ上で、外へ噴き出す所が見えなかった → 腹（z −1.0）を少し抜ける 1.3 m に（出口の外の広がりが字幕の上に来るように）
    TL_ = 1.3
    tube = cyl(tm_, (tx_, y + ty_, tz_ - TL_ / 2), 0.13, TL_, verts=32); tube["hollow"] = 1
    rim = add(bpy.ops.mesh.primitive_torus_add, mat("x_tube_rim", "#8FA3B5", rough=0.3), (tx_, y + ty_, tz_ + 0.01), major_radius=0.13, minor_radius=0.025)
    for o in (tube, rim):
        key(o, "scale", -100.0, (1, 1, 0.001), "CONSTANT"); key(o, "scale", PL.T_TUBE, (1, 1, 0.001)); key(o, "scale", PL.T_TUBE + 0.5, (1, 1, 1))
        vis(o, PL.T_TUBE - 0.05, PL.T_TUBE_END)
    ev(PL.T_TUBE, "slide", 0.3, "x_tube")
    track("cab14", empty((-6.1, y, 0.9)), 0.0); track("out14", empty((-6.6, y, -1.6)), 0.0)   # 札の重なりの点検：左上は「もしも」の札に重なった → 右へ   # 札「機内」「外」（確認役：14-01 で引きから急に寄り、どこが機内か外か分からなかった）
    track("x_tube", empty((tx_, y + ty_, tz_ + 0.6)), 0.0); track("x_tube_out", empty((tx_, y + ty_, tz_ - TL_ - 0.9)), 0.0)
    fm = glow_obj_mat("tube_flow", "#FFFFFF", 0.0); emit_set(fm, PL.T_TUBE_FLOW - 0.1, 3.0); emit_set(fm, PL.T_TUBE_END - 0.4, 0.0)
    NF_ = 80   # 確認役：40 個では流れ出す勢いが見えなかった → 80 個・出口の外で大きく広がる
    for k in range(NF_):   # 機内から管の口へ集まり、管を通って外へ広がる
        o = sphere(fm, (0, 0, 0), 0.035, seg=8); vis(o, PL.T_TUBE_FLOW - 0.1, PL.T_TUBE_END)   # 確認役（2 回目）：0.055 のたて長は、寄りでぼやけた大きなだ円になってまるロボを覆った
        a0 = rnd.choice((-1, 1)); r0 = rnd.uniform(0.5, 1.6); ph = k / float(NF_); T_ = 1.6
        # 確認役（2 回目）：周りの高い所から口へ集まる線が、口から上と横へ V の字に吹き出すように見えた → 床すれすれを横から口へ集め、管を下って外へ
        p0 = Vector((tx_ + a0 * r0, y + ty_ + rnd.uniform(-0.25, 0.25), tz_ + rnd.uniform(0.05, 0.3)))
        p1 = Vector((tx_, y + ty_, tz_)); p2 = Vector((tx_, y + ty_, tz_ - TL_))
        p3 = Vector((tx_ + rnd.uniform(-2.0, 2.0), y + ty_ + rnd.uniform(-0.3, 0.3), tz_ - TL_ - 0.2 + rnd.uniform(-0.25, 0.15)))   # 下へではなく横へ広げる（下は字幕）
        t = PL.T_TUBE_FLOW - T_ * ph
        while t < PL.T_TUBE_END + 0.2:
            for j, (u, pp) in enumerate(((0.0, p0), (0.45, p1), (0.6, p2), (1.0, p3))):
                key(o, "location", t + u * T_, tuple(pp), "LINEAR")
            t += T_
    ev(PL.T_TUBE_FLOW, "low_wind", 0.4, "x_tube")
    # まるロボ（元の大きさ）：管の口の横 → 吸い寄せられそうになり → ふんばる
    Mx = MaruR((M_X_[0], y + M_X_[1], M_X_[2]), face=0.0, s=PL.M_S); track("maru_x", Mx.body, 0.06); track("maru_x_top", Mx.body, 0.09)
    Mx.at(-100.0, look=-5)
    Mx.at(PL.T_TUBE + 0.6, face=250.0, look=-20)               # 床の管の口の方を見る
    Mx.lean(PL.T_MX_PULL, PL.T_MX_PULL + 0.5, 40.0, hold=PL.T_MX_BRACE - PL.T_MX_PULL - 0.5)   # 確認役：30 度では傾きが読み取れなかった → 40 度   # 吸い寄せられそうになる（管の方へ傾く）。試しの絵：長い区間の lean はゆっくりで見えなかった → 0.6 秒で傾けて止める
    Mx.lean(PL.T_MX_BRACE, PL.T_MX_BRACE + 0.5, -32.0, hold=1.2)  # 後ろへそらして、ふんばる（確認役：−22 度では読み取れなかった → −32 度）
    ev(PL.T_MX_BRACE, "beep_hmph", 0.4, "maru_x")
    for o in [Mx.h.parent] + list(Mx.h.parent.children_recursive):
        if o.type in ("MESH", "CURVE"): vis(o, s("14-01") - 0.3, PL.T_TUBE_END)
    # ---- 15 トイレへの道（便器 → 管 → タンク → 出口 → 外）の光と、つぶ・ウンチの印
    tx, _, tz = PL.X_TANK; lx, _ = PL.X_LAV
    # 確認役：外へ長く垂れた線が「ひも」に見えた → 出口は、機体の腹を抜けたすぐ外（0.9 m）までの短い口に
    route = [Vector((lx + 0.1, y, 0.35)), Vector((lx + 0.1, y, -0.35)), Vector((tx - 1.0, y, -0.35)), Vector((tx, y, tz))] + [Vector(p_) for p_ in X_OUT_PTS(y)[1:4]] + [Vector((tx + 3.0, y, -1.9))]
    rms = []
    for i in range(len(route) - 1):
        a_, b_ = route[i], route[i + 1]; d_ = b_ - a_
        rm_ = glow_obj_mat("route%d" % i, "#2FD9C8", 0.0); rms.append(rm_)
        o = cyl(rm_, tuple((a_ + b_) / 2), 0.09, d_.length + 0.09, verts=16)
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d_.normalized())
        vis(o, PL.T_ROUTE15 + 0.6 * i, None)   # 確認役：外の線が最初から青緑で見え、光る順が読めなかった → 光る時刻まで隠す（0.6 秒ずつ順に）
        emit_set(rm_, PL.T_ROUTE15 + 0.6 * i, 0.0); emit_set(rm_, PL.T_ROUTE15 + 0.6 * i + 0.2, 4.0)
        ev(PL.T_ROUTE15 + 0.6 * i + 0.2, "pi", 0.15, "")
    track("x_route_in", empty(tuple(route[0])), 0.0); track("x_route_out", empty(tuple(route[-1])), 0.0)
    track("x_cab15", empty((lx + 3.5, y, 1.3)), 0.0)   # 札「濃い」（機内）。文ごとの点検：lx−4 は 15 章の寄りの画面の外で「濃い」が出なかった → 便器とタンクの間の客室
    track("x_tank15", empty((tx, y, tz + 0.2)), 0.0)   # 札「タンク」（文ごとの点検：前の直しで、この行が説明書きの中に入って消えていた）
    L_ = [0.0]
    for i in range(len(route) - 1): L_.append(L_[-1] + (route[i + 1] - route[i]).length)
    def along(u):
        d = u * L_[-1]
        for i in range(len(route) - 1):
            if d <= L_[i + 1] or i == len(route) - 2:
                w = (d - L_[i]) / max(1e-6, L_[i + 1] - L_[i]); return route[i].lerp(route[i + 1], max(0.0, min(1.0, w)))
    rf = glow_obj_mat("route_flow", "#FFFFFF", 0.0); emit_set(rf, T_FLOW15_A, 4.0)
    for k in range(36):
        o = sphere(rf, (0, 0, 0), 0.2, seg=8); vis(o, T_FLOW15_A, None)   # 確認役（6章）：0.13 では機内のつぶにまぎれ、流れが見分けられなかった   # 文ごとの点検：0.07 では引きの絵で見えなかった
        T_ = 2.2; t = T_FLOW15_A - T_ * k / 36.0
        while t < CLOCK.get("T1", T_FLOW15_A + 20) + 0.5:
            for j in range(11):
                key(o, "location", t + T_ * j / 10, tuple(along(j / 10) + Vector((0, 0.05 * math.sin(k * 2.3), 0.05 * math.cos(k * 1.7)))), "LINEAR")
            t += T_
    # 確認役：キャラメル色の玉が、輪の中の小さな赤い四角に見え、管の途中から動き出した → ウンチの形を大きくし、便器の中に 0.5 秒見せてからタンクへ
    pb = poo((0, 0, 0), 8.0, "poo_x15", sparkle=False)   # 文ごとの点検：5.5 でも寄りの絵（17 m 先）で小さかった
    poo_vis(pb, PL.T_POO15 - 0.05, e("15-05") + 0.4)   # 6章の試しの絵：この行が上の説明書きの中に入っていて、3章から印が出しっぱなしだった（12〜15章はトイレの所、20章からはタンクの中）
    key(pb, "location", PL.T_POO15 - 0.05, tuple(along(0.0) + Vector((0, 0.3, -0.25))), "LINEAR")
    for j in range(13):
        u = min(1.0, j / 12 * (L_[3] / L_[-1]) / 1.0)
        key(pb, "location", PL.T_POO15 + 0.5 + 2.2 * j / 12, tuple(along(u) + Vector((0, 0.3, -0.25))), "LINEAR")
    track("x_poo_dot", pb, 0.5)   # ウンチの形（高さ 0.96 m）のまん中
    # ---- 5章 20-07〜20-09：タンクの中のつぶ → 上の出口から外へ出て、まばらに（吸いこむ力がたまる）
    # 確認役（2 回目）：タンクが白く中の見えない筒で、中のつぶが見えなかった → その間だけタンクを透かす
    for m_ in [m for m in bpy.data.materials if m.name.startswith("x_tank")]:
        alpha_set(m_, s("20-07") - 0.6, 1.0); alpha_set(m_, s("20-07") - 0.3, 0.22); alpha_set(m_, e("20-09") + 0.5, 0.22); alpha_set(m_, e("20-09") + 0.8, 1.0)
    tdm = alpha_mat("tank_dots", "#FFFFFF", 1.0, emit=1.6)
    T9 = s("20-09") + 0.6
    for k in range(28):
        o = sphere(tdm, (0, 0, 0), 0.075, seg=8)
        p0 = Vector((tx + rnd.uniform(-1.1, 1.1), y + rnd.uniform(-0.2, 0.2), tz + rnd.uniform(-0.4, 0.4)))
        for j in range(0, 70):
            t = s("20-07") - 1.0 + j * 0.25
            key(o, "location", t, tuple(p0 + Vector((0.04 * math.sin(t * 2.0 + k), 0, 0.04 * math.cos(t * 1.7 + k)))), "LINEAR")
        if k % 3 != 0:   # 3 つに 2 つは出ていく
            t0_ = T9 + 0.12 * k
            for j, pp in enumerate([Vector((tx + 0.5, y, tz + 0.3))] + [Vector(p_) for p_ in X_OUT_PTS(y)[1:]]):
                key(o, "location", t0_ + 0.5 * (j + 1), tuple(pp), "LINEAR")
            vis(o, s("20-07") - 1.0, t0_ + 3.3)
        else:
            vis(o, s("20-07") - 1.0, None)
    track("x_tank_c", empty((tx, y, tz)), 0.0)
    ch6_x(y, rnd, dm, ins)   # 6章〜まとめ（scenes11_6.py）
    return None


T_ROUTE15_SHOW = PL.T_ROUTE15 - 0.3
T_FLOW15_A = PL.T_FLOW15
M_X_ = PL.M_X


def ROUTE8(y):
    """11-08 の道：便器の底の穴 → 下へ → 細い管を後ろへ → タンク"""
    tx, _, tz = PL.X_TANK; lx, _ = PL.X_LAV
    return [Vector((lx + 0.1, y, 0.25)), Vector((lx + 0.1, y, -0.35)), Vector((tx - 1.0, y, -0.35)), Vector((tx - 0.4, y, tz))]


def route8(t_, lag=0.0):
    """11-08：言葉の時刻に合わせた、道の上の場所（「便器の」→ 穴・「細い管」→ 管・「後ろの」→ タンク）。
    lag：道の上で何 m 後ろを追うか（試しの絵：秒でおくらせると、管の中の速い所で 3.5 m 離れて画面に入らなかった）"""
    rt_ = ROUTE8(PL.X_Y)
    if lag:
        Ls = [0.0] + [0.0] * (len(rt_) - 1)
        for i in range(1, len(rt_)): Ls[i] = Ls[i - 1] + (rt_[i] - rt_[i - 1]).length
        p0 = route8(t_)
        d0 = next((Ls[i] + (p0 - rt_[i]).length for i in range(len(rt_) - 1) if (p0 - rt_[i]).length + (rt_[i + 1] - p0).length <= (rt_[i + 1] - rt_[i]).length + 1e-4), 0.0)
        d = d0 - lag
        if d < 0: return rt_[0] + Vector((0, 0, -d))
        # v2 の点検：①道の始めで 2 つが重なり、ウンチがまるロボの体に入った ②穴の上で待たせると、ウンチが管を速く進む間に
        #   まるロボが 0.6 m の縦の管を 0.1 秒で落ちた（ワープ）→ まるロボが先を行く（lag=-1.0。0.6 では下りてくるウンチがまるロボの頭に当たった）。はじめは管の曲がり角で待ち、ウンチが下りてくると一緒に進む
        for i in range(len(rt_) - 1):
            if d <= Ls[i + 1]: return rt_[i].lerp(rt_[i + 1], (d - Ls[i]) / max(1e-6, Ls[i + 1] - Ls[i]))
        return rt_[-1] + (rt_[-1] - rt_[-2]).normalized() * (d - Ls[-1])   # 先を行く（lag が負）ときは、タンクの奥まで進む
    T_a, T_b, T_c = wp("11-08", "便器の") + 0.1, wp("11-08", "細い管") - 0.1, wp("11-08", "後ろの") - 0.1
    T_d = e("11-08") + 0.2
    if t_ <= T_a: return rt_[0]
    if t_ <= T_b: return rt_[0].lerp(rt_[1], (t_ - T_a) / (T_b - T_a))
    if t_ <= T_c: return rt_[1].lerp(rt_[2], (t_ - T_b) / (T_c - T_b))
    return rt_[2].lerp(rt_[3], min(1.0, (t_ - T_c) / max(0.1, T_d - T_c)))


def cam8(t):
    """11-08 のカメラ：ウンチとまるロボのまん中を追い、文の終わりに引いてタンクを見せる"""
    c_ = (route8(t) + route8(t, -1.0)) / 2
    k = max(0.0, min(1.0, (t - (e("11-08") - 2.3)) / 2.1)); k = k * k * (3 - 2 * k)   # 試しの絵：引きが遅いと、タンクが画面の左から大きくかぶさった（1.5 秒でもまだ大きい → 2.1 秒）
    # v2 の点検：引きが足りず、タンク（長さ 1.8 m）の白い壁しか映らなかった → タンク全体が入るまで引く
    return (tuple(c_ + Vector((-0.1 + 0.9 * k, 1.85 + 2.2 * k, 0.05 + 0.5 * k))), tuple(c_ + Vector((0.0 + 0.9 * k, 0.25, -0.2))))


def X_OUT_PTS(y):
    """タンクの上の空気の出口 → 後ろへ → 機体の腹を抜けて下の外へ（真横から見える道）。最後の点は外の空気の中"""
    tx, _, tz = PL.X_TANK
    return [(tx + 0.5, y, tz + 0.5), (tx + 0.5, y, tz + 0.95), (tx + 2.6, y, tz + 0.95), (tx + 2.6, y, -1.25), (tx + 3.4, y, -2.6), (tx + 4.4, y, -3.6)]


# ======================================================================== カメラ（決まった時刻に動く・物を追う）
def CF(fn, lens=30.0, dt=0.1):
    """fn(t) → (場所, 見る所)。dt ごとにキーを打つ"""
    def mk(t0):
        c, tg = cam(fn(t0)[0], fn(t0)[1], lens)
        for k in range(0, int((CLOCK.get("T1", t0 + 12) - t0) / dt) + 2):
            t = t0 + k * dt; a, b = fn(t)
            key(c, "location", t, a, "LINEAR"); key(tg, "location", t, b, "LINEAR")
        return c, tg
    return mk


def pipe_follow(dx, dy, dz, look_dx, lens=28.0):
    y0, z0 = PL.PIPE_Y, PL.PIPE_Z
    return CF(lambda t: ((b_x(t) - PL.P_POO_GAP + dx, y0 + dy, z0 + dz), (b_x(t) - PL.P_POO_GAP + look_dx, y0, z0 - 0.3)), lens)


def pipe_fixed(t_fix, dx, look_dx, lens=26.0):
    """ビュンッ：管の中に止めたカメラ（t_fix のときの場所）"""
    x = b_x(t_fix) - PL.P_POO_GAP
    return C((x + dx, PL.PIPE_Y + 0.12, PL.PIPE_Z + 0.05), (x + look_dx, PL.PIPE_Y, PL.PIPE_Z - 0.25), lens)


exec(open(os.path.join(_K11, "scenes11_6.py"), encoding="utf-8").read())   # 6章〜まとめの 3D
RUN_RANGES = []
QUIET_RANGES = []
NO_SOUND = []
GAIN5 = []
X = PL.X_Y; TK = PL.TANK
def cz_(z): return PL.TANK[2] + z
CUTS = [
    # ---- 冒頭
    ("F01a", b_plane, 0.0, C((-24.0, 36.0, 9.0), (4.0, 0.0, 0.5), 35, (-19.0, 37.0, 8.5), (5.0, 0.0, 0.5), None, 6.0), "A"),   # 確認役：窓の側（+y）から見る 03-04 と、機体の向きが左右逆だった → どの外の絵も +y の側から
    ("F01b", b_plane, s("01-02") - 0.2, CA(s("01-02"), e("01-02") + 0.5, (0.0, 0.0, 1.35), (6.0, -0.1, 0.6), 28, (4.3, 0.0, 1.15), (6.0, -0.15, 0.45), 28), "A"),
    ("F01c", b_plane, s("01-03"), C((5.45, -0.42, 1.25), (5.98, 0.16, 0.48), 20, (5.47, -0.41, 1.24)), "A"),   # 確認役：ボタンがまるロボの後ろに隠れ、押す所が見えない → トイレの中の斜めから（便器の中・まるロボ・ボタンを 1 枚に）
    ("F01d", b_plane, PL.T_FLUSH1 + 0.3, C((4.5, 0.42, 0.95), (5.98, 0.29, 0.88), 20), "A"),   # 文ごとの点検：30 mm では着いたあとのまるロボ（01-06 のくらくら）が下のはしで字幕に隠れた → 天井と台の両方が入る
    ("F02a", b_plane, s("02-01") + 0.1, C((5.6, -0.35, 1.42), (5.95, -0.22, 0.13), 30), "A"),
    ("F02b", b_plane, s("02-03"), C((4.95, 0.05, 0.85), (5.86, 0.17, 0.70), 40), "A"),
    ("F03a", b_plane, s("03-01") - 0.1, C((1.5, -0.35, 1.1), (2.05, 1.45, 0.72), 28, (1.52, -0.3, 1.08)), "A"),
    ("F03b", b_plane, s("03-02"), C((1.62, 1.16, 1.36), (2.25, 5.0, -3.2), 24), "A"),   # 確認役：窓がまるロボの頭に隠れ、雲が見えない → 肩ごしに上から、窓の下を見下ろす
    ("F03c", b_plane, s("03-03"), C((2.0, 2.38, 0.86), (2.0, 1.4, 0.70), 35), "A"),
    ("F03d", b_plane, s("03-04"), CA(s("03-04"), e("03-04") + 0.3, (2.0, 9.0, 1.6), (2.0, 0.0, 1.0), 30, (-18.0, 45.0, 9.0), (4.0, 0.0, 1.0), 30), "A"),
    ("F03e", b_plane, s("03-05"), C((2.0, 2.3, 0.82), (2.0, 1.42, 0.71), 45), "A"),
    ("F04a", b_plane, s("04-01"), C((1.36, 0.85, 1.05), (2.0, 1.42, 0.66), 30), "A"),
    ("R04b", b_plane, s("04-02") - 0.1, C((5.55, -0.43, 0.95), (5.95, -0.24, 0.22), 32, (5.6, -0.42, 0.92)), "A"),
    ("R04c", b_plane, s("04-03"), C((5.35, -0.45, 1.1), (5.98, -0.12, 0.25), 30, (5.38, -0.44, 1.08)), "A"),          # 12 秒をこえないよう割った。右に家のトイレの小窓
    ("R04d", b_plane, s("04-04"), C((5.86, -0.25, 1.2), (5.99, -0.24, 0.13), 30, (5.87, -0.25, 1.15)), "A"),          # 真上：底のふた
    ("F04c", b_plane, s("04-05"), C((1.72, 0.95, 1.38), (2.05, 3.5, -1.5), 28, (1.73, 0.97, 1.37)), "A"),
    ("F04d", b_plane, s("04-06"), C((-60.0, 70.0, 25.0), (5.0, 0.0, 0.0), 35, (-54.0, 72.0, 23.0), None, None, 7.0), "A"),
    # ---- 1章
    ("R05a", b_plane, s("05-01") - 0.3, C((5.45, -0.05, 1.05), (6.0, 0.02, 0.35), 30, (5.5, -0.06, 1.0), None, None, 9.0), "A"),
    ("R05a2", b_plane, s("05-02"), C((5.6, 0.05, 0.95), (6.185, 0.25, 0.68), 32), "A"),                                # ボタンの寄り
    ("R05a3", b_plane, s("05-03"), C((5.70, -0.40, 0.75), (5.95, -0.24, 0.30), 32, (5.72, -0.39, 0.73)), "A"),         # ふちの水
    ("R05a4", b_plane, s("05-04"), C((5.55, -0.43, 0.95), (5.95, -0.24, 0.22), 32), "A"),
    ("R05b", b_plane, s("05-05"), C((5.72, -0.38, 0.62), (5.99, -0.24, 0.13), 35, (5.75, -0.36, 0.58)), "A"),
    ("R05c", b_plane, s("05-07"), C((5.80, -0.05, 0.70), (5.99, -0.24, 0.13), 35), "A"),
    ("F06a", b_plane, s("06-01"), C((4.7, -0.2, 0.95), (5.9, 0.05, 0.5), 30), "A"),
    ("M06b", b_plane, s("06-02"), C((5.55, -0.43, 0.95), (5.95, -0.24, 0.22), 32), "A"),
    ("F06c", b_plane, s("06-03"), C((5.6, -0.43, 0.9), (5.97, -0.24, 0.15), 32, (5.63, -0.42, 0.86)), "A"),
    ("F06d", b_plane, s("06-05"), C((5.42, 0.40, 1.40), (5.97, -0.24, 0.15), 30), "A"),   # 描いた絵：まるロボの体が画面の半分をふさいだ → 離して上から（y 0.52 はトイレの壁 0.50 の外で真っ黒だった → 0.40）
    ("F06e", b_plane, s("06-07"), C((4.7, -0.2, 0.95), (5.9, 0.05, 0.5), 30), "A"),
    # ---- 2章
    ("F07a", b_plane, s("07-01"), C((4.9, 0.25, 0.85), (5.98, 0.29, 0.62), 35), "A"),
    ("F07b", b_plane, s("07-02") - 0.6, C((5.84, -0.42, 0.50), (5.97, -0.2, 0.14), 26), "A"),   # 近さの点検：跳び移る小さいまるロボがカメラの前を通り、画面をふさいだ → 反対側から
    ("F07c", b_plane, s("07-04"), C((5.85, 0.3, 0.75), (6.185, 0.3, 0.70), 40), "A"),
    ("F08a", b_plane, PL.T_FLUSH2 - 0.3, C((5.97, -0.36, 0.34), (5.94, -0.21, 0.15), 18), "A"),   # 確認役：アンテナと穴が画面の外で「引っぱられる」が見えない → 少し上から引く   # カメラの点検：-0.37 では便器の水の膜の上にカメラがのっていた → 内へ
    ("F08b", b_plane, s("08-04"), C((5.74, -0.43, 0.55), (5.99, -0.24, 0.13), 30, (5.75, -0.42, 0.53)), "A"),
    ("F08c", b_plane, s("08-05"), CA(PL.T_INTO - 0.2, PL.T_INTO + 0.7, (5.86, -0.33, 0.60), (5.95, -0.22, 0.13), 26, (5.99, -0.242, 0.02), (5.99, -0.24, -0.3), 26), "A"),   # 穴の中へ（カメラも追って暗がりへ）。描いた絵：カメラが穴の上（0.17）で止まり、閉じたふたの灰色を大写しにした → 穴の筒の中（0.02）まで入る。カメラの点検：便座の輪を突き抜けていた → 輪のまん中の上から下りる
    ("P09a", b_pipe, s("09-01") - 0.5, pipe_follow(-1.3, 0.26, -0.05, 1.2), "B"),
    ("X09b", b_xray, s("09-02"), C((6.3, X + 44.0, 1.2), (6.3, X, 0.6), 30, (6.6, X + 43.0, 1.2)), "C"),   # v1 のコメント（09-10）「飛行機が画面からはみ出てるの分かりにくい」→ 同じ種類の引きは、機体の前から後ろまで入れる   # 描いた絵：機体が画面の下のはしに切れていた → X09f と同じ高さ・向き
    ("P09c", b_pipe, s("09-03"), pipe_follow(-1.1, 0.32, 0.02, 1.0, 24.0), "B"),   # 確認役：前から振り返る向きで、ウンチとまるロボの前後が入れかわって見えた → ほかの管のカットと同じ、後ろの斜めから
    ("P09d", b_pipe, s("09-05"), pipe_follow(-1.3, 0.12, -0.08, 1.2), "B"),
    ("P09d2", b_pipe, PL.T_BIG - 0.25, pipe_fixed(PL.T_BIG, -2.2, 2.0), "B"),
    ("P09e", b_pipe, s("09-08"), pipe_follow(1.3, -0.3, 0.1, 0.0, 30.0), "B"),
    ("X09f", b_xray, s("09-09"), C((6.3, X + 46.0, 1.4), (6.3, X, 0.8), 30), "C"),   # v1 のコメント「飛行機が画面からはみ出てる・矢印も」→ 機体と物さしの両はしを画面に入れる   # 描いた絵：遠くて薄かった → 寄せる（機体の全体は入る）
    ("X09g", b_xray, s("09-10"), C((6.3, X + 46.0, 2.4), (6.3, X, 0.4), 30), "C"),
    ("P10a", b_pipe, s("10-01"), pipe_follow(-1.5, 0.12, -0.05, 2.5), "B"),
    ("T10b", b_tank, s("10-02") - 0.2, C((TK[0] - 1.6, TK[1] - 2.3, 0.5), (TK[0] + 1.3, TK[1] - 0.2, 1.05), 16, (TK[0] - 1.5, TK[1] - 2.35, 0.5)), "T"),   # 文ごとの点検：床と壁だけで「大きな入れ物」に見えなかった → 引いて、入口の管・丸い天井・床を 1 枚に（高さ 0.5 m・16 mm。1.0 m からではウンチの着く所が画面の下の外だった）
    ("T10b2", b_tank, wp("10-03", "ころん") - 0.7, C((TK[0] + 0.3, TK[1] - 1.5, 0.45), (TK[0] + 1.45, TK[1] - 0.35, 0.3), 24), "T"),   # 確認役：「ころん」が遠くて転がるのが見えない → 着く所の寄り
    ("T10c", b_tank, s("10-04"), C((TK[0] - 2.6, TK[1] - 1.8, 1.6), (TK[0] + 0.6, TK[1], 1.2), 24, (TK[0] - 2.5, TK[1] - 1.85, 1.6)), "T"),   # タンクの全体
    ("X10c", b_xray, s("10-06"), C((16.0, X + 18.0, 0.0), (16.5, X, -0.3), 35), "C"),
    ("T10d", b_tank, s("10-07"), C((TK[0] + 0.2, TK[1] - 0.6, 0.7), (TK[0] + 1.55, TK[1] + 0.05, 0.25), 32), "T"),
    ("T11a", b_tank, s("11-02"), CA(s("11-03"), s("11-03") + 1.4, (TK[0] - 0.9, TK[1] - 2.6, 0.6), (TK[0] + 1.0, TK[1] - 0.1, 1.05), 16, (TK[0] - 0.9, TK[1] - 2.6, 0.6), (TK[0] + 0.4, TK[1], 2.6)), "T"),   # 確認役：のぼる線が入口の管の横に見え、出口が見えなかった → 「白い線を追ってみると」で上の出口へ振る   # 描いた絵：うずを巻く線だけで、ウンチとまるロボが画面の外だった → 引いて少し上向き（下にウンチとまるロボ・まわりにうず）。まるロボのそばの低い所からは、上を向きすぎて何も映らなかった。うず（半径 2.2 m）の外にカメラを置く（中だと線がカメラの前を大きく通る）
    ("X11a", b_xray, s("11-04"), C((19.3, X + 10.0, -0.8), (19.3, X, -0.9), 30), "C"),   # v1 のコメント「外に出てるのが分かりにくい」→ タンク・出口の管・腹の下の外を 1 枚に
    ("T11b", b_tank, s("11-05"), CA(wp("11-06", "上の出口") - 0.5, wp("11-06", "上の出口") + 0.6, (TK[0] + 1.2, TK[1] - 2.8, 0.6), (TK[0] + 1.0, TK[1], 1.0), 16, (TK[0] + 1.2, TK[1] - 2.8, 0.6), (TK[0] + 0.15, TK[1], 4.4)), "T"),   # 文ごとの点検：ウンチが字幕に重なった → 少し下向き。「上の出口」で上へ振る（輪が画面のはしで切れた）   # 描いた絵：上を向きすぎてウンチとまるロボが下のはしで小さかった → 引いて少し上向き（下にウンチとまるロボ・上へ抜ける空気）。0.3 m の低い所からではウンチが画面の外だった
    ("X11c", b_xray, s("11-07"), C((6.3, X + 44.0, 1.0), (6.3, X, 0.4), 30), "C"),
    ("X11d", b_xray, s("11-08") - 0.3, CF(cam8, 24), "C"),   # v1 のコメント（11-08）：ウンチとまるロボを言葉に合わせて追う。機体の中から 2 つのまん中を見る。確認役：タンクに着くと白い壁しか映らなかった → 着くころに引いて、タンクの形を見せる
    # ---- 3章（絵コンテ ../絵コンテ_3to5.md）
    ("T12a", b_tank, s("12-01") - 0.3, C((TK[0] + 0.35, TK[1] - 0.75, 0.55), (TK[0] + 1.6, TK[1] + 0.05, 0.3), 30), "T"),   # まるロボとウンチを右へ（左上に小窓）
    ("T12c", b_tank, s("12-03"), C((TK[0] + 0.1, TK[1] - 0.95, 0.4), (TK[0] + 1.5, TK[1] + 0.1, 0.45), 28), "T"),   # 12 秒をこえないよう割る（窓の外の小窓）
    ("X12b", b_air, s("12-04"), C((6.3, X + 58.0, 1.2), (6.3, X, 0.8), 30, (6.3, X + 44.0, 1.2), (6.3, X, 0.8)), "C"),   # 確認役：12-04〜13-01 の 8 秒、同じ引きの絵が止まっていた → 58 m から 44 m へゆっくり寄る
    ("X13b", b_air, s("13-02"), C((2.0, X + 18.0, 1.2), (2.0, X, 1.0), 30, (1.5, X + 16.0, 1.2), (1.5, X, 1.0)), "C"),
    ("X13c", b_air, s("13-03"), C((2.0, X + 7.5, 1.0), (2.0, X, 1.0), 30, (2.6, X + 7.2, 1.0), (2.6, X, 1.0)), "C"),
    ("X13d", b_air, s("13-04"), CA(s("13-04") + 0.2, s("13-04") + 1.6, (2.0, X + 9.0, 1.2), (2.0, X, 1.2), 28, (2.0, X + 9.0, 3.6), (2.0, X, 4.6)), "C"),
    ("X13e", b_air, s("13-05"), C((6.3, X + 45.0, 1.5), (6.3, X, 1.2), 30), "C"),
    ("X13g", b_air, s("13-07"), C((6.3, X + 45.0, 2.0), (6.3, X, 1.0), 30), "C"),
    ("F12w", b_plane, s("12-03") - 0.3, C((2.0, 1.52, 0.95), (2.0, 4.0, -0.45), 35), "A"),   # 小窓：窓の外の雲だけ（確認役：12-03 の小窓に F04c のまるロボの後ろ姿が大きく映った。さっきの小窓にまるロボは映さない）
    ("T15m", b_tank, s("15-06") - 0.3, C((TK[0] + 0.35, TK[1] - 0.75, 0.55), (TK[0] + 1.6, TK[1] + 0.05, 0.3), 30), "T"),   # 小窓：タンクの中のまるロボがうなずく（T12a と同じ向き）
    ("F13m", b_plane, s("13-07") - 0.3, C((2.0, 2.38, 0.80), (2.0, 1.4, 0.60), 35), "A"),   # 小窓：座席のまるロボ（窓の外から）。沈むと目が窓のふちで切れた → 少し下から
    ("X13f", b_air, s("13-08"), C((6.3, X + 45.0, 0.8), (6.3, X, 0.8), 30), "C"),
    ("X13h", b_air, s("13-09"), C((6.3, X + 45.0, 1.4), (6.3, X, 0.9), 30), "C"),
    ("E14a", b_air, s("14-01") - 0.1, C((-4.7, X + 3.9, 0.1), (-4.8, X, -0.4), 28), "C"),   # 確認役：7 m 先ではまるロボが約 50px で目も見えず、管の外の端が字幕のすぐ上 → 4.6 m に寄り、管の口から外の出口までを画面のまん中に
    ("E14b", b_air, s("14-04"), C((-4.2, X + 3.0, 1.3), (-4.75, X + 0.4, 0.1), 32), "C"),   # 確認役：低い角度で管の口が平たく、口がはっきり映らなかった → 上から見下ろし、口とまるロボを 1 枚に
    ("X14c", b_air, s("14-05"), C((6.3, X + 45.0, 0.2), (6.3, X, -0.2), 30), "C"),
    ("X14d", b_air, s("14-06"), C((6.3, X + 45.0, 0.2), (6.3, X, -0.2), 30), "C"),
    ("X15a", b_air, s("15-01"), C((13.5, X + 32.0, 0.6), (13.5, X, -0.3), 30, (12.6, X + 17.0, 0.4), (12.6, X, -0.3)), "C"),   # 確認役：絵コンテの「後ろ半分に寄る」がなく、トイレの場所が分からなかった → 便器・タンク・出口が入るまで寄る   # 後ろ半分：しっぽまで入れる（はみ出すと分かりにくい）
    ("F15b", b_plane, s("15-02"), C((5.62, -0.36, 1.05), (5.97, -0.24, 0.15), 30), "A"),
    ("X15c", b_air, s("15-03"), C((12.6, X + 17.0, 0.4), (12.6, X, -0.3), 30), "C"),
    ("X15d", b_air, s("15-04"), C((12.6, X + 17.0, 0.4), (12.6, X, -0.3), 30), "C"),
    ("X15e", b_air, s("15-06"), C((12.6, X + 18.5, 0.9), (12.6, X, -0.3), 30), "C"),
    # ---- 4章
    ("F16a", b_plane, s("16-01") - 0.4, C((4.85, -0.18, 1.02), (5.92, 0.05, 0.5), 28), "A"),   # 戻るまるロボと便器（確認役 2 回目：頭が上で切れた → 少し引いて上へ）
    ("F16b", b_plane, s("16-02"), C((5.62, -0.36, 1.05), (5.97, -0.24, 0.15), 30), "A"),                   # 便器の中：白い線が穴へ
    ("F16c", b_plane, s("16-03"), C((5.86, -0.33, 0.60), (5.98, -0.24, 0.13), 30), "A"),                   # 穴の寄り（便座の輪のまん中の上から）
    ("F16d", b_plane, s("16-04"), C((5.42, -0.12, 0.80), (5.98, 0.26, 0.62), 32), "A"),                     # まるロボの寄り（左上に小窓）
    ("F17a", b_plane, s("17-01"), C((4.95, -0.15, 0.95), (5.92, 0.02, 0.42), 28), "A"),
    ("F17b", b_plane, s("17-02"), C((5.15, 0.25, 0.85), (5.80, -0.55, 0.30), 30), "A"),                    # 便器を画面の左へ（右半分は家のトイレ）
    ("F17b2", b_plane, s("17-04"), C((5.35, 0.05, 0.95), (5.85, -0.55, 0.28), 30), "A"),                  # 12 秒をこえないよう割る（便器の寄り：ふちの少しの水）
    ("F17c", b_plane, s("17-05"), C((5.42, -0.12, 0.80), (5.98, 0.26, 0.62), 32), "A"),                     # まるロボの寄り（右に天びん・飛行機）
    ("F17d", b_plane, s("17-07"), C((5.62, -0.36, 1.05), (5.97, -0.24, 0.15), 30), "A"),
    ("F17e", b_plane, s("17-08"), C((5.42, -0.12, 0.80), (5.98, 0.26, 0.62), 32), "A"),                     # 昔のトイレの小窓
    ("F17f", b_plane, s("17-10"), C((4.95, -0.15, 0.95), (5.92, 0.02, 0.42), 28), "A"),
    # ---- 5章
    ("F18a", b_plane, s("18-01"), C((4.95, -0.25, 1.0), (6.0, 0.15, 0.50), 28), "A"),                     # まるロボ・ボタン・便器（左上に小窓）
    ("F18a2", b_plane, s("18-03"), C((5.42, -0.12, 0.80), (5.98, 0.26, 0.62), 32), "A"),                   # 首をかしげるまるロボの寄り
    ("F18b", b_plane, s("18-04"), CA(s("18-04") + 0.3, s("18-06"), (5.30, 0.05, 0.95), (6.18, 0.25, 0.66), 30, (5.95, -0.08, 0.72), (6.30, 0.20, 0.62), 38), "A"),   # 壁の中へ寄る。試しの絵：まるロボの後ろから寄ると体が板を隠した → 横（−y）から
    ("F19a", b_plane, s("19-01"), C((5.72, -0.38, 1.0), (6.2, 0.30, 0.66), 30), "A"),   # ボタンと壁の中の板。文ごとの点検：後ろからも上からも、壁に寄ったまるロボの体がボタンを隠した → まるロボの左（−y）ななめから（右は壁の外）
    ("F19a2", b_plane, s("19-02"), C((5.6, -0.05, 1.25), (6.2, 0.26, 0.62), 30), "A"),                   # 押す → 板へ光が走る（頭の上ごし）
    ("F19a4", b_plane, s("19-03"), C((5.42, -0.12, 0.80), (5.98, 0.26, 0.62), 32), "A"),                   # まるロボの寄り（右上にリモコンの小窓）
    ("F19a3", b_plane, s("19-04"), C((5.9, -0.25, 1.15), (6.31, 0.20, 0.62), 34), "A"),   # 板の寄り（確認役 2 回目：まるロボの頭が板を隠した → 左ななめから、頭の横ごし）
    ("F19b", b_plane, s("19-05") - 0.2, C((5.20, -0.15, 1.05), (6.08, -0.05, 0.38), 28), "A"),            # 線が水の口と底のふたへ
    ("F20a", b_plane, s("20-01"), C((4.95, -0.42, 0.85), (6.0, -0.12, 0.52), 28), "A"),   # 時計の帯がまるロボの頭を隠した（cover_check）→ 便器の方へ向ける                    # 時計の帯（上）と便器・ボタン
    ("F20p", b_plane, s("20-02"), C((5.72, -0.38, 1.0), (6.2, 0.30, 0.66), 30), "A"),   # 20-02「ボタンを押した瞬間が 0 秒」：押す所（点検：F20a を便器の方へ向けたら、押す所が画面の外で音も消えた）
    ("F20a2", b_plane, s("20-03"), C((5.20, -0.30, 0.90), (6.0, -0.10, 0.32), 30), "A"),                  # 0 秒のまま待つ
    ("F20b", b_plane, s("20-05"), C((5.30, -0.18, 0.92), (5.98, 0.26, 0.70), 30), "A"),   # じっと待つまるロボ（確認役 2 回目：時計の帯が頭に重なった → まるロボを画面の下寄りに）
    ("X20c", b_air, s("20-07"), C((17.5, X + 7.5, 0.2), (17.6, X, -0.2), 30), "C"),                        # タンクの寄り
    ("X20c2", b_air, s("20-09"), C((17.0, X + 9.0, 0.6), (17.8, X + 1.0, 0.0), 28), "C"),                  # つぶが出口から外へ
    ("F20m", b_plane, s("20-08") - 0.3, C((5.42, -0.12, 0.80), (5.98, 0.26, 0.62), 32), "A"),              # 小窓：ためて、ぴょん
    ("F20d", b_plane, s("20-10"), C((4.95, -0.42, 0.85), (6.0, -0.12, 0.52), 28), "A"),   # 時計の帯と便器（帯がまるロボに重なった → 便器の方へ）
    ("F20d2", b_plane, s("20-11"), C((5.62, -0.36, 1.05), (5.97, -0.24, 0.15), 30), "A"),   # ふちから水がちょろっ（確認役 2 回目：20-11 の引きでは水が見えなかった → 20-11 から便器の寄り）
    ("F20e", b_plane, s("20-14") - 0.3, C((5.62, -0.36, 1.05), (5.97, -0.24, 0.15), 30), "A"),   # ゴォッ：ウンチと水が吸いこまれる所を便器の寄りで（確認役 2 回目）
    ("F20e2", b_plane, s("20-15"), C((4.8, -0.32, 0.78), (6.0, 0.0, 0.50), 26), "A"),   # 20-15：ふたは開いたまま・まるロボがうなずく（帯の下に全身）
    ("F20f", b_plane, s("20-16"), C((5.62, -0.36, 1.05), (5.97, -0.24, 0.15), 30), "A"),                   # 便器の中が空になっていく
    ("F20g", b_plane, s("20-17"), C((4.95, -0.42, 0.85), (6.0, -0.12, 0.52), 28), "A"),   # 時計の帯がまるロボの頭を隠した（cover_check）→ 便器の方へ向ける
    ("F20g2", b_plane, s("20-18"), C((5.20, -0.42, 0.90), (6.0, -0.24, 0.32), 30), "A"),                  # 一例・順番の札
    ("F20h", b_plane, s("20-20"), C((5.9, -0.25, 1.15), (6.31, 0.20, 0.62), 34), "A"),   # 板の寄り（F19a3 と同じ。頭の横ごし）
    ("F21a", b_plane, s("21-01"), C((4.95, -0.25, 1.0), (6.05, 0.15, 0.62), 26), "A"),                    # センサーとまるロボ（跳ねて天井まで入る）
    ("F21a2", b_plane, s("21-03") - 0.3, C((4.5, 0.42, 0.95), (6.05, 0.34, 0.88), 20), "A"),   # ゴォッ → 跳ねて天井にこつん（冒頭の F01d と同じ。確認役 2 回目の「寄る」を試したら、便器の穴が映らず「ゴォッ」の音が消えた → もとに戻す）
    ("F21b", b_plane, s("21-05"), C((5.42, -0.10, 0.80), (6.02, 0.30, 0.62), 32), "A"),                     # まるロボの寄り（右上に小窓）
    ("F21c", b_plane, s("21-07"), C((5.20, -0.15, 1.05), (6.08, -0.05, 0.42), 28), "A"),
    # ---- 6章（絵コンテ ../絵コンテ_6toEnd.md）
    ("G22a", b_ground, s("22-01") - 0.1, C((-22.0, 48.0, 0.8), (6.0, 0.0, 0.4), 35, (-18.0, 42.0, 0.7), None, None, 7.5), "D"),   # 試しの絵：しっぽが画面の左で切れ、地面ばかりだった → 引いて、機体をまん中に
    ("X22b", b_air, s("22-03"), C((6.3, X + 46.0, 0.6), (6.3, X, -0.6), 30), "C"),
    ("X22c", b_air, s("22-04"), C((6.3, X + 46.0, 0.6), (6.3, X, -0.6), 30), "C"),
    ("E22d", b_air, s("22-06"), C((-4.7, X + 3.9, 0.1), (-4.8, X, -0.4), 28), "C"),
    ("F22e", b_plane, s("22-07") - 0.1, C((5.45, -0.42, 1.25), (5.98, 0.16, 0.48), 20), "A"),
    ("F22f", b_plane, s("22-08"), C((5.45, -0.42, 1.25), (5.98, 0.16, 0.48), 20), "A"),
    ("F22g", b_plane, s("22-10"), C((5.42, 0.40, 1.40), (5.97, -0.24, 0.15), 30), "A"),
    ("X23a", b_air, s("23-01"), C((12.6, X + 17.0, 0.4), (12.6, X, -0.3), 30), "C"),
    ("X23b", b_air, s("23-02"), C((18.3, X + 6.5, 0.15), (18.3, X, -0.2), 30), "C"),   # 一瞬の点検：23-02 で寄ると、濃いつぶがコマごとにちらついた → 23-02 からタンクの寄りに切りかえ（寄りではつぶを隠す）
    ("X23c", b_air, s("23-05"), C((18.3, X + 6.5, 0.15), (18.3, X, -0.2), 30), "C"),
    ("X23d", b_air, s("23-06"), C((12.6, X + 17.0, 0.4), (12.6, X, -0.3), 30), "C"),
    ("X23e", b_air, s("23-07"), C((18.3, X + 6.5, 0.15), (18.3, X, -0.2), 30), "C"),
    ("X24a", b_air, s("24-01"), C((13.5, X + 20.0, 0.6), (13.5, X, -0.3), 30), "C"),
    ("X24b", b_air, s("24-02"), C((19.05, X + 3.2, 0.5), (19.05, X, 0.35), 30), "C"),
    ("X24c", b_air, s("24-04"), C((17.0, X + 6.0, 0.0), (17.0, X, -0.25), 30), "C"),
    ("X24d", b_air, s("24-05"), C((18.3, X + 7.5, 0.0), (18.3, X, -0.25), 30), "C"),   # 試しの絵：左の高さの帯が機械を隠した → 機械を画面のまん中へ
    ("X24e", b_air, s("24-07"), C((18.3, X + 7.5, 0.0), (18.3, X, -0.25), 30), "C"),   # 試しの絵：左の高さの帯が機械を隠した → 機械を画面のまん中へ
    ("X24f", b_air, s("24-08"), C((18.3, X + 7.5, 0.0), (18.3, X, -0.25), 30), "C"),   # 試しの絵：左の高さの帯が機械を隠した → 機械を画面のまん中へ
    ("X24g", b_air, s("24-09"), C((18.3, X + 7.5, 0.0), (18.3, X, -0.25), 30), "C"),   # 確認役：空を飛ぶ機体の引きに「地上：機械」が出て合わなかった → 高さの帯の場面のまま（帯の上と下に札）
    ("X24h", b_air, s("24-10"), C((15.0, X + 2.6, -0.5), (15.0, X, -0.7), 30), "C"),
    ("F24m", b_plane, s("24-05") - 0.3, C((5.42, -0.12, 0.80), (5.98, 0.26, 0.62), 32), "A"),
    # ---- 7章
    ("A25a", b_plane, s("25-01"), C((-2.0, -0.5, 1.5), (5.2, 0.05, 0.95), 26), "A"),   # 試しの絵：真後ろからでは、並んだ 3 人が重なって 1 人に見えた → 少し横から
    ("F25b", b_plane, s("25-03"), C((5.45, -0.42, 1.25), (5.98, 0.16, 0.48), 20), "A"),
    ("X25c", b_air, s("25-04"), C((17.5, X + 6.0, 0.1), (17.5, X, -0.3), 30), "C"),
    ("F25m", b_plane, s("25-04") - 0.3, C((5.42, -0.12, 0.80), (5.98, 0.26, 0.62), 32), "A"),
    ("F25d", b_plane, s("25-05"), C((5.30, -0.20, 0.84), (5.98, 0.26, 0.62), 32), "A"),   # 近さの点検：0.72 m・画面の 66% で近すぎた → 引く
    ("X26a", b_air, s("26-01"), C((17.5, X + 6.0, 0.1), (17.5, X, -0.3), 30), "C"),
    ("X26b", b_air, s("26-03"), C((17.5, X + 6.0, 0.1), (17.5, X, -0.3), 30), "C"),
    ("T26c", b_tank, s("26-04"), C((TK[0] - 1.7, TK[1] - 1.5, cz_(2.75)), (TK[0] - 2.75, TK[1], cz_(2.55)), 30), "T"),
    ("T26d", b_tank, s("26-06"), C((TK[0] - 1.4, TK[1] - 1.9, cz_(2.8)), (TK[0] - 2.6, TK[1], cz_(2.35)), 28), "T"),
    ("T26e", b_tank, s("26-08"), C((TK[0] - 1.7, TK[1] - 1.5, cz_(2.75)), (TK[0] - 2.75, TK[1], cz_(2.55)), 30), "T"),
    ("F26m", b_plane, s("26-08") - 0.3, C((5.42, -0.12, 0.80), (5.98, 0.26, 0.62), 32), "A"),
    ("X26f", b_air, s("26-09"), C((17.5, X + 6.5, -0.4), (17.5, X, -0.6), 30), "C"),
    ("X26g", b_air, s("26-10"), C((17.5, X + 6.5, -0.4), (17.5, X, -0.6), 30), "C"),
    ("F26n", b_plane, s("26-10") - 0.3, C((5.42, -0.12, 0.80), (5.98, 0.26, 0.62), 32), "A"),
    ("F27a", b_plane, s("27-01"), C((5.64, -0.46, 1.04), (6.2, 0.30, 0.66), 30), "A"),   # 近さの点検：0.75 m → 引く
    ("F27b", b_plane, s("27-02"), C((5.25, -0.30, 1.20), (6.12, 0.02, 0.48), 24), "A"),   # 確認役：板が画面の上の外で、線が宙から出て見えた → 板・ボタン・便器が 1 枚に入る広さ   # 文ごとの一覧：板と底のふたが 1 枚に入らず、線が止まるのが分からなかった → 19-05 と同じ引き
    ("A27c", b_plane, s("27-03"), C((4.6, -0.25, 1.4), (-3.0, 0.1, 1.0), 28), "A"),
    ("F27d", b_plane, s("27-04"), C((5.18, -0.32, 0.88), (5.92, 0.26, 0.60), 30), "A"),   # 近さの点検：0.75 m → 引く
    ("X27e", b_air, s("27-05"), C((12.0, X + 18.0, 0.6), (12.0, X, -0.2), 30), "C"),
    # ---- 8章
    ("G28a", b_ground, s("28-01"), C((-22.0, 34.0, 0.0), (4.0, 0.0, -0.5), 35), "D"),
    ("G28b", b_ground, s("28-02"), C((17.0, 6.5, -2.5), (20.0, 0.8, -0.95), 32), "D"),
    ("G28c", b_ground, s("28-03"), C((14.0, 15.0, -1.0), (19.0, 2.0, -1.8), 30), "D"),
    ("G28d", b_ground, s("28-04"), C((12.0, 2.6, -2.6), (20.4, 2.3, -1.6), 28), "D"),   # 試しの絵：車の外がわからでは、ホースが車の向こうで見えなかった → 機体と車のすき間を前から見る
    ("X28e", b_air, s("28-05"), C((17.5, X + 5.5, 0.0), (17.5, X, -0.45), 30), "C"),
    ("X28f", b_air, s("28-06"), C((17.5, X + 5.5, 0.0), (17.5, X, -0.45), 30), "C"),
    ("A28g", b_plane, s("28-07"), C((2.0, 2.38, 0.86), (2.0, 1.4, 0.70), 35), "A"),
    ("G28m", b_ground, s("28-07") - 0.3, C((10.0, 18.0, 0.0), (24.0, 3.0, -2.0), 30), "D"),
    # ---- 9章
    ("X29a", b_air, s("29-01"), C((6.9, X + 4.0, 0.3), (6.9, X, 0.0), 30), "C"),   # 確認役：トイレが画面の上の外だった → 便器・床の下の管・影が 1 枚に入る   # 試しの絵：影のまるロボが小さかった → 寄る
    ("F29b", b_plane, s("29-03"), C((5.45, -0.42, 1.25), (5.98, 0.16, 0.48), 20), "A"),
    ("F29c", b_plane, s("29-04"), C((5.45, -0.42, 1.25), (5.98, 0.16, 0.48), 20), "A"),
    ("X29d", b_air, s("29-05"), C((6.9, X + 4.0, 0.3), (6.9, X, 0.0), 30), "C"),   # 確認役：1 本の線だけで管と分からなかった → 29-01 と同じ（便器から続く管）
    ("X29e", b_air, s("29-06"), C((1.0, X + 21.0, 0.8), (1.0, X, 0.2), 30), "C"),   # 確認役：トイレが 20 ピクセルの点で、暗くなるのが分からなかった → トイレ 3 つと詰まる所まで寄る（つぶは隠す）   # 試しの絵：しっぽが画面の左で切れた → 引く
    ("F29f", b_plane, s("29-07"), C((5.45, -0.42, 1.25), (5.98, 0.16, 0.48), 20), "A"),
    ("F29g", b_plane, s("29-08"), C((5.45, -0.42, 1.25), (5.98, 0.16, 0.48), 20), "A"),
    # ---- まとめ
    ("A30a", b_plane, s("30-01"), C((2.0, 2.38, 0.86), (2.0, 1.4, 0.70), 35), "A"),
    ("X30b", b_air, s("30-02"), C((6.3, X + 46.0, 1.2), (6.3, X, 0.4), 30), "C"),
    ("X30c", b_air, s("30-03"), C((6.3, X + 46.0, 1.2), (6.3, X, 0.4), 30), "C"),
    ("A30d", b_plane, s("30-04"), C((2.0, 2.38, 0.86), (2.0, 1.4, 0.70), 35), "A"),
    ("X30e", b_air, s("30-05"), C((12.6, X + 17.0, 0.4), (12.6, X, -0.3), 30), "C"),   # 確認役 2 回目：引きでは流れがつぶに埋もれた → 23-06 と同じ後ろ半分（流れが見えた）
    ("X30f", b_air, s("30-06"), C((6.3, X + 46.0, 1.2), (6.3, X, 0.4), 30), "C"),
    ("F30g", b_plane, s("30-07"), C((-24.0, 36.0, 14.0), (4.0, 0.0, -5.0), 35, (-36.0, 52.0, 18.0), (4.0, 0.0, -7.0), None, 7.0), "A"),   # 確認役：無地の空で「雲の上」に見えなかった → 見下ろして、下に雲の海
]
CUTS = [c for c in CUTS if c[3] is not None]
END_T = e("30-07") + 2.5   # 終わり：30-07 のあと約 2.5 秒
CUTS.sort(key=lambda c: c[2])
CLIPS = {}
PIP_CUTS = {"T15m": (s("15-06") - 0.4, e("15-06") + 0.6), "F12w": (s("12-03") - 0.4, s("12-03") + 0.6), "F13m": (s("13-07") - 0.4, e("13-07") + 0.6), "F20m": (s("20-08") - 0.4, e("20-08") + 0.6),
            "F24m": (s("24-05") - 0.4, e("24-07") + 0.6), "F25m": (s("25-04") - 0.4, e("25-04") + 0.6), "F26m": (s("26-08") - 0.4, e("26-08") + 0.6), "F26n": (s("26-10") - 0.4, e("26-10") + 0.6),
            "G28m": (s("28-07") - 0.4, e("28-07") + 0.6)}   # 小窓だけに使うカット（始め, 終わり）
_MAIN = [c for c in CUTS if c[0] not in PIP_CUTS]
for i, (nm, fn, tc, cm, par) in enumerate(_MAIN):
    t0 = max(0.0, tc - 0.1)
    t1 = (_MAIN[i + 1][2] + 0.75) if i + 1 < len(_MAIN) else END_T
    CLIPS[nm] = (fn, t0, t1, cm, par)
for c in CUTS:
    if c[0] in PIP_CUTS: CLIPS[c[0]] = (c[1], PIP_CUTS[c[0]][0], PIP_CUTS[c[0]][1], c[3], c[4])


if __name__ == "__main__" or True:
    if CLIPNAME == "--list":
        print(json.dumps({k: [round(v[1], 3), round(v[2], 3), round(([c[2] for c in CUTS if c[0] == k] or [v[1]])[0], 3), v[4]] for k, v in CLIPS.items()}))
    else:
        fn, t0, t1, cm, par = CLIPS[CLIPNAME]
        CLOCK["T0"] = t0; CLOCK["T1"] = t1
        M_ = fn(par)
        if os.environ.get("MARU_PLANONLY"):
            for m_ in MARU_ALL:
                m_.plan(END_T)
            print("MARU_LATE", json.dumps(MARU_LATE, ensure_ascii=False))
            sys.exit(0)
        bake_maru(t0, t1)
        if fn is b_plane: after_plane(M_)
        for M8 in M8S:   # 11-08 の小さなまるロボは、その文の間だけ
            for o in [M8.h.parent] + list(M8.h.parent.children_recursive):
                if o.type in ("MESH", "CURVE"): vis(o, s("11-08") - 0.3, e("11-08") + 0.8)
        for (Mt, tt) in MOVES_T:
            for o in [Mt.h.parent] + list(Mt.h.parent.children_recursive):
                if o.type in ("MESH", "CURVE"): vis(o, tt, s("16-01") if fn is b_tank else None)
        if cm is not None: cm(t0)
        FRS = tuple(int(x) for x in _opt("--frames", 2, ())) or None
        render_clip(CLIPNAME, t0, t1, OUTDIR, SAMPLES, RES, 1 if FRS else STEP, fr=FRS, stills=STILLS or None)
