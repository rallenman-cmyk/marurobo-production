# 19本目（メッセージの旅）：3D の場面を声の時刻に合わせて動かして描く（17本目の scenes.py と同じ作り方）
# blender -b --factory-startup --python scenes19.py -- <クリップ> <出力フォルダ> [--samples 4] [--res 480 270] [--step 3] [--stills 秒,秒] [--track]
#   舞台：A＝まるロボの部屋（b_room。16・17本目と同じ部屋に、大きなスマホ）／B＝スマホの中（b_inside。基板の町）／C＝町の上の空（b_sky）
#   舞台の組み立て（b_*）は、その舞台の動きを全部作り、カメラだけをクリップごとに選ぶ。絵コンテ表：../絵コンテ_v1.md
#   決まり：3D の中に字を書かない／まるロボは喋らない・本物の体を marumotion の予定で動かす（maru17.py）／動きは言い終えてから
#   この版は冒頭・1章（S01〜S08）。§2.6：章ごとに動く下書きで OK をもらう
import os, sys, math, json, random
KIT_HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv[sys.argv.index("--") + 1:]
import bpy
import mathutils
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.wm.read_factory_settings(use_empty=True)
TEX = os.environ.get("TEX17") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex17")
TEX19 = os.environ.get("TEX19") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex19")
exec(open(os.path.join(KIT_HERE, "kit17.py"), encoding="utf-8").read())
_K7 = KIT_HERE
exec(open(os.path.join(KIT_HERE, "..", "..", "ep06_haizen", "anim", "core.py"), encoding="utf-8").read().replace(
    'VO = os.path.join(KIT_HERE, "..", "voice")', 'VO = os.path.join(_K7, "..", "voice")'))
exec(open(os.path.join(KIT_HERE, "timing.py"), encoding="utf-8").read())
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
_M_ = [None]
exec(open(os.path.join(_K7, "maru17.py"), encoding="utf-8").read())


def cam(loc, target, lens=35, t0=None, t1=None, loc1=None, target1=None, lens1=None):
    c, tg = cam_rig(loc, target, lens)
    c.data.dof.use_dof = False; c.data.dof.aperture_fstop = 64.0
    if t0 is not None:
        cam_move(c, tg, t0, t1, loc, loc1 or loc, target, target1 or target, lens, lens1 or lens)
    return c, tg


def C(loc, tgt, lens=35, loc1=None, tgt1=None, lens1=None, d=8.0):
    """決まったカメラ（d 秒かけて loc → loc1 へゆっくり動く）"""
    def mk(t0):
        return cam(loc, tgt, lens, t0, t0 + d, loc1 or loc, tgt1 or tgt, lens1 or lens)
    return mk


def CA(t0_, t1_, loc, tgt, lens, loc1, tgt1, lens1=None):
    """決まった時刻（場面の時刻）に動くカメラ（寄り続ける・追いかける所）"""
    def mk(t0):
        return cam(loc, tgt, lens, t0_, t1_, loc1, tgt1, lens1 or lens)
    return mk


def pop_in(ob, t, s1=1.0, d=0.3):
    key(ob, "scale", -100.0, (0.001, 0.001, 0.001), "CONSTANT"); key(ob, "scale", t, (0.001, 0.001, 0.001)); key(ob, "scale", t + d, (s1, s1, s1))


def pop_out(ob, t, s0=1.0, d=0.25):
    key(ob, "scale", t, (s0, s0, s0)); key(ob, "scale", t + d, (0.001, 0.001, 0.001), "CONSTANT")


def white_in(cam_ob, t, d=0.7):
    """白から溶ける（舞台が替わった所。前の舞台は白い光の中で終わる）：カメラのすぐ前の白い板の透け具合を 1 → 0"""
    m = bpy.data.materials.new("white_in"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1, 1, 1, 1); em.inputs["Strength"].default_value = 1.0
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    fac = mx.inputs["Fac"]
    for tt, v in ((-100.0, 1.0), (t, 1.0), (t + d, 0.0)):
        fac.default_value = v; fac.keyframe_insert("default_value", frame=f(tt))
    bpy.ops.mesh.primitive_plane_add(size=1.0); p = bpy.context.object; p.data.materials.append(m)
    p.parent = cam_ob; p.location = (0, 0, -0.12); p.scale = (1.0, 1.0, 1.0)
    p.visible_shadow = False
    return p


def screen_mat(name, states, glow=1.0, white_at=None):
    """スマホの画面（12本目の決まり：地の色は黒・つやなし。絵は自分で光るだけ）。states：[(時刻, 絵)]。white_at：(t0, t1) で白く光る"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0; b.inputs["Coat Weight"].default_value = 0.0
    imgs = {}
    def tn(path):
        t = nt.nodes.new("ShaderNodeTexImage")
        if path not in imgs: imgs[path] = bpy.data.images.load(path)
        t.image = imgs[path]; return t
    col = tn(states[0][1]).outputs["Color"]
    for (t, path) in states[1:]:
        tx = tn(path); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        nt.links.new(col, mx.inputs[6]); nt.links.new(tx.outputs["Color"], mx.inputs[7])
        fi = mx.inputs["Factor"]
        fi.default_value = 0.0; fi.keyframe_insert("default_value", frame=f(t - 0.12))
        fi.default_value = 1.0; fi.keyframe_insert("default_value", frame=f(t))
        col = mx.outputs[2]
    nt.links.new(col, b.inputs["Emission Color"])
    es = b.inputs["Emission Strength"]
    es.default_value = glow; es.keyframe_insert("default_value", frame=f(-100.0))
    if white_at:
        es.keyframe_insert("default_value", frame=f(white_at[0]))
        es.default_value = 40.0; es.keyframe_insert("default_value", frame=f(white_at[1]))
    return m


# ======================================================================== 12本目の空と町（kit12.py から写した）
def sky_day():
    world("#BFD8EE", 1.0)
    bpy.ops.object.light_add(type='SUN', rotation=(R(40), 0, R(35))); s_ = bpy.context.object
    s_.data.energy = 4.0; s_.data.color = srgb("#FFF4E5")[:3]; s_.data.angle = R(4)
    return s_


def town_grid(n=7, block=60.0, seed=5):
    """上から見た町：道の網とブロックの建物。まん中は (0,0)"""
    rnd = random.Random(seed)
    asph = _m("t_asph", "#55595F", rough=0.85); big = _m("t_big", "#4A4E54", rough=0.8)
    grass = noise_mat("t_grass", "#8DB27A", "#7DA06B", 0.2, 0.95)
    half = n * block / 2
    cube(grass, (0, 0, -0.1), (n * block + 400, n * block + 400, 0.1))
    for k in range(n + 1):
        u = -half + k * block; wide = (k % 3 == 0)
        ww = 14.0 if wide else 6.0
        cube(big if wide else asph, (u, 0, 0.02), (ww, n * block, 0.04))
        cube(big if wide else asph, (0, u, 0.02), (n * block, ww, 0.04))
    cols = ["#D9CFC0", "#C9B8A2", "#B8C4CF", "#E3D9CC", "#C2B2A0", "#A9B7C2"]
    BLD = []
    for i in range(n):
        for j in range(n):
            cx = -half + (i + 0.5) * block; cy = -half + (j + 0.5) * block
            for _ in range(rnd.randint(2, 4)):
                bw = rnd.uniform(12, 22); bd = rnd.uniform(12, 22); bh = rnd.uniform(6, 26)
                p = (cx + rnd.uniform(-12, 12), cy + rnd.uniform(-12, 12))
                BLD.append((p, bw, bd, bh))
    return BLD, half, cols, rnd


# ======================================================================== A：まるロボの部屋（冒頭 S01〜S03）
HOUSE_S = 0.40
PHC = (0.6, 0.6, 0.0)                       # 床に寝かせた大きなスマホのまん中（長い向きが y。画面の上＝+y）。試しの絵：x 1.6 ではベッド（x 1.25〜2.9・y −0.35 まで）のすぐ横で、手前のカメラがベッドの中に入った → 左へ
PH_W, PH_L, PH_T = 0.65, 1.30, 0.05         # はば・長さ・厚さ（m）。まるロボ（0.40 倍、高さ約 0.5 m）が画面の上を跳ねられる大きさ
SCR_W, SCR_L = 0.57, 1.22                   # 画面の所
TOP = PH_T                                  # 画面の高さ


def scr(u, v):
    """画面の上の点（絵の 0〜1。左上が 0,0）→ 部屋の座標"""
    return (PHC[0] - SCR_W / 2 + u * SCR_W, PHC[1] + SCR_L / 2 - v * SCR_L, TOP)


SEND = scr(0.86, 0.935); PICK_ST = scr(0.22, 0.70); PICK_PH = scr(0.50, 0.62); MID = scr(0.55, 0.42)
START = (-0.08, 0.6, 0.0)


def town_view19(x1=3.0):
    """窓の外：遠くの町の建物（17本目の town_view17 から、塔を外した）。友だちの町は山の向こう（02-03）"""
    random.seed(7)
    for k in range(7):
        y = -3.2 + k * 1.05; h = random.uniform(2.6, 3.8)
        o = cube(mat("townb%d" % k, random.choice(["#B9C3CF", "#C7CED8", "#AEB9C6"]), rough=0.8), (x1 + 6.4, y, h / 2 - 0.3), (0.4, 0.9, h)); o.visible_shadow = False
    bpy.ops.mesh.primitive_uv_sphere_add(radius=6.0, location=(x1 + 14.0, -0.5, -2.0), segments=24, ring_count=12)
    hl = bpy.context.object; hl.scale = (0.6, 2.0, 1.0); hl.data.materials.append(mat("hill19", "#7FA474", rough=0.9)); hl.visible_shadow = False


PKO = []


def big_phone(states, white_at=None):
    e_ = empty(PHC, 0.0)
    cube(mat("bph_body", "#1D2126", rough=0.35, metal=0.4), (0, 0, PH_T / 2), (PH_W, PH_L, PH_T), bevel=0.03, parent=e_)
    cube(mat("bph_edge", "#8A9099", rough=0.25, metal=0.9), (0, 0, PH_T / 2), (PH_W + 0.006, PH_L + 0.006, PH_T * 0.7), bevel=0.03, parent=e_)
    m = screen_mat("bph_scr", states, glow=1.0, white_at=white_at)
    sc_ = plane(m, (0, 0, PH_T + 0.0015), (SCR_W, SCR_L), parent=e_)
    return e_, sc_


def b_room(cl):
    """S01〜S03：朝の部屋。スタンプと写真を送る → 一瞬で既読 → 問い → 題 → 時計 → もう一度送信 → 小さくなって画面の中へ"""
    room(window=True); door17(); town_view19()
    hat_rack((0.12, 1.32, 0.0)); trash_can((1.95, 1.45, 0.0))
    t_st = wp("01-02", "ネジ") - 0.1; t_ph = wp("01-03", "写真") - 0.1
    t_send = wp("01-04", "えいっ") + 0.15; t_out = s("01-05") + 0.05; t_read = wp("01-06", "印") - 0.15
    states = [(0.0, os.path.join(TEX19, "ph_home.png")), (t_st, os.path.join(TEX19, "ph_stamp.png")), (t_ph, os.path.join(TEX19, "ph_photo.png")),
              (t_out, os.path.join(TEX19, "ph_sent.png")), (t_read, os.path.join(TEX19, "ph_read.png")),
              (wp("03-06", "えいっ") + 0.1, os.path.join(TEX19, "ph_stamp.png"))]
    t_dive0 = s("03-07") + 0.2; t_dive1 = e("03-07") + 0.6
    ph, sc_ = big_phone(states, white_at=(t_dive1 - 0.9, t_dive1))
    track("phone", ph, 0.05); track("send", empty(SEND), 0.0)
    ev(t_out, "slip", 0.35, "phone"); ev(t_read, "tap", 0.3, "phone")
    M = MaruR(START, face=90.0, s=HOUSE_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    # 01：窓の外を見る → ぴょん（画面に跳び乗る）→ 写真の所へ → ぴょん、ぴょん → えいっ（送信）
    M.at(s("01-01") + 0.5, look=8)
    M.at(e("01-01") - 0.2, look=0)
    M.jump(t_st, MID)
    M.hopto(t_ph + 0.05, PICK_PH)
    p1 = wp("01-04", "ぴょん", 0) + 0.25; p2 = wp("01-04", "ぴょん", 1) + 0.25
    M.path([scr(0.70, 0.78), scr(0.80, 0.88)], [p1, p2])
    for pp_ in (p1, p2): ev(pp_ - 0.3, "jump", 0.25, "maru_c")          # 声がまねする「ぴょん」：言葉の時刻に跳ぶ音（跳ぶ道は音なしの作りなので足す）
    M.hopto(t_send - 0.05, SEND)
    ev(t_send - 0.03, "tap", 0.4, "send")
    # 向きは窓の方（+x）のまま（カメラの方へ 90 度向き直ると 1.9 秒おくれた）。顔を写すカメラは窓の側に置く
    M.confused(t_read + 0.4)
    # 02：まばたき → 窓へ向く → 首をかしげる → スマホを見下ろす
    M.blink(wp("02-02", "まばたき") + 0.1)
    M.confused(s("02-04") + 0.6)
    M.at(s("02-08") + 0.2, look=-22)
    M.at(e("02-09") + 0.2, look=0)
    # 03：顔を上げる → 気合い → もう一度送信（えいっ）→ 小さくなる
    M.wobble(s("03-02") + 0.6, s("03-02") + 1.6, deg=8, period=0.25)
    t_e2 = wp("03-06", "えいっ")
    M.hop(t_e2 - 0.15); ev(t_e2 + 0.15, "tap", 0.4, "send")
    MARU_SHRINK[:] = [(t_dive0, t_dive0 + 1.2)]
    ev(t_dive0, "shimmer", 0.35, "maru_c")
    return M


MARU_SHRINK = []


def shrink_after_bake(M):
    """（03-07）体のまん中を中心に小さくする（SKILL：root は足もとなので、delta_location で持ち上げる）"""
    if not MARU_SHRINK: return
    par = M.h.parent; t0, t1 = MARU_SHRINK[0]
    c = 0.30 * M.s
    # 通しの点検（v1h）：親の原点（はじめの立ち位置）を中心に小さくしていたので、まるロボが送信のボタンから原点の方へ飛んでいった
    #   （うしろからのカメラでは見えなかった）→ 小さくなりはじめのまるロボの足もと（xy）を中心にする
    sc = bpy.context.scene; sc.frame_set(int(round(f(t0)))); bpy.context.view_layer.update()
    P = M.body.matrix_world.translation.copy(); O = par.matrix_world.translation.copy()
    for k in range(9):      # 試しの絵：1.0 から打っていて、はじめからずっと 1.0 倍（大きなまるロボ）になっていた → いまの大きさ（M.s）にかける
        u = k / 8; sc_ = 1.0 - 0.9 * (u * u * (3 - 2 * u))
        key(par, "scale", t0 + (t1 - t0) * u, (M.s * sc_,) * 3)
        key(par, "delta_location", t0 + (t1 - t0) * u, ((P.x - O.x) * (1 - sc_), (P.y - O.y) * (1 - sc_), c * (1 - sc_)))


# ======================================================================== B：スマホの中（1章 S04〜S08 の前半）
BS = 1.0
B_MARU = (0.0, -0.6, 0.0)
PLATE = (0.0, 1.6, 1.25)        # 宙のスタンプの板（まん中）
DOTS_Y, DOTS_Z = 1.6, 1.25
PK = (0.0, 1.6, 0.0)            # 包み（下のまん中）
PK_S = 1.0       # 試しの絵：0.6 ではまるロボ（1.0 倍）より小さく、「しがみつく」に見えなかった
TOPZ = PK_S * 0.92 + 0.065   # 包みの上の面（ふたの上）。点検（hitcheck）：0.92 に立たせると、足がふたに 6 cm めりこんでいた


def pcb_floor():
    m = bpy.data.materials.new("pcb"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX19, "pcb.png"))
    mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp.inputs["Scale"].default_value = (6, 6, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55; b.inputs["Metallic"].default_value = 0.1
    plane(m, (0, 6, 0), (60, 60))


def chip(loc, w, d, h, pins=True, col="#15171B"):
    e_ = empty(loc)
    cube(mat("chip", col, rough=0.5), (0, 0, h / 2), (w, d, h), bevel=0.04, parent=e_)
    cube(mat("chip_top", "#23262C", rough=0.4), (0, 0, h + 0.005), (w * 0.8, d * 0.8, 0.01), parent=e_)
    if pins:
        pm = mat("pin", "#C9CED6", rough=0.25, metal=0.9)
        n = max(3, int(w / 0.35))
        for k in range(n):
            x = -w / 2 + (k + 0.5) * w / n
            for sy in (-1, 1): cube(pm, (x, sy * (d / 2 + 0.08), 0.05), (0.08, 0.18, 0.06), parent=e_)
    return e_


def cap(loc, r, h, col="#2E5FA8"):
    cyl(mat("cap" + col, col, rough=0.35, metal=0.3), (loc[0], loc[1], h / 2), r, h, verts=24)
    cyl(mat("cap_top", "#C9CED6", rough=0.3, metal=0.8), (loc[0], loc[1], h + 0.01), r * 0.92, 0.02, verts=24)


def tex_plane(name, path, loc, size, rot=(R(90), 0, 0)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Emission Strength"].default_value = 0.6; b.inputs["Roughness"].default_value = 0.6
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=loc, rotation=rot); p = bpy.context.object; p.scale = (size, size, 1); p.data.materials.append(m)
    p.name = name
    return p, b


def packet(loc):
    """包み：青緑の箱（ふたは上・横の面に白い札 3 枚。字なし）"""
    e_ = empty(loc)
    pm = mat("pk_body", "#2FC9B8", rough=0.35)
    cube(pm, (0, 0, PK_S / 2), (PK_S, PK_S, PK_S * 0.92), bevel=0.03, parent=e_)
    lid_h = empty((0, PK_S / 2, PK_S * 0.92)); lid_h.parent = e_
    cube(mat("pk_lid", "#26B3A3", rough=0.35), (0, -PK_S / 2, 0.03), (PK_S + 0.03, PK_S + 0.03, 0.06), bevel=0.02, parent=lid_h)
    # v2（05-02「開けたところから光が入る」）：箱の上の面に、暗い口（ふたを開けたときだけ見える。閉じるとふたの下にかくれる）
    cube(mat("pk_hole", "#0B3B37", rough=0.9), (0, 0, PK_S * 0.96 + 0.002), (PK_S * 0.84, PK_S * 0.84, 0.004), parent=e_)   # 箱の上の面は 0.96（まん中 0.5＋高さの半分 0.46）
    tags = []
    for k in range(3):
        tg = cube(mat("tagw%d" % k, "#F4F4F0", rough=0.6), ((-0.3 + k * 0.3) * PK_S, -PK_S / 2 - 0.006, PK_S * 0.5), (0.22 * PK_S, 0.012, 0.28 * PK_S), bevel=0.01, parent=e_)
        # v1 のコメント（06-09）「札それぞれにもイメージできるもの書いて、今の真っ白な状態じゃなくてね」：
        #   札の表に絵（あて先＝赤い印の建物・送り主＝まるロボの家・番号＝並んだ包みの「この 1 つ」。字・数字は書かない）を貼る。
        #   光らせるキー（emit_key の 0→4→1.2）は、絵の明るさの 0.25 倍を光らせるので、4 で絵がちょうど明るく光る（白く飛ばない）
        tm = bpy.data.materials.new("tag%d" % k); tm.use_nodes = True; nt = tm.node_tree; bs = nt.nodes["Principled BSDF"]
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(TEX19, ("tag_dest.png", "tag_from.png", "tag_num.png")[k]))
        mx = nt.nodes.new("ShaderNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[2].default_value = (0.25, 0.25, 0.25, 1)
        nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(tx.outputs["Color"], mx.inputs[1]); nt.links.new(mx.outputs[0], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = 0.0; bs.inputs["Roughness"].default_value = 0.6
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=((-0.3 + k * 0.3) * PK_S, -PK_S / 2 - 0.0135, PK_S * 0.5), rotation=(R(90), 0, 0))
        pi_ = bpy.context.object; pi_.scale = (0.2 * PK_S, 0.255 * PK_S, 1); pi_.data.materials.append(tm); pi_.parent = e_
        tags.append((tg, tm))
    return e_, lid_h, tags


def b_inside(cl):
    """S04〜S08 前半：スマホの中。スタンプ → 光る粒の列 → 包み → 札 3 枚 → しがみつく → 浮いて、光る出口へ"""
    world("#1B3346", 1.0)                                                # 試しの絵：真っ黒の空でさびしかった → こい紺
    bpy.ops.object.light_add(type='SUN', rotation=(R(35), 0, R(30))); sn = bpy.context.object; sn.data.energy = 2.2; sn.data.color = (0.85, 0.95, 1.0)
    bpy.ops.object.light_add(type='AREA', location=(0, 0, 6)); ar = bpy.context.object; ar.data.energy = 900; ar.data.size = 10
    pcb_floor()
    random.seed(4)
    chip((0.0, 7.5, 0), 4.2, 3.0, 1.6)                                # 計算する部品（まん中の大きなチップ）
    track("cpu", empty((0.0, 7.5, 1.6)), 0.0)
    for (x, y, w_, d_, h_) in ((-5.5, 4.0, 2.4, 2.0, 1.1), (5.2, 4.5, 2.0, 2.6, 0.9), (-4.0, 10.5, 3.0, 2.0, 1.3), (5.5, 10.0, 2.4, 2.4, 1.5),
                               (-7.5, 0.5, 1.6, 1.6, 0.8), (7.2, 0.0, 1.8, 1.4, 0.7), (-2.6, 13.0, 2.0, 1.6, 1.0), (2.8, 13.5, 2.2, 1.8, 1.2)):
        chip((x, y, 0), w_, d_, h_)
    for (x, y, r, h, c) in ((-2.8, 3.2, 0.35, 1.1, "#2E5FA8"), (2.9, 2.8, 0.3, 0.9, "#8A4FC0"), (-6.5, 7.5, 0.4, 1.3, "#2E5FA8"), (6.8, 7.2, 0.35, 1.0, "#C08A2E"),
                            (-1.2, 10.5, 0.25, 0.8, "#2E5FA8"), (1.6, 10.8, 0.3, 0.9, "#8A4FC0")):
        cap((x, y), r, h, c)
    # 金色の太い線（基板の道）を少し浮かせて、ゆっくり光を流す
    # 宙のスタンプの板 → 光る粒の列（04-02）
    pl, pb = tex_plane("stamp", os.path.join(TEX19, "stamp_screw.png"), PLATE, 1.3)
    t_un0 = wp("04-02", "ネジ") + 0.4; t_un1 = t_un0 + 2.4
    sc0 = pl.scale.copy()
    # v1 のコメント（04-02）「スタンプがバラバラになって光の列になるようにして」：
    #   v1 は板が横から細くなって消え、粒が左から順に出ていた（割れて見えない）。
    #   → 板を 6×6＝36 個のかけら（絵のその所を貼った小さな板）に割り、少し飛び散ってから、1 つずつ列の場所へ飛んで、光る粒になる（かけら 1 つ＝粒 1 つ）
    key(pl, "scale", t_un0 - 0.05, tuple(sc0), "CONSTANT"); key(pl, "scale", t_un0, (0.001, 0.001, 0.001), "CONSTANT")   # 0.01 秒差のキーは同じコマに重なって消えた（板がはじめから見えなかった）→ 1 コマ以上あける
    ev(t_un0, "shimmer", 0.3, "plate"); track("plate", pl, 0.0)
    N = 36; L0 = -2.6; L1 = 2.6; G = 6; cs = 1.3 / G
    dots = []
    hi = glow_mat("dot_hi", "#BFF8FF", 6.0); lo = glow_mat("dot_lo", "#2A6F78", 1.2)
    rnd_ = random.Random(19)
    for k in range(N):
        x = L0 + (L1 - L0) * k / (N - 1)
        d_ = sphere(hi if random.random() < 0.5 else lo, (x, DOTS_Y, DOTS_Z), 0.055, seg=12)
        t_ = t_un0 + 0.6 + (t_un1 - t_un0 - 0.6) * k / (N - 1)            # かけらが着いた時刻に粒が光る
        pop_in(d_, t_, 1.0, 0.15)
        dots.append(d_)
        # かけら k：上の行から、左から順に（列の左はしから並ぶ）
        r_, c_ = k // G, k % G; i_, j_ = c_, G - 1 - r_
        p0 = Vector((PLATE[0] - 0.65 + (i_ + 0.5) * cs, PLATE[1], PLATE[2] - 0.65 + (j_ + 0.5) * cs))
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=tuple(p0), rotation=(R(90), 0, 0)); tl = bpy.context.object
        tl.scale = (cs * 0.96, cs * 0.96, 1); tl.data.materials.append(pl.active_material)
        uvl = tl.data.uv_layers.active.data
        for lp in uvl: lp.uv = ((i_ + lp.uv[0]) / G, (j_ + lp.uv[1]) / G)
        sc1 = (cs * 0.96, cs * 0.96, 1.0)
        key(tl, "scale", -100.0, (0.001, 0.001, 0.001), "CONSTANT"); key(tl, "scale", t_un0 - 0.05, (0.001, 0.001, 0.001), "CONSTANT"); key(tl, "scale", t_un0, sc1)
        # 飛び散る（0.35 秒）：まん中から外へ・少し回る
        dv = p0 - Vector(PLATE); dv.y = 0.0
        pb_ = p0 + dv * 0.35 + Vector((rnd_.uniform(-0.08, 0.08), rnd_.uniform(-0.25, 0.05), rnd_.uniform(-0.08, 0.08)))
        key(tl, "location", t_un0, tuple(p0)); key(tl, "location", t_un0 + 0.35, tuple(pb_))
        key(tl, "rotation_euler", t_un0, (R(90), 0, 0)); key(tl, "rotation_euler", t_un0 + 0.35, (R(90) + rnd_.uniform(-0.5, 0.5), rnd_.uniform(-0.6, 0.6), 0))
        # 列の場所へ飛ぶ（0.5 秒）→ 着いたら小さくなって粒に替わる
        ta = max(t_un0 + 0.4, t_ - 0.5)
        key(tl, "location", ta, tuple(pb_)); key(tl, "location", t_, (x, DOTS_Y, DOTS_Z))
        key(tl, "rotation_euler", ta, (R(90) + rnd_.uniform(-0.5, 0.5), rnd_.uniform(-0.6, 0.6), 0)); key(tl, "rotation_euler", t_, (R(90), 0, 0))
        key(tl, "scale", ta, sc1); key(tl, "scale", t_ - 0.05, (cs * 0.5, cs * 0.5, 1.0)); key(tl, "scale", t_ + 0.08, (0.001, 0.001, 0.001), "CONSTANT")
    track("dots", dots[N // 2], 0.0); track("dots_l", dots[0], 0.0); track("dots_r", dots[-1], 0.0)
    # 包み（05-02）：下からせり上がり → 粒が中へ流れこむ → ふたが閉まる
    ZH = -2.3                                                          # 床の下にかくしておく（試しの絵：開いたふたが床から突き出ていた）
    pk, lid, tags = packet((PK[0], PK[1], ZH)); PKO.append(pk)
    track("packet", pk, PK_S * 0.5); track("tags", tags[1][0], 0.0)
    for k_, (tg, tm) in enumerate(tags): track("tag%d" % k_, tg, 0.0)
    t_up = wp("05-02", "小さな箱") - 0.45                               # v2：「小さな箱に」で箱が出る（v1 は文の頭で、言葉より 3 秒早かった）
    key(pk, "location", -100.0, (PK[0], PK[1], ZH), "CONSTANT"); key(pk, "location", t_up - 0.6, (PK[0], PK[1], ZH)); key(pk, "location", t_up + 0.7, PK)
    key(lid, "rotation_euler", -100.0, (R(-110), 0, 0), "CONSTANT"); key(lid, "rotation_euler", t_up + 0.7, (R(-110), 0, 0))
    t_in0 = wp("05-02", "すっと") + 0.1; t_in1 = t_in0 + 1.0            # v2：「すっと入りました」で口から入る
    for k, d_ in enumerate(dots):
        p0 = d_.location.copy(); tk = t_in0 + (t_in1 - t_in0) * (abs(k - N / 2) / (N / 2))
        # v1 のコメント（05-02）「箱の蓋開けたところから光が入るようにして」：v1 は列の場所からまっすぐ中へ動き、箱のかべを通りぬけていた
        #   → 開いた口の上（ふたより 0.4 m 上）へ集まってから、口から下へ落ちて入る
        # 包みの中では、下の方に短い列で並ぶ（07-04「すっぽり入りました」：箱の半分にも足りないのが、透かしたときに見えるように。通しの点検：1 か所に固まって見えなかった）
        up_ = (PK[0] - 0.2 + 0.4 * k / (N - 1), PK[1] - 0.05, PK_S * 0.92 + 0.4)
        key(d_, "location", tk - 0.6, tuple(p0)); key(d_, "location", tk - 0.22, up_); key(d_, "location", tk, (PK[0] - 0.3 + 0.6 * k / (N - 1), PK[1] - 0.15, 0.2))
        key(d_, "scale", tk - 0.6, (1, 1, 1)); key(d_, "scale", tk - 0.22, (0.8, 0.8, 0.8)); key(d_, "scale", tk, (0.55, 0.55, 0.55))
    ev(t_in0, "shimmer", 0.25, "packet")
    t_lid = t_in1 + 0.15
    key(lid, "rotation_euler", t_lid, (R(-110), 0, 0)); key(lid, "rotation_euler", t_lid + 0.35, (0, 0, 0))
    ev(t_lid + 0.33, "door_shut", 0.3, "packet")
    # 07-01：中を少し透かす（粒が見える）→ 07-04 のあと戻す
    body = [c for c in pk.children if c.type == 'MESH'][0]
    bm = body.active_material
    try:
        bm.blend_method = "BLEND"
    except Exception:
        pass
    al = bm.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
    for tt, v in ((-100.0, 1.0), (s("07-01") + 0.2, 1.0), (s("07-01") + 0.8, 0.35), (e("07-04"), 0.35), (e("07-04") + 0.5, 1.0)):
        al.default_value = v; al.keyframe_insert("default_value", frame=f(tt))
    # 札が 1 枚ずつ光る（06-02・06-06・06-09。06-11 で 3 枚目がもう一度）
    for k_, (lid_, wd) in enumerate((("06-02", "あて先"), ("06-06", "送り主"), ("06-09", "番号"))):
        tg, tm = tags[k_]; tt = wp(lid_, wd) - 0.05
        emit_key(tm, tt - 0.01, 0.0); emit_key(tm, tt + 0.2, 4.0); emit_key(tm, tt + (1.6 if k_ == 2 else 1.0), 1.2)
        ev(tt, "pi", 0.3, "tag%d" % k_)
    tm3 = tags[2][1]; t11 = s("06-11") + 0.3
    emit_key(tm3, t11, 1.2); emit_key(tm3, t11 + 0.3, 4.0); emit_key(tm3, t11 + 1.2, 1.2)
    for tg, tm in tags: emit_key(tm, e("06-12"), 1.2); emit_key(tm, e("06-12") + 0.4, 0.6)
    # まるロボ（1.0 倍）
    M = MaruR(B_MARU, face=180.0, s=BS); track("maru", M.body, 0.5); track("maru_top", M.body, 0.75)
    M.at(s("04-01") + 0.2, look=14)
    M.at(e("04-01"), look=0)
    M.confused(s("04-03") + 0.3)
    M.at(s("04-04") + 0.2, look=10); M.at(e("04-05"), look=0)
    M.nod(s("04-12") + 0.4)
    SIDE = (1.25, 0.6, 0.0)                                            # 包みの斜め前（札を写すカメラとの間に立たない。試しの絵：前に立つと札が体で隠れた）
    M.walk(s("05-02") - 0.2, e("05-02") + 0.1, SIDE)
    M.push(s("05-03") + 0.2, 0.25); ev(s("05-03") + 0.45, "tap", 0.3, "packet")
    # 05-05：包みのまわりを回る（右から後ろ、左、前へもどる）
    t5 = s("05-05")
    M.walk(t5 + 0.1, t5 + 1.8, (1.25, 2.3, 0.0))
    M.walk(t5 + 1.9, e("05-06") - 0.3, SIDE)
    M.at(s("06-02"), face=-128.0)                                        # 包みの方を向く
    M.confused(s("06-10") + 0.3)
    # 07-05：跳び乗って、しがみつく
    t_on = wp("07-05", "ぎゅっ") - 0.1
    M.jump(t_on, (PK[0], PK[1], TOPZ))
    M.lean(t_on + 0.3, t_on + 0.8, 14.0, hold=20.0)
    # 08-01〜08-02：包みが浮いて、光る出口（上）へ。まるロボも一緒に運ばれる
    t_f0 = s("08-01") + 0.2; t_f1 = s("08-02") + 0.4; t_ex = e("08-02") + 0.4
    EXIT = (0.0, 9.0, 14.0)
    def pth(t):
        if t <= t_f0: return (0.0, 0.0, 0.0)
        if t <= t_f1:
            u = (t - t_f0) / (t_f1 - t_f0); u = u * u * (3 - 2 * u); return (0.0, 0.0, 0.9 * u)
        u = min(1.0, (t - t_f1) / (t_ex - t_f1)); u = u * u
        return (EXIT[0] * u, (EXIT[1] - PK[1]) * u, 0.9 + (EXIT[2] - 0.9) * u)
    n_ = int((t_ex + 1.0 - t_f0) * FPS)
    for k in range(n_ + 1):
        tt = t_f0 + k / FPS; o = pth(tt)
        key(pk, "location", tt, (PK[0] + o[0], PK[1] + o[1], PK[2] + o[2]), "LINEAR")
    M.carry(t_f0, t_ex + 1.0, pth)
    ev(t_f0, "float", 0.35, "packet")
    ex_ = cyl(glow_mat("exit", "#EAFBFF", 30.0), EXIT, 2.2, 0.05, verts=48); track("exit", ex_, 0.0)
    ev(t_f1, "zoom", 0.35, "packet")
    return M


# ======================================================================== C：町の上の空（08-02 の後半〜08-10）
ANT = (150.0, 60.0, 0.0)        # アンテナの立つビル（屋上の高さ ANT_H）
ANT_H = 30.0
HOME_W = (0.0, -1.2, 5.0)        # まるロボの家の窓の前（包みが出てくる所）。試しの絵：y 0 では家のかべに半分めりこんだ
PAD = (ANT[0] - 3.0, ANT[1], ANT_H + 0.35)    # アンテナの台（包みが着く所）


def b_sky(cl):
    sky_day()
    BLD, half, cols, rnd = town_grid(7, 60.0, seed=19)
    for (p, bw, bd, bh) in BLD:
        if math.hypot(p[0] - ANT[0], p[1] - ANT[1]) < 25 or math.hypot(p[0], p[1]) < 20: continue
        if abs(p[1] * ANT[0] - p[0] * ANT[1]) / math.hypot(*ANT[:2]) < 14 and 0 < p[0] < ANT[0]: bh = min(bh, 14.0)   # 飛ぶ道の下の建物は低く（通りぬけない）
        cube(_m("tb%d" % rnd.randint(0, 5), rnd.choice(cols), rough=0.85), (p[0], p[1], bh / 2), (bw, bd, bh))
    # まるロボの家（窓のある小さな家）
    cube(_m("home", "#F2D9B5", rough=0.8), (0, 3.0, 3.5), (8, 6, 7))
    cube(_m("home_roof", "#B8574A", rough=0.7), (0, 3.0, 7.4), (8.6, 6.6, 0.8))
    cube(glow_mat("home_win", "#FFF2D0", 1.5), (0, -0.02, 4.8), (1.6, 0.05, 1.3))
    # アンテナのビルと、屋上のアンテナ（柱・3 枚の板・台）
    cube(_m("ant_bld", "#B8C4CF", rough=0.8), (ANT[0], ANT[1], ANT_H / 2), (16, 16, ANT_H))
    pm = mat("ant_pole", "#D5D9DE", rough=0.4, metal=0.6)
    cyl(pm, (ANT[0], ANT[1], ANT_H + 6.0), 0.35, 12.0, verts=16)
    for k in range(3):
        a = R(120 * k + 30)
        pn = cube(mat("ant_panel", "#EEF1F4", rough=0.5), (ANT[0] + 0.9 * math.cos(a), ANT[1] + 0.9 * math.sin(a), ANT_H + 10.0), (0.35, 1.0, 3.0))
        pn.rotation_euler = (0, 0, a)
    cube(mat("ant_pad", "#8C939C", rough=0.6, metal=0.5), (PAD[0], PAD[1], ANT_H + 0.15), (6.0, 6.0, 0.3))   # v2：ひっくり返って寝ころぶ長さ（約 2 m）が、包みの横の 4 m の台に収まらなかった → 6 m
    track("antenna", empty((ANT[0], ANT[1], ANT_H + 8.0)), 0.0); track("pad", empty(PAD), 0.0)
    # 包み（まるロボが乗っている）と電波の輪
    pk, lid, tags = packet(HOME_W); PKO.append(pk)
    track("packet", pk, PK_S * 0.5)
    t0 = s("08-02") + 0.3; t1 = wp("08-06", "着いて") - 0.1
    P0 = Vector(HOME_W); P1 = Vector(PAD)
    def pos(t):
        u = max(0.0, min(1.0, (t - t0) / (t1 - t0))); us = u * u * (3 - 2 * u)
        # 通しの点検（v1b）：出てすぐ家の方（+y）へ進みながら上がり、家のかべを突き抜けた → 先に屋根より上へ上がってから進む
        sm = lambda x: (lambda c: c * c * (3 - 2 * c))(max(0.0, min(1.0, x)))
        uy = sm((u - 0.04) / 0.96)
        p = P0.lerp(P1, uy); p.z = P0.z + (P1.z - P0.z) * uy + 22.0 * math.sin(math.pi * us)
        p.z += 4.0 * sm(u / 0.06) * (1.0 - sm((u - 0.85) / 0.15))
        return p
    n_ = int((t1 + 0.5 - (t0 - 1.0)) * FPS)
    for k in range(n_ + 1):
        tt = t0 - 1.0 + k / FPS; p = pos(tt)
        key(pk, "location", tt, tuple(p), "LINEAR")
    ev(t1, "thud", 0.4, "packet")
    # 輪（電波）：包みのまわりに、うすい水色の輪が次々に広がって消える
    rm = glow_mat("wave", "#9FE6FF", 2.0)
    try:
        rm.blend_method = "BLEND"
    except Exception:
        pass
    for k in range(int((t1 - t0) / 0.45)):
        tk = t0 + k * 0.45
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.04, location=tuple(pos(tk)))
        rg = bpy.context.object; rg.data.materials.append(rm); rg.rotation_euler = (R(90), 0, math.atan2(P1.y - P0.y, P1.x - P0.x) + R(90))
        hide_key(rg, -100.0, True); hide_key(rg, tk, False);   # v2 の点検：tk−0.01 の「かくす」は tk と同じコマに重なって消え、輪が場面のはじめから道すじに並んで見えていた
        key(rg, "scale", tk, (0.6, 0.6, 0.6)); key(rg, "scale", tk + 0.9, (2.0, 2.0, 2.0)); hide_key(rg, tk + 0.9, True)   # 通しの点検：3 倍ではカメラの前を大きな白い弧が横切った → 2 倍
    ev(t0, "float", 0.4, "packet")
    # まるロボ：包みの上に乗ったまま運ばれる → 着いたら、ころんと転がって台に落ちる → 起きて、柱の下を見る
    M = MaruR((HOME_W[0], HOME_W[1], HOME_W[2] + TOPZ + 0.025),          # 点検（hitcheck）：08-05 の驚くしゃがみで体の下がふたに 2 cm 入った → 2.5 cm 上げる（遠くからの絵なので浮きは見えない）
              face=-90.0 + math.degrees(math.atan2(P1.y - P0.y, P1.x - P0.x)) + 90.0, s=BS)
    track("maru", M.body, 0.5); track("maru_top", M.body, 0.75)
    M.lean(t0 - 0.5, t0 - 0.2, 8.0, hold=3.0)                            # 点検（hitcheck）：14° では、飛んでいる途中に足先がふたに入った
    def off(t): p = pos(t); return (p.x - HOME_W[0], p.y - HOME_W[1], p.z - HOME_W[2])
    M.carry(t0, t1 + 0.05, off)
    M.at(s("08-03") + 0.2, look=6); M.at(s("08-04"), look=0)
    M.surprise(wp("08-05", "あれ") + 0.1)
    t_k = wp("08-09", "ころん") - 0.35
    M.jump(s("08-09") + 0.7, (PAD[0] - 1.9, PAD[1] - 0.45, ANT_H + 0.3))   # v2：ひっくり返ると体が包みに入った（hitcheck maru packet 23 コマ）。倒れる向きは +y → 包みの x の横へ降りて、倒れる先に物がないように      # 包みから跳び降りて、少し立ちつくす（拍子ぬけ）
    # 「ころん」：横へ転がって寝ころぶ（部品一覧の roll_over。約 1.3 秒）→ 起き上がる（約 1.4 秒）。
    #   ひっくり返る（flip）は、床の高さを 0 として作られていて、屋上（30 m）では体が画面の外へ出た（試しの絵で見つけた）
    # 通しの点検（v1b・高さを測る道具）：roll_over は 0.35 秒で 80° 倒れて 16° 行き過ぎるので、アンテナの先が 0.2 秒、台に 30 cm 入った
    #   → ここは「傾く」（tilt）で 0.45 秒かけて 72° まで倒す（行き過ぎない）。音は前と同じ
    # v1 のコメント（08-09）「ころんはひっくりかえるうごきにして」：後ろへひっくり返り（足が斜め上）、起き上がる。
    #   flip は床の高さを 0 としていた → maru17 に floor を足して、台の上の面（ANT_H＋0.3）で使う。めりこみは flip の中で 1 コマずつ測って持ち上げる
    M.flip(t_k + 0.05, 0.75, floor=ANT_H + 0.3); ev(t_k + 0.5, "boing", 0.35, "maru_c"); ev(t_k + 0.8, "land", 0.3, "maru_c")
    M.flip_back(t_k + 1.35, 0.6); ev(t_k + 1.95, "land", 0.25, "maru_c")   # v2 の点検：t_k＋1.9 では起き上がるのが次のカットへの替わり目で見えなかった → 倒れ終わり（t_k＋1.33）のすぐあと
    M.at(t_k + 2.2, look=-20)                                             # 向き直らずに、下（柱の根元）を見る（90 度向き直ると 2.4 秒おくれた）
    # 2章へ：包みの上へ跳び乗る（D は乗った形で始まる）。jump は向き直りで 5 秒・hopto も 2〜3 秒おくれた → 置き場所の親を 1 秒の弧で運ぶ（carry）
    J0, J1 = e("08-10") - 1.2, e("08-10") - 0.2
    JD = Vector((PAD[0], PAD[1], PAD[2] + TOPZ)) - Vector((PAD[0] - 1.9, PAD[1] - 0.45, ANT_H + 0.3))
    def hop_(t):
        u = max(0.0, min(1.0, (t - J0) / (J1 - J0))); us = u * u * (3 - 2 * u)
        return (JD.x * us, JD.y * us, JD.z * us + 1.0 * math.sin(math.pi * u))
    M.carry(J0, J1, hop_); ev(J0, "jump", 0.25, "maru_c"); ev(J1, "land", 0.2, "maru_c")   # 2章へ：包みの上へ跳び乗る（D は乗った形で始まる。jump は向き直りで 5 秒おくれた → 向きを変えない hopto）
    M.confused(e("08-10") - 1.0)
    return M


# ======================================================================== クリップ（カメラ）

# ======================================================================== D：アンテナの柱の中 → 地面の下 → ガラスの線の寄り（2章 S09・10-01）
SH_R = 3.4                       # 柱の中の丸いかべの半径（試しの絵：2.2 ではカメラが包みに近すぎ、まるロボが写らなかった）
D_FLOOR = -15.0                  # 地面の下の部屋の床
CLOSE = (200.0, 0.0, 0.0)        # ガラスの線の寄り（別の所に作る。09-05 で切り替える）
PIPE_C = (3.5, -13.0)            # 管の束のまん中（x, z）。管は y 方向に走り、切り口は y=-1


def _hollow(m, loc, r, depth, rot=(0, 0, 0), verts=48):
    """ふたのない筒。面の向きを内側へ（中のカメラを camcheck が「物の中」と数えないように）"""
    o = add(bpy.ops.mesh.primitive_cylinder_add, m, loc, rot, (1, 1, 1), radius=r, depth=depth, vertices=verts, end_fill_type='NOTHING')
    bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode='OBJECT')
    return o


def b_down(cl):
    """09-01〜10-01：柱の中を下りる → 根元から土の中へ → 管の束 → 1 本へ寄る → ガラスの線の寄り（髪の毛と並べる）→ 光になって線の中へ"""
    world("#0B1622", 1.0)
    # 柱の中：丸いかべ・はしご・線の束・明かり
    _hollow(mat("shaft", "#8A939D", rough=0.6, metal=0.3), (0, 0, 16.0), SH_R, 32.0)
    rm_ = mat("ladder", "#B8BEC6", rough=0.4, metal=0.7)
    for yy in (-0.32, 0.32): cyl(rm_, (-SH_R + 0.15, yy, 16.0), 0.04, 32.0, verts=10)
    for k in range(64): cyl(rm_, (-SH_R + 0.15, 0, 0.25 + k * 0.5), 0.03, 0.64, rot=(R(90), 0, 0), verts=8)
    for k, yy in enumerate((-0.5, -0.2, 0.15)): cyl(mat("cable%d" % k, ("#202328", "#2A3A4A", "#3A2A2A")[k], rough=0.6), (SH_R - 0.2, yy, 16.0), 0.1, 32.0, verts=12)
    lamp = glow_mat("shaft_lamp", "#FFE7B0", 8.0)
    for k in range(7):
        cube(lamp, (0.0, -SH_R + 0.06, 2.0 + k * 4.5), (0.6, 0.06, 0.2)); cube(lamp, (0.0, SH_R - 0.06, 4.2 + k * 4.5), (0.6, 0.06, 0.2))
    _hollow(mat("shaft_ring", "#C9CED6", rough=0.3, metal=0.8), (0, 0, 0.0), SH_R - 0.03, 0.3)     # 柱の根元の印（09-02 で通る）。かべにそった帯（はじめは中までつまった円板で、包みが通りぬけた。hitcheck で見つけた）
    _hollow(mat("soil_shaft", "#7A5838", rough=0.95), (0, 0, -4.0), SH_R, 8.0)
    # 地面の下の部屋：土のかべ・管の束（7 本。切り口が手前）
    soil = mat("soil", "#8A6440", rough=0.95)
    cube(soil, (0, 0, D_FLOOR - 0.25), (28, 20, 0.5)); cube(soil, (0, 8.25, D_FLOOR + 3.5), (28, 0.5, 7.5))
    cube(soil, (-12.25, 0, D_FLOOR + 3.5), (0.5, 20, 7.5)); cube(soil, (12.25, 0, D_FLOOR + 3.5), (0.5, 20, 7.5))
    bpy.ops.object.light_add(type='AREA', location=(0, -4, D_FLOOR + 8)); al_ = bpy.context.object; al_.data.energy = 1800; al_.data.size = 10; al_.data.color = (1.0, 0.92, 0.8)
    bpy.ops.object.light_add(type='POINT', location=(0, 0, 12)); pl_ = bpy.context.object; pl_.data.energy = 900; pl_.data.shadow_soft_size = 1.0
    pipe = mat("pipe", "#1C1F24", rough=0.5); cap_m = mat("pipe_cap", "#3A3F47", rough=0.7); fib = glow_mat("fiber_end", "#9FF2FF", 4.0)
    cs = [(0, 0)] + [(1.15 * math.cos(R(60 * k)), 1.15 * math.sin(R(60 * k))) for k in range(6)]
    for (dx, dz) in cs:
        px, pz = PIPE_C[0] + dx, PIPE_C[1] + dz
        cyl(pipe, (px, 3.5, pz), 0.55, 9.0, rot=(R(90), 0, 0), verts=32)
        cyl(cap_m, (px, -1.0, pz), 0.5, 0.02, rot=(R(90), 0, 0), verts=32)
        for (fx, fz) in [(0, 0)] + [(0.22 * math.cos(R(60 * j + 30)), 0.22 * math.sin(R(60 * j + 30))) for j in range(6)]:
            cyl(fib, (px + fx, -1.03, pz + fz), 0.055, 0.04, rot=(R(90), 0, 0), verts=12)
    track("pipes", empty((PIPE_C[0], -1.0, PIPE_C[1])), 0.0)
    # ガラスの線の寄り（CLOSE）：暗い床・ガラスの線（まん中が光る）・髪の毛 1 本
    X0, Y0 = CLOSE[0], CLOSE[1]
    cube(mat("close_floor", "#1C2E44", rough=0.8), (X0 + 10, 0, -0.1), (60, 30, 0.2))
    gl = cyl(mat("glass_fiber", "#9FE6F0", rough=0.08, emit=0.25, alpha=0.45), (X0 + 15, Y0, 1.0), 0.75, 50.0, rot=(0, R(90), 0), verts=48)
    gl.active_material.blend_method = "BLEND" if hasattr(gl.active_material, "blend_method") else None
    core_m = glow_mat("fiber_core", "#CFFBFF", 0.8)
    cyl(core_m, (X0 + 15, Y0, 1.0), 0.26, 50.02, rot=(0, R(90), 0), verts=24)
    track("fiber", empty((X0 + 2.0, Y0, 1.0)), 0.0)
    emit_key(core_m, s("09-05"), 0.8); emit_key(core_m, wp("09-08", "光の線") - 0.1, 0.8); emit_key(core_m, wp("09-08", "光の線") + 0.4, 3.0)
    emit_key(core_m, s("09-13") - 0.1, 3.0); emit_key(core_m, s("09-13") + 0.5, 6.0)
    hair = cyl(mat("hair", "#6B4A30", rough=0.35, coat=0.4), (X0 + 55, Y0 + 1.85, 1.0), 0.62, 50.0, rot=(0, R(90), 0), verts=32)
    th = wp("09-06", "髪の毛") - 0.1
    key(hair, "location", -100.0, (X0 + 55, Y0 + 1.85, 1.0), "CONSTANT"); key(hair, "location", th, (X0 + 55, Y0 + 1.85, 1.0)); key(hair, "location", th + 1.3, (X0 + 15, Y0 + 1.85, 1.0))
    ev(th, "swish", 0.25, "fiber"); track("hair", empty((X0 + 2.0, Y0 + 1.85, 1.0)), 0.0)
    bpy.ops.object.light_add(type='AREA', location=(X0 + 2, -5, 6)); a2_ = bpy.context.object; a2_.data.energy = 1500; a2_.data.size = 8
    # 包み（まるロボが乗る）の道すじ
    pk, lid, tags = packet((0, 0, 30.0)); PKO.append(pk); track("packet", pk, PK_S * 0.5)
    PC = (X0, Y0 - 2.3, 0.0); END_ = (X0 - 11.5, Y0, 0.5)
    a1 = wp("09-01", "すとん") - 0.15; b1 = e("09-01") + 0.1; c1 = e("09-02") + 0.4; tp = s("09-05") - 0.05
    f0 = s("10-01") + 0.3; f1 = s("10-01") + 1.7
    def pos(t):
        if t <= a1: return Vector((0, 0, 30.0))
        if t <= b1: u = (t - a1) / (b1 - a1); return Vector((0, 0, 30.0 - 28.0 * u * u))
        if t <= c1: u = (t - b1) / (c1 - b1); u = u * (2 - u); return Vector((0, 0, 2.0 + (D_FLOOR - 2.0) * u))
        if t < tp: return Vector((0, 0, D_FLOOR))
        if t <= f0: return Vector(PC)
        u = min(1.0, (t - f0) / (f1 - f0)); us = u * u * (3 - 2 * u)
        p = Vector(PC).lerp(Vector(END_), us); p.z += 2.0 * math.sin(math.pi * us); return p
    n_ = int((f1 + 0.5 - (s("09-01") - 1.0)) * FPS)
    for k in range(n_ + 1):
        tt = s("09-01") - 1.0 + k / FPS; key(pk, "location", tt, tuple(pos(tt)), "LINEAR")
    ev(a1 + 0.1, "zoom", 0.3, "packet"); ev(c1 - 0.2, "land", 0.25, "packet")
    pm_ = bpy.data.materials.get("pk_body")
    if pm_: emit_key(pm_, f0 - 0.1, 0.0); emit_key(pm_, f0 + 0.5, 3.0)                # 10-01：包みが光になる
    ev(f0 + 0.2, "swish", 0.3, "packet")
    # まるロボ（包みの上に乗ったまま）
    M = MaruR((0, 0, 30.0 + TOPZ + 0.025), face=-60.0, s=BS)
    lt_ = bpy.data.lights.new("pk_light", "POINT"); lt_.energy = 350; lt_.shadow_soft_size = 0.6; lo_ = bpy.data.objects.new("pk_light", lt_); bpy.context.scene.collection.objects.link(lo_)
    lo_.parent = pk; lo_.location = (1.2, -1.6, 2.6)                     # 試しの絵：柱の中で、まるロボが暗くて見えなかった → 包みと一緒に動く明かり
    track("maru", M.body, 0.5); track("maru_top", M.body, 0.75)   # v3 の点検：明かりを足したとき、この行が覚え書きの後ろに入って動かず、吹き出しが出なかった
    M.lean(s("09-01") - 0.5, s("09-01") - 0.2, 8.0, hold=1.0)
    def off(t): q = pos(t); return (q.x, q.y, q.z - 30.0)
    M.carry(s("09-01") - 0.9, f1 + 0.4, off)
    M.blink(a1)
    M.look_around(s("09-03") + 0.6)
    M.at(s("09-07") + 0.3, look=-8); M.at(s("09-07") + 1.3, look=6); M.at(e("09-07"), look=0)
    M.confused(s("09-09") + 0.4)
    M.nod(s("09-14") + 1.2)
    return M


# ======================================================================== E：ガラスの線の中（10-01〜10-11）→ F：携帯の会社の建物（11-01〜11-07）
TB_R = 2.6                       # 管（ガラスの線の中）の半径
E_T0 = None                      # 下で決める（声の時刻から）
BX0, BX1 = 150.0, 212.0          # 建物の x の範囲


def b_glass(cl):
    ZE = -1.0                        # 包みの下の面の高さ（管のじくは 0。まるロボのアンテナの先まで管の中に入る高さ）
    world("#06121E", 1.0)
    _hollow(mat("tube_glass", "#7FD9E8", rough=0.1, emit=0.25, alpha=0.3), (BX0 / 2, 0, 0), TB_R, BX0, rot=(0, R(90), 0), verts=64)   # 建物の前のかべまで（v3 の点検：建物の中までのびて、中の絵が青くかすんだ）
    for m_ in bpy.data.materials:
        if m_.name.startswith("tube_glass"):
            try: m_.blend_method = "BLEND"
            except Exception: pass
    ringm = glow_mat("tube_ring", "#9FE6FF", 1.2)
    for k in range(int(BX0 / 3.0)):
        bpy.ops.mesh.primitive_torus_add(major_radius=TB_R - 0.03, minor_radius=0.025, location=(k * 3.0, 0, 0), rotation=(0, R(90), 0)); bpy.context.object.data.materials.append(ringm)
    # 建物（窓のない灰色の箱。管が前のかべを通る）・中の機械の棚
    gm = mat("bldg_wall", "#9AA3AD", rough=0.8)
    H0, H1 = -7.0, 12.0; hole = 2.9
    cube(gm, (BX0, -(14 + hole) / 2, (H0 + H1) / 2), (0.6, 14 - hole, H1 - H0)); cube(gm, (BX0, (14 + hole) / 2, (H0 + H1) / 2), (0.6, 14 - hole, H1 - H0))
    cube(gm, (BX0, 0, (hole + H1) / 2), (0.6, 2 * hole, H1 - hole)); cube(gm, (BX0, 0, (H0 - hole) / 2), (0.6, 2 * hole, -hole - H0))
    cube(gm, ((BX0 + BX1) / 2, -14, (H0 + H1) / 2), (BX1 - BX0, 0.6, H1 - H0)); cube(gm, ((BX0 + BX1) / 2, 14, (H0 + H1) / 2), (BX1 - BX0, 0.6, H1 - H0))
    cube(gm, ((BX0 + BX1) / 2, 0, H1), (BX1 - BX0, 28.6, 0.6)); cube(mat("bldg_floor", "#5C636C", rough=0.7), ((BX0 + BX1) / 2, 0, H0), (BX1 - BX0, 28.6, 0.4))
    cube(gm, (BX1, 0, (H0 + H1) / 2), (0.6, 28.6, H1 - H0))
    rk = mat("rack", "#262B32", rough=0.6, metal=0.3); leds = [glow_mat("led%d" % k, c, 4.0) for k, c in enumerate(("#4CFF9A", "#5AB8FF", "#FFD24A"))]
    rnd = random.Random(19)
    for sd in (-1, 1):
        for k in range(14):
            x = BX0 + 3.0 + k * 4.2
            cube(rk, (x, sd * 4.8, (H0 + 4.0) / 2), (3.8, 1.2, 4.0 - H0))
            for j in range(4):
                cube(rnd.choice(leds), (x - 1.4 + rnd.random() * 2.8, sd * 4.18, H0 + 1.5 + rnd.random() * 8.5), (0.16, 0.04, 0.1))
    for k in range(4):
        bpy.ops.object.light_add(type='AREA', location=(BX0 + 8 + k * 14, 0, H1 - 1.0)); l_ = bpy.context.object; l_.data.energy = 2500; l_.data.size = 6; l_.data.color = (0.85, 0.95, 1.0)
    bpy.ops.object.light_add(type='SUN', rotation=(R(50), 0, R(-30))); sn = bpy.context.object; sn.data.energy = 3.5
    cube(mat("e_ground", "#4A5560", rough=0.9), (BX0 - 20, 0, -7.2), (140, 120, 0.4))              # 試しの絵：建物の外が真っ黒だった → 地面と日の光
    # 包み（光になっている）の道すじ：ジグザグ（右・左のかべではね返る）→ 止まる → 建物へ → 棚の間を通りぬける
    pk, lid, tags = packet((0, 0, ZE)); PKO.append(pk); track("packet", pk, PK_S * 0.5)
    pm_ = bpy.data.materials.get("pk_body"); emit_key(pm_, -100.0, 3.0) if pm_ else None
    t0 = s("10-01") + 1.6; ts = s("10-04") + 0.05; V = 6.0; A = 1.15; PER = 1.8   # v3 の点検：アンテナの先が管のかべから 0.25 m 出た → 道を管のまん中へ下げ（ZE）、ジグザグの幅を 1.15 m に
    xs = 2.0 + V * (ts - 0.3 - t0)
    t3 = s("11-01") + 0.2; t4 = s("11-02") - 0.3; t5 = s("11-03") - 0.1; t6 = e("11-03"); XB = BX0 + 2.0; XE = BX1 - 8.0
    tri = lambda u: 4 * abs(u - math.floor(u + 0.5)) - 1.0           # −1〜1 の三角波
    def pos(t):
        if t <= t0: return Vector((2.0, 0, ZE))
        if t <= ts - 0.3: return Vector((2.0 + V * (t - t0), -A * tri((t - t0) / PER + 0.25), ZE))
        if t <= ts + 0.3:
            u = (t - ts + 0.3) / 0.6; y0 = -A * tri((ts - 0.3 - t0) / PER + 0.25)
            return Vector((xs + V * 0.3 * u * (2 - u), y0 * (1 - u * u * (3 - 2 * u)), ZE))
        xs2 = xs + V * 0.3
        if t <= t3: return Vector((xs2, 0, ZE))
        if t <= t4: u = (t - t3) / (t4 - t3); u = u * u * (3 - 2 * u); return Vector((xs2 + (XB - xs2) * u, 0.6 * math.sin((t - t3) * 2 * math.pi / 1.2), ZE))
        if t <= t5: u = (t - t4) / (t5 - t4); return Vector((XB + 8.0 * u, 0, ZE))
        if t <= t6: u = (t - t5) / (t6 - t5); u = u * (2 - u); return Vector((XB + 8.0 + (XE - XB - 8.0) * u, 0, ZE))
        return Vector((XE, 0, ZE))
    n_ = int((e("11-07") + 2.0 - (t0 - 0.5)) * FPS)
    for k in range(n_ + 1):
        tt = t0 - 0.5 + k / FPS; key(pk, "location", tt, tuple(pos(tt)), "LINEAR")
    # はね返りの点（右・左のかべ）・通った光の筋・かべの光
    trm = glow_mat("trail", "#FFF3C0", 5.0); flm = glow_mat("flash", "#FFFFFF", 8.0)
    tb = []; k = 0
    while True:
        tk = t0 + PER * (0.25 + 0.5 * k)
        if tk > ts - 0.35: break
        tb.append(tk); k += 1
    pts = [(t0, pos(t0))] + [(tk, pos(tk)) for tk in tb]
    for (ta, pa), (tb_, pb) in zip(pts, pts[1:]):
        c_ = (pa + pb) / 2 + Vector((0, 0, 0.5)); dv = pb - pa
        sg = cyl(trm, tuple(c_), 0.05, dv.length, verts=8); sg.rotation_euler = Vector((0, 0, 1)).rotation_difference(dv.normalized()).to_euler()
        hide_key(sg, -100.0, True); hide_key(sg, tb_, False)
    for j, tk in enumerate(tb):
        p_ = pos(tk); sd = 1 if p_.y > 0 else -1
        fl = sphere(flm, (p_.x, sd * (TB_R - 0.05), 0.0), 0.3, seg=16)
        hide_key(fl, -100.0, True); hide_key(fl, tk - 0.02, False); hide_key(fl, tk + 0.25, True)
        if tk < e("10-02"): ev(tk, "pi", 0.12, "packet")
    ev(t3, "zoom", 0.3, "packet"); ev(t5, "swish", 0.3, "packet")
    track("bldg", empty((BX0, 0, 4.0)), 0.0)
    # まるロボ（+x を向いて乗る）
    M = MaruR((2.0, 0, ZE + TOPZ + 0.025), face=0.0, s=BS)
    lt_ = bpy.data.lights.new("pk_light2", "POINT"); lt_.energy = 400; lt_.shadow_soft_size = 0.6; lo_ = bpy.data.objects.new("pk_light2", lt_); bpy.context.scene.collection.objects.link(lo_)
    lo_.parent = pk; lo_.location = (1.6, -1.0, 2.2)                     # 試しの絵：管の中で、まるロボが暗い灰色だった
    track("maru", M.body, 0.5); track("maru_top", M.body, 0.75)   # v3 の点検：明かりを足したとき、この行が覚え書きの後ろに入って動かず、吹き出しが出なかった
    def off(t): q = pos(t); return (q.x - 2.0, q.y, q.z - ZE)
    M.carry(t0 - 0.5, e("11-07") + 2.0, off)
    M.lean(t0 + 0.2, t0 + 0.6, 10.0, hold=2.5)
    M.wobble(s("10-03") + 0.1, e("10-03") + 0.2, deg=14, period=PER)
    M.confused(s("10-04") + 0.3)
    M.at(s("10-07") + 0.3, look=10); M.at(e("10-08"), look=0)
    M.surprise(s("10-11") + 0.3)
    M.surprise(s("11-03") + 0.6)
    M.at(s("11-04") + 0.3, look=-6); M.at(e("11-06"), look=0)
    return M


# ======================================================================== F：光の線の分かれ道（4章 S12〜S14）
RX = [12.0, 40.0, 64.0, 88.0, 108.0, 130.0]      # 機械の x（道の右 −y に置く）。12-01 の分かれ道・13 の 3 台・13-09 で通る 1 台・14 の行列の 1 台
RY = -2.7                                          # 機械の y（包みの −y の面＝札の側）
QN = 6                                             # 行列の白い包みの数


def b_route(cl):
    """12-01〜14-16：分かれ道の機械（ルーター）。札だけを読む → 光った道へ → となりしか知らない地図 → 行列"""
    world("#0E1A2B", 1.0)
    cube(mat("net_floor", "#1A2A40", rough=0.85), (70, 0, -0.1), (260, 120, 0.2))
    bpy.ops.object.light_add(type='SUN', rotation=(R(50), 0, R(-25))); sn = bpy.context.object; sn.data.energy = 2.2
    for k in range(8):
        bpy.ops.object.light_add(type='AREA', location=(k * 20.0, -3, 9)); l_ = bpy.context.object; l_.data.energy = 1400; l_.data.size = 8
    road = glow_mat("road", "#3FD9C8", 1.6); road_hi = glow_mat("road_hi", "#7FFFF0", 1.6)
    def seg(m, a, b, r=0.16):
        a = Vector(a); b = Vector(b); dv = b - a
        o = cyl(m, tuple((a + b) / 2), r, dv.length, verts=12); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(dv.normalized()).to_euler(); return o
    seg(road, (-60, 0, 0.16), (RX[0], 0, 0.16))
    seg(road_hi, (RX[0], 0, 0.16), (200, 0, 0.16))                    # まっすぐ（光る道）
    seg(road, (RX[0], 0, 0.16), (RX[0] + 30, 22, 0.16))               # 左へななめ（v4 のコメント「キラキラの線とそこに行きたい件、丸々カット」→ ほかと同じ道）
    seg(road, (RX[0], 0, 0.16), (RX[0] + 30, -26, 0.16))              # 右へななめ
    for x_ in RX[1:]:                                                   # ほかの分かれ道（短い枝）
        seg(road, (x_, 0, 0.16), (x_ + 14, 12, 0.16)); seg(road, (x_, 0, 0.16), (x_ + 12, -14, 0.16))
    tm_ = s("12-06"); emit_key(road_hi, -100.0, 1.6); emit_key(road_hi, tm_ - 0.05, 1.6); emit_key(road_hi, tm_ + 0.35, 5.0); emit_key(road_hi, s("13-01") - 1.0, 5.0); emit_key(road_hi, s("13-01"), 2.4)
    # 機械（灰色の箱・前のランプ・上の地図）
    lamps = []
    for k, x_ in enumerate(RX):
        cube(mat("router", "#7D8691", rough=0.5, metal=0.3), (x_, RY, 0.7), (2.4, 2.0, 1.4), bevel=0.06)
        lm = glow_mat("rlamp%d" % k, "#7CFFB0", 1.0); lamps.append(lm)
        sphere(lm, (x_ - 0.6, RY + 1.0, 1.05), 0.11, seg=12)
        tp, tb = tex_plane("rmap%d" % k, os.path.join(TEX19, "router_map%d.png" % (k % 3)), (x_, RY, 1.405), 1.8, rot=(0, 0, 0))
        track("router%d" % k, empty((x_, RY, 1.4)), 0.0)
    # 包み（まるロボが乗る）の道すじ
    Z0 = 0.3
    pk, lid, tags = packet((-6.0, 0, Z0)); PKO.append(pk); track("packet", pk, PK_S * 0.5)
    for k_, (tg, tmm) in enumerate(tags): track("tag%d" % k_, tg, 0.0)
    STOP = [RX[0] - 3.0, RX[1] - 1.5, RX[2] - 1.5, RX[3] - 1.5]          # v4 の点検：2〜4 台目は 3 m 手前では遠く、上の地図をのぞいて見えなかった → 1.5 m 手前
    QX0 = RX[5] - 1.6 - 1.6 * QN                                       # 行列のいちばんうしろ（まるロボの包みが止まる所）
    STEP = 1.6; TQ = [s("14-03") + 0.3 + 2.4 * k for k in range(QN)]  # 先頭を送り出す時刻
    K = [(s("12-01") - 1.0, -6.0), (s("12-03"), STOP[0]), (e("12-06") - 0.3, STOP[0]), (s("13-01") - 0.4, STOP[1]),
         (s("13-04") + 0.2, STOP[1]), (wp("13-04", "もう一度") - 0.4, STOP[2]), (s("13-05") - 0.1, STOP[2]), (s("13-05") + 1.0, STOP[3]),
         (s("13-09") + 0.3, STOP[3]), (e("13-09") + 0.4, QX0 - 6.0), (s("14-01") + 1.6, QX0)]
    for k in range(QN): K += [(TQ[k], QX0 + STEP * k), (TQ[k] + 0.6, QX0 + STEP * (k + 1))]
    def px(t):
        if t <= K[0][0]: return K[0][1]
        for (ta, xa), (tb, xb) in zip(K, K[1:]):
            if t <= tb: u = (t - ta) / max(1e-6, tb - ta); u = u * u * (3 - 2 * u); return xa + (xb - xa) * u
        return K[-1][1]
    n_ = int((e("14-16") + 2.0 - (s("12-01") - 1.5)) * FPS)
    for k in range(n_ + 1):
        tt = s("12-01") - 1.5 + k / FPS; key(pk, "location", tt, (px(tt), 0, Z0), "LINEAR")
    # 行列の白い包み（先頭から 1 つずつ送り出す）
    wm = mat("pk_white", "#F4F6F8", rough=0.4)
    for k in range(QN):
        q = cube(wm, (0, 0, 0), (PK_S, PK_S, PK_S * 0.92), bevel=0.03); x0_ = RX[5] - 1.6 - STEP * k
        j = QN - 1 - k                                                   # 先頭（いちばん前）が j=0
        key(q, "location", -100.0, (x0_, 0, Z0 + PK_S * 0.46), "CONSTANT")
        xs_ = x0_
        for m_ in range(QN):
            if m_ < j: key(q, "location", TQ[m_], (xs_, 0, Z0 + PK_S * 0.46)); xs_ += STEP; key(q, "location", TQ[m_] + 0.6, (xs_, 0, Z0 + PK_S * 0.46))
            elif m_ == j:
                key(q, "location", TQ[m_], (xs_, 0, Z0 + PK_S * 0.46)); key(q, "location", TQ[m_] + 1.4, (xs_ + 22.0, 0, Z0 + PK_S * 0.46))
                hide_key(q, -100.0, False); hide_key(q, TQ[m_] + 1.45, True); ev(TQ[m_], "swish", 0.15, "queue"); break
    track("queue", empty((RX[5] - 1.6 - STEP * (QN - 1) / 2, 0, 1.0)), 0.0)
    # 12-04：機械のランプから、1 枚目の札（あて先）へ光の筋。札が光る
    t4 = wp("12-04", "札だけ") - 0.1
    bx = cyl(glow_mat("beam", "#BFFFE0", 4.0), (0, 0, 0), 0.04, 1.0, verts=8)
    a_ = Vector((RX[0] - 0.6, RY + 1.0, 1.05)); b_ = Vector((STOP[0] - 0.3 * PK_S, -PK_S / 2 - 0.02, Z0 + PK_S * 0.5)); dv = b_ - a_
    bx.location = (a_ + b_) / 2; bx.scale = (1, 1, dv.length); bx.rotation_euler = Vector((0, 0, 1)).rotation_difference(dv.normalized()).to_euler()
    hide_key(bx, -100.0, True); hide_key(bx, t4, False); hide_key(bx, e("12-04") + 0.2, True)
    tg0m = tags[0][1]; emit_key(tg0m, -100.0, 0.0); emit_key(tg0m, t4, 0.0); emit_key(tg0m, t4 + 0.25, 4.0); emit_key(tg0m, e("12-04") + 0.2, 4.0); emit_key(tg0m, e("12-04") + 0.7, 0.0)
    ev(t4, "pi", 0.25, "router0"); ev(tm_, "pop", 0.25, "packet")
    for lm in lamps: emit_key(lm, -100.0, 1.0)
    emit_key(lamps[0], t4 - 0.05, 1.0); emit_key(lamps[0], t4 + 0.15, 6.0); emit_key(lamps[0], e("12-04") + 0.3, 1.0)
    # 13-09：通るたびに機械のランプがともる
    for k_ in (3, 4):
        tk = next((tt for tt in [s("13-09") + 0.3 + i * 0.05 for i in range(200)] if px(tt) >= RX[k_] - 0.6), None)
        if tk: emit_key(lamps[k_], tk - 0.05, 1.0); emit_key(lamps[k_], tk + 0.1, 7.0); emit_key(lamps[k_], tk + 0.9, 1.0); ev(tk, "pi", 0.15, "router%d" % k_)
    for tq in TQ: emit_key(lamps[5], tq - 0.05, 1.0); emit_key(lamps[5], tq + 0.1, 6.0); emit_key(lamps[5], tq + 0.6, 1.0)
    # まるロボ（+x を向いて包みの上）
    M = MaruR((-6.0, 0, Z0 + TOPZ + 0.025), face=0.0, s=BS)
    track("maru", M.body, 0.5); track("maru_top", M.body, 0.75)
    lt_ = bpy.data.lights.new("pk_light3", "POINT"); lt_.energy = 300; lt_.shadow_soft_size = 0.6; lo_ = bpy.data.objects.new("pk_light3", lt_); bpy.context.scene.collection.objects.link(lo_)
    lo_.parent = pk; lo_.location = (1.4, -1.4, 2.4)
    M.carry(s("12-01") - 1.4, e("14-16") + 2.0, lambda t: (px(t) + 6.0, 0.0, 0.0))
    M.confused(s("12-03") + 0.2)
    M.at(s("12-04"), look=-12); M.at(e("12-04"), look=0)
    # （v4 のコメントで 12-07・12-08「きらきらの道が気になる → 引きもどされる」を台本ごと外した。face は 0 で −y（カメラの方）、＋で左回り）
    # のぞく：機械の方（前の右。face +29）を向いて前へ乗り出す。13-04〜13-05 は向いたまま進む（向き直りが 0.95 秒おくれたため。計画 MARU_LATE）
    M.at(s("13-01") + 0.1, face=29.0); M.lean(s("13-01") + 0.7, s("13-01") + 1.2, 22.0, hold=e("13-03") - s("13-01") - 1.6)
    # 13-03 の終わりで正面に戻さず、13-05 まで機械の方を向いたまま（戻して向き直すと 0.59 秒おくれたため）
    for (tt, dd) in ((wp("13-04", "もう一度") + 0.1, e("13-04")), (s("13-05") + 1.1, e("13-05") + 0.2)):
        M.lean(tt, tt + 0.5, 22.0, hold=max(0.2, dd - tt - 1.0))
    M.at(e("13-05") + 0.4, face=0.0)
    M.confused(s("13-03") + 0.8); M.confused(wp("13-04", "やっぱり") + 0.2)
    M.surprise(s("13-06") + 0.3)
    M.hops(s("13-09") + 3.8, n=1, height=0.12)
    M.lean(s("14-02") + 0.2, s("14-02") + 0.8, -10.0, hold=2.4)                        # 背のびしてのぞく
    M.hops(s("14-05") + 0.3, n=6, height=0.04, sound=False)
    for k in range(10): ev(s("14-05") + 0.35 + k * 0.42, "step", 0.05, "maru_c")
    M.confused(s("14-06") + 0.3); M.confused(s("14-11") + 0.3); M.surprise(s("14-16") + 1.0)
    return M


# ---------------------------------------------------------------- 5章（S15〜S17）G アプリの会社の建物
AX_IN, AX_OUT = 0.0, 60.0                                    # 建物の入口・出口の x
SH_X = [27.0, 29.0, 31.0, 33.0, 35.0]; SH_FX = 31.0          # 棚（引き出しのかべ）の列の x。友だちあての箱は、下の段の x=31
SH_Y0, SH_Y1 = 1.3, 3.8                                      # 棚は道の横（+y）に、口を道（カメラの側）へ向けて並ぶ（v6 の試しの絵：道をふさぐ向きでは柱が札の前をふさいだ）
SH_CELL = 2.0; SH_H = 4.0                                   # 棚の 1 マス（幅・高さ）。包み（1 m）＋まるロボが入る（点検：2.8・3.2 では、アンテナが上の板に当たった（16-04 で跳ねるとき）。口の上の印の板（高さ 0.8）の下も通れる高さ）
PK_IN = (SH_Y0 + SH_Y1) / 2                                  # 箱の中の包みの y


def app_keys():
    """5章の包みの (時刻, x, y)。scenes と overlays の地図の赤い点で同じ。16-03 は「たとえ」の場面で、箱の中へ置き直す"""
    F_, I_ = SH_FX, PK_IN
    return [(e("14-16") + 0.75, -46.0, 0.0), (e("15-01") - 0.3, AX_IN + 2.0, 0.0), (s("15-02") + 1.2, 10.0, 0.0), (s("15-05") + 0.3, 10.0, 0.0),
            (wp("15-05", "相手あての箱") - 0.3, F_, 0.0), (e("15-05") - 0.2, F_, I_), (s("15-08") + 0.3, F_, I_), (s("15-08") + 1.3, F_, 0.0),
            (s("16-01") + 0.2, AX_OUT + 4.0, 0.0), (s("16-03") - 0.06, AX_OUT + 4.0, 0.0), (s("16-03") - 0.05, F_, I_),
            (s("16-04") + 0.3, F_, I_), (s("16-04") + 1.3, F_, 0.0), (s("16-05") + 0.8, AX_OUT + 2.0, 0.0), (e("17-07") + 3.0, AX_OUT + 36.0, 0.0)]


def app_pos(t):
    K = app_keys()
    if t <= K[0][0]: return K[0][1], K[0][2]
    for (ta, xa, ya), (tb, xb, yb) in zip(K, K[1:]):
        if t <= tb:
            u = (t - ta) / max(1e-6, tb - ta); u = u * u * (3 - 2 * u); return xa + (xb - xa) * u, ya + (yb - ya) * u
    return K[-1][1], K[-1][2]


def b_app(cl):
    """15-01〜17-07：光の線を乗りついで、窓のない大きな建物（アプリの会社）へ。棚の友だちあての箱に入る → 札を付けかえる → 送り出す。
    16 は「つながらないとき」のたとえ（箱の中で待つ）。17 は出口の光の線で、包みの中をのぞく → くもって見えない"""
    world("#0E1A2B", 1.0)
    cube(mat("app_ground", "#1A2A40", rough=0.85), (40, 0, -0.1), (300, 160, 0.2))
    bpy.ops.object.light_add(type='SUN', rotation=(R(50), 0, R(-25))); sn = bpy.context.object; sn.data.energy = 1.6
    road = glow_mat("app_road", "#3FD9C8", 1.6)
    def seg(m, a, b, r=0.16):
        a = Vector(a); b = Vector(b); dv = b - a
        o = cyl(m, tuple((a + b) / 2), r, dv.length, verts=12); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(dv.normalized()).to_euler(); return o
    seg(road, (-80, 0, 0.16), (220, 0, 0.16))
    for x_ in (-40.0, -30.0, -20.0, 90.0, 115.0, 140.0):                      # 外の分かれ道（短い枝）
        seg(road, (x_, 0, 0.16), (x_ + 12, 12, 0.16)); seg(road, (x_, 0, 0.16), (x_ + 10, -12, 0.16))
    for k in range(6):
        bpy.ops.object.light_add(type='AREA', location=(-40 + k * 40.0, -6, 10)); l_ = bpy.context.object; l_.data.energy = 1200; l_.data.size = 8
    # 外の機械（15-01：包みが通るたびにランプが光る）
    rm = mat("app_router", "#7D8691", rough=0.5, metal=0.3); alamps = []
    for k, x_ in enumerate((-34.0, -24.0, -14.0, 94.0, 119.0, 144.0)):
        cube(rm, (x_, -2.7, 0.7), (2.4, 2.0, 1.4), bevel=0.06)
        lm = glow_mat("app_rlamp%d" % k, "#7CFFB0", 1.0); alamps.append(lm); sphere(lm, (x_ - 0.6, -1.7, 1.05), 0.11, seg=12)
    # 建物（窓のない大きな箱。入口・出口は光の線が通る四角い口）
    wm = mat("app_wall", "#5E6878", rough=0.8); BY, BH, DW, DH = 20.0, 14.0, 2.4, 3.6
    for xw in (AX_IN, AX_OUT):
        cube(wm, (xw, -(BY + DW) / 2, BH / 2), (0.6, BY - DW, BH)); cube(wm, (xw, (BY + DW) / 2, BH / 2), (0.6, BY - DW, BH))
        cube(wm, (xw, 0, DH + (BH - DH) / 2), (0.6, 2 * DW, BH - DH))
        cube(glow_mat("app_door%d" % int(xw), "#9FF5EA", 0.8), (xw - 0.31 if xw == AX_IN else xw + 0.31, 0, DH + 0.06), (0.04, 2 * DW, 0.12))   # 口の上の光る線
    cube(wm, ((AX_IN + AX_OUT) / 2, -BY, BH / 2), (AX_OUT - AX_IN, 0.6, BH)); cube(wm, ((AX_IN + AX_OUT) / 2, BY, BH / 2), (AX_OUT - AX_IN, 0.6, BH))
    cube(mat("app_roof", "#3A4352", rough=0.9), ((AX_IN + AX_OUT) / 2, 0, BH + 0.3), (AX_OUT - AX_IN + 0.6, 2 * BY + 0.6, 0.6))
    cube(mat("app_floor", "#16202E", rough=0.7), ((AX_IN + AX_OUT) / 2, 0, -0.04), (AX_OUT - AX_IN, 2 * BY, 0.08))
    for k in range(5):
        bpy.ops.object.light_add(type='AREA', location=(6 + k * 12.0, -2.0, BH - 1.0)); l_ = bpy.context.object; l_.data.energy = 1600; l_.data.size = 9
    # 中の機械の棚（背の高い棚が何列も。前のランプが点滅する）
    rk = mat("app_rack", "#2B3442", rough=0.5, metal=0.4)
    lms = [glow_mat("app_rl%d" % j, ("#7CFFB0", "#7FD8FF", "#FFE08A")[j], 1.0) for j in range(3)]
    for j in range(3):
        for k in range(24): emit_key(lms[j], s("15-01") + k * 1.4 + j * 0.45, 4.0 if k % 2 == 0 else 0.6, "CONSTANT")
    for r_, y_ in enumerate((6.0, 10.0, 14.0)):
        for x0 in (4.0, 20.0, 40.0):
            L_ = 12.0 if x0 != 20.0 else 10.0
            cube(rk, (x0 + L_ / 2, y_, 2.6), (L_, 1.2, 5.2), bevel=0.04)
            for i in range(int(L_ / 1.0)):
                for lv in range(4):
                    cube(lms[(i + lv + r_) % 3], (x0 + 0.5 + i * 1.0, y_ - 0.62, 0.8 + lv * 1.2), (0.16, 0.04, 0.08))
    # 棚（引き出しのかべ）：5 列 × 2 段。道の横（+y）に、口を道へ向けて並ぶ。おくの板と、マスのしきり。口の上に、だれあてかの印
    sm = mat("app_shelf", "#C9D2DE", rough=0.5); sb = mat("app_shelf_back", "#8E9AAD", rough=0.6)
    x0_, x1_ = SH_X[0] - SH_CELL / 2, SH_X[-1] + SH_CELL / 2; L_ = x1_ - x0_
    cube(sb, ((x0_ + x1_) / 2, SH_Y1 + 0.06, SH_H), (L_ + 0.2, 0.12, 2 * SH_H))                       # おくの板
    for xb in [x - SH_CELL / 2 for x in SH_X] + [x1_]:
        cube(sm, (xb, (SH_Y0 + SH_Y1) / 2, SH_H), (0.14, SH_Y1 - SH_Y0, 2 * SH_H))                     # しきり
    for lv in range(0, 3):
        cube(sm, ((x0_ + x1_) / 2, (SH_Y0 + SH_Y1) / 2, lv * SH_H + (0.06 if lv == 0 else 0)), (L_ + 0.14, SH_Y1 - SH_Y0, 0.12))   # 段の板
    k_ = 0
    for lv in range(2):
        for i, x_ in enumerate(SH_X):
            fr_ = (lv == 0 and x_ == SH_FX)
            img = "drawer_friend.png" if fr_ else "drawer_%d.png" % (k_ % 6)
            if not fr_: k_ += 1
            cube(sm, (x_, SH_Y0 - 0.02, (lv + 1) * SH_H - 0.4), (SH_CELL - 0.1, 0.08, 0.7))             # 印をつける板
            tex_plane("app_ic%d_%d" % (lv, i), os.path.join(TEX19, img), (x_, SH_Y0 - 0.07, (lv + 1) * SH_H - 0.4), 0.6)
    fg = glow_mat("app_fglow", "#FF8FB0", 0.0)                                # 友だちあての箱のふち（15-05 で光る）
    for (xx, zz, sx, sz) in ((SH_FX - SH_CELL / 2 + 0.1, SH_H / 2, 0.08, SH_H - 0.2), (SH_FX + SH_CELL / 2 - 0.1, SH_H / 2, 0.08, SH_H - 0.2), (SH_FX, 0.2, SH_CELL - 0.2, 0.08)):
        cube(fg, (xx, SH_Y0 - 0.06, zz), (sx, 0.06, sz))
    emit_key(fg, -100.0, 0.0); emit_key(fg, s("15-05") + 0.4, 0.0); emit_key(fg, s("15-05") + 0.8, 4.0); emit_key(fg, e("15-08"), 4.0); emit_key(fg, e("15-08") + 0.6, 0.0)
    emit_key(fg, s("16-03") - 0.05, 3.0, "CONSTANT"); emit_key(fg, e("16-04"), 3.0); emit_key(fg, e("16-04") + 0.6, 0.0)
    track("shelf_friend", empty((SH_FX, SH_Y0, SH_H)), 0.0)
    # 包み（まるロボが乗る）
    Z0 = 0.3
    pk, lid, tags = packet((-46.0, 0, Z0)); PKO.append(pk); track("packet", pk, PK_S * 0.5)
    for k_, (tg, tmm) in enumerate(tags): track("tag%d" % k_, tg, 0.0)
    px = lambda t: app_pos(t)[0]
    n_ = int((e("17-07") + 3.0 - (e("14-16") + 0.6)) * FPS)
    for k in range(n_ + 1):
        tt = e("14-16") + 0.6 + k / FPS; x_, y_ = app_pos(tt); key(pk, "location", tt, (x_, y_, Z0), "LINEAR")
    for k, x_ in enumerate((-34.0, -24.0, -14.0, 94.0, 119.0, 144.0)):     # 包みが通るとき、外の機械のランプが光る
        tk = next((tt for tt in [e("14-16") + 0.6 + i * 0.05 for i in range(3000)] if px(tt) >= x_ - 0.6), None)
        emit_key(alamps[k], -100.0, 1.0)
        if tk: emit_key(alamps[k], tk - 0.05, 1.0); emit_key(alamps[k], tk + 0.1, 7.0); emit_key(alamps[k], tk + 0.9, 1.0); ev(tk, "swish", 0.12, "packet")
    # 15-07：1 枚目の札（あて先＝建物）が光って、友だちのスマホの絵に付けかわる
    tsw = wp("15-07", "付けかえ") - 0.2
    tm2 = bpy.data.materials.new("tag_friend"); tm2.use_nodes = True; nt = tm2.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(TEX19, "tag_friend.png"))
    mx = nt.nodes.new("ShaderNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[2].default_value = (0.25, 0.25, 0.25, 1)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(tx.outputs["Color"], mx.inputs[1]); nt.links.new(mx.outputs[0], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 0.0
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(-0.3 * PK_S, -PK_S / 2 - 0.0165, PK_S * 0.5), rotation=(R(90), 0, 0))
    nf = bpy.context.object; nf.scale = (0.2 * PK_S, 0.255 * PK_S, 1); nf.data.materials.append(tm2); nf.parent = pk
    hide_key(nf, -100.0, True); hide_key(nf, tsw + 0.35, False)
    tg0m = tags[0][1]; emit_key(tg0m, -100.0, 0.0); emit_key(tg0m, tsw, 0.0); emit_key(tg0m, tsw + 0.3, 6.0)
    emit_key(tm2, -100.0, 6.0); emit_key(tm2, tsw + 0.35, 6.0); emit_key(tm2, tsw + 1.1, 0.0)
    ev(tsw + 0.3, "shimmer", 0.3, "tag0")
    # 17-04：包みのふたが、くもりガラスのように白くかすむ（中は見えない）
    lm_ = bpy.data.materials.get("pk_lid"); bl = lm_.node_tree.nodes["Principled BSDF"]
    def lidcol(t, c, em):
        bl.inputs["Base Color"].default_value = c; bl.inputs["Base Color"].keyframe_insert("default_value", frame=f(t))
        bl.inputs["Emission Color"].default_value = c; bl.inputs["Emission Color"].keyframe_insert("default_value", frame=f(t))
        bl.inputs["Emission Strength"].default_value = em; bl.inputs["Emission Strength"].keyframe_insert("default_value", frame=f(t))
    tfo = s("17-04") - 0.2
    lidcol(-100.0, (0.15, 0.45, 0.40, 1), 0.0); lidcol(tfo, (0.15, 0.45, 0.40, 1), 0.0); lidcol(tfo + 0.6, (0.86, 0.92, 0.96, 1), 0.6)
    ev(tfo + 0.3, "tick", 0.25, "packet")
    # まるロボ（包みの上。−y＝カメラの側を向く）
    M = MaruR((-46.0, 0, Z0 + TOPZ + 0.025), face=0.0, s=BS)
    track("maru", M.body, 0.5); track("maru_top", M.body, 0.75)
    lt_ = bpy.data.lights.new("pk_light4", "POINT"); lt_.energy = 300; lt_.shadow_soft_size = 0.6; lo_ = bpy.data.objects.new("pk_light4", lt_); bpy.context.scene.collection.objects.link(lo_)
    lo_.parent = pk; lo_.location = (1.4, -1.4, 2.4)
    M.carry(e("14-16") + 0.5, e("17-07") + 3.0, lambda t: (app_pos(t)[0] + 46.0, app_pos(t)[1], 0.0))
    M.act(s("15-02") + 0.4, "awe", dur=3.0, pitch=20)                         # 棚の高さを見上げる
    M.confused(s("15-04") + 0.3)
    M.surprise(tsw + 0.35)                                                    # 札が付けかわるのを見て、目をまるく
    M.act(s("16-03") + 0.3, "rest", dur=3.6)                                  # 箱の中で、ちょこんと沈んで待つ
    M.hops(s("16-04") + 0.5, n=1, height=0.12)
    M.at(s("17-02") + 0.2, look=-25); M.at(e("17-02"), look=0)
    M.act(s("17-03") + 0.2, "peer", dur=2.6, bend=24)                         # 包みのふたをのぞきこむ
    M.sigh(s("17-05") + 0.3)
    return M



# ---------------------------------------------------------------- 6章（S18〜S19）H 写真の包み（橙）の大行列・分かれ道・行列
WV = {}
exec(open(os.path.join(KIT_HERE, "wave19.py"), encoding="utf-8").read(), WV)   # 動きの計画（2D の地図と同じ物）
WVX = WV


def fast_loc(ob, ts, xs, ys, zs):
    """動きの印を、まとめて付ける（key() は 1 つずつ全部の印を見直すので、数万の印では遅い）。間は直線"""
    ob.animation_data_create(); act = bpy.data.actions.new(ob.name + "_mv"); ob.animation_data.action = act
    for i, vs in enumerate((xs, ys, zs)):
        fc = act.fcurves.new("location", index=i); fc.keyframe_points.add(len(ts))
        co = []
        # 19本目 v7 のコメント「まるロボが小刻みに揺れてる」：印の場所を f()（コマの番号に丸める）で決めると、0.05 秒（1.2 コマ）ごとの印が
        #   1 コマおき・2 コマおきにずれ、包みの進みが 1 コマ 0.03・0.06 m とでこぼこになって、上のまるロボが揺れて見えた → 丸めない（小数のコマ）
        for t, v in zip(ts, vs): co += [(t - CLOCK["T0"]) * FPS, float(v)]
        fc.keyframe_points.foreach_set("co", co)
        fc.keyframe_points.foreach_set("interpolation", [1] * len(ts))         # 1 = LINEAR
        fc.update()


def b_wave(cl):
    """18-01〜19-06：5章の出口から続く光の線の帯。うしろから写真の包み（橙）の大行列が追いぬいていく → 分かれ道で横の道へ行く物と、
    まっすぐの道（機械の前に行列）へ行く物に分かれる → 2 本の道の先の門をくぐる順番が入れかわる"""
    P = WV["plan"](s, e, wp); XF, XR, XM = WV["XF"], WV["XR"], WV["XM"]
    world("#0E1A2B", 1.0)
    cube(mat("wv_ground", "#1A2A40", rough=0.85), (40, 0, -0.1), (420, 160, 0.2))
    bpy.ops.object.light_add(type='SUN', rotation=(R(50), 0, R(-25))); sn = bpy.context.object; sn.data.energy = 1.8
    for k in range(10):
        bpy.ops.object.light_add(type='AREA', location=(-120 + k * 30.0, -6, 10)); l_ = bpy.context.object; l_.data.energy = 1400; l_.data.size = 9
    road = glow_mat("wv_road", "#3FD9C8", 1.2)
    road_b = glow_mat("wv_road_b", "#3FD9C8", 1.2); road_s = glow_mat("wv_road_s", "#3FD9C8", 1.2)    # 19-03「こちら」「あちら」で光らせる横の道・まっすぐの道
    def seg(m, a, b, r=0.09):
        a = Vector(a); b = Vector(b); dv = b - a
        o = cyl(m, tuple((a + b) / 2), r, dv.length, verts=10); o.rotation_euler = Vector((0, 0, 1)).rotation_difference(dv.normalized()).to_euler(); return o
    def curve(m, x0, y0, x1, y1, n=8):
        ss = lambda u: u * u * (3 - 2 * u)
        pts = [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * ss(k / n), 0.1) for k in range(n + 1)]
        for a, b in zip(pts, pts[1:]): seg(m, a, b)
    for y in (0.0,) + tuple(WV["LANES"]):                                       # 分かれ道までの 5 本の帯
        seg(road, (-170, y, 0.1), (XF - 1.0 if y > -2.0 else XF + 0.6, y, 0.1))
    seg(road_s, (XF - 1.0, 0, 0.1), (240, 0, 0.1))                             # まっすぐの道
    curve(road_s, XF - 1.0, -1.3, XF + 4.0, 0.0); curve(road_s, XF + 0.6, -2.6, XF + 5.6, 0.0)
    for y0, y1 in WV["BRANCH_Y"].items():                                       # 横の道
        seg(road, (XF - 1.0, y0, 0.1), (XF, y0, 0.1)); curve(road_b, XF, y0, XF + 6.0, y1); seg(road_b, (XF + 6.0, y1, 0.1), (240, y1, 0.1))
    tb_, ts_ = wp("19-03", "こちら") - 0.1, wp("19-03", "あちら") - 0.1
    # v7 のコメント「どっちがこちらで、どっちがあちらか分かるようにして」：2 本とも光ったままで分からなかった
    #   → 「こちら」で横の道だけ光り、「あちら」で光がまっすぐの道へ移る（札「↑ こちら」「↓ あちら」は 2D の overlays19.py）
    for m_, t_, t_off in ((road_b, tb_, ts_), (road_s, ts_, e("19-03") + 0.2)):
        emit_key(m_, -100.0, 1.2); emit_key(m_, t_, 1.2); emit_key(m_, t_ + 0.3, 9.0); emit_key(m_, t_off, 9.0); emit_key(m_, t_off + 0.4, 1.2)
        # 道が光る「ぴっ」は 2D の音の表（overlays19.py）で鳴らす（v7 の点検：音の元を包みにしたら、包みが映らない真上のカットで鳴らなかった）
    # 道案内の機械（まっすぐの道の横。4章と同じ形）。送り出すたびにランプが光る
    cube(mat("wv_router", "#7D8691", rough=0.5, metal=0.3), (XR, -2.7, 0.7), (2.4, 2.0, 1.4), bevel=0.06)
    rl = glow_mat("wv_rlamp", "#7CFFB0", 1.0); sphere(rl, (XR - 0.6, -1.7, 1.05), 0.11, seg=12)
    tex_plane("wv_rmap", os.path.join(TEX19, "router_map0.png"), (XR, -2.7, 1.405), 1.8, rot=(0, 0, 0))
    track("router", empty((XR, -2.7, 1.4)), 0.0)
    emit_key(rl, -100.0, 1.0)
    for m in P["members"]:
        tr = m.get("t_rel")
        if tr: emit_key(rl, tr - 0.02, 1.0, "CONSTANT"); emit_key(rl, tr, 6.0, "CONSTANT"); emit_key(rl, tr + 0.25, 1.0, "CONSTANT")
    # 門（2 本の道をまたぐ。くぐる所）。19-04 で白く光らせた包みがくぐると光る
    gm = mat("wv_gate", "#C9D2DE", rough=0.5); gg = glow_mat("wv_gate_glow", "#FFE9A8", 0.6)
    for yy in (-1.6, 8.0):
        cube(gm, (XM, yy, 2.0), (0.5, 0.5, 4.0), bevel=0.03)
    cube(gm, (XM, 3.2, 4.15), (0.6, 10.1, 0.5), bevel=0.03); cube(gg, (XM - 0.32, 3.2, 4.15), (0.04, 9.6, 0.24))
    track("gate", empty((XM, 3.2, 4.0)), 0.0)
    emit_key(gg, -100.0, 0.6)
    M_ = {m["id"]: m for m in P["members"]}
    for k_ in ("hiB", "hiS"):
        ta = WV["arrive"](P, M_[P[k_]])
        emit_key(gg, ta - 0.02, 0.6, "CONSTANT"); emit_key(gg, ta, 6.0, "CONSTANT"); emit_key(gg, ta + 0.5, 0.6)
        ev(ta, "pop", 0.25, "gate")
    # 写真の包み（橙）：青緑の包みと同じ形・同じ大きさ。札は白（字・絵なし）。形は 1 つ目を写して使う
    Z0 = 0.3
    om = mat("wv_orange", "#F29B38", rough=0.4); ol = mat("wv_orange_lid", "#DE8326", rough=0.4); tw = mat("wv_tagw", "#F4F4F0", rough=0.6)
    hm = glow_mat("wv_hi", "#FFFFFF", 5.0)
    grp = empty((0, 0, 0)); track("oranges", grp, 0.0)
    tmpl = []
    r0 = empty((0, 0, 0))
    tmpl.append(cube(om, (0, 0, PK_S / 2), (PK_S, PK_S, PK_S * 0.92), bevel=0.03, parent=r0))
    tmpl.append(cube(ol, (0, 0, PK_S * 0.95), (PK_S + 0.03, PK_S + 0.03, 0.06), bevel=0.02, parent=r0))
    for k in range(3): tmpl.append(cube(tw, ((-0.3 + k * 0.3) * PK_S, -PK_S / 2 - 0.006, PK_S * 0.5), (0.22 * PK_S, 0.012, 0.28 * PK_S), bevel=0.01, parent=r0))
    sub = list(range(0, len(P["ts"]), 3)); tsub = [P["ts"][i] for i in sub]
    for i_, m in enumerate([m for m in P["members"] if m["kind"] == "orange"]):
        if i_ == 0: root = r0
        else:
            root = empty((0, 0, 0))
            for o in tmpl:
                c_ = o.copy(); bpy.context.scene.collection.objects.link(c_); c_.parent = root
        root.parent = grp; root.name = "wv_" + m["id"]
        fast_loc(root, tsub, [m["xs"][i] for i in sub], [m["ys"][i] for i in sub], [Z0] * len(sub))
        if m["id"] in (P["hiB"], P["hiS"]):                                    # 19-04：白く光るふち
            fr_ = empty((0, 0, 0)); fr_.parent = root
            for (xx, yy, sx, sy) in ((0, -0.58, 1.2, 0.06), (0, 0.58, 1.2, 0.06), (-0.58, 0, 0.06, 1.2), (0.58, 0, 0.06, 1.2)):
                cube(hm, (xx, yy, PK_S * 0.5), (sx, sy, 0.08), parent=fr_)
            hide_key(fr_, -100.0, True); hide_key(fr_, s("19-04") - 0.1, False); hide_key(fr_, e("19-05") + 0.4, True)
            track("hi_" + ("B" if m["id"] == P["hiB"] else "S"), root, 0.5)
    # 青緑の包み（まるロボが乗る）
    tl = P["teal"]
    pk, lid, tags = packet((0.0, 0, Z0)); PKO.append(pk); track("packet", pk, PK_S * 0.5)
    for k_, (tg, tmm) in enumerate(tags): track("tag%d" % k_, tg, 0.0)
    # v8 の点検：6章の始まり（T0）より前の印がなく、I18 の頭の 1 コマで包みが止まり、まるロボだけ 6 cm 進んだ → 1 秒前から同じ速さで進める
    t_pre = [P["T0"] - 1.0 + k * 0.05 for k in range(20)]
    #   計画（wave19.py）のまっすぐの側の位置は、1 段（STEP＝0.05 秒）先の値で記録されているので、前の動きも 1 段先に合わせる（つなぎ目で 6 cm とんだ）
    xpre = lambda t: WV["VT"] * (t - P["T0"] + WV["STEP"])
    fast_loc(pk, t_pre + P["ts"], [xpre(t) for t in t_pre] + tl["xs"], [0.0] * 20 + tl["ys"], [Z0] * (20 + len(P["ts"])))
    lm_ = bpy.data.materials.get("pk_lid"); bl = lm_.node_tree.nodes["Principled BSDF"]       # 5章の 17-04 のくもり（ふたは白いまま）
    bl.inputs["Base Color"].default_value = (0.86, 0.92, 0.96, 1); bl.inputs["Emission Color"].default_value = (0.86, 0.92, 0.96, 1); bl.inputs["Emission Strength"].default_value = 0.6
    # まるロボ（包みの上。進む向き +x を向いて乗る）
    M = MaruR((0.0, 0, Z0 + TOPZ + 0.025), face=90.0, s=BS)
    track("maru", M.body, 0.5); track("maru_top", M.body, 0.75)
    lt_ = bpy.data.lights.new("pk_light6", "POINT"); lt_.energy = 300; lt_.shadow_soft_size = 0.6; lo_ = bpy.data.objects.new("pk_light6", lt_); bpy.context.scene.collection.objects.link(lo_)
    lo_.parent = pk; lo_.location = (1.4, -1.4, 2.4)
    M.carry(P["T0"] - 1.0, P["T1"], lambda t: (xpre(t), 0.0, 0.0) if t < P["T0"] else (WV["pos"](P, tl, t)[0], WV["pos"](P, tl, t)[1], 0.0))
    ev(wp("18-01", "うしろ") - 0.2, "rumble", 0.5, "packet")              # 「ゴゴゴ」はだんだん大きくなる音（2 秒で大きく）。「うしろから」で鳴り始め、「ゴゴゴ」の言葉で聞こえる（v7 の点検：言葉の 0.3 秒前からではまだ小さかった）
    M.blink(wp("18-01", "ゴゴゴ") + 0.6)
    M.at(wp("18-02", "橙色"), face=-90.0)                                     # 「振り返ると」で振り返り、「橙色」で向き終わる（向き終わる時刻を書く）
    M.surprise(wp("18-02", "橙色") + 0.4)
    M.confused(s("18-04") + 0.4)
    M.at(s("18-06") + 0.3, face=-70.0); M.at(s("18-08") + 0.3, face=-110.0); M.at(s("18-09") + 0.5, face=-90.0)
    M.wobble(s("18-10") + 0.2, e("18-10") + 0.2, deg=16, period=0.5)
    M.at(wp("18-10", "のまれて") - 0.3, face=0.0); M.at(wp("18-10", "もみくちゃ") + 0.85, face=90.0)    # くるっと半回転（90 度ずつ。180 度を一度に回ると遅れた）
    ev(wp("18-10", "のまれて"), "flurry", 0.3, "maru"); ev(wp("18-10", "もみくちゃ"), "flurry", 0.3, "maru")
    M.at(s("19-02") + 0.2, face=160.0); M.at(e("19-02") + 0.1, face=90.0)                  # 横の道へ行く包みを見送る
    M.confused(s("19-06") + 0.4)
    return M


# ---------------------------------------------------------------- 7章（S20〜S23）I 光の線の管 → J 友だちの町 → K 友だちのスマホの中
FT = {}
exec(open(os.path.join(KIT_HERE, "ft19.py"), encoding="utf-8").read(), FT)   # 動きの計画（2D の地図と同じ物）


def b_ftube(cl):
    """20-01：また光の線（ガラスの管）へ。青緑の包みと橙の包みが、かべではね返りながら進む。まるロボは体をのばして楽しむ"""
    ZE = -1.0; X0 = 0.0; V = 6.0; A = 1.0; PER = 1.6; L_ = 90.0
    world("#06121E", 1.0)
    _hollow(mat("tube_glass", "#7FD9E8", rough=0.1, emit=0.25, alpha=0.3), (L_ / 2 - 10, 0, 0), TB_R, L_, rot=(0, R(90), 0), verts=64)
    for m_ in bpy.data.materials:
        if m_.name.startswith("tube_glass"):
            try: m_.blend_method = "BLEND"
            except Exception: pass
    ringm = glow_mat("tube_ring", "#9FE6FF", 1.2)
    for k in range(int(L_ / 3.0)):
        bpy.ops.mesh.primitive_torus_add(major_radius=TB_R - 0.03, minor_radius=0.025, location=(-10 + k * 3.0, 0, 0), rotation=(0, R(90), 0)); bpy.context.object.data.materials.append(ringm)
    bpy.ops.object.light_add(type='SUN', rotation=(R(50), 0, R(-30))); bpy.context.object.data.energy = 3.0
    for k in range(4):
        bpy.ops.object.light_add(type='AREA', location=(k * 18.0, 0, 6.0)); l_ = bpy.context.object; l_.data.energy = 900; l_.data.size = 6; l_.data.color = (0.85, 0.95, 1.0)
    t0 = s("20-01") - 0.9
    tri = lambda u: 4 * abs(u - math.floor(u + 0.5)) - 1.0
    def pos(t, ph=0.25, dx=0.0):
        return Vector((X0 + dx + V * (t - t0), -A * tri((t - t0) / PER + ph), ZE))
    pk, lid, tags = packet((0, 0, ZE)); PKO.append(pk); track("packet", pk, PK_S * 0.5)
    ts_ = [t0 - 0.5 + k / FPS for k in range(int((e("20-01") + 2.5 - t0) * FPS))]
    fast_loc(pk, ts_, [pos(t).x for t in ts_], [pos(t).y for t in ts_], [ZE] * len(ts_))
    # 前を行く橙の包み（写真の包みも一緒に）：同じはね返り（少しずらす）
    om = mat("ft_orange", "#F29B38", rough=0.4); ol = mat("ft_orange_lid", "#DE8326", rough=0.4)
    for j, (dx, ph) in enumerate(((6.0, 0.75), (11.0, 0.25), (16.0, 0.75))):
        r_ = empty((0, 0, 0))
        cube(om, (0, 0, PK_S / 2), (PK_S, PK_S, PK_S * 0.92), bevel=0.03, parent=r_); cube(ol, (0, 0, PK_S * 0.95), (PK_S + 0.03, PK_S + 0.03, 0.06), bevel=0.02, parent=r_)
        fast_loc(r_, ts_, [pos(t, ph, dx).x for t in ts_], [pos(t, ph, dx).y for t in ts_], [ZE] * len(ts_))
    # はね返りの光
    flm = glow_mat("flash", "#FFFFFF", 8.0)
    k = 0
    while True:
        tk = t0 + PER * (0.25 + 0.5 * k)
        if tk > e("20-01") + 1.5: break
        p_ = pos(tk); sd = 1 if p_.y > 0 else -1
        fl = sphere(flm, (p_.x, sd * (TB_R - 0.05), 0.0), 0.3, seg=16)
        hide_key(fl, -100.0, True); hide_key(fl, tk - 0.02, False); hide_key(fl, tk + 0.25, True)
        if s("20-01") <= tk <= e("20-01"): ev(tk, "pi", 0.12, "packet")
        k += 1
    M = MaruR((0.0, 0, ZE + TOPZ + 0.025), face=90.0, s=BS)
    lt_ = bpy.data.lights.new("pk_light7", "POINT"); lt_.energy = 400; lt_.shadow_soft_size = 0.6; lo_ = bpy.data.objects.new("pk_light7", lt_); bpy.context.scene.collection.objects.link(lo_)
    lo_.parent = pk; lo_.location = (1.6, -1.0, 2.2)
    track("maru", M.body, 0.5); track("maru_top", M.body, 0.75)
    M.carry(t0 - 0.5, e("20-01") + 2.5, lambda t: (pos(t).x - X0, pos(t).y, 0.0))
    M.at(s("20-01") + 0.1, look=22)                                          # 体をのばして上を見る（3章とちがい、慣れて楽しむ）
    M.wobble(s("20-01") + 0.2, e("20-01") + 0.6, deg=9, period=PER)
    return M


def b_ftown(cl):
    """20-02〜20-06：友だちの町。地面の光の線 → 携帯の会社の建物を通りぬける → 塔の中を上る → 台 → 電波で友だちの家の窓へ"""
    TT = FT["town"](s, e, wp); P_ = lambda t: FT["town_pos"](TT, t)
    sky_day()
    BLD, half, cols, rnd = town_grid(7, 60.0, seed=23)
    for (p, bw, bd, bh) in BLD:
        if abs(p[1]) < 22 and -170 < p[0] < 60: continue                              # 光の線と建物・塔のまわりはあける
        if math.hypot(p[0] - FT["FT_HOUSE"][0], p[1] - FT["FT_HOUSE"][1]) < 26 or math.hypot(p[0] - 80, p[1] - 17) < 22: continue   # 家と、塔から家へ飛ぶ道の下
        cube(_m("ftb%d" % rnd.randint(0, 5), rnd.choice(cols), rough=0.85), (p[0], p[1], bh / 2), (bw, bd, bh))
    road = glow_mat("ft_road", "#3FD9C8", 1.4)
    cyl(road, (-60.0, 0, 0.12), 0.12, 200.0, verts=12).rotation_euler = (0, R(90), 0)
    # 携帯の会社の建物（窓のない灰色の箱。光の線が入口から出口へ通る）
    wm = mat("ft_bldg", "#8E98A4", rough=0.8); B0, B1 = FT["FT_B0"], FT["FT_B1"]; BY, BH, DW, DH = 10.0, 12.0, 1.8, 3.8
    for xw in (B0, B1):
        cube(wm, (xw, -(BY + DW) / 2, BH / 2), (0.6, BY - DW, BH)); cube(wm, (xw, (BY + DW) / 2, BH / 2), (0.6, BY - DW, BH))
        cube(wm, (xw, 0, DH + (BH - DH) / 2), (0.6, 2 * DW, BH - DH))
        cube(glow_mat("ft_door%d" % int(-xw), "#9FF5EA", 0.8), (xw, -0.0, DH + 0.06), (0.66, 2 * DW, 0.12))
    cube(wm, ((B0 + B1) / 2, -BY, BH / 2), (B1 - B0, 0.6, BH)); cube(wm, ((B0 + B1) / 2, BY, BH / 2), (B1 - B0, 0.6, BH))
    cube(mat("ft_roof", "#6E7884", rough=0.9), ((B0 + B1) / 2, 0, BH + 0.3), (B1 - B0 + 0.6, 2 * BY + 0.6, 0.6))
    track("bldg", empty(((B0 + B1) / 2, 0, BH)), 0.0)
    # 塔：中が透けた柱（光の線が柱の中を上る）と、上の台（まん中に包みが上がってくる口）・アンテナの板
    TX, TY = FT["FT_T"]; H = FT["FT_H"]
    _hollow(mat("ft_pole", "#BFE7F0", rough=0.1, emit=0.15, alpha=0.18), (TX, TY, (H - 0.3) / 2), 1.7, H - 0.3, verts=48)   # v9 の点検：0.35 では、中を上るまるロボがかすんだ
    for m_ in bpy.data.materials:
        if m_.name.startswith("ft_pole"):
            try: m_.blend_method = "BLEND"
            except Exception: pass
    for a in (0, 120, 240):
        cyl(road, (TX + 1.5 * math.cos(R(a)), TY + 1.5 * math.sin(R(a)), (H - 0.3) / 2), 0.07, H - 0.3, verts=8)
    pm = mat("ft_pad", "#8C939C", rough=0.6, metal=0.5); Z1 = H - 0.15
    cube(pm, (37.0 + 0.6, 0, Z1), (1.2, 8.0, 0.3)); cube(pm, ((41.8 + 47.0) / 2, 0, Z1), (47.0 - 41.8, 8.0, 0.3))
    cube(pm, (40.0, -2.9, Z1), (3.6, 2.2, 0.3)); cube(pm, (40.0, 2.9, Z1), (3.6, 2.2, 0.3))
    cube(mat("ft_tower", "#B8C4CF", rough=0.8), (TX + 3.0, TY, (H - 0.3) / 2), (1.0, 1.0, H - 0.3))      # 台をささえる柱
    mp = mat("ant_pole2", "#D5D9DE", rough=0.4, metal=0.6); cyl(mp, (46.0, 3.0, H + 4.0), 0.25, 8.0, verts=12)
    for k in range(3):
        a = R(120 * k + 30)
        cube(mat("ant_panel2", "#EEF1F4", rough=0.5), (46.0 + 0.7 * math.cos(a), 3.0 + 0.7 * math.sin(a), H + 6.5), (0.3, 0.8, 2.4)).rotation_euler = (0, 0, a)
    track("antenna", empty((46.0, 3.0, H + 6.0)), 0.0); track("pad", empty((FT["FT_PAD"][0], 0, H)), 0.0)
    # 友だちの家（赤い屋根。−x の面に大きな窓。中はうす暗い）
    hx, hy = FT["FT_HOUSE"]; hw = mat("ft_home", "#F2E6C8", rough=0.8); WX = hx - 4.0
    cube(hw, (hx + 0.3, hy, 3.5), (7.4, 8.0, 7.0))                                    # 窓の面より奥の家
    for (yy, zz, sy, sz) in ((hy - 2.65, 3.5, 2.7, 7.0), (hy + 2.65, 3.5, 2.7, 7.0), (hy, 0.7, 2.6, 1.4), (hy, 5.8, 2.6, 2.4)):
        cube(hw, (WX, yy, zz), (0.4, sy, sz))
    cube(mat("ft_home_roof", "#B8574A", rough=0.7), (hx, hy, 7.4), (8.6, 8.6, 0.8))
    wg = glow_mat("ft_win", "#FFF2D0", 1.2); cube(wg, (WX + 0.6, hy, 3.0), (0.05, 2.6, 3.2))
    emit_key(wg, -100.0, 1.2); emit_key(wg, TT["t_in"] - 0.3, 1.2); emit_key(wg, TT["t_in"], 14.0); emit_key(wg, TT["t_in"] + 0.8, 3.0)
    ev(TT["t_in"], "shimmer", 0.3, "house"); track("house", empty((WX, hy, 3.0)), 0.0)
    # 包み（まるロボが乗る）
    pk, lid, tags = packet((-112.0, 0, 0.3)); PKO.append(pk); track("packet", pk, PK_S * 0.5)
    for k_, (tg, tmm) in enumerate(tags): track("tag%d" % k_, tg, 0.0)
    t_a, t_b = TT["K"][0][0] - 0.5, TT["t_in"] + 3.0
    ts_ = [t_a + k / FPS for k in range(int((t_b - t_a) * FPS))]
    fast_loc(pk, ts_, [P_(t)[0] for t in ts_], [P_(t)[1] for t in ts_], [P_(t)[2] for t in ts_])
    hide_key(pk, -100.0, False); hide_key(pk, TT["t_in"] + 0.4, True)
    ev(TT["K"][3][0], "zoom", 0.25, "packet")                                         # 塔を上る
    # 電波の輪（1章と同じ）
    rm = glow_mat("wave2", "#9FE6FF", 2.0)
    try: rm.blend_method = "BLEND"
    except Exception: pass
    for k in range(int((TT["tf1"] - TT["tf0"]) / 0.45)):
        tk = TT["tf0"] + k * 0.45
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.04, location=P_(tk))
        rg = bpy.context.object; rg.data.materials.append(rm); rg.rotation_euler = (R(90), 0, math.atan2(FT["FT_WIN"][1], FT["FT_WIN"][0] - FT["FT_PAD"][0]) + R(90))
        hide_key(rg, -100.0, True); hide_key(rg, tk, False)
        key(rg, "scale", tk, (0.6, 0.6, 0.6)); key(rg, "scale", tk + 0.9, (2.0, 2.0, 2.0)); hide_key(rg, tk + 0.9, True)
    ev(TT["tf0"], "float", 0.4, "packet")
    lt_ = bpy.data.lights.new("pk_light8", "POINT"); lt_.energy = 500; lt_.shadow_soft_size = 0.6; lo_ = bpy.data.objects.new("pk_light8", lt_); bpy.context.scene.collection.objects.link(lo_)
    lo_.parent = pk; lo_.location = (1.4, -1.4, 2.4)
    M = MaruR((-112.0, 0, 0.3 + TOPZ + 0.025), face=90.0, s=BS)
    track("maru", M.body, 0.5); track("maru_top", M.body, 0.75)
    M.carry(t_a, TT["t_in"] + 0.4, lambda t: (P_(t)[0] + 112.0, P_(t)[1], P_(t)[2] - 0.3))
    M.at(wp("20-02", "アンテナ") - 0.3, look=25); M.at(e("20-02") - 0.2, look=0)       # 塔を上るとき、上を見る
    M.look_around(s("20-03") + 0.4)
    hf = math.degrees(math.atan2(-(FT["FT_HOUSE"][0] - FT["FT_PAD"][0]), FT["FT_HOUSE"][1])) - 180.0   # 家の方の向き
    M.at(s("20-04") + 1.0, face=hf)
    M.surprise(TT["tf1"] - 0.6)                                                      # 窓が近づいて、目を大きく
    return M


def pcb_floor2():
    """友だちのスマホの基板（1章と同じ形。色だけうすい紫）"""
    m = bpy.data.materials.new("pcb2"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX19, "pcb.png"))
    mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp.inputs["Scale"].default_value = (6, 6, 1)
    mx = nt.nodes.new("ShaderNodeMixRGB"); mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1.0; mx.inputs[2].default_value = (0.86, 0.74, 1.0, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs["Color"], mx.inputs[1]); nt.links.new(mx.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55; b.inputs["Metallic"].default_value = 0.1
    plane(m, (0, 4, 0), (60, 60))


def opacket(loc, tile_uv=None, tile_mat=None, name="op"):
    """写真の包み（橙）。札 3 枚は青緑の包みと同じ絵（3 枚目＝番号）。上の面に写真のかけら（tile_uv＝(u0, v0, u1, v1)）"""
    e_ = empty(loc); e_.name = name
    cube(mat("op_body", "#F29B38", rough=0.4), (0, 0, PK_S / 2), (PK_S, PK_S, PK_S * 0.92), bevel=0.03, parent=e_)
    for k in range(3):
        tm = bpy.data.materials.get("op_tag%d" % k)
        if tm is None:
            tm = bpy.data.materials.new("op_tag%d" % k); tm.use_nodes = True; nt = tm.node_tree; bs = nt.nodes["Principled BSDF"]
            tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(TEX19, ("tag_dest.png", "tag_from.png", "tag_num.png")[k]))
            nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.6
        cube(mat("op_tagw", "#F4F4F0", rough=0.6), ((-0.3 + k * 0.3) * PK_S, -PK_S / 2 - 0.006, PK_S * 0.5), (0.22 * PK_S, 0.012, 0.28 * PK_S), bevel=0.01, parent=e_)
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=((-0.3 + k * 0.3) * PK_S, -PK_S / 2 - 0.0135, PK_S * 0.5), rotation=(R(90), 0, 0))
        pi_ = bpy.context.object; pi_.scale = (0.2 * PK_S, 0.255 * PK_S, 1); pi_.data.materials.append(tm); pi_.parent = e_
    if tile_uv is not None:
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, PK_S * 0.96 + 0.004)); tl = bpy.context.object   # 箱の上の面は 0.96（まん中 0.5＋高さの半分 0.46）。試しの絵：0.92 では箱の中に入って見えなかった
        tl.scale = (PK_S * 0.96, PK_S * 0.96, 1); tl.data.materials.append(tile_mat); tl.parent = e_
        u0, v0, u1, v1 = tile_uv
        for lp in tl.data.uv_layers.active.data: lp.uv = (u0 + (u1 - u0) * lp.uv[0], v0 + (v1 - v0) * lp.uv[1])
    return e_


def b_fphone(cl):
    """21-01〜23-03：友だちのスマホの中。包みのふたが開く → 数字の列 → スタンプにもどる（0.200 秒）→ 写真の包みが番号の順に並ぶ（11 番はおくれる）→ 画面の内側から友だちを見上げる"""
    world("#2A2246", 1.0)
    bpy.ops.object.light_add(type='SUN', rotation=(R(35), 0, R(30))); sn = bpy.context.object; sn.data.energy = 2.2; sn.data.color = (0.92, 0.9, 1.0)
    bpy.ops.object.light_add(type='AREA', location=(0, 3, 8)); ar = bpy.context.object; ar.data.energy = 1400; ar.data.size = 12
    pcb_floor2()
    for (x, y, w_, d_, h_) in ((-11.0, 4.0, 3.0, 2.4, 1.4), (15.0, 3.0, 2.6, 3.0, 1.1), (-10.0, 11.5, 3.4, 2.0, 1.2), (10.5, 12.0, 3.0, 2.6, 1.6),
                               (-12.0, -4.0, 2.0, 2.0, 0.9), (12.0, -5.0, 2.2, 1.6, 0.8), (0.0, 14.5, 4.0, 2.4, 1.5)):
        chip((x, y, 0), w_, d_, h_)
    for (x, y, r, h, c) in ((-9.0, 0.0, 0.4, 1.2, "#2E5FA8"), (9.5, 8.0, 0.35, 1.0, "#8A4FC0"), (-8.5, 8.5, 0.35, 1.1, "#C08A2E"), (13.5, -3.0, 0.3, 0.9, "#2E5FA8")):   # v9 の点検：包みが着く所をますの右へ移したので、そこにあった部品を外へ（チップに包みが入りこんだ）
        cap((x, y), r, h, c)
    ex_ = cyl(glow_mat("ent", "#EAFBFF", 20.0), FT["ENT"], 2.0, 0.05, verts=48); track("ent", ex_, 0.0)
    hide_key(ex_, -100.0, False); hide_key(ex_, s("23-01") - 1.0, True)            # 23：見上げた先の顔の手前に入るので、かくす（試しの絵：まん中に白い丸）
    # 4×4 のますの線（床の上の白い細い線）
    gl = glow_mat("grid_line", "#F4F0FF", 1.2); GX0, GY0, GS = FT["GX0"], FT["GY0"], FT["GS"]
    for k in range(5):
        cube(gl, (GX0 - GS / 2 + k * GS, GY0 - 1.5 * GS, 0.012), (0.04, 4 * GS, 0.02)); cube(gl, (GX0 + 1.5 * GS, GY0 + GS / 2 - k * GS, 0.012), (4 * GS, 0.04, 0.02))
    track("grid", empty((GX0 + 1.5 * GS, GY0 - 1.5 * GS, 0.5)), 0.0)
    # --- 21：青緑の包みが入口から降りてくる → ふたが開く → 粒の列 → スタンプにもどる
    TPK = Vector(FT["TPK"]); ENT = Vector(FT["ENT"])
    pk, lid, tags = packet(tuple(ENT)); PKO.append(pk); track("packet", pk, PK_S * 0.5)
    td0, td1 = s("21-01") - 0.9, s("21-01") + 0.9
    def ppos(t):
        u = max(0.0, min(1.0, (t - td0) / (td1 - td0))); us = u * u * (3 - 2 * u)
        q = ENT.lerp(TPK, us); q.z = ENT.z + (TPK.z - ENT.z) * (u * u); return q
    ts_ = [td0 - 0.5 + k / FPS for k in range(int((td1 + 1.0 - td0 + 0.5) * FPS))]
    fast_loc(pk, ts_, [ppos(t).x for t in ts_], [ppos(t).y for t in ts_], [ppos(t).z for t in ts_])
    ev(td1, "thud", 0.3, "packet")
    t_lid = wp("21-01", "開きます") - 0.3
    key(lid, "rotation_euler", -100.0, (0, 0, 0), "CONSTANT"); key(lid, "rotation_euler", t_lid, (0, 0, 0)); key(lid, "rotation_euler", t_lid + 0.45, (R(-110), 0, 0))
    ev(t_lid + 0.1, "katan", 0.3, "packet")
    N = 36; G6 = 6; PL = Vector(FT["PLATE2"]); cs = 1.3 / G6; DY, DZ = TPK.y - 1.0, 1.5
    hi = glow_mat("dot_hi2", "#BFF8FF", 6.0); lo = glow_mat("dot_lo2", "#2A6F78", 1.2); rnd_ = random.Random(21)
    pl, pb = tex_plane("stamp2", os.path.join(TEX19, "stamp_screw.png"), tuple(PL), 1.3)
    t_st = wp("21-03", "ネジのスタンプ") - 0.25
    key(pl, "scale", -100.0, (0.001, 0.001, 0.001), "CONSTANT"); key(pl, "scale", t_st - 0.05, (0.001, 0.001, 0.001), "CONSTANT"); key(pl, "scale", t_st, (1.3, 1.3, 1.0), "CONSTANT")
    track("plate", pl, 0.0); ev(t_st, "shimmer", 0.3, "plate")
    t_out0 = s("21-02") + 0.2; t_out1 = e("21-02") - 0.4
    t_fl0 = s("21-03") + 0.3; t_fl1 = t_st - 0.1
    for k in range(N):
        x = TPK.x - 2.6 + 5.2 * k / (N - 1)
        d_ = sphere(hi if rnd_.random() < 0.5 else lo, (TPK.x, TPK.y, 0.5), 0.055, seg=12)
        tk = t_out0 + (t_out1 - t_out0) * abs(k - N / 2) / (N / 2)
        key(d_, "scale", -100.0, (0.001, 0.001, 0.001), "CONSTANT"); key(d_, "scale", tk - 0.6, (0.001, 0.001, 0.001), "CONSTANT"); key(d_, "scale", tk - 0.55, (0.55, 0.55, 0.55))
        key(d_, "location", tk - 0.55, (TPK.x - 0.3 + 0.6 * k / (N - 1), TPK.y, 0.5)); key(d_, "location", tk - 0.2, (TPK.x - 0.2 + 0.4 * k / (N - 1), TPK.y, 1.4)); key(d_, "location", tk, (x, DY, DZ))
        key(d_, "scale", tk, (1, 1, 1))
        # 21-03：粒が、スタンプの絵のかけらになって、板の場所へ集まる（04-02 の逆）
        r_, c_ = k // G6, k % G6; i_, j_ = c_, G6 - 1 - r_
        p1 = Vector((PL.x - 0.65 + (i_ + 0.5) * cs, PL.y, PL.z - 0.65 + (j_ + 0.5) * cs))
        tf = t_fl0 + (t_fl1 - 0.5 - t_fl0) * k / (N - 1)
        key(d_, "scale", tf - 0.05, (1, 1, 1)); key(d_, "scale", tf, (0.001, 0.001, 0.001), "CONSTANT")
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(x, DY, DZ), rotation=(R(90), 0, 0)); tl = bpy.context.object
        tl.scale = (0.001, 0.001, 0.001); tl.data.materials.append(pl.active_material)
        for lp in tl.data.uv_layers.active.data: lp.uv = ((i_ + lp.uv[0]) / G6, (j_ + lp.uv[1]) / G6)
        key(tl, "scale", -100.0, (0.001, 0.001, 0.001), "CONSTANT"); key(tl, "scale", tf - 0.05, (0.001, 0.001, 0.001), "CONSTANT"); key(tl, "scale", tf, (cs * 0.5, cs * 0.5, 1.0))
        key(tl, "location", tf, (x, DY, DZ)); key(tl, "location", tf + 0.5, tuple(p1)); key(tl, "scale", tf + 0.5, (cs * 0.96, cs * 0.96, 1.0))
        key(tl, "scale", t_st - 0.05, (cs * 0.96, cs * 0.96, 1.0)); key(tl, "scale", t_st, (0.001, 0.001, 0.001), "CONSTANT")
    ev(t_out0 + 0.3, "shimmer", 0.25, "packet")
    pm2 = pl.active_material                                                       # 21-04：スタンプが光る（tex_plane が返す 2 つ目は材質の中の部品なので、材質を使う）
    emit_key(pm2, -100.0, 0.6); emit_key(pm2, s("21-04") + 0.2, 0.6); emit_key(pm2, s("21-04") + 0.6, 3.0); emit_key(pm2, e("21-04"), 0.6)
    # --- 22：写真の包み 16 個（上の面に写真のかけら）
    MP = FT["phone"](s, e, wp)
    tmx = bpy.data.materials.new("photo_tiles"); tmx.use_nodes = True; nt = tmx.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(TEX19, "photo_maru.png"))
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 0.3; bs.inputs["Roughness"].default_value = 0.6
    emit_key(tmx, -100.0, 0.3); emit_key(tmx, s("22-12") + 0.2, 0.3); emit_key(tmx, s("22-12") + 0.6, 1.6); emit_key(tmx, e("22-12") + 0.5, 0.6)
    ev(s("22-12") + 0.3, "shimmer", 0.3, "grid")
    for n in sorted(MP):
        m = MP[n]; r_, c_ = divmod(n - 1, 4)
        ob = opacket(tuple(m["K"][0][1:]), (c_ / 4, (3 - r_) / 4, (c_ + 1) / 4, (4 - r_) / 4), tmx, name="op%d" % n)
        track("o%d" % n, ob, PK_S + 0.2)
        ts_ = [m["t_show"] - 0.5 + k * 0.05 for k in range(int((e("23-03") + 2.0 - m["t_show"]) / 0.05))]
        qs = [FT["phone_pos"](m, t) for t in ts_]
        fast_loc(ob, ts_, [q[0] for q in qs], [q[1] for q in qs], [q[2] for q in qs])
        hide_key(ob, -100.0, True); hide_key(ob, m["t_show"], False)
        ev(m["arrive"], "thud", 0.12, "o%d" % n)
        if n != 11 and m["place"] < e("22-05"): ev(m["place"] - 0.6, "slide", 0.1, "o%d" % n)
    ev(MP[11]["place"], "tap", 0.35, "o11")                                         # v9 の点検：click は声をよけて 0.18 秒早く鳴った → 物が鳴らす音は動かさない（SKILL の 12本目 ①）。ずらさない tap に
    # 11 番のすき間：赤い点線の枠（22-06 から、11 番がはまるまで）
    sl = MP[11]["slot"]; rd = glow_mat("gap_red", "#FF4A4A", 4.0); fr_ = empty((sl[0], sl[1], 0.03))
    for k in range(4):
        for j in range(4):
            u = -0.45 + 0.3 * j
            for (xx, yy, sx, sy) in ((u, -0.55, 0.18, 0.05), (u, 0.55, 0.18, 0.05), (-0.55, u, 0.05, 0.18), (0.55, u, 0.05, 0.18)):
                if k == 0: cube(rd, (xx, yy, 0), (sx, sy, 0.03), parent=fr_)
    hide_key(fr_, -100.0, True); hide_key(fr_, wp("22-06", "すき間") - 0.2, False); hide_key(fr_, MP[11]["place"] + 0.3, True)
    track("gap", fr_, 0.3)
    # 22-09：「もう 1 回送って」の知らせ（字なしの光る矢印）が、すき間から入口へ上っていく
    aw = glow_mat("nack", "#FFFFFF", 6.0); ar_ = empty((sl[0], sl[1], 0.6))
    cyl(aw, (0, 0, 0), 0.2, 1.5, verts=12, ).parent = ar_                                  # v9 の点検：小さくて、何が上っていくのか分からなかった → 2.5 倍
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.55, radius2=0.0, depth=0.9, location=(0, 0, 1.15)); cn = bpy.context.object; cn.data.materials.append(aw); cn.parent = ar_
    t_n0, t_n1 = wp("22-09", "来た道") - 0.5, e("22-09") - 0.2
    key(ar_, "location", -100.0, (sl[0], sl[1], 0.6), "CONSTANT"); key(ar_, "location", t_n0, (sl[0], sl[1], 0.6)); key(ar_, "location", t_n1, tuple(ENT))
    hide_key(ar_, -100.0, True); hide_key(ar_, t_n0 - 0.4, False); hide_key(ar_, t_n1 + 0.05, True)
    track("nack", ar_, 0.0); ev(t_n0, "zoom", 0.25, "nack")
    # --- 23：天井は画面のガラス。その向こうに友だちの顔（にっこりに替わる）。指がスタンプをなでる
    rx, ry = 0.6, 0.6
    gz = 6.0; gm_ = mat("screen_glass", "#CFE8F5", rough=0.05, alpha=0.08)           # 試しの絵：0.18 では顔が白くかすんだ
    try: gm_.blend_method = "BLEND"
    except Exception: pass
    gl_ = cube(gm_, (rx, ry + 4.0, gz), (14.0, 16.0, 0.06))
    st2, _b2 = tex_plane("stamp_glass", os.path.join(TEX19, "stamp_screw.png"), (rx + 0.6, ry + 4.5, gz - 0.06), 2.2, rot=(R(180), 0, 0))
    fn_, fs_ = [], []
    for kind in ("n", "s"):
        fp, fb = tex_plane("friend_" + kind, os.path.join(TEX19, "friend_%s.png" % kind), (rx, ry + 5.5, gz + 4.0), 10.0, rot=(R(180), 0, 0))   # 下から見上げる（試しの絵：Z も 180 回すと上下さかさま）
        fb.inputs["Emission Strength"].default_value = 0.8
        (fn_ if kind == "n" else fs_).append(fp)
    t_sm = wp("23-02", "にっこり") - 0.2; t_c0 = s("23-01") - 1.0
    for o in [gl_, st2] + fn_ + fs_: hide_key(o, -100.0, True)
    for o in [gl_, st2] + fn_: hide_key(o, t_c0, False)
    for o in fn_: hide_key(o, t_sm, True)
    for o in fs_: hide_key(o, t_sm, False)
    fg = cyl(mat("finger", "#F5CBA7", rough=0.6), (0, 0, 0), 0.45, 1.8, verts=24); fg.rotation_euler = (R(80), 0, 0)
    tf0, tf1 = s("23-03") + 0.2, e("23-03") + 0.2
    key(fg, "location", -100.0, (rx + 3.5, ry + 9.0, gz + 0.5), "CONSTANT"); key(fg, "location", tf0, (rx + 2.0, ry + 6.0, gz + 0.5))
    key(fg, "location", tf0 + 1.2, (rx - 0.2, ry + 4.4, gz + 0.5)); key(fg, "location", tf0 + 2.4, (rx + 1.4, ry + 4.6, gz + 0.5)); key(fg, "location", tf1, (rx - 0.2, ry + 4.4, gz + 0.5))
    hide_key(fg, -100.0, True); hide_key(fg, tf0 - 0.3, False)
    track("friend", fn_[0], 0.0); track("glass_stamp", st2, 0.0)
    # まるロボ：包みに乗って降りる → 横へ跳び降りる → スタンプを見上げる → ぴょん → 写真のそばへ歩く → すき間 → 見上げる → ほっと → 画面を見上げる
    M = MaruR((ENT.x, ENT.y, ENT.z + TOPZ + 0.025), face=180.0, s=BS)
    track("maru", M.body, 0.5); track("maru_top", M.body, 0.75)
    M.carry(td0 - 0.5, td1 + 0.05, lambda t: (ppos(t).x - ENT.x, ppos(t).y - ENT.y, ppos(t).z - ENT.z))
    M.jump(s("21-01") + 1.6, (TPK.x + 1.4, TPK.y - 1.1, 0.0))
    M.at(s("21-02") + 1.4, face=-120.0); M.at(s("21-02") + 1.6, look=12)          # 跳び降りて着いてから向く（s+0.2 では 1.2 秒おくれた）
    M.at(s("21-03") + 0.3, look=22); M.at(e("21-03") + 0.2, look=0)
    M.hops(s("21-04") + 0.6, n=1, height=0.18)
    M.walk(s("22-01") + 0.3, s("22-01") + 2.8, (-0.6, 1.0, 0.0))
    M.at(s("22-01") + 4.0, face=90.0)                                              # 歩き終わってから向く（+3.0 では 0.9 秒おくれた）
    M.look_around(s("22-02") + 0.3)
    M.confused(wp("22-06", "すき間") + 0.1)
    M.peer(s("22-07") + 0.9, dur=2.0)
    M.at(s("22-08") + 0.2, look=28); M.at(e("22-09") + 0.2, look=0)
    M.sigh(wp("22-12", "ほっと") - 0.3)
    M.nod(s("22-13") + 1.1)
    M.at(s("23-01") - 0.6, face=180.0); M.at(s("23-01") + 0.2, look=38)          # 画面の向こう（+y の上）を見上げる
    M.nod(s("23-03") + 0.6)
    return M

# --- 8章（S24）：冒頭と同じ部屋で、本当の速さでもう一度送る
def b_room2(cl):
    """24-01〜24-04：冒頭 S01 と同じ部屋。まるロボは送信のボタンのとなり → 押す → 0.2 秒で既読 → きょとん。カメラは窓へ引く"""
    room(window=True); door17(); town_view19()
    hat_rack((0.12, 1.32, 0.0)); trash_can((1.95, 1.45, 0.0))
    t_send = wp("24-02", "押して") + 0.1
    states = [(0.0, os.path.join(TEX19, "ph_stamp.png")), (t_send + 0.02, os.path.join(TEX19, "ph_sent.png")), (t_send + 0.20, os.path.join(TEX19, "ph_read.png"))]
    ph, sc_ = big_phone(states)
    track("phone", ph, 0.05); track("send", empty(SEND), 0.0)
    ev(t_send + 0.02, "slip", 0.35, "phone"); ev(t_send + 0.20, "pop", 0.3, "phone")
    M = MaruR(scr(0.72, 0.86), face=90.0, s=HOUSE_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    M.hopto(t_send - 0.05, SEND)
    ev(t_send - 0.03, "tap", 0.4, "send")
    M.confused(wp("24-03", "届きました") - 0.2)
    return M


# --- 8章（S24）・まとめ（S25）：日本の地図の上の道のり
MP = {}
exec(open(os.path.join(KIT_HERE, "map19.py"), encoding="utf-8").read(), MP)   # 道のりの計画（2D の札と同じ物）


def _bez_line(name, pts, r, m, lift=0.0):
    """点の並びを通る光る線（曲線）。lift＞0 なら、まん中を持ち上げた弧（電波＝空を飛ぶ所）"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new("BEZIER")
    if lift > 0:
        (x0, y0, z0), (x1, y1, z1) = pts[0], pts[-1]
        pts = [pts[0], ((x0 + x1) / 2, (y0 + y1) / 2, max(z0, z1) + lift), pts[-1]]
    sp.bezier_points.add(len(pts) - 1)
    for bp, q in zip(sp.bezier_points, pts):
        bp.co = q; bp.handle_left_type = bp.handle_right_type = "AUTO"
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob); ob.data.materials.append(m)
    return ob


def b_map(cl):
    """24-04〜25-07：日本の地図の板の上に、通った道が光の線で描かれていく。電波の所は水色の弧、地面の下の光の線は白。
    道案内の機械の点は 25-04 で 1 つずつともる。まるロボは地図のすみ（東京の東の海の上）に立つ"""
    world("#B0D6EE", 0.45)                                                         # 試しの絵：0.9 では地図が白くかすんだ
    bpy.ops.object.light_add(type='SUN', rotation=(R(40), 0, R(25))); bpy.context.object.data.energy = 3.0
    plane(mat("sea_far", "#B0D6EE", rough=0.9), (0.0, 0.0, -0.05), (600.0, 600.0))   # 地図の板の外も海の色（試しの絵：板のはしが灰色に見えた）
    cx = ((MP["LON_A"] + MP["LON_B"]) / 2 - MP["LON0"]) * MP["KX"]; cy = ((MP["LAT_A"] + MP["LAT_B"]) / 2 - MP["LAT0"]) * MP["KY"]
    mp_, mb_ = tex_plane("jmap", os.path.join(TEX19, "japan_map.png"), (cx, cy, 0.0), 1.0, rot=(0, 0, 0))
    mp_.scale = ((MP["LON_B"] - MP["LON_A"]) * MP["KX"], (MP["LAT_B"] - MP["LAT_A"]) * MP["KY"], 1); mb_.inputs["Emission Strength"].default_value = 0.12
    P_ = MP["P"]; RV = MP["reveal"](s, e, wp)
    skym = glow_mat("route_sky", "#3FB8FF", 2.5); grm = glow_mat("route_ground", "#FFFFFF", 2.5)
    for m_, a_ in ((skym, 2.5), (grm, 2.5)): emit_key(m_, -100.0, a_)
    # 25-03：「最初と最後」で水色の弧 →「地面の下」で白い線を強く。24-07・25-06 は全部を強く
    t_f, t_g = wp("25-03", "最初と最後") - 0.1, wp("25-03", "地面の下") - 0.1
    for m_, tt in ((skym, t_f), (grm, t_g)):
        emit_key(m_, tt - 0.2, 2.5); emit_key(m_, tt + 0.3, 9.0); emit_key(m_, tt + 2.0, 9.0); emit_key(m_, tt + 2.6, 2.5)
    for tt in (wp("24-07", "長い道のり") - 0.3, s("25-06") + 0.2):
        for m_ in (skym, grm): emit_key(m_, tt - 0.3, 2.5); emit_key(m_, tt + 0.3, 7.0); emit_key(m_, tt + 1.8, 7.0); emit_key(m_, tt + 2.4, 2.5)
    Z = 0.35
    for a, b, kd in MP["SEGS"]:
        (xa, ya), (xb, yb) = P_[a][1], P_[b][1]
        ob = _bez_line("seg_%s_%s" % (a, b), [(xa, ya, Z + (1.2 if kd == "sky" else 0)), (xb, yb, Z + (1.2 if kd == "sky" else 0))],
                       0.22 if kd == "sky" else 0.32, skym if kd == "sky" else grm, lift=(2.5 if kd == "sky" else 0.0))
        t0, t1 = RV[(a, b)]
        cu = ob.data; cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=f(-100.0))
        cu.keyframe_insert("bevel_factor_end", frame=f(t0)); cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=f(t1))
        if (a, b) in ((MP["SEGS"][0][0], MP["SEGS"][0][1]), (MP["SEGS"][6][0], MP["SEGS"][6][1])): ev(t0, "swish", 0.15, "pt_" + b)   # 線がのびる音は、24-05・24-06 の始まりだけ（v10 の点検：短い線ごとに鳴らすと重なった）
    # 所の印（家・アンテナ・携帯の会社・道案内の機械・アプリの会社）。線がそこへ着いたら出る（はじめの家は、はじめから）
    t_at = {MP["SEGS"][0][0]: -100.0}
    for a, b, kd in MP["SEGS"]: t_at[b] = RV[(a, b)][1] - 0.05
    rtm = []
    for n_, (kd, (x, y)) in P_.items():
        e_ = empty((x, y, 0.0)); obs = []
        if kd == "home":
            obs.append(cube(mat("mhome", "#F2E6CE", rough=0.7), (0, 0, 0.6), (1.4, 1.4, 1.2), parent=e_))
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.15, depth=0.8, location=(0, 0, 1.6), rotation=(0, 0, R(45))); rf = bpy.context.object
            rf.data.materials.append(mat("mroof", "#C4544A", rough=0.6)); rf.parent = e_; obs.append(rf)
        elif kd == "ant":
            obs.append(cyl(mat("mant", "#C9CED6", rough=0.4, metal=0.5), (0, 0, 2.0), 0.14, 4.0, parent=e_, verts=12))
            obs.append(cube(mat("mantp", "#F4F6F8", rough=0.4), (0, 0, 4.1), (0.5, 0.5, 0.7), parent=e_))
        elif kd == "tel":
            obs.append(cube(mat("mtel", "#9AA6B4", rough=0.7), (0, 0, 1.2), (2.6, 2.6, 2.4), bevel=0.05, parent=e_))
        elif kd == "app":
            obs.append(cube(mat("mapp", "#5E6B7D", rough=0.7), (0, 0, 1.5), (3.8, 2.8, 3.0), bevel=0.05, parent=e_))
        elif kd == "rt":
            obs.append(cube(mat("mrt", "#2E3440", rough=0.5), (0, 0, 0.35), (1.4, 0.9, 0.7), bevel=0.04, parent=e_))
            lm = glow_mat("rtlamp_" + n_, "#5DF2C8", 0.6); rtm.append((n_, lm))
            obs.append(sphere(lm, (0, 0, 1.05), 0.55, parent=e_, seg=16))   # v10 の点検：0.32 では、1 つずつともるのが分からなかった
        for o in obs: hide_key(o, -100.0, True); hide_key(o, t_at[n_], False)
        if t_at[n_] > 0 and kd in ("tel", "app", "home"): ev(t_at[n_], "pi", 0.15, "pt_" + n_)   # 「ぴっ」は建物と家だけ（大阪の近くで 0.3 秒に 4 つ重なった）
        track("pt_" + n_, e_, 2.0)
    # 25-04：道案内の機械の点が、となりへ渡すように 1 つずつともる
    t4 = wp("25-04", "となりへ") - 0.2
    for k, (n_, lm) in enumerate(rtm):
        tk = t4 + k * 0.55
        emit_key(lm, -100.0, 0.6); emit_key(lm, tk, 0.6); emit_key(lm, tk + 0.15, 30.0); emit_key(lm, tk + 2.5, 30.0); emit_key(lm, tk + 3.2, 0.6)
        ev(tk, "pi", 0.15, "pt_" + n_)
    # 24-07：道のりのはしからはしまで光が走る。25-02：青緑の包みが道のりの上を走る
    rp = MP["route_pts"]()
    def run(ob, ta, tb):
        ts_ = [ta + k * (tb - ta) / 40 for k in range(41)]
        qs = [MP["along"](rp, (t - ta) / (tb - ta)) for t in ts_]
        fast_loc(ob, ts_, [q[0] for q in qs], [q[1] for q in qs], [Z + 0.9] * len(ts_))
        hide_key(ob, -100.0, True); hide_key(ob, ta, False); hide_key(ob, tb + 0.05, True)
    fl = sphere(glow_mat("runlight", "#FFFFFF", 14.0), (0, 0, 0), 0.8, seg=16)
    t7 = wp("24-07", "こんなに") - 0.1; run(fl, t7, t7 + 1.6); ev(t7, "shimmer", 0.3, "runlight"); track("runlight", fl, 0.0)
    pk, lid, tags = packet((0, 0, 0)); pk.scale = (3.2, 3.2, 3.2)   # v10 の点検：1.6 倍では引きの地図で見えなかった
    t2 = wp("25-02", "光の速さ") - 0.25; run(pk, t2, t2 + 2.4); ev(t2, "swish", 0.25, "packet"); PKO.append(pk); track("packet", pk, 0.8)   # 「光の速さの線で運んで」で走る（v10 の点検：「包み」で走り出すと、走る音が声に重なって継ぎ目の音に聞こえた）
    # まるロボ：地図のすみに立って、道のりを見る → 25-07 で足もとの線を見下ろして、うなずく
    rx, ry = MP["ROBOT"]
    M = MaruR((rx, ry, 0.0), face=0.0, s=2.0); track("maru", M.body, 1.2); track("maru_top", M.body, 1.6)       # 南（線の方）を向く
    M.at(s("25-01") + 0.4, look=12); M.at(e("25-06"), look=0)
    M.at(wp("25-07", "足もと") - 0.2, look=-28)
    M.nod(wp("25-07", "思い出して") + 0.2)
    return M


CUTS = [
    # 冒頭（A まるロボの部屋）。スマホは (0.6, 0.6)。まるロボは画面の上で窓（+x）を向く。顔を写すカメラは +x の側。ベッド（x 1.25〜・y −0.35 まで）の上にカメラを置かない
    ("A01", b_room, s("01-01") - 0.5, C((-0.8, -1.4, 1.4), (0.8, 0.6, 0.2), 24, (-0.7, -1.3, 1.35)), "A"),
    ("A01b", b_room, s("01-02"), C((-0.45, -0.6, 1.05), (0.55, 0.6, 0.12), 28), "A"),
    ("A01c", b_room, s("01-03"), C((0.6, -0.45, 1.35), (0.6, 0.45, 0.0), 28), "A"),
    ("A01d", b_room, s("01-04"), C((1.85, 0.15, 0.78), (0.62, 0.3, 0.12), 28), "A"),   # 通しの点検（v1g）：背中ばかりで顔が見えなかった（絵コンテ「顔が見える」）→ 窓の側から
    ("A01d2", b_room, s("01-05"), C((1.8, 0.4, 1.15), (0.72, 0.45, 0.05), 26), "A"),   # 通しの点検（v1g）：体で画面がかくれ、送った絵が見えなかった → 窓の側の上から、画面のやりとりと顔を一緒に
    ("A01e", b_room, s("01-06"), C((1.75, 0.0, 0.45), (0.8, 0.07, 0.22), 28), "A"),
    ("A02", b_room, s("02-01"), C((-0.8, -1.4, 1.4), (0.8, 0.6, 0.2), 24), "A"),
    ("A02b", b_room, s("02-02"), C((1.75, 0.1, 0.33), (0.8, 0.07, 0.25), 48), "A"),
    ("A02c", b_room, s("02-03"), C((0.0, -0.25, 0.62), (3.0, -0.3, 1.25), 26), "A"),
    ("A02d", b_room, s("02-04"), C((1.8, 0.4, 0.7), (0.8, 0.1, 0.25), 30), "A"),
    ("A02e", b_room, s("02-05"), C((-0.8, -1.4, 1.4), (0.8, 0.6, 0.2), 24, (-0.65, -1.25, 1.3)), "A"),
    ("A02e2", b_room, s("02-06"), C((-0.1, -0.75, 0.75), (0.8, 0.2, 0.2), 28), "A"),
    ("A02e3", b_room, s("02-07"), C((1.2, -0.8, 0.95), (0.7, 0.35, 0.15), 26), "A"),
    ("A02f", b_room, s("02-08"), C((0.15, -0.7, 0.95), (0.8, 0.1, 0.1), 30), "A"),
    ("A02g", b_room, s("02-09"), C((0.0, -0.45, 0.9), (0.0, 0.65, 0.0), 30, (0.0, -0.1, 0.35), (0.0, 0.75, 0.0)), "A"),
    ("A03", b_room, s("03-01"), C((1.78, 0.05, 0.38), (0.8, 0.07, 0.25), 29), "A"),
    ("A03b", b_room, s("03-03"), C((-0.8, -1.4, 1.4), (0.8, 0.6, 0.2), 24), "A"),
    ("A03b2", b_room, s("03-04"), C((1.2, -0.9, 0.9), (0.75, 0.25, 0.2), 28), "A"),
    ("A03b3", b_room, s("03-05"), C((0.0, -1.05, 0.55), (0.8, 0.1, 0.25), 30, (0.15, -0.95, 0.55)), "A"),
    ("A03c", b_room, s("03-06"), None, "A"),
    # 1章（B スマホの中）
    ("B04", None, s("04-01") - 0.6, C((1.6, -3.4, 0.7), (0.0, 6.0, 2.2), 22, (1.5, -3.0, 0.8)), "B"),   # 通しの点検：スタンプの板がまるロボの頭のすぐ上に重なり、帽子に見えた → 横へ
    ("B04b", None, s("04-02"), C((3.2, -0.6, 1.5), (0.0, 1.4, 1.1), 26), "B"),
    ("B04c", None, s("04-03"), C((1.3, 0.6, 1.0), (0.0, -0.6, 0.7), 30), "B"),
    ("B04d", None, s("04-04"), C((-2.6, 1.6, 3.0), (0.0, 7.5, 0.8), 26, (-2.3, 2.0, 3.0)), "B"),
    ("B04e", None, s("04-05"), C((-1.6, -1.0, 1.5), (0.0, 1.6, 1.2), 28), "B"),
    ("B04e2", None, s("04-06"), C((-4.6, 3.0, 2.0), (0.0, 7.5, 1.0), 26), "B"),
    ("B04e3", None, s("04-07"), C((1.6, 0.9, 1.2), (0.0, -0.4, 0.8), 28), "B"),
    ("B04e4", None, s("04-08"), C((0.0, -3.0, 6.5), (0.0, 4.0, 0.0), 24, (0.6, -2.6, 6.2)), "B"),
    ("B04e5", None, s("04-09"), C((-2.2, 0.4, 1.6), (0.0, 1.6, 1.25), 30), "B"),
    ("B04f", None, s("04-10"), C((-3.2, -3.2, 1.7), (-1.0, 1.6, 1.25), 30, (2.8, -3.2, 1.7), (1.2, 1.6, 1.25), d=6.0), "B"),   # 点検（camdist）：y −1.2 ではまるロボのすぐ横（0.88 m）を通った
    ("B04f2", None, s("04-11"), C((0.0, -2.8, 2.6), (0.0, 1.6, 1.0), 26), "B"),
    ("B04g", None, s("04-12"), C((-1.3, 0.6, 1.0), (0.0, -0.6, 0.7), 30), "B"),
    ("B05", None, s("05-01"), C((2.6, -1.6, 1.3), (0.0, 1.2, 1.0), 26), "B"),
    ("B05a", None, s("05-02"), C((-1.9, -0.9, 2.5), (0.0, 1.55, 0.75), 28), "B"),   # v2：開いた口に粒が入るのが見えるよう、上から見下ろす
    ("B05b", None, s("05-03"), C((-1.2, -0.9, 1.2), (0.6, 1.0, 0.55), 28), "B"),   # 試しの絵：横からでは、まるロボの体が画面をふさいだ → 左前から
    ("B05c", None, s("05-05"), C((2.8, -2.8, 2.6), (0.5, 1.5, 0.4), 26), "B"),
    ("B05d", None, s("05-06"), C((-0.35, -0.6, 0.7), (0.0, 1.1, 0.5), 30), "B"),
    ("B05e", None, s("06-01"), C((-0.9, -0.4, 0.9), (0.0, 1.1, 0.5), 30), "B"),
    ("B05f", None, s("06-02"), C((-0.6, 0.0, 0.6), (-0.3, 1.1, 0.5), 36), "B"),
    ("B05f2", None, s("06-03"), C((-1.9, -1.6, 1.7), (0.5, 1.1, 0.5), 26), "B"),
    ("B05g", None, s("06-04"), C((-2.0, 0.0, 1.6), (0.3, 1.3, 0.5), 28), "B"),
    ("B05h", None, s("06-05"), C((-2.6, -2.2, 2.6), (0.0, 1.4, 0.5), 24), "B"),
    ("B06", None, s("06-06"), C((0.0, -0.1, 0.6), (0.0, 1.1, 0.5), 36), "B"),
    ("B06a", None, s("06-07"), C((-0.8, -1.5, 1.3), (0.6, 1.0, 0.5), 28), "B"),
    ("B06a2", None, s("06-08"), C((-2.2, -1.9, 1.6), (0.0, 1.4, 0.5), 26), "B"),
    ("B06a3", None, s("06-09"), C((0.45, -0.1, 0.6), (0.3, 1.1, 0.5), 36), "B"),
    ("B06b", None, s("06-10"), C((1.25, 2.1, 1.0), (1.25, 0.6, 0.7), 30), "B"),   # 包みの右うしろから、まるロボの顔
    ("B06c", None, s("06-11"), C((0.45, -0.1, 0.6), (0.3, 1.1, 0.5), 42), "B"),
    ("B06d", None, s("06-12"), C((2.4, -1.9, 1.6), (0.2, 1.4, 0.5), 26), "B"),
    ("B07", None, s("07-01"), C((-1.4, -0.6, 1.6), (0.0, 1.6, 0.5), 30), "B"),
    ("B07a", None, s("07-02"), C((-1.8, 0.4, 2.2), (0.0, 1.6, 0.5), 28), "B"),
    ("B07a2", None, s("07-03"), C((-1.9, 0.0, 1.2), (0.6, 1.05, 0.62), 28), "B"),   # 通しの点検（v1d）：体が画面の半分をふさぎ、顔が端で切れた → 前から、包みと顔を一緒に
    ("B07a3", None, s("07-04"), C((-1.3, -0.5, 0.75), (0.0, 1.5, 0.3), 30), "B"),   # 通しの点検：上からでは中の粒が見えなかった → 横から
    ("B07b", None, s("07-05"), C((-3.4, -1.4, 2.2), (0.1, 1.5, 1.4), 26), "B"),   # 通しの点検：乗ったあと頭が画面の上で切れた → 上へ向ける
    ("B08", None, s("08-01"), None, "B"),
    # 1章（C 空）
    ("C08", None, s("08-02") + 0.4, None, "C"),
    ("C08a", None, s("08-03"), None, "C"),
    ("C08b", None, s("08-04"), None, "C"),
    ("C08c", None, s("08-05"), C((PAD[0] - 24.0, PAD[1] - 10.0, ANT_H + 9.0), (ANT[0], ANT[1], ANT_H + 4.0), 30), "C"),
    ("C08d", None, s("08-06"), C((PAD[0] - 9.0, PAD[1] - 9.0, ANT_H + 5.0), (PAD[0], PAD[1], ANT_H + 1.2), 28), "C"),
    ("C08e", None, s("08-07"), C((ANT[0] - 60.0, ANT[1] - 120.0, 120.0), (ANT[0] * 0.5, ANT[1] * 0.5, 0.0), 26), "C"),
    ("C08f", None, s("08-09") - 0.3, C((PAD[0] - 5.5, PAD[1] - 5.0, ANT_H + 2.4), (PAD[0] - 1.3, PAD[1] - 0.4, ANT_H + 0.8), 30), "C"),
    ("C08g", None, s("08-10"), C((PAD[0] - 5.5, PAD[1] + 2.0, ANT_H + 2.2), (ANT[0], ANT[1], ANT_H + 0.3), 30), "C"),
    # 2章（D 柱の中 → 地面の下 → ガラスの線の寄り）
    ("D09", None, s("09-01"), None, "D"),
    ("D09c", None, s("09-03"), C((-5.5, -10.0, D_FLOOR + 4.5), (2.0, 0.0, D_FLOOR + 1.6), 22), "D"),
    ("D09d", None, s("09-04"), CA(s("09-04") + 0.2, e("09-04") + 0.3, (-0.5, -8.5, PIPE_C[1] + 0.6), (PIPE_C[0], -1.0, PIPE_C[1]), 26, (PIPE_C[0], -2.4, PIPE_C[1] + 0.05), (PIPE_C[0], -1.0, PIPE_C[1]), 40), "D"),
    ("D09e", None, s("09-05"), C((CLOSE[0] - 6.0, -7.0, 2.6), (CLOSE[0] + 1.0, -0.6, 0.8), 28), "D"),   # まるロボは -x・-y を向く → 顔の側から
    ("D09f", None, s("09-06"), C((CLOSE[0] - 5.5, -6.0, 5.2), (CLOSE[0] + 1.5, 0.3, 0.9), 24), "D"),
    ("D09g", None, s("09-07"), C((CLOSE[0] - 2.0, -3.0, 7.0), (CLOSE[0] + 3.0, 1.0, 0.9), 30), "D"),
    ("D09h", None, s("09-08"), C((CLOSE[0] - 4.5, -5.0, 2.4), (CLOSE[0] + 1.0, -0.2, 1.0), 28), "D"),
    ("D09i", None, s("09-09"), C((CLOSE[0] - 3.4, -6.4, 2.0), (CLOSE[0] + 0.6, -2.0, 1.1), 30), "D"),
    ("D09j", None, s("09-13"), C((CLOSE[0] - 5.0, -4.0, 4.0), (CLOSE[0] + 4.0, 0.0, 0.8), 24), "D"),
    ("D09k", None, s("09-14"), C((CLOSE[0] - 3.4, -6.4, 2.0), (CLOSE[0] + 0.6, -2.0, 1.1), 30), "D"),
    ("D10", None, s("10-01"), C((CLOSE[0] + 4.0, -6.5, 3.0), (CLOSE[0] - 7.0, -0.8, 0.8), 26), "D"),
    # 3章（E ガラスの線の中 → F 携帯の会社の建物）
    ("E10", None, s("10-01") + 1.6, None, "E"),
    ("E10b", None, s("10-03"), None, "E"),
    ("E10c", None, s("10-04"), None, "E"),
    ("E10d", None, s("10-07"), None, "E"),
    ("F11", None, s("11-01"), C((112.0, -34.0, 12.0), (160.0, 0.0, 0.0), 28), "E"),
    ("F11b", None, s("11-02"), C((BX0 + 2.0, -3.4, 4.8), (BX0 + 28.0, 0.0, -0.8), 22), "E"),
    ("F11c", None, s("11-03"), None, "E"),
    ("F11d", None, s("11-04"), C((BX1 - 14.0, -3.4, 3.4), (BX1 - 8.0, 0.0, 0.4), 26), "E"),
    # 4章（F 光の線の分かれ道）
    ("G12", None, s("12-01"), C((-12.0, -18.0, 11.0), (16.0, 2.0, 0.0), 26, (-8.0, -17.0, 10.0)), "F"),
    ("G12b", None, s("12-02"), C((3.0, -9.5, 3.4), (11.0, -1.4, 0.9), 26), "F"),
    ("G12c", None, s("12-04"), C((6.4, -6.2, 2.4), (9.6, -1.2, 0.9), 30), "F"),
    ("G12e", None, s("12-06"), C((2.0, -14.0, 9.0), (18.0, 1.0, 0.0), 24), "F"),
    ("G12h", None, s("12-09"), C((31.0, -10.0, 3.4), (39.0, -1.5, 0.8), 26), "F"),
    ("G13", None, s("13-01"), C((34.8, -7.2, 3.8), (38.4, -2.2, 1.3), 28), "F"),
    ("G13b", None, wp("13-03", "地図には") - 0.15, C((39.4, -4.6, 5.2), (40.0, -2.7, 1.4), 32), "F"),   # 地図の寄りは「あれ？」のあと（v4 の点検：寄りの間に「？」が出て、まるロボが映らなかった）
    ("G13c", None, s("13-04"), None, "F"),
    ("G13d", None, s("13-05") + 1.0, C((82.6, -7.2, 3.8), (86.4, -2.2, 1.3), 28), "F"),
    ("G13e", None, s("13-06"), C((85.3, -5.6, 2.0), (86.6, 0.0, 1.35), 32), "F"),
    ("G13f", None, s("13-09"), None, "F"),   # v4 の点検：高い所からの引きでは、まるロボとランプが小さく見えなかった → 包みを追う
    ("G14", None, s("14-01"), C((111.0, -8.5, 3.4), (123.0, -0.5, 0.8), 26), "F"),
    ("G14b", None, s("14-03"), C((133.5, -7.5, 2.8), (124.0, 0.0, 0.8), 26), "F"),
    ("G14c", None, s("14-05"), None, "F"),
    ("G14d", None, s("14-06"), C((118.0, -11.0, 4.5), (126.0, 0.0, 0.8), 26), "F"),
    ("G14e", None, s("14-11"), None, "F"),
    ("G14f", None, s("14-12"), C((118.0, -11.0, 4.5), (126.0, 0.0, 0.8), 26), "F"),
    # 5章（G アプリの会社の建物）。1 つ目のカットの始まりは e("14-16") + 0.75：4章の最後のカット G14f の終わり（PC で本番を描いている範囲）を変えないため
    ("H15", None, e("14-16") + 0.75, None, "G"),
    ("H15b", None, wp("15-01", "ひときわ") - 0.2, C((-32.0, -34.0, 14.0), (2.0, 0.0, 4.0), 24), "G"),
    ("H15c", None, s("15-02"), C((6.0, -7.0, 1.2), (14.0, 6.0, 4.0), 22), "G"),
    ("H15d", None, s("15-03"), C((8.4, -4.6, 2.2), (10.0, 0.0, 1.3), 30), "G"),
    ("H15e", None, s("15-04"), C((10.6, -3.6, 1.9), (10.0, 0.0, 1.6), 34), "G"),
    ("H15f", None, s("15-05"), C((25.0, -9.5, 3.6), (31.0, 1.5, 2.2), 26), "G"),
    ("H15g", None, s("15-07"), C((31.6, -2.9, 1.5), (31.0, 2.2, 1.0), 30), "G"),
    ("H15h", None, s("15-08"), C((29.0, -13.0, 3.6), (42.0, 1.0, 1.2), 22), "G"),   # 点検：包みを追うと出口のかべの中をカメラが通った → 中から。v6 の 1 秒ごとの一覧：出口だけで 3 秒包みが映らなかった → 箱から出る所から出口まで入る広さ
    ("H16", None, s("16-01"), C((2.0, -12.0, 6.0), (12.0, 8.0, 3.0), 24), "G"),
    ("H16b", None, s("16-03"), C((31.6, -4.4, 2.5), (31.0, 2.2, 1.7), 30), "G"),   # v6 の一覧：頭が画面の上で切れた → 引いて上へ
    ("H16c", None, s("16-05"), C((71.0, -13.0, 6.5), (60.5, 0.0, 2.0), 28), "G"),
    ("H17", None, s("17-01"), None, "G"),
    ("H17b", None, s("17-02"), None, "G"),
    ("H17c", None, s("17-03"), None, "G"),
    ("H17d", None, s("17-05"), None, "G"),
    ("H17e", None, s("17-06"), None, "G"),
    # 6章（H 写真の包みの大行列）。1 つ目のカットの始まりは e("17-07") + 0.75：5章の最後のカット H17e の範囲を v6 と同じにするため
    ("I18", None, e("17-07") + 0.75, None, "H"),
    ("I18b", None, s("18-02"), None, "H"),
    ("I18c", None, s("18-03"), None, "H"),
    ("I18d", None, s("18-04"), None, "H"),
    ("I18e", None, s("18-05"), None, "H"),
    ("I18e2", None, s("18-06"), None, "H"),
    ("I18f", None, s("18-07"), None, "H"),
    ("I18g", None, s("18-08"), None, "H"),
    ("I18g2", None, s("18-09"), None, "H"),
    ("I18h", None, s("18-10"), None, "H"),
    ("J19", None, s("19-01"), C((WVX["XF"] - 14.0, -16.0, 14.0), (WVX["XF"] + 6.0, 2.0, 0.0), 24), "H"),
    ("J19b", None, s("19-02"), None, "H"),   # v7 の 1 秒ごとの一覧：包みのうしろから写すと、門の柱が左に大きく入った → 包みの前から
    ("J19c", None, s("19-03"), C(((WVX["XF"] + WVX["XM"]) / 2, 0.4, 34.0), ((WVX["XF"] + WVX["XM"]) / 2, 0.5, 0.0), 40), "H"),   # v7 の 390px の点検：機械が字幕のすぐ上 → 絵を上げる
    ("J19c2", None, s("19-04"), C((WVX["XM"] + 9.0, -11.0, 15.0), (WVX["XF"] + 9.0, 2.5, 0.0), 26), "H"),   # 門のうしろの高い所から、2 本の道と分かれ道
    ("J19c3", None, s("19-05"), C((WVX["XM"] + 7.0, -9.0, 5.5), (WVX["XM"] - 5.0, 2.5, 0.8), 26), "H"),     # 門をくぐる所（行列の包みがあとから着く）
    ("J19d", None, s("19-06"), None, "H"),
    # 7章（I 光の線の管 → J 友だちの町 → K 友だちのスマホの中）。1 つ目のカットの始まりは e("19-06") + 0.75：6章の最後のカット J19d の範囲を v8 と同じにするため
    ("K20", None, e("19-06") + 0.75, None, "I"),   # v9 の点検：包みを追う横のカメラが管の壁の外へ出入りし、輪が白い帯になって一瞬映った → 3章と同じく管の中で前後だけ追う
    ("K20b", None, s("20-02"), None, "J"),
    ("K20b1", None, wp("20-02", "建物"), C((FT["FT_B1"] + 6.0, -9.0, 3.0), (FT["FT_B1"], 0.0, 1.5), 24), "J"),   # v9 の点検：追うカメラでは、包みが建物の中にいる間、壁だけが映った → 出口の外で待って、出てくる所を見せる
    ("K20b2", None, wp("20-02", "アンテナ") - 0.8, CA(wp("20-02", "アンテナ") - 0.6, e("20-02") - 0.2, (FT["FT_T"][0] - 9.0, -12.0, 2.0), (FT["FT_T"][0], 0.0, 1.5), 30, (FT["FT_T"][0] - 9.0, -12.0, FT["FT_H"] + 1.0), (FT["FT_T"][0], 0.0, FT["FT_H"] + 0.5)), "J"),   # 塔を上る包みと一緒に上がる（v9 の点検：塔ぜんぶの引きでは、包みが小さくて見えなかった）
    ("K20c", None, s("20-03"), C((FT["FT_PAD"][0] - 6.5, -5.5, FT["FT_H"] + 3.2), (FT["FT_PAD"][0] + 6.0, 4.0, FT["FT_H"] + 0.8), 26), "J"),
    ("K20d", None, s("20-04"), C((FT["FT_PAD"][0] + 1.0, -3.6, FT["FT_H"] + 2.2), (FT["FT_PAD"][0], 0.0, FT["FT_H"] + 1.3), 32), "J"),
    ("K20e", None, s("20-05"), None, "J"),
    ("K20f", None, s("20-06"), C((FT["FT_WIN"][0] - 12.0, FT["FT_WIN"][1] - 9.0, 5.0), (FT["FT_WIN"][0], FT["FT_WIN"][1], 3.0), 28, loc1=(FT["FT_WIN"][0] - 8.0, FT["FT_WIN"][1] - 6.0, 3.8)), "J"),   # 窓へゆっくり寄る（家の中のスマホに着く所は 2D の小窓）
    ("L21", None, s("21-01"), C((FT["TPK"][0] + 3.0, FT["TPK"][1] - 5.5, 3.2), (FT["TPK"][0], FT["TPK"][1], 1.2), 28), "K"),
    ("L21b", None, s("21-02"), C((FT["TPK"][0] + 1.5, FT["TPK"][1] - 6.5, 2.6), (FT["TPK"][0], FT["TPK"][1] - 0.5, 1.4), 28), "K"),
    ("L21c", None, s("21-03"), C((FT["TPK"][0], FT["TPK"][1] - 5.0, 2.6), (FT["TPK"][0], FT["TPK"][1], 2.2), 30), "K"),
    ("L21d", None, s("21-04"), C((FT["TPK"][0] + 3.6, FT["TPK"][1] - 4.6, 2.4), (FT["TPK"][0] + 0.8, FT["TPK"][1], 1.4), 26), "K"),
    ("L21e", None, wp("21-04", "スタンプ") - 0.3, C((FT["TPK"][0] - 3.0, FT["TPK"][1] - 4.0, 3.4), (FT["TPK"][0], FT["TPK"][1], 2.0), 26), "K"),   # 8 秒をこえないように「スタンプの 0.2 秒の旅は」で分ける
    ("M22", None, s("22-01"), C((-4.5, -8.5, 5.0), (4.5, 2.0, 3.5), 20), "K"),     # v9 の点検：包みが着く所を、ますの右どなりへ移した（カメラも右へ）
    ("M22a2", None, wp("22-01", "包みの数") - 0.3, C((15.5, -7.0, 5.5), (5.5, 2.0, 2.0), 24), "K"),   # 8 秒をこえないように分ける
    ("M22b", None, s("22-02"), C((8.6, -7.5, 7.5), (7.0, 1.2, 0.0), 26), "K"),
    ("M22c", None, s("22-03"), C((8.6, -4.0, 0.9), (8.6, -1.4, 0.5), 30, loc1=(9.0, -6.5, 3.0), tgt1=(8.2, 0.5, 0.5), lens1=26), "K"),
    ("M22c2", None, wp("22-03", "出発") - 0.3, C((6.6, -4.5, 11.0), (6.6, 1.2, 0.0), 24), "K"),   # 番号の札は、全部が入る高い所から（v9 の点検：近い横からでは札どうしが重なった）
    ("M22d", None, s("22-04"), C((7.13, 0.65, 11.9), (7.13, 0.75, 0.0), 24, loc1=(6.9, 0.65, 11.4), tgt1=(6.9, 0.75, 0.0)), "K"),   # 真上から、ますと着いた所の両方（札が時計・地図にかからないよう左寄せ）。8 秒になるので、ゆっくり寄る
    ("M22e", None, s("22-05"), C((2.6, 1.0, 9.5), (2.6, 1.1, 0.0), 24), "K"),   # 並んだますを真上から（v9 の点検：ななめでは番号の札が重なった）。22-06 のすき間もこのまま見せる
    ("M22g", None, s("22-07"), C((0.6, -4.2, 2.6), (1.4, 0.8, 0.7), 26), "K"),   # 試しの絵：まるロボが左で切れた
    ("M22h", None, s("22-08"), C((-3.6, -2.6, 1.5), (-0.2, 1.4, 0.8), 30), "K"),   # v9 の点検：まるロボの頭が下で半分切れた
    ("M22i", None, s("22-09"), C((-4.0, -6.5, 3.0), (2.0, 3.5, 5.0), 22), "K"),
    ("M22j", None, s("22-10"), C((2.9, 2.2, 11.0), (2.9, 2.3, 0.0), 24), "K"),
    ("M22k", None, s("22-11"), C((-2.5, -4.0, 5.5), (2.9, 1.6, 0.4), 26), "K"),
    ("M22l", None, s("22-12"), C((-2.6, -2.6, 2.0), (0.8, 1.6, 0.8), 28), "K"),
    ("M22m", None, s("22-13"), C((7.5, -4.5, 6.5), (2.4, 1.6, 0.0), 26), "K"),
    ("N23", None, s("23-01"), C((-2.0, -5.0, 1.0), (0.0, 5.0, 5.3), 14), "K"),     # まるロボの頭が下、友だちの顔が上に入る見上げ（試しの絵：頭も顔も入らなかった → ガラス 6 m・顔 10 m に下げた（23 の 1 秒前まで隠す））
    ("N23b", None, s("23-02"), C((-1.2, -1.2, 1.4), (0.7, 6.0, 9.0), 20), "K"),
    ("N23c", None, s("23-03"), C((-2.8, -4.6, 0.8), (0.2, 5.0, 4.8), 15), "K"),   # v9 の点検：まるロボがうなずく所が画面の外だった → 一歩引いて、まるロボと友だちの顔を一緒に
    # 8章：冒頭と同じ部屋・同じカメラ → 送って一瞬で既読 → 窓へ引いて、地図の上へ上がる
    ("O24", None, e("23-03") + 0.75, C((-0.8, -1.4, 1.4), (0.8, 0.6, 0.2), 24, (-0.7, -1.3, 1.35)), "L"),
    ("O24b", None, s("24-02"), C((1.8, 0.4, 1.15), (0.72, 0.45, 0.05), 26), "L"),
    ("O24c", None, s("24-04"), CA(s("24-04"), s("24-04") + 1.5, (0.2, -0.9, 1.4), (3.0, -0.2, 1.5), 26, (2.9, -0.2, 1.5), (8.0, -0.2, 2.0)), "L"),
    ("P24", None, s("24-04") + 1.2, CA(s("24-04") + 1.2, s("24-05") + 0.4, (24.3, -1.8, 4.0), (24.3, 2.8, 0.5), 24, (21.0, -30.0, 46.0), (15.0, -6.0, 0.0)), "M"),
    ("P24b", None, s("24-05"), C((21.0, -26.0, 46.0), (16.0, -2.0, 0.0), 24, loc1=(18.0, -34.0, 44.0), tgt1=(13.0, -7.0, 0.0)), "M"),   # 仙台が右上の時計の所に入らないように（v10 の点検）
    ("P24c", None, s("24-06"), C((12.0, -50.0, 38.0), (7.5, -12.0, 0.0), 24), "M"),
    ("P24d", None, s("24-07"), C((8.0, -48.0, 42.0), (7.5, -9.0, 0.0), 24, loc1=(2.0, -46.0, 44.0)), "M"),
    # まとめ：地図の道のりを、文ごとに向きを変えて見る（8 秒をこえない）→ 最後はまるロボへ寄る
    ("P25", None, s("25-01"), C((-22.0, -48.0, 40.0), (7.0, -9.0, 0.0), 24, loc1=(-12.0, -52.0, 42.0)), "M"),   # 試しの絵：低いと、地図の板のはしの海の境目が見えた
    ("P25b", None, s("25-02"), C((35.0, -40.0, 26.0), (7.0, -9.0, 0.0), 24, loc1=(40.0, -30.0, 28.0)), "M"),
    ("P25c", None, s("25-03"), C((8.0, -48.0, 42.0), (7.5, -9.0, 0.0), 24), "M"),
    ("P25d", None, s("25-04"), C((30.0, -35.0, 24.0), (12.0, -12.0, 0.0), 26, loc1=(25.0, -40.0, 26.0)), "M"),
    ("P25d2", None, wp("25-04", "それでも") - 0.3, C((26.0, -10.0, 30.0), (12.0, -12.0, 0.0), 26, loc1=(28.0, -16.0, 30.0)), "M"),   # 8 秒をこえないように「それでも」で分ける（機械の点が 1 つずつともる所は、横から）
    ("P25e", None, s("25-05"), C((-18.0, -52.0, 40.0), (5.0, -12.0, 0.0), 24), "M"),
    ("P25f", None, s("25-06"), C((8.0, -48.0, 42.0), (7.5, -9.0, 0.0), 24, loc1=(8.0, -44.0, 38.0)), "M"),
    ("P25g", None, s("25-07"), CA(s("25-07"), s("25-07") + 3.0, (8.0, -40.0, 25.0), (7.3, -14.4, 0.0), 24, (8.6, -26.0, 9.5), (7.3, -16.8, 0.4)), "M"),   # 足もとの線（手前）と、その向こうのまるロボを一緒に（v10 の点検：線が画面の下のはしだった）   # まるロボの前（南）から寄る
]
STAGE = {"A": b_room, "B": b_inside, "C": b_sky, "D": b_down, "E": b_glass, "F": b_route, "G": b_app, "H": b_wave, "I": b_ftube, "J": b_ftown, "K": b_fphone, "L": b_room2, "M": b_map}


def _follow_pk(dx, dy, dz, lens=30, tx=0.0, ty=0.0, tz=0.3):
    """包みを追うカメラ（包みの名前で探す）"""
    def mk(t0):
        c = cam_follow(PKO[0], (dx, dy, dz), tz, lens); c.data.dof.aperture_fstop = 64.0
        return c
    return mk


def _cam_dive(t0):
    """03-06〜03-07：送信のボタンのまるロボを前から → 小さくなる → 画面へ寄り続けて白い光の中へ"""
    a = s("03-07") + 0.3; b = e("03-07") + 0.6
    # 通しの点検（v1g）：はじめは背中で、顔が見えなかった → 窓の側の斜め前から始めて、画面へ寄る
    return cam((1.85, 0.15, 0.65), (0.8, 0.12, 0.14), 30, a, b, (0.62, -0.1, 0.16), (0.6, 0.3, 0.05), 40)   # 通しの点検（v1i）：小さくなる中心を足もとにしたら、寄る道がまるロボを通りぬけた → 20 cm 横へ


def _cam_up(t0):
    """08-01〜08-02：包みと一緒に上がり、光る出口の白へ"""
    # 通しの点検（v1b）：カメラが包みより先に上を向き、約 1 秒、何も映らない暗い画面になった → 包みの上がる 0.9 m に合わせて上げる
    c, tg = cam((2.4, -1.6, 1.5), (0.0, 1.6, 1.1), 26, s("08-01") + 0.2, s("08-02") + 0.4, (2.6, -1.8, 2.5), (0.0, 1.7, 2.2), 26)
    return c, tg


def _cam_fly(t0):
    """08-02〜08-03：窓の外へ飛び出す包みの横を一緒に飛ぶ（追う）"""
    return _follow_pk(-4.0, -6.0, 1.6, 26)(t0)


def _cam_side(t0):
    return _follow_pk(5.5, -1.0, 2.2, 24, tz=0.6)(t0)


def _cam_brace(t0):
    return _follow_pk(2.1, -3.4, 1.45, 30, tz=1.5)(t0)   # 通しの点検（v1c）：顔が画面の上で切れた → 少し引いて上へ



def _follow_x(dx, dz, lens=22, ahead=4.0, look_dz=-0.2):
    """包みの x だけを追うカメラ（y・z は動かない。管の中で、包みが右・左へはね返るのが見える）"""
    def mk(t0):
        hold = empty((0, 0, 0)); con = hold.constraints.new('COPY_LOCATION'); con.target = PKO[0]; con.use_y = False; con.use_z = False
        bpy.ops.object.camera_add(location=(dx, 0.0, dz)); c = bpy.context.object; c.data.lens = lens; c.parent = hold
        tg = empty((ahead, 0.0, look_dz)); tg.parent = hold
        tt = c.constraints.new('TRACK_TO'); tt.target = tg; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
        bpy.context.scene.camera = c; c.data.dof.use_dof = False
        return c
    return mk


def _e_stop(dx, dy, dz, tdx, tdy, tdz, lens):
    """包みが止まっている所（10-04〜10-11）を、決まった場所から写す"""
    def mk(t0):
        p = PKO[0].matrix_world.translation if False else None
        bpy.context.scene.frame_set(f(s("10-05")))
        q = PKO[0].matrix_world.translation.copy()
        return cam((q.x + dx, q.y + dy, q.z + dz), (q.x + tdx, q.y + tdy, q.z + tdz), lens)
    return mk

CUTS = [(n, STAGE[p], t, {"A03c": _cam_dive, "B08": _cam_up, "C08": _cam_fly, "C08a": _cam_side, "C08b": _cam_brace, "D09": _follow_pk(2.3, -2.2, 0.3, 18, tz=1.3), "E10": _follow_x(-5.5, 1.7), "E10b": _follow_pk(3.0, -0.9, 1.0, 24, tz=1.3), "E10c": _e_stop(3.2, -1.4, 1.5, 0.0, 0.0, 1.3, 28), "E10d": _e_stop(-1.6, -1.9, 2.0, 6.0, 0.9, 0.6, 24), "F11c": _follow_pk(-4.5, -2.3, 1.6, 26, tz=0.8), "G13c": _follow_pk(-3.0, -6.5, 3.2, 26, tz=1.0), "G13f": _follow_pk(-5.0, -9.0, 4.5, 26, tz=1.0), "G14c": _follow_pk(-2.5, -4.6, 1.0, 28, tz=1.5), "H15": _follow_pk(-6.0, -9.0, 6.5, 26, tz=1.0), "H17": _follow_pk(4.0, -8.0, 3.0, 26, tz=1.0), "H17b": _follow_pk(1.2, -3.2, 1.6, 32, tz=1.4), "H17c": _follow_pk(0.8, -2.2, 3.0, 32, tz=1.0), "H17d": _follow_pk(0.6, -3.4, 1.7, 34, tz=1.5), "H17e": _follow_pk(4.0, -8.0, 6.0, 26, tz=1.0), "G14e": _follow_pk(-2.5, -4.6, 1.0, 28, tz=1.5), "I18": _follow_pk(4.5, -2.2, 1.8, 28, tz=1.2), "I18b": _follow_pk(2.4, -1.4, 2.5, 24, tz=1.0), "I18c": _follow_pk(2.0, -9.0, 3.5, 24, tz=0.8), "I18d": _follow_pk(-2.6, -2.0, 1.9, 32, tz=1.4), "I18e": _follow_pk(-6.0, -12.0, 9.0, 24, tz=0.5), "I18e2": _follow_pk(-3.5, -6.0, 2.2, 26, tz=0.8), "I18f": _follow_pk(-5.0, -4.2, 2.2, 26, tz=1.0), "I18g2": _follow_pk(-4.5, -3.0, 3.2, 26, tz=1.0), "I18g": _follow_pk(6.0, -5.0, 7.0, 22, tz=0.0), "I18h": _follow_pk(-1.0, -3.6, 3.0, 28, tz=1.6), "J19b": _follow_pk(3.0, -3.4, 2.2, 30, tz=1.4), "J19d": _follow_pk(2.6, -2.2, 1.9, 32, tz=1.4), "K20": _follow_x(-5.5, 0.9, 22, 4.0, -0.6), "K20b": _follow_pk(-9.0, -13.0, 6.0, 26, tz=1.5), "K20e": _follow_pk(-9.0, -8.0, 4.0, 26, tz=1.0)}.get(n, cm), p) for (n, _f, t, cm, p) in CUTS]
END_T = e("25-07") + 1.5
CUTS.sort(key=lambda c: c[2])
CLIPS = {}
for i, (nm, fn, tc, cm, par) in enumerate(CUTS):
    t0 = max(0.0, tc - 0.1)
    t1 = (CUTS[i + 1][2] + 0.75) if i + 1 < len(CUTS) else END_T
    CLIPS[nm] = (fn, t0, t1, cm, par)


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
            print("MARU_LATE", json.dumps(MARU_LATE, ensure_ascii=False)); sys.exit(0)
        bake_maru(t0, t1)
        if par == "A": shrink_after_bake(M_)
        c_ = cm(t0) if cm is not None else None
        cobj = c_[0] if isinstance(c_, tuple) else c_
        if cobj is not None:
            bpy.context.scene.camera = cobj
            if par == "B" and CLIPNAME == "B04": white_in(cobj, t0 + 0.1, 0.7)
            if par == "C" and CLIPNAME == "C08": white_in(cobj, t0 + 0.05, 0.7)
            if par == "E" and CLIPNAME == "E10": white_in(cobj, t0 + 0.05, 0.7)
        FRS = tuple(int(x) for x in _opt("--frames", 2, ())) or None
        render_clip(CLIPNAME, t0, t1, OUTDIR, SAMPLES, RES, 1 if FRS else STEP, fr=FRS, stills=STILLS or None)
