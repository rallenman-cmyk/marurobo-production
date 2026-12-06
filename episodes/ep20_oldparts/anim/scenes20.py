# 20本目（80 年前の部品でスマホ）：3D の場面を声の時刻に合わせて動かして描く（19本目の scenes19.py と同じ作り方）
# blender -b --factory-startup --python scenes20.py -- <クリップ> <出力フォルダ> [--samples 4] [--res 480 270] [--step 3] [--stills 秒,秒] [--track]
#   舞台：A＝暗い所のスマホ（b_dark）／A2＝スマホの中（b_in。基板と頭脳）／B＝白い床（b_floor。1章〜2章）
#   舞台の組み立て（b_*）は、その舞台の動きを全部作り、カメラだけをクリップごとに選ぶ。絵コンテ表：../絵コンテ_v1.md
#   決まり：3D の中に字を書かない／まるロボは喋らない・本物の体を marumotion の予定で動かす（maru17.py）／動きは言い終えてから
#   時刻・数・置き場所は plan20.py（2D の札 overlays20.py と同じ物を読む）
#   この版は冒頭〜2章（S01〜S07）。§2.6：章ごとに動く下書きで OK をもらう
import os, sys, math, json, random
KIT_HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv[sys.argv.index("--") + 1:]
import bpy
import mathutils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
TEX = os.environ.get("TEX17") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex17")
TEX20 = os.environ.get("TEX20") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex20")
_K20 = KIT_HERE
KIT_HERE = os.path.join(_K20, "..", "..", "ep06_haizen", "anim")
exec(open(os.path.join(KIT_HERE, "kit.py"), encoding="utf-8").read())      # 材質・形・光・カメラ（3本目 → 6本目の部品）
KIT_HERE = _K20
_K7 = KIT_HERE
exec(open(os.path.join(KIT_HERE, "..", "..", "ep06_haizen", "anim", "core.py"), encoding="utf-8").read().replace(
    'VO = os.path.join(KIT_HERE, "..", "voice")', 'VO = os.path.join(_K7, "..", "voice")'))
exec(open(os.path.join(KIT_HERE, "timing.py"), encoding="utf-8").read())
sys.path.insert(0, KIT_HERE)
import plan20 as PL
CLIPNAME = _argv[0]; OUTDIR = _argv[1] if len(_argv) > 1 else "/tmp/x"
os.environ.setdefault("MARU_DUMP_DIR", OUTDIR); os.environ.setdefault("MARU_DUMP_NAME", CLIPNAME)   # 本物の体の寸法を <カット>_maru_log.json に（maru17._dump_real）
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


def _m(name, col, **kw): return mat(name, col, **kw)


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
    if ob.get("keep_hidden"):   # 20本目 本番（11本目 v4 と同じ）：本物の体の道具が隠した部品（荷台のふち）を、まるロボを見せる命令がまた見せていた → いつも隠す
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
        fi.default_value = 0.0; fi.keyframe_insert("default_value", frame=f(t) - 1)   # v9 のコメント「写真に変わる時一瞬変なの映る」：0.12 秒（3 コマ）まぜると、2 つの絵がまざった灰色の絵が見えた → 1 コマで替える
        fi.default_value = 1.0; fi.keyframe_insert("default_value", frame=f(t))
        col = mx.outputs[2]
    nt.links.new(col, b.inputs["Emission Color"])
    es = b.inputs["Emission Strength"]
    es.default_value = glow; es.keyframe_insert("default_value", frame=f(-100.0))
    if white_at:
        es.keyframe_insert("default_value", frame=f(white_at[0]))
        es.default_value = 30.0; es.keyframe_insert("default_value", frame=f(white_at[1]))
        es.default_value = glow; es.keyframe_insert("default_value", frame=f(white_at[1] + 0.5))   # 試しの絵：白く光ったままだった
    return m


# ======================================================================== 共通の物：スマホ・昔のスイッチ
PH_W, PH_H, PH_T = 0.10, 0.20, 0.012          # スマホ（会社・機種の分からない形：角の丸い黒い板）


def phone_obj(parent=None, states=None, white_at=None):
    """スマホ（立てた向き：画面＝−y、上＝+z）。戻り値：(根, 画面の材質)"""
    root = empty((0, 0, 0))
    if parent is not None: root.parent = parent
    cube(_m("ph_body", "#16191E", rough=0.35, metal=0.4), (0, 0, 0), (PH_W, PH_T, PH_H), bevel=0.012, parent=root)
    cube(_m("ph_edge", "#8A9099", rough=0.25, metal=0.9), (0, 0, 0), (PH_W + 0.002, PH_T * 0.7, PH_H + 0.002), bevel=0.012, parent=root)
    sm = None
    if states:
        sm = screen_mat("ph_scr", states, glow=1.1, white_at=white_at)
        plane(sm, (0, -PH_T / 2 - 0.0006, 0), (PH_W * 0.9, PH_H * 0.93), rot=(R(90), 0, 0), parent=root)
    else:
        plane(_m("ph_dark", "#0C0E12", rough=0.15), (0, -PH_T / 2 - 0.0006, 0), (PH_W * 0.9, PH_H * 0.93), rot=(R(90), 0, 0), parent=root)
    return root, sm


def head_anchor(M):
    """まるロボの頭の上（胴の子）。スマホを寝かせて（画面が上）のせる所。17本目の帽子と同じ高さ（胴の中心から 0.40）"""
    hm = empty((0, 0, 0)); hm.parent = M.torso; hm.location = (0, 0.0, 0.54); hm.rotation_euler = (R(-105), 0, 0)
    # 試しの絵：寝かせると横からは線にしか見えなかった → 画面を前の上へ 15° 向ける。
    # 当たりの点検（hitcheck）：頭のてっぺんは胴の中心から 0.196 m（形の頂点を測った）。0.43（0.172 m）では頭に 202 コマめりこんだ → 0.54（0.216 m）
    k = 1.0 / M.s; hm.scale = (k, k, k)
    return hm


TUBE_MATS = {}
_TPL = {}


def _empty_fast(loc, name="e"):
    """ops を使わない empty（たくさん作るとき。ops は物が増えるほど遅い）"""
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc
    return o


def _tube_template():
    """昔のスイッチの形の見本（1 回だけ作る。遠くに置いて描かない）。部品：台・ガラスの筒・丸い頭・金属の板・光る線・足 2 本"""
    if _TPL: return _TPL["parts"]
    TUBE_MATS["base"] = _m("tb_base", "#1E2024", rough=0.5)
    g = bpy.data.materials.new("tb_glass"); g.use_nodes = True; b = g.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb("#DDE6EE"); b.inputs["Roughness"].default_value = 0.05
    b.inputs["Transmission Weight"].default_value = 0.92; b.inputs["IOR"].default_value = 1.2
    b.inputs["Emission Color"].default_value = srgb("#FF9A3A"); b.inputs["Emission Strength"].default_value = 0.0   # 05-05：ガラスごと光らせる時の色（ふだんは 0）
    TUBE_MATS["glass"] = g
    TUBE_MATS["plate"] = _m("tb_plate", "#8E959E", rough=0.35, metal=0.8)
    TUBE_MATS["fil0"] = glow_obj_mat("tb_fil0", "#FF8A2A", 0.0)
    parts = [cyl(TUBE_MATS["base"], (0, 0, 0.008), 0.02, 0.016, verts=24),
             cyl(TUBE_MATS["glass"], (0, 0, 0.016 + 0.028), 0.015, 0.056, verts=24),
             sphere(TUBE_MATS["glass"], (0, 0, 0.072), 0.015, scale=(1, 1, 0.8), seg=20),
             cyl(TUBE_MATS["plate"], (0, 0, 0.042), 0.008, 0.034, verts=12),
             cyl(TUBE_MATS["fil0"], (0, 0, 0.04), 0.0022, 0.05, verts=8)]
    for k in (-1, 1): parts.append(cyl(TUBE_MATS["plate"], (k * 0.007, 0, 0.004), 0.0015, 0.012, verts=6))
    for o in parts:
        o["_loc"] = tuple(o.location); o.location = (o.location[0], o.location[1], o.location[2] - 50.0); o.hide_render = True
    _TPL["parts"] = parts
    return parts


TUBE_S = 2.2      # 試しの絵：0.085 m では、まるロボ（0.46 m）の横で小さすぎて、何か分からなかった → 高さ約 0.19 m


def tube_obj(loc, s_=1.0, name="tube", fil=None):
    """昔のスイッチ（電球のような部品）：黒い台・すきとおったガラスの筒（上は丸い）・中の金属の板と細い線（光る）。高さ約 0.085 m。
    fil：光る線の材質（同時に光る物どうしで同じ材質を使う）。省くと、この 1 本だけの材質を作る。戻り値：(根, 光る線の材質)"""
    parts = _tube_template()
    root = _empty_fast(loc, name); root.scale = (s_ * TUBE_S,) * 3
    fm = fil or glow_obj_mat(name + "_fil", "#FF8A2A", 0.0)
    for k, pt in enumerate(parts):
        o = pt.copy(); bpy.context.scene.collection.objects.link(o)
        o.parent = root; o.location = pt["_loc"]; o.hide_render = False
        if k == 4:
            o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = fm
    return root, fm


def tube_simple_mesh(name="tube_s"):
    """たくさん並べる用の軽い昔のスイッチ（台＋すりガラスの筒。1 つの形）。早送りの床・棚に使う"""
    a = cyl(_m("tbs_base", "#1E2024", rough=0.5), (0, 0, 0.008), 0.02, 0.016, verts=8)
    b = cyl(_m("tbs_glass", "#C9D3DC", rough=0.25, metal=0.1), (0, 0, 0.05), 0.015, 0.068, verts=8)
    bpy.ops.object.select_all(action='DESELECT'); a.select_set(True); b.select_set(True); bpy.context.view_layer.objects.active = a
    bpy.ops.object.join(); a.name = name
    a.scale = (TUBE_S,) * 3; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return a


# ======================================================================== A：暗い所のスマホ（冒頭 S01〜S02）
A_PH = (0.20, 0.30, 0.66)                      # 浮かぶスマホのまん中
A_MARU = (-0.22, 0.06, 0.0)                    # まるロボ（0.40 倍）。スマホを見上げる所
A_S = 0.40
A_FACE = 115.0                                 # スマホの方を向く（face＝atan2(−dx, dy)−180：dx 0.42・dy 0.24）
A_SCR = (A_PH[0], A_PH[1] - PH_T / 2 - 0.001, A_PH[2])   # 画面の前の点（中へ入る所）
MOVES = []                                     # 焼いたあとに打つ（まるロボが小さくなって画面へ入る・出てくる）


def dark_world():
    world("#0A1530", 0.55)
    fl = plane(_m("a_floor", "#0F1A30", rough=0.3, metal=0.0), (0, 0, 0), (40, 40))
    bpy.ops.object.light_add(type='AREA', location=(0.0, -0.6, 2.0)); a1 = bpy.context.object; a1.data.energy = 55; a1.data.size = 1.6
    a1.rotation_euler = (R(18), 0, 0)
    bpy.ops.object.light_add(type='AREA', location=(-1.2, 1.2, 1.2)); a2 = bpy.context.object; a2.data.energy = 25; a2.data.size = 1.0
    a2.data.color = (0.55, 0.75, 1.0); a2.rotation_euler = (R(-60), R(-35), 0)
    return fl


def b_dark(cl):
    """S01〜S02：暗がりに浮かぶスマホ。まるロボが見上げ、跳んで小さくなって画面の中へ → 02-01 で出てくる → 題 → スマホを頭に"""
    dark_world()
    states = [(0.0, os.path.join(TEX20, "ph_home.png")), (PL.T_PHOTO if CLIPNAME != "A01b" else 3.0, os.path.join(TEX20, "ph_photo.png")), (PL.T_MSG, os.path.join(TEX20, "ph_msg.png"))]   # v9 のあとの点検：写真に替わるのが A01b の頭の 3 コマあとで、新しいカットで前の画面が一瞬見えた → A01b では最初から写真（A01 はそのまま）
    ph, sm = phone_obj(states=states, white_at=(PL.T_DIVE1 - 0.5, PL.T_DIVE1))
    # 浮かぶ（ゆっくり上下 1 cm）
    for k in range(0, 60):
        t = k * 2.0; key(ph, "location", t, (A_PH[0], A_PH[1], A_PH[2] + 0.01 * math.sin(k * 1.3)))
    track("phone", ph, 0.0); track("phone_top", ph, PH_H / 2 + 0.02)
    ev(PL.T_PHOTO, "pop_ui", 0.25, "phone"); ev(PL.T_MSG, "pop_ui", 0.25, "phone")
    # 02-02〜02-03：スマホの上の小さな光の点（今のスイッチ 1 つ）→ 大きくなりかけて止まる（答えは見せない）
    dm = glow_obj_mat("a_dot", "#2FD9C8", 0.0)
    dot = sphere(dm, (A_PH[0], A_PH[1] - 0.02, A_PH[2] + PH_H / 2 + 0.09), 0.012, seg=20)
    key(dot, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(dot, "scale", PL.T_DOT_UP, (0.001,) * 3); key(dot, "scale", PL.T_DOT_UP + 0.4, (1, 1, 1))
    emit_set(dm, PL.T_DOT_UP, 6.0)
    key(dot, "scale", PL.T_DOT_GROW0, (1, 1, 1)); key(dot, "scale", PL.T_DOT_GROW0 + 0.6, (2.6,) * 3); key(dot, "scale", PL.T_DOT_GROW1, (2.4,) * 3)
    key(dot, "scale", e("02-03") + 0.2, (2.4,) * 3); key(dot, "scale", e("02-03") + 0.6, (0.001,) * 3)
    ev(PL.T_DOT_UP, "twinkle", 0.25, ""); ev(PL.T_DOT_GROW0, "rise", 0.3, "")
    track("dot", dot, 0.0)
    M = MaruR(A_MARU, face=A_FACE, s=A_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    # 01-03：見上げる・首をかしげる
    M.at(s("01-03") + 0.3, look=12)
    M.confused(wp("01-03", "いったい") + 0.2)
    M.at(e("01-03") + 0.2, look=0)
    # 01-04：ぴょん → 小さくなりながら画面へ（焼いたあとに動かす）
    M.hop(PL.T_HOP_IN)
    MOVES.append(("in", M))
    # 02-01：画面から出てきて、もとの大きさに（下の move で。元の場所に着く）
    M.at(PL.T_OUT1 + 0.3, look=10)
    M.confused(s("02-06") + 0.4)
    M.at(e("02-06") + 0.3, look=0)
    # 02-07 の終わり：スマホがゆっくり下りて、まるロボの頭の上に（寝かせて・画面が上）
    hm = head_anchor(M)
    ct = ph.constraints.new("COPY_TRANSFORMS"); ct.target = hm
    ct.influence = 0.0; ct.keyframe_insert("influence", frame=f(-100.0)); ct.keyframe_insert("influence", frame=f(PL.T_PH_HEAD0))
    ct.influence = 1.0; ct.keyframe_insert("influence", frame=f(PL.T_PH_HEAD1))
    ev(PL.T_PH_HEAD1, "tap", 0.3, "phone")
    M.nod(PL.T_PH_HEAD1 + 0.2, n=1)
    return M


def after_dark(M):
    """b_dark を焼いたあと：01-04 で小さくなって画面へ、02-01 で画面から出てくる"""
    bpy.context.scene.frame_set(int(round(f(PL.T_DIVE0)))); bpy.context.view_layer.update()
    Pm = M.body.matrix_world.translation.copy(); c = 0.30 * M.s
    stand = Vector((A_MARU[0], A_MARU[1], c))
    scr = Vector(A_SCR)
    par = M.h.parent
    # 入る：いまの所（跳んだあと）→ 画面の前、大きさ 1 → 0.04。入りきったら見えなくする
    O = par.matrix_world.translation.copy()
    n = 14
    for i in range(n + 1):
        u = i / n; uu = u * u * (3 - 2 * u); k = 1.0 - 0.96 * uu
        Q = stand + (scr - stand) * uu
        d = Q - (O + (stand - O) * k)
        key(par, "scale", PL.T_DIVE0 + (PL.T_DIVE1 - PL.T_DIVE0) * u, (M.s * k,) * 3, "LINEAR")
        key(par, "delta_location", PL.T_DIVE0 + (PL.T_DIVE1 - PL.T_DIVE0) * u, tuple(d), "LINEAR")
    # 出る：画面の前 → もとの所、大きさ 0.04 → 1
    for i in range(n + 1):
        u = i / n; uu = u * u * (3 - 2 * u); k = 0.04 + 0.96 * uu
        Q = scr + (stand - scr) * uu
        d = Q - (O + (stand - O) * k)
        key(par, "scale", PL.T_OUT0 + (PL.T_OUT1 - PL.T_OUT0) * u, (M.s * k,) * 3, "LINEAR")
        key(par, "delta_location", PL.T_OUT0 + (PL.T_OUT1 - PL.T_OUT0) * u, tuple(d), "LINEAR")
    for o in [par] + list(par.children_recursive):
        if o.type in ("MESH", "CURVE") and not o.get("keep_hidden"):   # 本番：本物の体の荷台のふち（keep_hidden）は、ここでも見せない（T_OUT0 で見せるキーを直接打っていた）
            vis(o, None, None); hide_key(o, PL.T_DIVE1 + 0.02, True); hide_key(o, PL.T_OUT0, False)
    ev(PL.T_DIVE0, "shimmer", 0.35, "maru_c"); ev(PL.T_OUT0, "shimmer", 0.35, "")


# ======================================================================== A2：スマホの中（冒頭 S01 の 01-05〜01-14、02-04〜02-05）
CHIP = (0.0, 6.0, 0.0); CHIP_W, CHIP_D, CHIP_H = 4.2, 3.0, 0.6
CHIP_TOP = CHIP_H + 0.012
IN_LAND = (0.0, 2.6, 0.0)                     # 中に落ちて着く所
IN_ON = (0.0, 4.75, CHIP_TOP)                 # 頭脳の上（手前のはし）


def pcb_floor():
    m = bpy.data.materials.new("pcb"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX20, "pcb.png"))
    mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord"); mp.inputs["Scale"].default_value = (6, 6, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55; b.inputs["Metallic"].default_value = 0.1
    plane(m, (0, 6, 0), (60, 60))


def chip_box(loc, w, d, h, pins=True, col="#15171B"):
    e_ = empty(loc)
    cube(_m("chip", col, rough=0.5), (0, 0, h / 2), (w, d, h), bevel=0.04, parent=e_)
    if pins:
        pm = _m("pin", "#C9CED6", rough=0.25, metal=0.9)
        n = max(3, int(w / 0.35))
        for k in range(n):
            x = -w / 2 + (k + 0.5) * w / n
            for sy in (-1, 1): cube(pm, (x, sy * (d / 2 + 0.08), 0.04), (0.08, 0.18, 0.05), parent=e_)
    return e_


def cap(loc, r, h, col="#2E5FA8"):
    cyl(_m("cap" + col, col, rough=0.35, metal=0.3), (loc[0], loc[1], h / 2), r, h, verts=24)
    cyl(_m("cap_top", "#C9CED6", rough=0.3, metal=0.8), (loc[0], loc[1], h + 0.01), r * 0.92, 0.02, verts=24)


def chip_surface():
    """頭脳の上の面：細かい模様（だんだん細かく → ぼやけて灰色）。その上に光の点の板（今のスイッチの場所。オン・オフで切りかわる）"""
    m = bpy.data.materials.new("chip_top"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(TEX20, "grid.png")); tx.interpolation = "Cubic"
    nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], tx.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[7].default_value = srgb("#3A3F48")
    nt.links.new(tx.outputs["Color"], mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    sc_ = mp.inputs["Scale"]
    for t, v in ((-100.0, 4.0), (PL.T_GRID0, 4.0), (PL.T_GRID1, 40.0)):
        sc_.default_value = (v, v * CHIP_D / CHIP_W, 1); sc_.keyframe_insert("default_value", frame=f(t))
    fac = mx.inputs["Factor"]
    for t, v in ((-100.0, 0.0), (PL.T_BLUR0, 0.0), (PL.T_BLUR1, 1.0)):
        fac.default_value = v; fac.keyframe_insert("default_value", frame=f(t))
    plane(m, (CHIP[0], CHIP[1], CHIP_TOP - 0.004), (CHIP_W * 0.94, CHIP_D * 0.94))
    # 光の点の板：黒い所はすける。点の明るさで光る。浮かぶ（T_DOTS）→ ちかちか（T_BLINK0〜1）
    d = bpy.data.materials.new("dots"); d.use_nodes = True; nt = d.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); ms = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3, 3 * CHIP_D / CHIP_W, 1)   # 試しの絵：14 では点が細かすぎて、青緑のもやに見えた
    nt.links.new(tc.outputs["UV"], mp.inputs[0])
    names = ["dots_all", "dots_0", "dots_1", "dots_2", "dots_3"]
    texs = []
    for nm in names:
        t_ = nt.nodes.new("ShaderNodeTexImage"); t_.image = bpy.data.images.load(os.path.join(TEX20, nm + ".png")); t_.interpolation = "Cubic"
        nt.links.new(mp.outputs[0], t_.inputs[0]); texs.append(t_)
    col = texs[0].outputs["Color"]; mixes = []
    for t_ in texs[1:]:
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; nt.links.new(col, mx.inputs[6]); nt.links.new(t_.outputs["Color"], mx.inputs[7])
        col = mx.outputs[2]; mixes.append(mx)
    for mx in mixes:
        mx.inputs["Factor"].default_value = 0.0; mx.inputs["Factor"].keyframe_insert("default_value", frame=f(-100.0))
    # ちかちか：0.12 秒ごとに 4 通りの並びを切りかえる（写真・メッセージの言葉で、もっと速く）
    t = PL.T_BLINK0; k = 0; rnd = random.Random(3)
    while t < PL.T_BLINK1:
        j = rnd.randrange(4)
        for i, mx in enumerate(mixes):
            mx.inputs["Factor"].default_value = 1.0 if i <= j else 0.0
            mx.inputs["Factor"].keyframe_insert("default_value", frame=f(t))
        fast = any(a <= t <= a + 0.9 for a in (PL.T_FLASH_PHOTO, PL.T_FLASH_MSG))
        t += 0.06 if fast else 0.12; k += 1
    for i, mx in enumerate(mixes):
        mx.inputs["Factor"].default_value = 1.0 if i == 0 else 0.0; mx.inputs["Factor"].keyframe_insert("default_value", frame=f(PL.T_BLINK1 + 0.05))
    for c_ in nt.animation_data.action.fcurves:
        for kp in c_.keyframe_points: kp.interpolation = "CONSTANT"
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(col, bw.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; nt.links.new(bw.outputs[0], mul.inputs[0])
    fade = mul.inputs[1]
    for t_, v in ((-100.0, 0.0), (PL.T_DOTS, 0.0), (PL.T_DOTS + 0.8, 1.6)):
        fade.default_value = v; fade.keyframe_insert("default_value", frame=f(t_))
    clamp = nt.nodes.new("ShaderNodeClamp"); nt.links.new(mul.outputs[0], clamp.inputs[0])
    nt.links.new(clamp.outputs[0], ms.inputs[0]); nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2])
    nt.links.new(col, em.inputs["Color"]); em.inputs["Strength"].default_value = 3.0
    nt.links.new(ms.outputs[0], out.inputs[0])
    p = plane(d, (CHIP[0], CHIP[1], CHIP_TOP + 0.004), (CHIP_W * 0.94, CHIP_D * 0.94))
    p.visible_shadow = False
    return p


def b_in(cl):
    """スマホの中：基板の町。まるロボが落ちて着く → 頭脳を見る → 頭脳の上へ跳び乗る → 模様が細かく → ぼやけて → 光の点 → ちかちか"""
    world("#1B3346", 1.0)
    bpy.ops.object.light_add(type='SUN', rotation=(R(35), 0, R(30))); sn = bpy.context.object; sn.data.energy = 2.2; sn.data.color = (0.85, 0.95, 1.0)
    bpy.ops.object.light_add(type='AREA', location=(0, 4, 6)); ar = bpy.context.object; ar.data.energy = 900; ar.data.size = 10
    pcb_floor()
    ch = chip_box(CHIP, CHIP_W, CHIP_D, CHIP_H)
    track("cpu", empty((CHIP[0], CHIP[1], CHIP_H)), 0.0)
    chip_surface()
    for (x, y, w_, d_, h_) in ((-5.0, 4.0, 2.0, 1.6, 0.5), (5.0, 4.5, 1.8, 2.2, 0.4), (-4.2, 9.5, 2.6, 1.8, 0.6), (5.2, 9.0, 2.0, 2.0, 0.7),
                               (-7.0, 1.0, 1.4, 1.4, 0.4), (6.8, 0.5, 1.6, 1.2, 0.35), (-2.6, 11.5, 1.8, 1.4, 0.5), (2.8, 12.0, 2.0, 1.6, 0.55)):
        chip_box((x, y, 0), w_, d_, h_)
    for (x, y, r, h, c) in ((-2.6, 2.6, 0.3, 0.7, "#2E5FA8"), (2.8, 2.2, 0.26, 0.6, "#8A4FC0"), (-6.2, 6.8, 0.35, 0.9, "#2E5FA8"), (6.6, 6.4, 0.3, 0.7, "#C08A2E"),
                            (-3.4, 0.4, 0.22, 0.5, "#C08A2E"), (3.6, -0.2, 0.25, 0.55, "#2E5FA8")):
        cap((x, y), r, h, c)
    M = MaruR(IN_LAND, face=180.0, s=0.55); track("maru", M.body, 0.34); track("maru_top", M.body, 0.42)   # 試しの絵：1.0 倍ではカメラが体に入った
    M.drop(PL.T_LAND_IN - 0.55, PL.T_LAND_IN, 2.6)
    M.at(s("01-05") + 0.3, look=6)
    M.at(e("01-06") - 0.2, look=0)
    M.jump(PL.T_UP_CHIP, IN_ON)
    M.look_around(e("01-08") - 1.2)
    M.at(PL.T_DOTS + 0.3, look=-8)
    M.surprise(wp("01-13", "190億") + 0.25)
    for o in [M.h.parent] + list(M.h.parent.children_recursive):
        if o.type in ("MESH", "CURVE"): vis(o, None, e("01-14") + 1.0)        # 02-01 からは外（中の場面の 02-04〜02-05 にはいない）
    ev(PL.T_LAND_IN - 0.55, "whoosh", 0.25, "maru_c")
    ev(PL.T_DOTS, "twinkle", 0.3, "cpu"); ev(PL.T_BLINK0, "chichi", 0.18, ""); ev(PL.T_FLASH_PHOTO, "chichi", 0.18, ""); ev(PL.T_FLASH_MSG, "chichi", 0.18, "")
    ev(PL.T_GRID0, "zoom_in", 0.25, "cpu")
    return M


# ======================================================================== B：白い床（1章〜2章 S03〜S07）
B_S = 0.40


def floor_world():
    world("#CFE4F2", 0.9)
    m = bpy.data.materials.new("bfloor"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(TEX20, "floor_m.png")); mp.inputs["Scale"].default_value = (200, 200, 1)
    nt.links.new(tc.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], tx.inputs[0]); nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    plane(m, (0, 0, 0), (200, 200))
    bpy.ops.object.light_add(type='SUN', rotation=(R(42), 0, R(30))); s_ = bpy.context.object
    s_.data.energy = 3.2; s_.data.color = srgb("#FFF6EA")[:3]; s_.data.angle = R(6)


def button(loc, name):
    """スイッチの模型：床に置く丸いボタン（灰色。オンで黄色に光る）。戻り値：(根, 光る材質, 押す板)"""
    root = empty((loc[0], loc[1], 0.0)); root.name = name
    cyl(_m("btn_ring", "#7C8490", rough=0.4, metal=0.3), (0, 0, 0.012), PL.BTN_R + 0.025, 0.024, parent=root, verts=40)
    gm = bpy.data.materials.new(name + "_m"); gm.use_nodes = True; b = gm.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb("#B9C0CA"); b.inputs["Roughness"].default_value = 0.35
    b.inputs["Emission Color"].default_value = srgb("#FFA800"); b.inputs["Emission Strength"].default_value = 0.0   # 2 回目の確認役：クリーム色に見えた → だいだいに近い黄
    emit_key(gm, -100.0, 0.0)
    top = cyl(gm, (0, 0, PL.BTN_H / 2 + 0.004), PL.BTN_R, PL.BTN_H - 0.008, parent=root, verts=40)
    return root, gm, top


def btn_set(gm, t, on):
    """ボタンの明かり：オン＝黄色に光る・オフ＝灰色"""
    b = gm.node_tree.nodes["Principled BSDF"]; bc = b.inputs["Base Color"]
    emit_set(gm, t, 1.3 if on else 0.0)   # v1 の確認役：光ったボタンがうすい。2 回目：光を強くすると白っぽいクリーム色になった → 光は弱く、地の色を濃い黄に
    fc = None
    if gm.node_tree.animation_data and gm.node_tree.animation_data.action:
        fc = [c for c in gm.node_tree.animation_data.action.fcurves if "Base Color" in c.data_path]
    if fc: bc.default_value = tuple(c.evaluate(f(t - 0.05)) for c in sorted(fc, key=lambda c: c.array_index))
    bc.keyframe_insert("default_value", frame=f(t - 0.05))
    bc.default_value = srgb("#F2A900" if on else "#B9C0CA"); bc.keyframe_insert("default_value", frame=f(t))


def b_floor(cl):
    """1章〜2章：白い床。ボタンでオン・オフ → 3 つで 8 通り → 奥へ増える → 昔のスイッチ → あちっ → 数え方 → 1 本ずつ並べる → 早送り → 昔のコンピューター 1 台"""
    floor_world()
    M = MaruR(PL.B_START, face=-90.0, s=B_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    hm = head_anchor(M); ph, _ = phone_obj(parent=None, states=[(0.0, os.path.join(TEX20, "ph_home.png"))])
    ct = ph.constraints.new("COPY_TRANSFORMS"); ct.target = hm
    track("phone", ph, 0.0)
    # ---- 03-01〜03-02：歩いて来て、ボタンの前へ
    M.walk(s("03-01") + 0.2, PL.T_B_ARRIVE, (-0.9, 0.05, 0.0))
    M.walk(s("03-02") + 0.3, PL.T_B_FRONT, PL.B_FRONT)
    M.at(s("03-03") + 1.2, face=180.0)                       # 下書きの点検：着いてすぐ向き直ると 1.7 秒おくれた → ボタンの話のあいだに
    # ---- ボタン 1・2・3
    btns = []
    for i, (x, y) in enumerate(PL.BTN):
        r_, gm, top = button((x, y), "btn%d" % i); btns.append((r_, gm, top))
        track("btn%d" % i, r_, PL.BTN_H)
    for i in (1, 2):
        r_ = btns[i][0]
        key(r_, ("location", 2), -100.0, -0.08, "CONSTANT"); key(r_, ("location", 2), PL.T_RISE23 + 0.3 * (i - 1), -0.08)
        key(r_, ("location", 2), PL.T_RISE23 + 0.3 * (i - 1) + 0.35, 0.0)
        ev(PL.T_RISE23 + 0.3 * (i - 1) + 0.3, "pop", 0.3, "btn%d" % i)
    # ---- 03-04：乗ると……カチッ（声の「カチッ」に、着いて押す）→ 明かり → 驚く
    M.jump(PL.T_CLICK1 - 0.12, (0.0, 0.6, PL.BTN_H))
    top1 = btns[0][2]
    # v1 の点検（決まり：まるロボが乗った物は、乗っている間ずっと沈む）：カチッのあと 0.45 秒で戻り、乗ったまま上がっていた
    #   → 乗っている間は沈んだまま。上がるのは、跳んで足が離れている間（体の高さを測った：ぴょん 126.35〜126.78 秒・降りる跳び 134.17 秒〜）だけ
    UP_, DN_ = PL.BTN_H / 2 + 0.004, PL.BTN_H / 2 - 0.008
    T_HOP_OFF, T_LEAVE = PL.T_CLICK2 - 0.47, PL.T_OFF_BTN + 2.4   # 降りる跳びをおそくしたので測り直した：足が離れるのは T_OFF_BTN + 2.45 秒（138.2 秒）
    for t_, v_ in ((PL.T_CLICK1 - 0.06, UP_), (PL.T_CLICK1, DN_), (T_HOP_OFF, DN_), (T_HOP_OFF + 0.12, UP_),
                   (PL.T_CLICK2 - 0.06, UP_), (PL.T_CLICK2, DN_), (T_LEAVE, DN_), (T_LEAVE + 0.15, UP_)):
        key(top1, ("location", 2), t_, v_)
    for tc_ in (PL.T_CLICK1, PL.T_CLICK2):
        ev(tc_, "click", 0.45, "btn0")
    btn_set(btns[0][1], PL.T_CLICK1, True)
    M.surprise(wp("03-04", "明かりが") + 0.05)
    # ---- 03-06：もう一度ぴょん → 消える
    M.hop(PL.T_CLICK2 - 0.55)          # 下書きの点検：着く前に明かりが消えていた → 早めに跳んで、着いた時に「カチッ」
    btn_set(btns[0][1], PL.T_CLICK2, False)
    M.tilt(s("03-07") + 0.5, 24, d=0.4); M.tilt(e("03-07") - 0.2, 0, d=0.4)
    # ---- 03-08：前へ降りる → ボタンが 2 つせり上がる
    # v1 の確認役：降りる前に向きを変え、03-07 の終わり（前のカメラ）が背中ばかり。向き直り（1.8 秒）は跳ぶ時刻と関係なく、前の動きのすぐあと
    #   （133.1 秒）に始まっていた → 向き直りの終わりの時刻を決めて（03-08 に入ってから回りはじめる）、そのあとに跳ぶ
    M.at(s("03-08") + 1.9, face=0.0)
    M.jump(PL.T_OFF_BTN + 2.2, (0.0, -0.05, 0.0))
    # ---- 03-09：8 通り（左・まん中・右。声の「並べ方」から 0.55 秒ずつ）
    for k, pat in enumerate(PL.PATTERNS):
        tk = PL.pat_t(k)
        prev = PL.PATTERNS[k - 1] if k else (0, 0, 0)
        for j, bi in enumerate((1, 0, 2)):
            if pat[j] != prev[j] or k == 0:
                btn_set(btns[bi][1], tk, bool(pat[j]))
        ev(tk, "click", 0.18, "btn0")
    for bi in (0, 1, 2): btn_set(btns[bi][1], PL.T_PAT_END + 0.1, False)
    M.at(PL.pat_t(0) - 0.2, look=-6); M.at(PL.T_PAT_END, look=0)
    # ---- 03-10〜03-12：奥へボタンが増える → いっせいにちかちか
    more = []
    for (r, c), tr_ in PL.more_btn_times():
        x, y = PL.ROW_X[c], PL.ROWS_Y[r]
        r_, gm, top = button((x, y), "bm%d_%d" % (r, c)); more.append((r_, gm, tr_))
        key(r_, ("location", 2), -100.0, -0.08, "CONSTANT"); key(r_, ("location", 2), tr_, -0.08); key(r_, ("location", 2), tr_ + 0.3, 0.0)
        if r == 0: ev(tr_ + 0.25, "pop", 0.22, "")
    ev(wp("03-12", "スイッチが多い") + 0.2, "pop_many", 0.25, "")
    allb = [(b[0], b[1]) for b in btns] + [(m_[0], m_[1]) for m_ in more]
    rnd = random.Random(11)
    for r_, gm in allb:
        t = PL.T_FLICK0 + rnd.uniform(0, 0.3); on = False
        while t < PL.T_FLICK1:
            on = not on if rnd.random() < 0.7 else on
            emit_set(gm, t, 1.3 if on else 0.0); t += rnd.uniform(0.12, 0.3)   # v1 の確認役：光ったボタンがうすい → 強く
        emit_set(gm, PL.T_FLICK1 + 0.05, 0.0)
    ev(PL.T_FLICK0, "chichi", 0.2, "")
    # 03-12：もう一度、少しちかちか（たくさんの計算を一度に）
    for r_, gm in allb:
        t = wp("03-12", "たくさん") + rnd.uniform(0, 0.2)
        for k in range(4):
            emit_set(gm, t, 1.3 if rnd.random() < 0.5 else 0.0); t += 0.2
        emit_set(gm, t + 0.05, 0.0)
    # ---- 03-13：まん中のボタンだけ残して沈む。04-02：残ったボタンも沈み、床から昔のスイッチ
    for i, (r_, gm, top) in enumerate(btns):
        if i == 0: continue
        key(r_, ("location", 2), PL.T_SINK_ALL, 0.0); key(r_, ("location", 2), PL.T_SINK_ALL + 0.8, -0.09)
    for k, (r_, gm, tr_) in enumerate(more):
        key(r_, ("location", 2), PL.T_SINK_ALL + 0.01 * k, 0.0); key(r_, ("location", 2), PL.T_SINK_ALL + 0.8 + 0.01 * k, -0.09)
    ev(PL.T_SINK_ALL, "sink", 0.3, "")
    key(btns[0][0], ("location", 2), PL.T_SINK1, 0.0); key(btns[0][0], ("location", 2), PL.T_SINK1 + 0.6, -0.09)
    M.at(e("03-12") + 2.6, face=180.0)                        # 降りたあとは手前（カメラ）向きなので、ボタンの方へ向き直る
    M.at(s("04-01") + 0.4, look=-10)
    # ---- 04：昔のスイッチ
    tb, fm = tube_obj((PL.TUBE[0], PL.TUBE[1], 0.0), 1.0, "tube1")
    track("tube", tb, 0.05); track("tube_top", tb, PL.TUBE_H + 0.02); track("tube_mid", tb, PL.TUBE_H * 0.5); track("tube_fil", tb, PL.TUBE_H * 0.8)   # 04-03「細い金属の線」の矢印の先
    key(tb, ("location", 2), -100.0, -0.22, "CONSTANT"); key(tb, ("location", 2), PL.T_TUBE_UP, -0.22); key(tb, ("location", 2), PL.T_TUBE_UP + 0.7, 0.0)
    ev(PL.T_TUBE_UP + 0.6, "pop", 0.3, "tube")
    M.at(PL.T_TUBE_UP + 0.5, look=0)
    emit_set(fm, PL.T_GLOW_TEST, 3.0); emit_set(fm, PL.T_GLOW_TEST + 0.5, 0.0)
    for k, tt in enumerate(PL.T_ONOFF):
        emit_set(fm, tt, 4.0 if k == 0 else 0.0)
        ev(tt, "click", 0.18, "tube")
    M.peer(s("04-12") + 0.4, dur=1.4)
    M.walk(s("04-13") + 0.1, PL.T_TOUCH - 0.3, (0.0, 0.15, 0.0))   # v1 の動きの点検：0.13 では、かたむいても筒まで 2 cm 足りず、ふれていなかった（測って 0.15）
    M.push(PL.T_ACHI - 0.6, d=0.7)   # 2 回目：ふれる所が短い → 長く。3 回目：ふれてから「あちっ」まで 1 秒何も起きない → ふれてすぐ「あちっ」
    emit_set(fm, PL.T_TOUCH - 0.4, 0.0)
    M.hopto(PL.T_ACHI + 0.35, (0.0, -0.06, 0.0), silent=True)      # v1 の確認役：驚く動き（うしろへ少しかたむく）では「跳びのく」に見えなかった → すぐうしろへ跳ぶ
    ev(PL.T_ACHI + 0.05, "achi", 0.45, "maru_c")
    emit_set(fm, PL.T_HOT, 7.0)
    emit_set(fm, PL.T_CUT - 0.05, 7.0); emit_set(fm, PL.T_CUT, 0.0)
    ev(PL.T_CUT, "putsu", 0.4, "tube")
    # ---- 05：数え方の決まり。左に昔のスイッチ、右に今のスイッチ（光る点と輪）
    t05 = s("05-01") - 0.2
    key(tb, "location", t05 - 0.05, (PL.TUBE[0], PL.TUBE[1], 0.0)); key(tb, "location", t05, (PL.TUBE[0], PL.TUBE[1], -0.25))
    M.walk(s("05-01") - 0.3, s("05-02") + 1.2, (0.0, 1.6, 0.0))     # 試しの絵：左右の物のまん中の手前に立つと、両方を隠した → 2 つのうしろ（奥）へ回る
    M.at(s("05-03") - 0.1, face=0.0)                                 # こちら（カメラ）を向いて、左右を見る
    nm_ = glow_obj_mat("now_dot", "#2FD9C8", 0.0)
    ring = bpy.data.materials.new("now_ring"); ring.use_nodes = True; b_ = ring.node_tree.nodes["Principled BSDF"]
    b_.inputs["Base Color"].default_value = srgb("#2FD9C8"); b_.inputs["Emission Color"].default_value = srgb("#2FD9C8"); b_.inputs["Emission Strength"].default_value = 1.5
    # 右：今のスイッチの点 100 個（10×10 のます目。はじめは 1 つだけ見える）
    dots = []; tubes = []
    DM = [glow_obj_mat("nd_a", "#2FD9C8", 0.0), glow_obj_mat("nd_b", "#2FD9C8", 0.0), glow_obj_mat("nd_c", "#2FD9C8", 0.0)]   # 1 個目・2〜10 個目・11〜100 個目
    for dm_ in DM: emit_set(dm_, s("05-01") - 0.5, 0.0)           # 光る前は暗い点。v1 の試しの絵：この印を 1 つ目の「光る」の印よりあとに打つと、そこまでゆっくり明るくなった → 先に打つ
    for dm_ in DM: dm_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = srgb("#16403D")   # 試しの絵：光る前から明るい青緑で、光った 1 つと見分けがつかなかった → 地は暗い青緑
    # v1 の確認役：うかぶ点と輪では「すじの板と半円」に見え、何の物か分からなかった → 頭脳と同じ暗い板の上に、光の点を並べる
    dsrc = sphere(DM[0], (0, 0, -50), 0.009, seg=10); dsrc.hide_render = True
    D_Z = 0.03
    for k in range(100):
        i, j = k % 10, k // 10
        p = (PL.CNT_R[0] - 0.135 + i * 0.03, PL.CNT_R[1] - 0.135 + j * 0.03, D_Z)
        dm = DM[0 if k == 0 else (1 if k < 10 else 2)]
        o = dsrc.copy(); bpy.context.scene.collection.objects.link(o); o.location = p; o.hide_render = False
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = dm
        dots.append((o, dm))
    rg = cube(_m("now_plate", "#2A2E36", rough=0.5), (PL.CNT_R[0], PL.CNT_R[1], 0.01), (0.34, 0.34, 0.02), bevel=0.004)
    for o, dm in dots + [(rg, None)]:                             # v1 の確認役：0.25 秒でぱっと消えた → 1 秒かけて床へ沈む
        vis(o, s("05-01"), PL.T_C_SINK + 1.1)
        z0 = o.location.z; key(o, ("location", 2), PL.T_C_SINK, z0); key(o, ("location", 2), PL.T_C_SINK + 1.0, z0 - 0.06)
    track("now", rg, 0.0); track("now_top", rg, 0.05)
    # 左：昔のスイッチ 100 本（10×10。0.06 m ずつ）。光る線は全部同じ材質（いっしょに光る）
    CT_FIL = glow_obj_mat("ct_fil", "#FF8A2A", 0.0)
    for k in range(100):
        i, j = k % 10, k // 10
        p = (PL.CNT_L[0] + 0.495 - i * 0.11, PL.CNT_L[1] - 0.495 + j * 0.11, 0.0)   # 下書きの点検：1 本目が左の奥の角（画面の外）に出た → 1 本目は手前の右の角（まん中より）から
        o, fmk = tube_obj(p, 0.9, "ct%d" % k, fil=CT_FIL); tubes.append((o, fmk))
    track("old", tubes[0][0], 0.05); track("old_top", tubes[0][0], 0.12)
    track("old_all", empty((PL.CNT_L[0], PL.CNT_L[1], 0.0)), 0.1)
    def show_n(n, t):
        for k in range(n):
            o, fmk = tubes[k]
            if o.get("_shown"): continue
            o["_shown"] = 1; key(o, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(o, "scale", t + 0.004 * k, (0.001,) * 3); key(o, "scale", t + 0.25 + 0.004 * k, (0.9,) * 3)
            dto, ddm = dots[k]
            if not ddm.get("_lit"): ddm["_lit"] = 1; emit_set(ddm, t - 0.15, 5.0)
    show_n(1, PL.T_C1); ev(PL.T_C1 + 0.2, "pop", 0.3, "old")
    show_n(10, PL.T_C10); ev(PL.T_C10 + 0.2, "pop_many", 0.25, "old")
    show_n(100, PL.T_C100); ev(PL.T_C100 + 0.2, "pop_many", 0.3, "old")
    t = PL.T_SAME0; on = True
    while t < PL.T_SAME1:                                         # 同じ役目：左と右が同時に光る・消える（v1 の確認役：筒の光が見えなかった → 強く）
        emit_set(CT_FIL, t, 16.0 if on else 0.0)
        emit_set(TUBE_MATS["glass"], t, 1.2 if on else 0.0)        # 試しの絵：中の線は小さくて、光っても見えなかった → ガラスごと橙に光らせる（このとき出ている筒はこの 100 本だけ）
        for dm in DM: emit_set(dm, t, 5.0 if on else 0.5)
        on = not on; t += 0.5
    emit_set(CT_FIL, PL.T_SAME1 + 0.05, 0.0); emit_set(TUBE_MATS["glass"], PL.T_SAME1 + 0.05, 0.0)
    for k in range(1, 100):                                       # 05-08 の終わり：100 本が沈み、1 本だけ残る（v1 の確認役：0.6 秒ではぱっと消えた → 1.2 秒・奥から順に）
        o = tubes[k][0]; t_ = PL.T_C_SINK + 0.3 * (k // 10) / 9; key(o, ("location", 2), t_, 0.0); key(o, ("location", 2), t_ + 1.2, -0.25)
    ev(PL.T_C_SINK, "sink", 0.3, "")
    M.at(PL.T_C1 - 0.4, look=-8); M.at(e("05-04") + 0.3, look=0)
    # ---- 06：1 本ずつ並べる（ぴょん、コトッ）。まるロボは列の手前を横へ移りながら
    keep = tubes[0][0]
    kx, ky = PL.CNT_L[0] + 0.495, PL.CNT_L[1] - 0.495                # v1 の確認役：残した 1 本が 06-01 の前に消え、「1 本ずつ並べていきます」の間に 1 本もなかった → 06-01 の終わりまで残す
    key(keep, "location", e("06-01") + 0.05, (kx, ky, 0.0)); key(keep, "location", e("06-01") + 0.85, (kx, ky, -0.25))
    track("keep", keep, 0.12)
    pt = PL.place_times(); rowt = []
    for k in range(100):
        x, y = PL.slot(k)
        o, fmk = tube_obj((x, y, 0.0), 1.0, "row%d" % k, fil=TUBE_MATS.get("fil0"))
        tk = pt[k]
        key(o, "location", -100.0, (x, y, 2.4), "CONSTANT"); key(o, "location", tk - 0.5, (x, y, 2.4)); key(o, "location", tk, (x, y, 0.0), "LINEAR")   # 2 回目の確認役：0.35 m の宙に急に出た → 画面の上の外から下りる
        vis(o, tk - 0.52, PL.T_FF0 + 0.2)   # 3 回目の確認役：06-03 の引いた絵では 1.4 m も画面の中で、宙に出た → 2.4 m から
        rowt.append(o)
        if k < 2: ev(tk, "koto", 0.45, "")              # 声がまねする「コトッ」：物を付けず、必ず鳴らす（SKILL §6）
        elif k < 10: ev(tk, "koto", 0.3, "")
        elif k in (10, 20, 30, 40, 50, 60, 70, 80, 90): ev(tk, "koto_many", 0.22, "")
    track("row0", rowt[0], 0.05); track("row9", rowt[9], 0.05); track("row_mid", empty((PL.ROW_ORIGIN[0] + 0.54, PL.ROW_ORIGIN[1] - 0.45, 0.0)), 0.04)
    track("desk_c", empty((PL.ROW_ORIGIN[0] + 0.54, PL.ROW_ORIGIN[1] - 0.45, 0.0)), 0.0)
    for nm, (x, y) in (("desk0", (PL.ROW_ORIGIN[0] - 0.06, PL.ROW_ORIGIN[1] + 0.05)), ("desk1", (PL.ROW_ORIGIN[0] + 1.14, PL.ROW_ORIGIN[1] + 0.05)),
                       ("desk2", (PL.ROW_ORIGIN[0] + 1.14, PL.ROW_ORIGIN[1] - 0.95)), ("desk3", (PL.ROW_ORIGIN[0] - 0.06, PL.ROW_ORIGIN[1] - 0.95))):
        track(nm, empty((x, y, 0.0)), 0.0)
    # まるロボ：列の手前で、ぴょん（2 回）→ そのあとは置かれるのを見ながら少しずつ右へ
    x0 = PL.slot(0)[0]
    # 遅れの数え：沈むのを待って歩くと、列の方を向くのが 2.3 秒おくれた → 05-08 のうちに、左の 100 本と右の輪のあいだ（x 0.12）を手前へ歩いておく
    #   最後は下から上（+y）へ歩いて着くので、着いたときには列の方を向いている（向き直りの 2 秒がいらない）
    M.walk(PL.T_C_SINK + 0.3, s("06-01") + 1.2, (x0 + 0.06, PL.ROW_ORIGIN[1] + 0.36, 0.0))   # 05 で立っていた所（y 1.6）から、横へ少しだけ
    M.at(s("06-01") + 3.0, face=0.0)                                                         # 列（手前）の方を向く
    M.hop(PL.T_POP[0], sound=False); M.hop(PL.T_POP[1], sound=False)
    for tp_ in PL.T_POP: ev(tp_ + 0.05, "jump", 0.3, "")          # 声がまねする「ぴょん」：言葉の時刻に跳ぶ音（物を付けず、必ず鳴らす）
    M.walk(PL.T_KOTO[1] + 0.4, wp("06-04", "10本") - 0.3, (PL.slot(5)[0], PL.ROW_ORIGIN[1] + 0.36, 0.0))
    M.at(s("06-05") - 0.2, face=0.0)
    M.at(s("06-07") + 0.1, face=-90.0)                 # 2 回目の確認役：列の方を向いたまま倒れると、顔が列に重なって見えなかった → 先に列からはなれた横（−x）を向く
    M.gakkuri(PL.T_TIRED, e("06-07") + 0.2)       # v1 の文ごとの点検：slump は後ろへそって目が上を向き、見上げたように見えた（へとへとに見えない）→ がっくり（前へ倒れて沈む）
    ev(PL.T_TIRED + 0.35, "tired", 0.35, "maru_c")                 # 声の「へとへと」の時刻
    # ---- 07：早送り。床に昔のスイッチの列が広がる（横 92 本 × 縦 185 列）→ 棚に組み上がる
    gt = tube_simple_mesh("grid_tubes")
    gt.location = (PL.ROW_ORIGIN[0], PL.ROW_ORIGIN[1], 0.0)
    a1 = gt.modifiers.new("ax", "ARRAY"); a1.use_relative_offset = False; a1.use_constant_offset = True; a1.constant_offset_displace = (PL.DX, 0, 0)
    a2 = gt.modifiers.new("ay", "ARRAY"); a2.use_relative_offset = False; a2.use_constant_offset = True; a2.constant_offset_displace = (0, -PL.DY, 0)
    def cnt(mod, t, v):
        mod.count = v; mod.keyframe_insert("count", frame=f(t))
    cnt(a1, -100.0, 10); cnt(a2, -100.0, 10); cnt(a1, PL.T_FF0, 10); cnt(a2, PL.T_FF0, 10)
    cnt(a1, PL.T_FF0 + 1.0, PL.GX); cnt(a2, PL.T_FF0 + 1.0, 11)
    cnt(a2, PL.T_1K, 11); cnt(a2, PL.T_1K + PL.HOLD, 11); cnt(a2, PL.T_10K, 109); cnt(a2, PL.T_10K + PL.HOLD, 109); cnt(a2, PL.T_17K, PL.GY)   # 言った数で止める（右上の数と同じ）
    vis(gt, PL.T_FF0 + 0.15, PL.T_RISE_M1 + 0.1)
    key(gt, ("location", 2), PL.T_RISE_M0, 0.0); key(gt, ("location", 2), PL.T_RISE_M1, -0.1)
    gx1 = PL.ROW_ORIGIN[0] + PL.GX * PL.DX; gy1 = PL.ROW_ORIGIN[1] - PL.GY * PL.DY
    track("grid_c", empty(((PL.ROW_ORIGIN[0] + gx1) / 2, (PL.ROW_ORIGIN[1] + gy1) / 2, 0.0)), 0.0)
    ev(PL.T_FF0 + 0.2, "ff_koto", 0.3, ""); ev(PL.T_1K - 0.6, "ff_koto", 0.3, ""); ev(PL.T_10K - 1.0, "ff_koto", 0.3, "")
    # まるロボ：列の前を走り回る（早送り）
    ry = PL.ROW_ORIGIN[1] + 0.45
    pts = [(5.0, ry)]        # 下書きの点検：行ったり来たりでは、向きを変えるたびに 2 秒ほどおくれた → 列の前を一方向へ走る（最後は機械の口の前）
    ta = s("07-01") + 0.3; tb_ = PL.T_17K + 0.2; dt = (tb_ - ta) / len(pts)
    for k, p in enumerate(pts): M.walk(ta + k * dt, ta + (k + 1) * dt - 0.1, (p[0], p[1], 0.0))
    RUN_RANGES.append((ta, tb_))
    # 棚（U の字。奥と左右）が床から組み上がる。棚の前の面に、昔のスイッチがずらり（光る）
    MC = (PL.MC_X, PL.MC_Y)        # 機械（U の字）。口（y 0.49）の前にまるロボ（列は −y へ並ぶので、機械も −y 側）。3章：奥を 8 m → 17.5 m（教室 2 つ半。ユーザーの選択）
    cab = empty((MC[0], MC[1], 0.0)); cab.name = "cabinets"
    cm_ = _m("cab", "#2A2E35", rough=0.5, metal=0.5)
    sh_m = _m("cab_shelf", "#4A505A", rough=0.45, metal=0.6)
    gl = bpy.data.materials.new("cab_glow"); gl.use_nodes = True; bb = gl.node_tree.nodes["Principled BSDF"]
    bb.inputs["Base Color"].default_value = srgb("#C9D3DC"); bb.inputs["Emission Color"].default_value = srgb("#FF9A3C"); bb.inputs["Emission Strength"].default_value = 0.0
    emit_key(gl, -100.0, 0.0)
    L_ = PL.M_L; W_ = PL.M_W; H_ = PL.M_H; Dp = PL.M_DP
    # 左右の壁は 1 mm 低く（角で 2 つの箱の上の面が同じ高さに重なり、点滅した：zfight_check C08d）。棚・筒の列も角で重ねない
    walls = [((0, -W_ / 2, H_ / 2), (L_, Dp, H_), 0.0, (0, 1)), ((-L_ / 2, 0, (H_ - 0.001) / 2), (Dp, W_, H_ - 0.001), 90.0, (1, 0)), ((L_ / 2, 0, (H_ - 0.001) / 2), (Dp, W_, H_ - 0.001), -90.0, (-1, 0))]
    for (c_, sz, rz, nv) in walls:
        cube(cm_, c_, sz, parent=cab)
        ln = sz[0] if rz == 0.0 else sz[1]
        for zk in range(7):
            z = 0.25 + zk * 0.3
            if rz == 0:   # 奥の棚は左右の棚の間だけ・左右の棚は奥の壁の前から（角で上の面が重なった）。口の側は 1 mm 手前まで（側面の板の先と重なり、点滅した：zfight_check B07b）
                sh = cube(sh_m, (c_[0], c_[1] + nv[1] * (Dp / 2 + 0.02), z), (L_ - Dp - 0.102, 0.06, 0.012), parent=cab)
            else:
                sh = cube(sh_m, (c_[0] + nv[0] * (Dp / 2 + 0.02), Dp / 4, z), (0.06, W_ - Dp / 2 - 0.002, 0.012), parent=cab)
            tt = tube_simple_mesh("cabt"); tt.data.materials.clear(); tt.data.materials.append(_m("tbs_base", "#1E2024", rough=0.5)); tt.data.materials.append(gl)
            for poly in tt.data.polygons: poly.material_index = 1 if poly.center.z > 0.036 else 0
            tt.parent = cab
            if rz == 0.0:
                tt.location = (c_[0] - ln / 2 + Dp / 2 + 0.1, c_[1] + nv[1] * (Dp / 2 + 0.04), z + 0.006)     # 角では左右の列と重なって点滅した（C08d・C08e）→ 左右の壁の間だけに並べる
                ar_ = tt.modifiers.new("a", "ARRAY"); ar_.use_relative_offset = False; ar_.use_constant_offset = True; ar_.constant_offset_displace = (0.11, 0, 0); ar_.count = int((ln - Dp - 0.2) / 0.11) + 1
            else:
                tt.location = (c_[0] + nv[0] * (Dp / 2 + 0.04), c_[1] - ln / 2 + Dp / 2 + 0.2, z + 0.006)        # 奥の壁の前から・奥の列の端の筒と 1 本分あける（重なって点滅した：zfight_check C08d・C08e）
                ar_ = tt.modifiers.new("a", "ARRAY"); ar_.use_relative_offset = False; ar_.use_constant_offset = True; ar_.constant_offset_displace = (0, 0.11, 0); ar_.count = int((ln - Dp / 2 - 0.3) / 0.11)
    # 線のたば：棚の上から立ち上がり（たて）、高さ 3.3 m の格子（天井）を渡る。3章 08-03「線のたばが、天井まで」・08-11 で黄色い光が流れる
    cab_m = bpy.data.materials.new("cable"); cab_m.use_nodes = True; bb2 = cab_m.node_tree.nodes["Principled BSDF"]
    bb2.inputs["Base Color"].default_value = srgb("#24324F"); bb2.inputs["Roughness"].default_value = 0.6   # 3 回目の確認役：黒い鉄骨に見えた → 紺の線の色
    bb2.inputs["Emission Color"].default_value = srgb("#FFD23A"); bb2.inputs["Emission Strength"].default_value = 0.0
    emit_key(cab_m, -100.0, 0.0)
    TZ = PL.TRAY_Z - 0.0
    for k in range(6):                                              # 奥へ渡るたば（6 本）
        cyl(cab_m, (-L_ / 2 + 1.0 + k * 1.4, 0.0, TZ), 0.035, W_, rot=(R(90), 0, 0), parent=cab, verts=10)
    ny = int(W_ / 3.5)                                              # 試しの絵：1.75 m おきでは黒い格子がかごのように目立ち、上から中が見えなかった → 3.5 m おき・細く
    for j in range(ny + 1):                                         # 左右へ渡るたばと、左右の棚の上から立ち上がるたば
        y_ = -W_ / 2 + j * (W_ / ny)
        cyl(cab_m, (0.0, y_, TZ + 0.06), 0.035, L_, rot=(0, R(90), 0), parent=cab, verts=10)
        for sx in (-1, 1):
            for dx_ in (-0.08, 0.08):
                cyl(cab_m, (sx * L_ / 2 + dx_, y_, (H_ + TZ) / 2), 0.045, TZ - H_ + 0.1, parent=cab, verts=10)
    for j in range(int(W_ / 1.75) + 1):                             # 確認役：細いたてのたばが見えず「線のたば」が天井の骨組みにしか見えなかった → 1.75 m おきに太いたばと、棚の上を通るたば
        y_ = -W_ / 2 + j * 1.75
        for sx in (-1, 1):
            for dy_ in (-0.15, -0.09, -0.03, 0.03, 0.09, 0.15):     # 2 回目の確認役：1 本では手すりの柱に見えた。3 回目：3 本でも柱に見えた → 細い線を 6 本ずつ
                cyl(cab_m, (sx * L_ / 2 + 0.02 * ((int(dy_ * 100) // 6) % 2), y_ + dy_, (H_ + TZ) / 2), 0.022, TZ - H_ + 0.12, parent=cab, verts=8)
    for sx in (-1, 1): cyl(cab_m, (sx * L_ / 2, 0.0, TZ), 0.08, W_, rot=(R(90), 0, 0), parent=cab, verts=12)
    for k in range(6):                                              # 奥の棚の上から立ち上がるたば
        cyl(cab_m, (-L_ / 2 + 1.0 + k * 1.4, -W_ / 2, (H_ + TZ) / 2), 0.05, TZ - H_ + 0.1, parent=cab, verts=10)
    track("cable_v", empty((MC[0] - L_ / 2, MC[1] + W_ / 2 - 3.5, (H_ + TZ) / 2 + 0.1)), 0.0)   # 08-03「線のたば」の矢印の先：左の棚の上から立ち上がる太いたば
    key(cab, ("location", 2), -100.0, -2.6, "CONSTANT"); key(cab, ("location", 2), PL.T_RISE_M0, -2.6); key(cab, ("location", 2), PL.T_RISE_M1, 0.0)
    vis(cab, PL.T_RISE_M0 - 0.05, None)
    emit_set(gl, PL.T_DONE, 0.0); emit_set(gl, PL.T_DONE + 0.6, 1.8)
    ev(PL.T_RISE_M0 + 0.2, "rise", 0.35, ""); ev(PL.T_RISE_M1, "gashan", 0.4, ""); ev(PL.T_DONE, "jaan", 0.35, "")
    track("machine", empty((MC[0], MC[1], 1.2)), 0.0); track("machine_top", empty((MC[0], MC[1], PL.TRAY_Z + 0.2)), 0.0)
    # 07-05〜07-08：まるロボは U の字の口（手前）に立って、機械を見る → 大喜び
    M.at(s("07-05") + 0.2, face=0.0)
    M.at(PL.T_DONE + 0.2, look=14); M.at(e("07-06") - 0.5, look=0)
    M.hops(PL.T_JOY, n=3, height=0.12)
    ch3(M, gl, cab_m, ph)
    if CLOCK["T1"] > s("10-01") - 1.0: ch4(M, gl, cab, ph)    # 4章の物は 4章のカットでだけ作る（3章までのカットの絵を変えない）
    if CLOCK["T1"] > s("14-01") - 1.0: ch5(M, gl)             # 5章の物も 5章のカット（と、つなぐ 13-05 のカット）でだけ作る
    if CLOCK["T1"] > s("15-01") - 1.0: ch6(M, gl)             # 6章の物も 6章のカットでだけ作る
    if CLOCK["T1"] > s("19-01") - 1.0: ch7(M, gl, ph)         # 7章の物も 7章のカットでだけ作る
    return M

# 16本目 scenes_ch4.py の dim_lens を写した（SKILL §6：目の光が下がるは、レンズの光の強さを直接動かす。marumotion の light はアンテナだけ）
def dim_lens(M, t0, d=1.6, k=0.25):
    """目（レンズ）の光を t0 から d 秒で k 倍に下げる。marumotion の light はアンテナの光だけなので、レンズの光る色（青緑）の強さを直接動かす
    （試しの絵：24-08「目の光が下がって」で、目が明るいままだった）。本物のまるロボも、光る青緑の材質を同じ形で探す"""
    done = {}
    for o in [M.torso] + list(M.torso.children_recursive):
        for sl in getattr(o, "material_slots", []):
            m = sl.material
            if not m or not m.use_nodes or "light" in m.name.lower(): continue
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED": es, ec = n.inputs["Emission Strength"], n.inputs["Emission Color"]
                elif n.type == "EMISSION": es, ec = n.inputs["Strength"], n.inputs["Color"]
                else: continue
                c = ec.default_value
                if es.default_value > 0.5 and c[2] > c[0] * 1.3:
                    if m.name not in done:
                        m2 = m.copy(); m2.name = m.name + " dim"; done[m.name] = m2
                    sl.material = done[m.name]
    for m2 in done.values():
        for n in m2.node_tree.nodes:
            es = n.inputs.get("Emission Strength") if n.type == "BSDF_PRINCIPLED" else (n.inputs.get("Strength") if n.type == "EMISSION" else None)
            if es is None or es.default_value <= 0.5: continue
            base = es.default_value
            for t_, v_ in ((-100.0, base), (t0, base), (t0 + d, base * k)):
                es.default_value = v_; es.keyframe_insert("default_value", frame=f(t_))
            if n.type == "BSDF_PRINCIPLED":         # 色も暗い灰色の青へ（確認役：光を下げると、色が濃くなって明るく見えた）
                bc = n.inputs["Base Color"]; c0 = tuple(bc.default_value)
                for t_, v_ in ((-100.0, c0), (t0, c0), (t0 + d, (0.05, 0.09, 0.11, 1.0))):
                    bc.default_value = v_; bc.keyframe_insert("default_value", frame=f(t_))
                ec = n.inputs["Emission Color"]; e0 = tuple(ec.default_value)
                for t_, v_ in ((-100.0, e0), (t0, e0), (t0 + d, (0.10, 0.22, 0.26, 1.0))):
                    ec.default_value = v_; ec.keyframe_insert("default_value", frame=f(t_))
    return len(done)


def ch3(M, gl, cab_m, ph):
    """3章（S08〜S09）：昔のコンピューター 1 台の中を歩く → 広さ・重さ・暑い・電気 → 口の外へ → あと何台？ → ばたん。絵コンテ表：../絵コンテ_3章.md"""
    # ---- 08-01〜08-03：口から中へ歩いて入る → 左右を見る → 上（線のたば）を見る
    M.walk(PL.T_IN0, PL.T_IN1, PL.P_IN1)
    M.look_around(PL.T_LOOKAR)
    M.at(PL.T_LOOKUP, look=14); M.at(e("08-03") + 0.2, look=0)
    # ---- 08-04〜08-07：奥へ歩く（上からの絵・重さの絵のあいだ）
    M.walk(s("08-04") + 0.1, e("08-05") - 0.3, PL.P_IN2)
    QUIET_RANGES.append((s("08-04"), e("08-05")))         # 2 回目の確認役：上から見た絵（まるロボは数ピクセル）で足音が鳴った
    M.walk(s("08-06") + 0.1, e("08-07") - 0.6, PL.P_IN3)
    # ---- 08-08：暑い（筒の光が強くなる・しおれる）
    M.sigh(PL.T_HOT2)                                     # 3 回目の確認役：がっくり（前へ 26°）は転びかけに見え、09-07 の「ばたん」を先に見せたよう → ため息でしおれる
    ev(PL.T_HOT2 + 0.35, "tired", 0.3, "maru_c")
    emit_set(gl, PL.T_HOT2, 1.8); emit_set(gl, PL.T_HOT2 + 0.8, 3.2)
    # ---- 08-11：電気。線のたばに黄色い光が流れる・見上げる
    M.at(PL.T_ELEC - 0.3, look=14); M.at(e("08-11") + 0.1, look=0)
    t = PL.T_ELEC; on = True
    while t < e("08-11") + 0.6:
        emit_set(cab_m, t, 2.5 if on else 0.5); on = not on; t += 0.35
    emit_set(cab_m, e("08-11") + 0.7, 0.0)
    ev(PL.T_ELEC + 0.05, "buzz", 0.15, "")
    # ---- 08-12〜09-01：口の外へ歩いて戻る（向きを変えて）→ こちらを向いて上を見る
    M.walk(PL.T_BACK0, PL.T_BACK1, PL.P_OUT)
    QUIET_RANGES.append((PL.T_BACK0, PL.T_BACK1))       # 確認役：画面で数ピクセルのまるロボの足音が 14 秒ざわざわ鳴った → この歩きの足音は鳴らさない
    M.at(wp("09-01", "スマホの頭脳") - 0.2, look=15); M.at(e("09-01") + 0.3, look=0)   # 2 回目の確認役：台本の「頭の上のスマホを見上げる」がなかった
    # ---- 09-06：驚く → 09-07：ばたん（うしろへひっくり返る。声の「ばたん」で床に着く）→ 目の光が弱くなる
    M.surprise(PL.T_SURP)
    M.flip(PL.T_FLIP, dur=0.5)                           # 文ごとの絵：0.75 秒で 09-06 のうちに倒れはじめ、「ばたん」のカットでは倒れたあとだった → 09-07 の頭から 0.5 秒で倒れる
    M.glow(s("09-08") + 0.2, 0.25)
    dim_lens(M, s("09-08") + 0.2, d=1.2, k=0.25)          # 試しの絵：glow（アンテナだけ）では目が明るいままだった
    # 3 回目の確認役：倒れても頭のスマホがくっついたまま床に立ち、「立ってスマホを持っている」ように見えた → 倒れて着く時に頭から落ち、床に寝る
    t_off = PL.T_FLIP + 0.32
    for o in ph.children_recursive:
        if o.type == "MESH": vis(o, None, t_off)
    fph, _ = phone_obj(states=[(0.0, os.path.join(TEX20, "ph_home.png"))])
    fph.rotation_euler = (R(-90), 0, R(25))
    key(fph, "location", -100.0, (5.32, 0.42, 0.26), "CONSTANT"); key(fph, "location", t_off, (5.32, 0.42, 0.26)); key(fph, "location", t_off + 0.25, (5.32, 0.42, PH_T / 2 + 0.002))
    for o in fph.children_recursive:
        if o.type == "MESH": vis(o, t_off, None)
    track("floor_phone", fph, 0.0)
    ev(PL.T_FLIP + 0.3, "thump", 1.6, "")                # 確認役：声より 15 dB 小さく弱い・体が着くより 0.3 秒おそい → 着く時に・もっと大きく              # 声がまねする「ばたん」：物を付けず、必ず鳴らす（SKILL §6）
    ev(PL.T_BATAN + 0.45, "power_down", 0.3, "")
    # ---- 2D の札の目じるし
    for i, y in enumerate(PL.CLASS_Y):                    # 08-05：教室の点線（上から見た床の角）
        for j, x in enumerate(PL.CLASS_X): track("cls%d_%d" % (i, j), empty((x, y, PL.CLASS_Z)), 0.0)
    track("shelf_l", empty((PL.MC_X - PL.M_L / 2 + 0.3, -4.5, 1.2)), 0.0)


# ======================================================================== 4章（S10〜S13）：機械を並べる → 空へ → 東京の真ん中 → 地上で見上げる。絵コンテ表：../絵コンテ_4章.md
def _ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / max(1e-6, b - a))); return u * u * (3 - 2 * u)


def _mesh_obj(name, boxes, quads):
    """箱（材質の番号, (x0,y0,z0), (x1,y1,z1)）と、絵を貼る面（材質の番号, 4 点, 4 つの uv）から 1 つの形を作る"""
    V, Fc, UV, MI = [], [], [], []
    for mi, a, b in boxes:
        x0, y0, z0 = a; x1, y1, z1 = b; n = len(V)
        V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for fc in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            Fc.append(tuple(n + i for i in fc)); UV.append([(0, 0)] * 4); MI.append(mi)
    for mi, pts, uv in quads:
        n = len(V); V += list(pts); Fc.append((n, n + 1, n + 2, n + 3)); UV.append(uv); MI.append(mi)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], Fc); me.update()
    ul = me.uv_layers.new()
    for poly in me.polygons:
        poly.material_index = MI[poly.index]
        for k, li in enumerate(poly.loop_indices): ul.data[li].uv = UV[poly.index][k]
    return me


def _img_mat(name, img, rough=0.5, coords=None, scale=(1, 1, 1), loc=(0, 0, 0), extension="REPEAT"):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(TEX20, img)); tx.extension = extension
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale; mp.inputs["Location"].default_value = loc
    if coords is not None: tc.object = coords
    nt.links.new(tc.outputs["Object" if coords is not None else "UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], tx.inputs[0])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    return m, tx, nt, b


def lite_machine_mesh():
    """2 台目からの機械（軽い形）：3章の 1 台と同じ大きさ・形（U の字の棚 9 m × 17.5 m × 2.4 m、口は +y、上に線のたばの格子 3.3 m）。
    棚の内側の面に、昔のスイッチが 7 段（光らない。4章の機械は動いていない）"""
    L2, W2, H, D = PL.M_L / 2, PL.M_W / 2, PL.M_H, PL.M_DP
    boxes = [(0, (-L2, -W2, 0), (-L2 + D, W2, H)), (0, (L2 - D, -W2, 0), (L2, W2, H)), (0, (-L2 + D, -W2, 0), (L2 - D, -W2 + D, H))]
    TZ = PL.TRAY_Z
    for sx in (-1, 1):
        boxes.append((2, (sx * (L2 - D / 2) - 0.09, -W2, TZ - 0.09), (sx * (L2 - D / 2) + 0.09, W2, TZ + 0.09)))       # 棚の上を奥へ渡る太いたば
        for k in range(6):
            y_ = -W2 + 1.0 + k * 3.1
            boxes.append((2, (sx * (L2 - D / 2) - 0.12, y_ - 0.12, H), (sx * (L2 - D / 2) + 0.12, y_ + 0.12, TZ)))   # 棚の上から立ち上がるたば
    for k in range(6):
        y_ = -W2 + 0.6 + k * 3.3
        boxes.append((2, (-L2, y_ - 0.04, TZ + 0.05), (L2, y_ + 0.04, TZ + 0.13)))                                 # 左右へ渡るたば
    e_ = 0.012
    quads = [(1, [(-L2 + D + e_, -W2 + D, 0), (-L2 + D + e_, W2, 0), (-L2 + D + e_, W2, H), (-L2 + D + e_, -W2 + D, H)], [(0, 0), ((PL.M_W - D) / 1.1, 0), ((PL.M_W - D) / 1.1, 1), (0, 1)]),
             (1, [(L2 - D - e_, W2, 0), (L2 - D - e_, -W2 + D, 0), (L2 - D - e_, -W2 + D, H), (L2 - D - e_, W2, H)], [(0, 0), ((PL.M_W - D) / 1.1, 0), ((PL.M_W - D) / 1.1, 1), (0, 1)]),
             (1, [(-L2 + D, -W2 + D + e_, 0), (L2 - D, -W2 + D + e_, 0), (L2 - D, -W2 + D + e_, H), (-L2 + D, -W2 + D + e_, H)], [(0, 0), ((PL.M_L - 2 * D) / 1.1, 0), ((PL.M_L - 2 * D) / 1.1, 1), (0, 1)])]
    # 確認役：上から見ると、ふたのない空の枠（トレー）に見え、目の高さの「棚の機械」と同じ物と分からなかった → 上にふた（筒の頭の並びの絵）
    quads.append((3, [(-L2, -W2, H + 0.01), (L2, -W2, H + 0.01), (L2, W2, H + 0.01), (-L2, W2, H + 0.01)], [(0, 0), (1, 0), (1, 1), (0, 1)]))
    me = _mesh_obj("c4_machine", boxes, quads)
    me.materials.append(_m("c4_cab", "#2A2E35", rough=0.5, metal=0.5))
    me.materials.append(_img_mat("c4_rack", "rack.png", rough=0.45)[0])
    me.materials.append(_m("c4_cable", "#24324F", rough=0.6))
    me.materials.append(_img_mat("c4_roof", "roof.png", rough=0.5)[0])
    return me


def big_ground(origin):
    """4章の地面（50 km 四方）：白い床の 1 m の線（3章までの床と同じ線の位置）→ 空へ上がると線を消す → 109 万台で東京の地図。
    戻り値：(線を消す割合の入れ物, 地図の割合の入れ物)"""
    m = bpy.data.materials.new("c4_ground"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = origin
    mp1 = nt.nodes.new("ShaderNodeMapping"); t1 = nt.nodes.new("ShaderNodeTexImage"); t1.image = bpy.data.images.load(os.path.join(TEX20, "floor_m.png"))
    nt.links.new(tc.outputs["Object"], mp1.inputs[0]); nt.links.new(mp1.outputs[0], t1.inputs[0])
    mp2 = nt.nodes.new("ShaderNodeMapping"); t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(os.path.join(TEX20, "tokyo_map.png")); t2.extension = "EXTEND"
    K = PL.MAP_KM * 1000.0
    mp2.inputs["Scale"].default_value = (1 / K, 1 / K, 1); mp2.inputs["Location"].default_value = (0.5 - PL.SQ_C[0] / K, 0.5 - PL.SQ_C[1] / K, 0)
    nt.links.new(tc.outputs["Object"], mp2.inputs[0]); nt.links.new(mp2.outputs[0], t2.inputs[0])
    mx1 = nt.nodes.new("ShaderNodeMix"); mx1.data_type = "RGBA"; mx1.inputs[7].default_value = (*srgb("#ECEEF0")[:3], 1.0)
    nt.links.new(t1.outputs["Color"], mx1.inputs[6])
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"
    nt.links.new(mx1.outputs[2], mx2.inputs[6]); nt.links.new(t2.outputs["Color"], mx2.inputs[7]); nt.links.new(mx2.outputs[2], b.inputs["Base Color"])
    g = plane(m, (0, 0, 0), (50000, 50000))
    return g, mx1.inputs["Factor"], mx2.inputs["Factor"]


def fac_keys(inp, pts):
    """入れ物（ノードの数）に (時刻, 値) の印を順に打つ"""
    for t_, v_ in pts:
        inp.default_value = v_; inp.keyframe_insert("default_value", frame=f(t_))


def undim_lens(t0, d=0.6):
    """3章 09-08 で下げた目（レンズ）の光を、t0 から d 秒でもとにもどす（dim_lens で作った「… dim」の材質。もとの材質の値へ）"""
    n_ = 0
    for m2 in list(bpy.data.materials):
        if not m2.name.endswith(" dim") or not m2.node_tree.animation_data: continue
        src = bpy.data.materials.get(m2.name[:-4]); act = m2.node_tree.animation_data.action
        for n in m2.node_tree.nodes:
            n0 = src.node_tree.nodes.get(n.name) if src else None
            if n0 is None: continue
            for idx, inp in enumerate(n.inputs):
                path = 'nodes["%s"].inputs[%d].default_value' % (n.name, idx)
                fcs = sorted([c for c in act.fcurves if c.data_path == path], key=lambda c: c.array_index)
                if not fcs: continue
                cur = [c.evaluate(f(t0)) for c in fcs]
                tgt = list(n0.inputs[idx].default_value) if len(fcs) > 1 else [n0.inputs[idx].default_value]
                for t_, v_ in ((t0, cur), (t0 + d, tgt)):
                    inp.default_value = v_ if len(fcs) > 1 else v_[0]; inp.keyframe_insert("default_value", frame=f(t_))
                n_ += 1
    return n_


G4 = {}   # 4章・5章で作った物（6章が使う）


def ch4(M, gl, cab, ph):
    """4章（S10〜S13）。3章の 1 台（cab）を 1 台目に、通りの奥と手前へ並べる"""
    # ---- 地面：3章までの床（200 m）を 4章の大きな地面に替える（同じ線の位置。替わり目は見えない）
    origin = _empty_fast((0, 0, 0), "c4_origin")
    old_floor = next(o for o in bpy.data.objects if o.type == "MESH" and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name == "bfloor")
    TSW = s("10-01") - 0.3
    vis(old_floor, None, TSW)
    gnd, f_line, f_map = big_ground(origin); vis(gnd, TSW, None)
    G4.update(f_line=f_line, f_map=f_map, cab=cab)            # 6章が使う（空のカットで地図を出す）
    fac_keys(f_line, [(-100.0, 0.0), (PL.T_RISE_SKY, 0.0), (PL.T_RISE_SKY + 3.0, 1.0), (PL.T_DOWN1 - 0.8, 1.0), (PL.T_DOWN1, 0.0)])
    fac_keys(f_map, [(-100.0, 0.0), (PL.T_MAP, 0.0), (PL.T_MAP + 0.6, 1.0), (PL.T_DOWN0 + 1.4, 1.0), (PL.T_DOWN0 + 2.0, 0.0)])
    # ---- 10-01：起き上がる。目の光がもどる。床のスマホが頭へ（動いてから。ワープさせない）
    M.flip_back(PL.T_GETUP, dur=1.0)
    M.glow(PL.T_GETUP + 0.8, 0.9)
    undim_lens(PL.T_GETUP + 0.8, 0.6)
    ev(PL.T_GETUP + 0.85, "pipo", 0.25, "maru_c")
    fph = TRACK["floor_phone"][0]
    hm = ph.constraints[0].target
    ct = fph.constraints.new("COPY_TRANSFORMS"); ct.target = hm
    ct.influence = 0.0; ct.keyframe_insert("influence", frame=f(-100.0)); ct.keyframe_insert("influence", frame=f(PL.T_PHUP0))
    ct.influence = 1.0; ct.keyframe_insert("influence", frame=f(PL.T_PHUP1))
    for o in fph.children_recursive:
        if o.type == "MESH": hide_key(o, PL.T_PHUP1 + 0.02, True)
    for o in ph.children_recursive:
        if o.type == "MESH": hide_key(o, PL.T_PHUP1 + 0.02, False)
    ev(PL.T_PHUP1, "tap", 0.3, "phone")
    # ---- 10-02：通りの先（+x）を向いて、うなずく。3章の 1 台の光を消す（4章の機械は動いていない）
    M.at(e("10-02") - 0.2, face=90.0)                     # その場で通りの先（+x）を向く（90° に約 2.5 秒。10-01 を言い終えてから回る）
    M.nod(e("10-02") + 0.05, n=1)
    emit_set(gl, PL.T_10 - 0.3, 3.2); emit_set(gl, PL.T_10 + 0.5, 0.0)   # 確認役：10-02 で言葉も音もなく消えた → 10 台が並ぶ時に、ほかと同じ「動いていない」機械に（音あり）
    ev(PL.T_10 - 0.3, "stop", 0.25, "")
    # ---- 10-03〜10-07：機械がせり上がる（言った数の時に、まるロボの近くから外へ）
    me = lite_machine_mesh(); col = bpy.context.scene.collection
    T_BACK = PL.T_DOWN0 + 1.1                            # 地上へ下りる途中（約 500 m）で、四角の色 → 本物の機械に替える
    T_HIDE = PL.T_1M                                      # 空から見る間は本物の機械を隠す
    hide_key(cab, T_HIDE, True); hide_key(cab, T_BACK, False)
    roof1 = plane(me.materials[3], (PL.MC_X, PL.MC_Y, PL.M_H + 0.01), (PL.M_L, PL.M_W)); vis(roof1, PL.T_10 - 0.1, T_HIDE); hide_key(roof1, T_BACK, False)   # 2 回目の確認役：3章の 1 台だけふたがなく、穴に見えた → 10 台が並ぶ時から、ふた
    for (x, y, flip, grp, j, k) in PL.c4_slots():
        o = bpy.data.objects.new("m4_%s_%d_%d" % (grp, j, k), me); col.objects.link(o)
        o.location = (x, y, 0.0); o.rotation_euler = (0, 0, math.pi if flip else 0.0)
        if grp == "far":
            vis(o, T_BACK, None)          # 地上へ戻る途中から（試しの絵：空からは細い黒い帯に見えた）
        else:
            tr = PL.c4_rise_t(x, y, grp)
            key(o, ("location", 2), -100.0, -2.7, "CONSTANT"); key(o, ("location", 2), tr, -2.7); key(o, ("location", 2), tr + 0.8, 0.0)
            vis(o, tr - 0.02, None); hide_key(o, T_HIDE, True); hide_key(o, T_BACK, False)   # 2 回目の確認役：空の四角のまん中に 1,000 台の所が窓に見えた → 空では四角の色だけ
    for tt, g_ in ((PL.T_10, 0.35), (PL.T_100, 0.4), (PL.T_1000, 0.45)):
        ev(tt - 0.1, "rise", g_, ""); ev(tt + 0.75, "gashan", g_ * 0.8, "")
    M.at(PL.T_10 + 0.2, look=12); M.at(e("10-04") - 0.2, look=0)
    M.look_around(s("10-06") + 0.6)
    M.at(PL.T_1000 + 0.3, look=14); M.at(s("11-01") + 0.5, look=14)
    # ---- 11：空から見る機械の四角（上から見た模様。1 万台・10 万台・109 万台で広がる）
    fm, ftx, fnt, fb = _img_mat("c4_field", "machines_top.png", rough=0.6, coords=origin,
                                scale=(1 / PL.C4_DX, 1 / PL.C4_DY, 1), loc=(-(PL.MC_X - PL.C4_DX / 2) / PL.C4_DX, -(PL.MOUTH_Y + 0.05 - PL.C4_DY) / PL.C4_DY, 0))
    mxf = fnt.nodes.new("ShaderNodeMix"); mxf.data_type = "RGBA"; mxf.inputs[7].default_value = (*srgb("#%02X%02X%02X" % tuple(int(v * 0.8) for v in json.load(open(os.path.join(TEX20, "machines_top.json")))["mean"]))[:3], 1.0)   # 模様の平均の色（tokyo_map.py が書く）の 0.8 倍。下書きの一覧：本物の 1,000 台（影がある）がまわりより暗く、穴に見えた（測ると 85 と 101）   # 試しの絵：うすい灰色で機械に見えなかった → 本物の機械の並び（上から 146,154,161）に近い濃さ。遠くでは模様の平均の色（細かい模様がちらつかないよう）
    fnt.links.new(ftx.outputs["Color"], mxf.inputs[6]); fnt.links.new(mxf.outputs[2], fb.inputs["Base Color"])
    fac_keys(mxf.inputs["Factor"], [(-100.0, 1.0)])   # いつも平らな色（ふたの絵の平均）。下書きの一覧：1 万台の高さでも、ふたの細かい点がちらついて砂あらしに見えた   # 下書きの一覧：10 万台で広がる時、細かい模様がちらついて曲がった線が見えた → 広がる前に平らな色へ
    field = plane(fm, (PL.SQ_C[0], PL.SQ_C[1], 0.03), (1.0, 1.0))
    G4.update(field=field, field_b=fb, roof1=roof1)
    S1, S2, S3 = PL.SQ_SIDE["1m"], PL.SQ_SIDE["10m"], PL.SQ_SIDE["109m"]
    for t_, sd in ((-100.0, 480.0), (PL.T_1M - 0.05, 480.0), (PL.T_1M + 0.55, S1), (PL.T_10M - 0.05, S1), (PL.T_10M + 0.55, S2), (PL.T_109M - 0.05, S2), (PL.T_109M + 0.55, S3)):
        key(field, "scale", t_, (sd / 2, sd / 2, 1.0))     # plane() は大きさ÷2 を scale にする（試しの絵：四角が 2 倍の大きさだった）
    vis(field, PL.T_1M - 0.06, T_BACK + 0.08)
    ev(PL.T_1M, "swish", 0.3, ""); ev(PL.T_10M, "swish", 0.3, "")
    # ---- 12-06：山手線の輪（黄緑の光る線でなぞる）と、輪の中をうすく塗る
    Y = json.load(open(os.path.join(TEX20, "yamanote.json")))["pts"]
    cu = bpy.data.curves.new("yamanote", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(len(Y))
    for i, (x, y) in enumerate(Y + [Y[0]]): sp.points[i].co = (PL.SQ_C[0] + x, PL.SQ_C[1] + y, 60.0, 1.0)
    cu.bevel_depth = 75.0; cu.bevel_resolution = 1
    ym = bpy.data.materials.new("yamanote_m"); ym.use_nodes = True; yb = ym.node_tree.nodes["Principled BSDF"]
    yb.inputs["Base Color"].default_value = srgb("#8BD23A"); yb.inputs["Emission Color"].default_value = srgb("#8BD23A"); yb.inputs["Emission Strength"].default_value = 2.0
    cu.materials.append(ym)
    yo = bpy.data.objects.new("yamanote", cu); col.objects.link(yo)
    cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=f(-100.0)); cu.keyframe_insert("bevel_factor_end", frame=f(PL.T_YAMA))
    cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=f(PL.T_YAMA + 1.6))
    vis(yo, PL.T_YAMA, s("12-07") + 0.3)
    fme = bpy.data.meshes.new("yama_fill"); fme.from_pydata([(PL.SQ_C[0] + x, PL.SQ_C[1] + y, 40.0) for x, y in Y], [], [tuple(range(len(Y)))])
    fmat = bpy.data.materials.new("yama_fill_m"); fmat.use_nodes = True; fb2 = fmat.node_tree.nodes["Principled BSDF"]
    fb2.inputs["Base Color"].default_value = srgb("#8BD23A"); fb2.inputs["Alpha"].default_value = 0.4; fb2.inputs["Emission Color"].default_value = srgb("#8BD23A"); fb2.inputs["Emission Strength"].default_value = 0.3
    fme.materials.append(fmat); fo = bpy.data.objects.new("yama_fill", fme); col.objects.link(fo)
    vis(fo, PL.T_YAMA + 1.6, s("12-07") + 0.3)
    if CLIPNAME == "D12d":   # v9 のあとの点検（blink_check）：D12d の頭 0.33 秒だけ緑の輪が映って消えた → このカットでは最初から出さない
        for o_ in (yo, fo): hide_key(o_, s("12-07") - 0.5, True)   # 前の「出す」キーのあと・カットの頭より前に、消すキーを打つ
    ev(PL.T_YAMA, "zoom", 0.25, "")
    # ---- 13：地上へ戻る → 見くらべる（頭の上のスマホと列）→ 見上げる → 首をかしげる → うなずく
    # 確認役：黒目が少し動くだけで「見くらべる」が見えなかった → 頭のスマホを大きく見上げ（30°）、列の方へ体ごと 45° 向き、また見上げる
    M.at(s("13-02") + 0.3, look=30); M.at(wp("13-02", "機械の列") + 0.9, face=135.0); M.at(wp("13-02", "機械の列") + 1.0, look=4)
    M.at(wp("13-02", "見くらべて") + 0.4, look=30); M.at(e("13-02") + 0.2, look=4); M.at(e("13-02") + 0.3, face=90.0)
    M.at(s("13-03") + 0.4, look=20)
    M.at(s("13-05") + 0.2, look=0); M.confused(s("13-05") + 0.5)
    M.nod(s("13-06") + 0.25, n=1)
    # ---- 2D の札の目じるし
    L2, H_ = PL.M_L / 2, PL.M_H + 0.05
    xa, xb = PL.MC_X - 2 * PL.C4_DX - L2, PL.MC_X + 2 * PL.C4_DX + L2
    for nm, (y0, y1) in (("gb", (PL.MOUTH_Y - PL.M_W, PL.MOUTH_Y)), ("gf", (PL.MOUTH_Y + PL.C4_AISLE, PL.MOUTH_Y + PL.C4_AISLE + PL.M_W))):   # 10-04：体育館の点線（5 台の段の角）
        for i, (x, y) in enumerate(((xa, y0), (xb, y0), (xb, y1), (xa, y1))): track("%s%d" % (nm, i), _empty_fast((x, y, H_)), 0.0)
    h3 = S3 / 2
    for i, (dx, dy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):   # 12-03・12-04：13.5 km の四角の角
        track("sq%d" % i, _empty_fast((PL.SQ_C[0] + dx * h3, PL.SQ_C[1] + dy * h3, 0.0)), 0.0)
    track("sq_c", _empty_fast((PL.SQ_C[0], PL.SQ_C[1], 0.0)), 0.0)
    yc = (sum(p[0] for p in Y) / len(Y), sum(p[1] for p in Y) / len(Y))
    track("yama_c", _empty_fast((PL.SQ_C[0] + yc[0], PL.SQ_C[1] + yc[1], 0.0)), 0.0)
    track("yama_n", _empty_fast((PL.SQ_C[0] + max(Y, key=lambda p: p[1])[0], PL.SQ_C[1] + max(p[1] for p in Y), 0.0)), 0.0)
    track("block_c", _empty_fast((PL.MC_X - PL.C4_DX / 2, PL.AISLE_Y, 2.4)), 0.0)
    track("row_far", _empty_fast((PL.MC_X + 40.0, PL.AISLE_Y + 3.0, 1.6)), 0.0)
    # 10-08：1,000 台の四角を、東京ドーム 1 つ分ずつ（はばの 1/3.6）に分ける線の角（ふたの高さ）
    bx0 = PL.MC_X - 25 * PL.C4_DX - PL.C4_DX / 2; bx1 = PL.MC_X + 24 * PL.C4_DX + PL.C4_DX / 2
    by0 = PL.C4_YB - 9 * PL.C4_DY - PL.C4_DY / 2; by1 = PL.C4_YF + 9 * PL.C4_DY + PL.C4_DY / 2
    for k, u in enumerate((0.0, 1.0, 2.0, 3.0, 3.5)):
        x_ = bx0 + (bx1 - bx0) * u / 3.6
        track("dm%d_0" % k, _empty_fast((x_, by0, PL.M_H + 0.05)), 0.0); track("dm%d_1" % k, _empty_fast((x_, by1, PL.M_H + 0.05)), 0.0)
    track("maru4", _empty_fast(PL.P_AISLE), 0.0)


# ======================================================================== 5章（S14）：電気を入れる → （想像の場面は 2D） → 降りて、明かりが消える。絵コンテ表：../絵コンテ_5章.md
def _wave_glow(m, gain=2.6, base=0.0):
    """4章の機械の材質（棚の面・ふたの絵）に、昔のスイッチの橙の光を足す。光るのは絵の明るい所（筒）だけ。
    まるロボの所から外へ、波のように光る（物の場所＝Object Info のまん中からの距離を、走る光の先と比べる）。降りると消える"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(tx.outputs["Color"], bw.inputs[0])
    mk = nt.nodes.new("ShaderNodeMapRange"); mk.inputs["From Min"].default_value = 0.10; mk.inputs["From Max"].default_value = 0.30   # 絵の色は線形の値（0.62 の明るさは 0.34）。試しの絵：0.45〜0.62 ではふたの筒の頭が光らなかった
    nt.links.new(bw.outputs[0], mk.inputs["Value"])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; ad.inputs[1].default_value = base; nt.links.new(mk.outputs["Result"], ad.inputs[0])   # ふたは全体もうすく光らせる（上から見て明かりの海に）
    oi = nt.nodes.new("ShaderNodeNewGeometry")   # 2 回目の確認役：物のまん中の場所で決めると、手前の棚が 1 台ずつ一度に光った → 面の点ごとの場所で、棚の上を順に光らせる
    dv = nt.nodes.new("ShaderNodeVectorMath"); dv.operation = "DISTANCE"; dv.inputs[1].default_value = (PL.P_BIG[0], PL.AISLE_Y, 0.0)
    nt.links.new(oi.outputs["Position"], dv.inputs[0])
    fr = nt.nodes.new("ShaderNodeValue"); fr.name = "wave_front"
    sb = nt.nodes.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; nt.links.new(fr.outputs[0], sb.inputs[0]); nt.links.new(dv.outputs["Value"], sb.inputs[1])
    mw = nt.nodes.new("ShaderNodeMapRange"); mw.inputs["From Min"].default_value = 0.0; mw.inputs["From Max"].default_value = 3.0
    nt.links.new(sb.outputs[0], mw.inputs["Value"])
    on = nt.nodes.new("ShaderNodeValue"); on.name = "wave_on"
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; nt.links.new(ad.outputs[0], m1.inputs[0]); nt.links.new(mw.outputs["Result"], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"; nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(on.outputs[0], m2.inputs[1])
    m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = "MULTIPLY"; m3.inputs[1].default_value = gain; nt.links.new(m2.outputs[0], m3.inputs[0])
    b.inputs["Emission Color"].default_value = srgb("#FF9A3C"); nt.links.new(m3.outputs[0], b.inputs["Emission Strength"])
    far = 1500.0
    tn, dn = PL.LIGHT_NEAR
    fac_keys(fr.outputs[0], [(-100.0, -20.0), (PL.T_LIGHT, 0.0), (PL.T_LIGHT + 0.8, 10.0), (PL.T_LIGHT + tn, dn)])   # 3 回目の確認役：手前の棚が 0.25 秒で全部ついた → はじめの 0.8 秒で 10 m   # まるロボの足もとから 0.6 秒で 14 m（手前の棚が順に）
    fr.outputs[0].default_value = far; fr.outputs[0].keyframe_insert("default_value", frame=f(PL.T_LIGHT + tn + (far - dn) / PL.LIGHT_V))
    for fc in nt.animation_data.action.fcurves:
        if "wave_front" in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    fac_keys(on.outputs[0], [(-100.0, 1.0), (PL.T_OFF5 + 0.05, 1.0), (PL.T_OFF5 + 0.6, 0.0)])   # 2 回目の確認役：消える瞬間が 1 コマ → 3 回目：なめらかな印では「ふう」の中まで残った → 着いてすぐ、0.55 秒でまっすぐ消す
    for fc in nt.animation_data.action.fcurves:
        if "wave_on" in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


NO_SOUND = []   # (音の種類, 始め, 終わり)：この間はその音を鳴らさない
GAIN5 = []      # (音の種類, 始め, 終わり, かける数)：この間のその音を小さく


def ch5(M, gl):
    """5章（S14）。4章の物（機械の列・まるロボ・地面）の上に、大きなスイッチと、機械の光を足す"""
    # ---- 14-01：大きなスイッチが床からせり上がる（1章のボタンを 1.6 倍）。「えいっ」で跳び乗る → カチッ・黄色
    root, gm, top = button((PL.P_BIG[0], PL.P_BIG[1]), "big_sw")
    G4.update(big_sw=root)
    k_ = PL.BIG_R / PL.BTN_R; root.scale = (k_, k_, k_)
    key(root, ("location", 2), -100.0, -PL.BIG_H - 0.03, "CONSTANT"); key(root, ("location", 2), PL.T_BIG_UP0, -PL.BIG_H - 0.03); key(root, ("location", 2), PL.T_BIG_UP1, 0.0)
    for o in [root] + list(root.children_recursive): vis(o, PL.T_BIG_UP0 - 0.05, None)
    ev(PL.T_BIG_UP0 + 0.05, "rise", 0.25, "big_sw"); ev(PL.T_BIG_UP1, "pop", 0.2, "big_sw")
    track("big_sw", _empty_fast((PL.P_BIG[0], PL.P_BIG[1], PL.BIG_H + 0.05)), 0.0)
    UP_, DN_ = PL.BTN_H / 2 + 0.004, PL.BTN_H / 2 - 0.008          # 1章のボタンと同じ（大きさは root で 1.6 倍）。乗っている間ずっと沈む
    z_on = k_ * (DN_ + (PL.BTN_H - 0.008) / 2)                       # 沈んだ上の面の高さ（足を置く高さ）
    M.jump(PL.T_EI, (PL.P_BIG[0], PL.P_BIG[1], z_on))
    T_LEAVE5 = PL.T_OFF5 - 0.4                                      # うしろへ跳び降りる時の、足が離れるころ
    for t_, v_ in ((-100.0, UP_), (PL.T_EI - 0.05, UP_), (PL.T_EI, DN_), (T_LEAVE5, DN_), (T_LEAVE5 + 0.12, UP_)):
        key(top, ("location", 2), t_, v_)
    ev(PL.T_EI, "click", 0.45, "big_sw"); btn_set(gm, PL.T_EI, True)
    # ---- 14-02：機械の列に、明かりがずらっと走る（まるロボの所から外へ）。3章の 1 台も光る。言い終えて、喜んで跳ねる
    for nm in ("c4_rack", "c4_roof"):
        m_ = bpy.data.materials.get(nm)
        if m_: _wave_glow(m_, 2.6 if nm == "c4_rack" else 2.4)   # 確認役：ふたを全体に光らせると、上から橙のタイルの床に見えた → 筒の頭（点）だけ光らせる
    # 確認役：昼の明るい空と床では、光が走るのが見えにくい・上からは床に見えた → 明かりがついている間は、空と日の光を暗くする（劇の照明を落とすように）
    wn = bpy.context.scene.world.node_tree.nodes.get("Background")
    suns = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    for t_, v_ in ((-100.0, 1.0), (s("14-02") - 0.1, 1.0), (PL.T_LIGHT - 0.2, 0.12), (PL.T_OFF5 + 0.05, 0.12), (PL.T_OFF5 + 0.9, 1.0)):   # 2 回目の確認役：0.3 では空が明るい灰色のまま → 0.12。3 回目：光がつく前から暗く（14-02 の頭から）
        if wn: wn.inputs["Strength"].default_value = 0.9 * v_; wn.inputs["Strength"].keyframe_insert("default_value", frame=f(t_))
        for o in suns: o.data.energy = 3.2 * v_; o.data.keyframe_insert("energy", frame=f(t_))
    emit_set(gl, PL.T_LIGHT, 0.0); emit_set(gl, PL.T_LIGHT + 0.3, 1.8); emit_set(gl, PL.T_OFF5 + 0.05, 1.8); emit_set(gl, PL.T_OFF5 + 0.6, 0.0)
    ev(PL.T_LIGHT, "pipo", 0.25, ""); ev(PL.T_LIGHT + 0.1, "twinkle", 0.22, "")
    M.at(PL.T_LIGHT + 0.3, look=10); M.glow(PL.T_LIGHT + 0.2, 1.3)
    M.hops(PL.T_JOY5, n=2, height=0.08)
    # ---- 14-04〜14-14（想像の場面の間）：右下の小窓に映すまるロボ（スイッチの上のまま）。確認役：60 秒まるロボが出ない → 話に合わせて反応
    M.surprise(PL.T_DARK0 + 0.3)                                   # 明かりが消えていく
    M.confused(s("14-05") + 0.3)                                   # いったい何が？
    M.at(wp("14-08", "約1億6千万キロワット") - 0.3, look=14); M.surprise(wp("14-08", "約1億6千万キロワット") + 0.2)   # 大きな数に驚く
    M.at(s("14-10") + 0.2, look=0); M.nod(wp("14-10", "8月5日") + 0.1, n=1)
    M.surprise(wp("14-12", "ほぼ同じ") + 0.1)                       # ほぼ同じ！
    M.gakkuri(wp("14-14", "足りなく"), e("14-14") - 0.6)             # がっくり
    # ---- 14-15：あわてて、うしろへ跳び降りる（向きは変えない）→ スイッチが灰色・機械の明かりが消える
    M.at(PL.T_SURP5 - 0.1, look=0); M.glow(PL.T_SURP5, 0.9)
    M.surprise(PL.T_SURP5)
    M.wobble(PL.T_SURP5 + 1.3, PL.T_OFF5 - 0.75, deg=14, period=0.25)   # 確認役：「あわてて」なのに立ったまま → 驚いたあと、ぶるぶるふるえてから跳び降りる
    GAIN5.append(("beep_surprise", PL.T_SURP5 - 0.1, PL.T_SURP5 + 1.0, 0.45))   # 確認役：いちばん大きい電子音が声と重なった → 小さく
    M.hopto(PL.T_OFF5, (PL.P_AISLE[0], PL.P_AISLE[1], 0.0))
    ev(T_LEAVE5 + 0.05, "click", 0.35, "big_sw"); btn_set(gm, PL.T_OFF5, False)
    ev(PL.T_OFF5 + 0.1, "stop", 0.25, "")
    # ---- 14-16：ふう（ため息）
    M.sigh(PL.T_FUU); NO_SOUND.append(("sigh", PL.T_FUU - 0.3, PL.T_FUU + 2.5))   # 声の「ふう」と同じ所なので、ため息の電子音は鳴らさない（16本目の決まり）


# ======================================================================== 6章（S15〜S18）：もしも電気が足りたら → 切れる・遠い・熱い。絵コンテ表：../絵コンテ_6章.md
def dead_tube(name, x, y, z, t_brk, t_fix=None, sx=-1):
    """切れた昔のスイッチ：棚の面（x）の光る筒の前に、光らない灰色の筒と、棚の地の色の板を置く。
    t_brk に白く光ってから灰色に（ぷつっ）。t_fix で消える（取りかえて、また光る筒に）。sx：棚の面が向く側（−1＝−x）"""
    root = empty((x, y, z)); root.name = name
    mb = bpy.data.materials.new(name + "_bg"); mb.use_nodes = True; bb = mb.node_tree.nodes["Principled BSDF"]
    bb.inputs["Base Color"].default_value = srgb("#2A2E35"); bb.inputs["Roughness"].default_value = 0.6
    cube(mb, (sx * 0.004, 0.0, 0.0), (0.004, 0.085, 0.205), parent=root)
    mg = bpy.data.materials.new(name + "_g"); mg.use_nodes = True; bg = mg.node_tree.nodes["Principled BSDF"]
    bg.inputs["Base Color"].default_value = srgb("#8E96A0"); bg.inputs["Roughness"].default_value = 0.3
    bg.inputs["Emission Color"].default_value = srgb("#FFF4E0")
    for t_, v_ in ((-100.0, 0.0), (t_brk - 0.02, 0.0), (t_brk, 9.0), (t_brk + 0.12, 9.0), (t_brk + 0.3, 0.0)):   # 切れる時に白く光る（電球が切れる時のように）
        bg.inputs["Emission Strength"].default_value = v_; bg.inputs["Emission Strength"].keyframe_insert("default_value", frame=f(t_))
    cyl(mg, (sx * 0.024, 0.0, -0.012), 0.02, 0.135, parent=root, verts=16)
    sphere(mg, (sx * 0.024, 0.0, 0.055), 0.02, parent=root, seg=16)
    vis(root, t_brk - 0.02, t_fix)
    track(name, root, 0.0)
    return root


def lens6(t0, d, dim):
    """目（レンズ）の光を t0 から d 秒で下げる（dim=True）・もどす（False）。3章で作った「… dim」の材質に印を足す（dim_lens・undim_lens と同じ値）"""
    for m2 in list(bpy.data.materials):
        if not m2.name.endswith(" dim") or not m2.node_tree.animation_data: continue
        src = bpy.data.materials.get(m2.name[:-4]); act = m2.node_tree.animation_data.action
        for n in m2.node_tree.nodes:
            n0 = src.node_tree.nodes.get(n.name) if src else None
            if n0 is None: continue
            for idx, inp in enumerate(n.inputs):
                path = 'nodes["%s"].inputs[%d].default_value' % (n.name, idx)
                fcs = sorted([c for c in act.fcurves if c.data_path == path], key=lambda c: c.array_index)
                if not fcs: continue
                cur = [c.evaluate(f(t0)) for c in fcs]
                full = list(n0.inputs[idx].default_value) if len(fcs) > 1 else [n0.inputs[idx].default_value]
                if not dim: tgt = full
                elif inp.name == "Emission Strength": tgt = [full[0] * 0.25]
                elif inp.name == "Base Color": tgt = [0.05, 0.09, 0.11, 1.0]
                elif inp.name == "Emission Color": tgt = [0.10, 0.22, 0.26, 1.0]
                else: continue
                for t_, v_ in ((t0, cur), (t0 + d, tgt)):
                    inp.default_value = v_ if len(fcs) > 1 else v_[0]; inp.keyframe_insert("default_value", frame=f(t_))


def ch6(M, gl):
    """6章（S15〜S18）。4章・5章の物（機械の列・まるロボ・地面・四角）を使い、機械を全部光らせる。
    空から見るカット（PL.SKY6）は、カットごとに本物の機械を隠し、四角の模様と地図を出す（つなぎは溶かすので、前のカットの絵は止めてある）"""
    T0c = CLOCK["T0"] - 0.02
    # ---- 15-01：機械が全部光る（5章の光の材質をもう一度つける。空と日の光はふつう）
    for nm in ("c4_rack", "c4_roof"):
        m_ = bpy.data.materials.get(nm)
        on = m_.node_tree.nodes.get("wave_on") if m_ else None
        if on is None: continue
        fac_keys(on.outputs[0], [(PL.T_LIT6 - 0.3, 0.0), (PL.T_LIT6, 1.0)])
        for fc in m_.node_tree.animation_data.action.fcurves:
            if "wave_on" in fc.data_path:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    emit_set(gl, PL.T_LIT6, 1.8)
    rm_ = bpy.data.materials.get("c4_roof")                 # 確認役：上から見ると機械が茶色で、光っていない → 6章はふたを強く光らせる
    if rm_:
        for n_ in rm_.node_tree.nodes:
            if n_.type == "MATH" and n_.operation == "MULTIPLY" and not n_.inputs[1].is_linked and abs(n_.inputs[1].default_value - 2.4) < 1e-6: n_.inputs[1].default_value = 6.0
            if n_.type == "MATH" and n_.operation == "ADD" and not n_.inputs[1].is_linked: n_.inputs[1].default_value = 0.15
    # ---- 大きなスイッチは床へ沈める（空のカットの間。5章でせり上がった逆）
    bs = G4.get("big_sw")
    if bs: key(bs, ("location", 2), PL.T_LIT6, 0.0); key(bs, ("location", 2), PL.T_LIT6 + 0.5, -PL.BIG_H - 0.03)
    # ---- 空から見る四角：橙に光る（18-04 で赤く）
    fb = G4["field_b"]
    fb.inputs["Emission Color"].default_value = srgb("#FF9A3C")
    for n_ in G4["field"].material_slots[0].material.node_tree.nodes:   # 試しの絵：地の色（明るい灰）に光を足すと白っぽい桃色 → 地を暗くして、光の色が出るように
        if n_.type == "MIX" and n_.data_type == "RGBA": n_.inputs[7].default_value = (*srgb("#20160F")[:3], 1.0)
    # 試しの絵：0.9 では、うすい桃色の平らな四角で、光る機械に見えなかった → 強く
    for t_, v_ in ((-100.0, 0.0), (PL.T_FIELD6, 0.0), (PL.T_FIELD6 + 0.5, 1.1), (PL.T_RED6 - 0.05, 1.1), (PL.T_RED6 + 0.6, 1.4)):
        fb.inputs["Emission Strength"].default_value = v_; fb.inputs["Emission Strength"].keyframe_insert("default_value", frame=f(t_))
    for t_, c_ in ((-100.0, "#FF9A3C"), (PL.T_RED6 - 0.05, "#FF9A3C"), (PL.T_RED6 + 0.6, "#FF2A10")):
        fb.inputs["Emission Color"].default_value = srgb(c_); fb.inputs["Emission Color"].keyframe_insert("default_value", frame=f(t_))
    # ---- カットごとの舞台：空のカットは本物の機械を隠して四角と地図。地上・白い床のカットは 4章の終わりと同じ（四角は隠れ、地図なし）
    if CLIPNAME in PL.SKY6:
        for o in bpy.data.objects:
            if o.name.startswith("m4_"): hide_key(o, T0c, True)
        for o in (G4["cab"], G4["roof1"]): hide_key(o, T0c, True)
        hide_key(G4["field"], T0c, False)
        fac_keys(G4["f_map"], [(T0c, 1.0)]); fac_keys(G4["f_line"], [(T0c, 1.0)])
    # ---- まるロボ：通りから持ち場（手前の 1 台の口の中、右の棚の面に沿って奥を向く）へ歩く（空のカットの間）
    M.run(PL.T_GO6, PL.T_AT6, PL.P6_1)                     # 見えない所で走る（空のカットの間）
    QUIET_RANGES.append((s("15-01") - 0.3, s("15-03") - 0.3))   # 組み立てた動画：空から見る間（まるロボは四角のまん中の見えない点）に足音が鳴った → 鳴らさない
    M.at(PL.T_AT6 + 0.05, face=180.0)                      # 奥（+y）を向く。棚の面は体の右
    M.shake(PL.T_NO6)                                       # 15-03「動きません」（確認役：真横では分からない → 奥（カメラ）を向いてから）
    M.nod(wp("15-04", "3つ") + 0.1, n=1)
    # ---- 16-01：T1 が切れる → 見る。16-04：頭で押しこむ → また光る
    t1 = dead_tube("dead_T1", PL.XA6, PL.tube_y6(PL.I_T1), PL.tube_z6(0), PL.T_BRK1, PL.T_FIX1 + 0.05)
    ev(PL.T_BRK1, "putsu", 0.3, "dead_T1")
    M.at(PL.T_BRK1 + 0.25, face=140.0); M.at(s("16-02") + 1.2, face=180.0)
    M.walk(PL.T_FIX1 - 1.4, PL.T_FIX1 - 0.55, PL.P6_1b)     # 筒の横まで 0.11 m 進む
    M.tilt(PL.T_FIX1 - 0.4, 28, d=0.4); M.push(PL.T_FIX1 - 0.4, d=0.4); M.tilt(PL.T_FIX1 + 0.35, 0, d=0.4)      # 体を前と右へかたむけて、頭で筒を押す
    ev(PL.T_FIX1, "click", 0.35, "dead_T1"); ev(PL.T_FIX1 + 0.15, "pipo", 0.22, "maru_c")
    M.nod(e("16-04") - 0.3, n=1)
    # ---- 16-06〜16-07（空から）：小窓のまるロボが、あちこちで切れるのに驚く
    M.surprise(PL.T_DOTS6 + 0.5); M.look_around(wp("16-07", "どこかで"))
    # ---- 16-08：T2 へ走る（棚に沿って奥へ。向きは変えない）→ 16-09：押しこむ。うしろで次々に切れる
    t2 = dead_tube("dead_T2", PL.XA6, PL.tube_y6(PL.I_T2), PL.tube_z6(0), PL.T_DOTS6 + 1.0, PL.T_FIX2 + 0.05)
    M.run(PL.T_RUN6, PL.T_RUN6_AT, PL.P6_2b); RUN_RANGES.append((PL.T_RUN6, PL.T_RUN6_AT + 0.1))
    M.tilt(PL.T_FIX2 - 0.4, 30, d=0.4); M.push(PL.T_FIX2 - 0.4, d=0.4); M.tilt(PL.T_FIX2 + 0.35, 0, d=0.4)
    ev(PL.T_FIX2, "click", 0.35, "dead_T2")
    # うしろの棚（まるロボより口に近い側）で切れる：右の棚の上の段・左の棚
    # 下書きの試しの絵：まるロボより口に近い側では、奥から撮ると小さくて見えなかった → 16-09 の 5 本はカメラとまるロボのあいだ（右の棚の、まるロボより奥）、16-10 の 2 本はまるロボの向こう
    # 組み立てた動画：上の段（5 段目）は画面の上の外・奥の 2 本は画面の左の外で、見えなかった → カメラの中に入る下の段・近い所
    spots = [(126, 1), (124, 3), (122, 2), (120, 1), (118, 2), (140, 0), (144, 0)]   # 確認役：横から追うカメラにしたので、まるロボの先（奥）の棚
    for k, (t_, (i_, row_)) in enumerate(zip(PL.T_BRK_MANY, spots)):
        dead_tube("dead_%d" % k, PL.XA6, PL.tube_y6(i_), PL.tube_z6(row_), t_, None, -1)
        ev(t_, "putsu", 0.2 - 0.015 * k, "dead_%d" % k)
    M.surprise(PL.T_FIX2 + 1.0)                             # 押し終わってから、うしろで切れていくのに驚く（押している間に驚かせると、かたむいたままになった）
    # ---- 16-10：目の光が下がって、がっくり
    lens6(PL.T_DIM6, 1.2, True); M.gakkuri(PL.T_DIM6 + 0.2, e("16-10") + 0.5)
    lens6(s("17-05") + 0.3, 0.6, False)                     # 17-05 からは小窓で反応するので、目をもどす
    # ---- 17（小窓）：17-09 首をかしげる・17-10 驚く
    M.confused(wp("17-09", "それだけ") + 0.1); M.surprise(wp("17-10", "何十万回") + 0.3)
    # ---- 18：汗（2D の吹き出し）・暑くてゆらゆら・18-05 うつむく
    M.wobble(PL.T_HEAT6, e("18-04") + 0.3, deg=6, period=0.6)
    M.at(PL.T_GAK6, look=-16); lens6(PL.T_GAK6, 0.8, True)   # 18-05 うつむく（確認役：がっくりは前へ倒れたように見えた → 下を向いて目の光を下げる）
    track("maru6", _empty_fast((PL.MX6, PL.tube_y6(PL.I_T2), 0.0)), 0.0)
    # ---- 17-02〜17-04・17-11：機械のない白い床に、ボタン 3 つ（線でつなぐ）。合図は黄色い光の点
    px, py = PL.P_DEMO
    xs = [px - PL.DEMO_DX, px, px + PL.DEMO_DX]
    gms = []
    for i, x_ in enumerate(xs):
        r_, gm_, top_ = button((x_, py), "demo%d" % i); gms.append(gm_)
        tu = PL.T_DEMO_UP + 0.15 * i
        key(r_, ("location", 2), -100.0, -PL.BTN_H - 0.03, "CONSTANT"); key(r_, ("location", 2), tu, -PL.BTN_H - 0.03); key(r_, ("location", 2), tu + 0.5, 0.0)
        track("demo%d" % i, r_, PL.BTN_H + 0.02)
        ev(tu + 0.05, "rise", 0.18, "demo%d" % i)
    wm = _m("demo_wire", "#30343B", rough=0.5)
    for i in range(2):
        a_, b_ = xs[i] + PL.BTN_R + 0.02, xs[i + 1] - PL.BTN_R - 0.02
        w_ = cyl(wm, ((a_ + b_) / 2, py, 0.012), 0.009, b_ - a_, rot=(0, R(90), 0), verts=10)
        vis(w_, PL.T_DEMO_UP + 0.15 * (i + 1) + 0.45, None)   # 一覧：ボタンがせり上がる前に、線だけ宙に浮いていた → 両はしのボタンが上がってから
    dm = glow_obj_mat("demo_sig", "#FFC828", 6.0)
    def sig_dot(nm, pts):
        o = sphere(dm, (pts[0][1], py, 0.05), 0.05, seg=16); o.name = nm   # 試しの絵：小さくて点に見えない → 大きく
        for t_, x_ in pts: key(o, ("location", 0), t_, x_, "LINEAR")
        vis(o, pts[0][0] - 0.01, pts[-1][0] + 0.02); track(nm, o, 0.0)
    L0, L1 = xs[0] + PL.BTN_R + 0.02, xs[1] - PL.BTN_R - 0.02
    R0, R1 = xs[1] + PL.BTN_R + 0.02, xs[2] - PL.BTN_R - 0.02
    btn_set(gms[0], PL.T_SIG_A, True); ev(PL.T_SIG_A, "click", 0.3, "demo0")
    sig_dot("sig_a", [(PL.T_SIG_A + 0.25, L0), (PL.T_SIG_B - 0.05, L1)])
    btn_set(gms[1], PL.T_SIG_B, True); ev(PL.T_SIG_B, "click", 0.3, "demo1"); ev(PL.T_SIG_A + 0.25, "pi", 0.18, "sig_a")
    sig_dot("sig_b", [(PL.T_SIG_C0, R0), (PL.T_SIG_C - 0.05, R1)])
    btn_set(gms[2], PL.T_SIG_C, True); ev(PL.T_SIG_C, "click", 0.3, "demo2")
    # 17-11：もう一度（まん中・右は消える）。点は線のまん中で、ほとんど止まっている
    for i in (1, 2): btn_set(gms[i], s("17-05") + 0.5, False)
    sig_dot("sig_c", [(s("17-11") - 0.3, L0 + 0.12), (e("17-11") + 1.0, L0 + 0.24)])


# ======================================================================== 7章・まとめ（S19〜S22）：最初の不思議にもどる → 80 年を早送り → この先 → まとめ。絵コンテ表：../絵コンテ_7章.md
def _hide_all(o, t, hidden=True):
    hide_key(o, t, hidden)


def _sm(name, col, glow=0.0, rough=0.4):
    """色と光の材質（あとで光の強さに印を打つ）"""
    return glow_obj_mat(name, col, glow)


def ch7(M, gl, ph):
    """7章（S19〜S22）。6章の終わり（機械の中のまるロボ）から。S20 で機械が縮んでまるロボの頭のスマホにもどり、白い床に立つ"""
    T0c = CLOCK["T0"] - 0.02
    # ---- 19-01：顔を上げ、目の光がもどる → 頭の上のスマホを見上げる
    M.at(PL.T_UP7, look=0); lens6(PL.T_UP7, 0.6, False); M.glow(PL.T_UP7 + 0.2, 1.0)
    ev(PL.T_UP7 + 0.35, "pipo", 0.22, "maru_c")
    M.at(PL.T_UP7 + 1.1, look=15)
    # ---- 19-02：首をかしげる。19-03：スマホをのせて棚に沿って歩く（持ち運ぶ）→ 首を横にふる。19-04：うなずく
    M.confused(PL.T_WHY7)
    M.at(s("19-03") - 0.25, look=0)                          # 歩く前に見上げをもどす（SKILL：見上げは体ごと傾く）
    M.walk(PL.T_WALK7_0, PL.T_WALK7_1, PL.P7); STEP_MIN.append((PL.T_WALK7_0 - 0.5, PL.T_WALK7_1 + 0.3, 0.1))
    M.shake(PL.T_SHAKE7)
    M.nod(PL.T_NOD7, n=1)
    # ---- 19-05〜19-08（白い床の模型の間）：右下の小窓のまるロボが反応する
    M.surprise(wp("19-05", "あっという間") + 0.35)
    M.nod(wp("19-06", "熱も") + 0.5, n=1)
    M.nod(wp("19-07", "ほとんど") + 0.1, n=1)
    M.glow(PL.T_FAST7, 1.3); M.nod(wp("19-08", "できるように") + 0.1, n=1)
    # ---- 19-09：うなずく（2 回）
    M.nod(PL.T_NOD7b, n=2); M.glow(PL.T_NOD7b, 1.2)
    # ---- 19-05：くらべる模型 1（左：1章の大きさのボタン 2 つが遠い／右：0.4 倍のボタン 2 つがすぐとなり）
    px, py = PL.P_DEMO7
    wm7 = _m("demo7_wire", "#30343B", rough=0.5)
    dm7 = glow_obj_mat("demo7_sig", "#FFC828", 6.0)
    def pair(x0, gap, k_, nm, t_up, py=py):
        """ボタン 2 つ（大きさ k_）を gap（線の長さ）はなして並べる。戻り値：(光る材質 2 つ, 線の左はし, 右はし)"""
        r_ = PL.BTN_R * k_; xs_ = [x0, x0 + 2 * r_ + gap]
        gms_ = []
        for i, x_ in enumerate(xs_):
            rt, gm_, top_ = button((x_, py), "%s%d" % (nm, i)); rt.scale = (k_, k_, k_); gms_.append(gm_)
            if t_up is not None:
                key(rt, ("location", 2), -100.0, -PL.BTN_H * k_ - 0.03, "CONSTANT"); key(rt, ("location", 2), t_up + 0.12 * i, -PL.BTN_H * k_ - 0.03); key(rt, ("location", 2), t_up + 0.12 * i + 0.45, 0.0)
                ev(t_up + 0.12 * i + 0.05, "rise", 0.16, "%s%d" % (nm, i))
            track("%s%d" % (nm, i), rt, PL.BTN_H * k_ + 0.02)
        a_, b_ = xs_[0] + r_ + 0.01, xs_[1] - r_ - 0.01
        w_ = cyl(wm7, ((a_ + b_) / 2, py, 0.012 * k_ + 0.004), 0.009 * max(k_, 0.6), b_ - a_, rot=(0, R(90), 0), verts=10)
        if t_up is not None: vis(w_, t_up + 0.6, None)
        track(nm + "_c", _empty_fast(((xs_[0] + xs_[1]) / 2, py, 0.0)), 0.0)
        return gms_, a_, b_
    gF, aF, bF = pair(px - 1.25, PL.FAR_GAP7, 1.0, "far7_", None)          # 遠い 2 つ（奥の列。はじめから）
    gN, aN, bN = pair(px - 0.74, PL.NEAR_GAP7, 0.4, "near7_", PL.T_SMALL7, py - 0.5)   # 近い 2 つ（手前の列のまん中。「すぐとなりに」でせり上がる）。確認役 v8 の 2：右はしでは札と小窓の下に隠れた → 2 列にして、札・小窓をよけたまん中に（proj7 で計算）
    def sig7(nm, a_, b_, t0_, r_, py=py):
        o = sphere(dm7, (a_, py, 0.05), r_, seg=16); o.name = nm
        t1_ = t0_ + (b_ - a_) / PL.SIG_V7
        key(o, ("location", 0), t0_, a_, "LINEAR"); key(o, ("location", 0), t1_, b_, "LINEAR")
        vis(o, t0_ - 0.01, t1_ + 0.02); track(nm, o, 0.0)
        return t1_
    for gms_, a_, b_, nm, r_, yy in ((gF, aF, bF, "sigF7", 0.05, py), (gN, aN, bN, "sigN7", 0.03, py - 0.5)):
        btn_set(gms_[0], PL.T_SIG7, True); ev(PL.T_SIG7, "click", 0.25, "far7_0" if nm == "sigF7" else "near7_0")
        t_at = sig7(nm, a_, b_, PL.T_SIG7 + 0.05, r_, yy)
        btn_set(gms_[1], t_at, True); ev(t_at, "pi", 0.22, "far7_1" if nm == "sigF7" else "near7_1")
    # ---- 19-06〜19-08：くらべる模型 2（左：昔のスイッチ／右：今のスイッチ＝暗い板の青緑の点）
    cx, cy = PL.P_CMP7
    tb7, fm7 = tube_obj((cx - 0.1, cy - 0.15, 0.0), 1.0, "tube7")   # 確認役 v8 の 3：今のスイッチの板が筒より大きく見え、言葉と逆 → 筒を手前に、今のスイッチは小さな点だけ奥に
    track("tube7", tb7, 0.05); track("tube7_top", tb7, PL.TUBE_H + 0.02); track("tube7_mid", tb7, PL.TUBE_H * 0.55)
    emit_set(fm7, s("19-06") - 0.5, 2.0)                       # 働いている（ぼんやり橙）
    emit_set(fm7, PL.T_HOT7, 9.0)                               # 「熱も」で強く橙に（熱い）
    emit_set(TUBE_MATS["glass"], -100.0, 0.0); emit_set(TUBE_MATS["glass"], PL.T_HOT7, 0.0); emit_set(TUBE_MATS["glass"], PL.T_HOT7 + 0.4, 0.9)
    emit_set(fm7, PL.T_BRK7 - 0.05, 9.0); emit_set(fm7, PL.T_BRK7, 30.0); emit_set(fm7, PL.T_BRK7 + 0.15, 0.0)   # ぷつっ（白く光って消える）
    emit_set(TUBE_MATS["glass"], PL.T_BRK7 + 0.1, 0.0)
    ev(PL.T_BRK7, "putsu", 0.4, "tube7")
    pm7 = _m("now7_plate", "#2A2E36", rough=0.5)
    NX7, NY7 = cx + 0.2, cy + 0.12                                  # 今のスイッチ（奥）
    plate7 = cube(pm7, (NX7, NY7, 0.005), (0.045, 0.045, 0.01), bevel=0.002)   # 確認役 v8 の 3：点だけ（筒より小さく）。台は小さな黒い粒
    nd7 = glow_obj_mat("now7_dot", "#2FD9C8", 5.0)
    dot7 = sphere(nd7, (NX7, NY7, 0.014), 0.008, seg=12)
    track("now7", plate7, 0.02)
    if CLIPNAME == "H19h": vis(tb7, None, -50.0)                     # 確認役 v8 の 19：19-08 の寄りで、筒が左の札の裏にかくれ、切りかえで急に大きく見えた → 19-08 のカットでは出さない（時刻で消すと、つなぎの途中で消えた）
    # 19-08：板が 10×10 の点に（5章と同じ）。速くちかちか（1 秒に 5 回ほど）
    gd = [glow_obj_mat("now7_g%d" % i, "#2FD9C8", 0.0) for i in range(4)]
    for m_ in gd: m_.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = srgb("#16403D")
    big7 = cube(pm7, (NX7, NY7, 0.01), (0.34, 0.34, 0.02), bevel=0.004)
    dsrc = sphere(gd[0], (0, 0, -50), 0.009, seg=10); dsrc.hide_render = True
    grid = []
    rnd = random.Random(7)
    for k_ in range(100):
        i, j = k_ % 10, k_ // 10
        o = dsrc.copy(); bpy.context.scene.collection.objects.link(o); o.location = (NX7 - 0.135 + i * 0.03, NY7 - 0.135 + j * 0.03, 0.03); o.hide_render = False
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = gd[rnd.randrange(4)]
        grid.append(o)
    for o in [big7] + grid: vis(o, s("19-08") + 0.15, None)       # 3 回目：19-08 の頭 1.3 秒、小さな点だけ → 文の頭から板（ちかちかは「速く」から）
    for o in (plate7, dot7): vis(o, None, s("19-08") + 0.15)
    if CLIPNAME == "H19h":   # v9 のあとの点検（blink_check）：H19h の頭 0.2 秒だけ小さな点が映り、板に替わった → このカットでは最初から板
        for o in [big7] + grid: hide_key(o, s("19-08") - 0.5, False)   # カットの頭より前に替えておく
        for o in (plate7, dot7): hide_key(o, s("19-08") - 0.5, True)
    for i, m_ in enumerate(gd):
        t_ = PL.T_FAST7 + 0.05 * i; on = True
        while t_ < e("19-08") + 0.8:
            emit_set(m_, t_, 5.0 if on else 0.3); on = not on; t_ += 0.1
    ev(PL.T_FAST7, "chichi", 0.2, "now7")
    track("grid7", big7, 0.03)
    # ---- S20：機械は縮んで、まるロボの頭の上のスマホにもどる（空から下りるカット H20a からあとは、機械も 6章の切れた筒も出さない）
    M.at(s("20-03"), face=0.0)                                 # 空のカットの間に、手前（−y）を向く（下りてきたカメラの方）。確認役 v8 の 20：20-01 の前に向き直りが映った → 空のカットのまん中で
    QUIET_RANGES.append((s("20-01") - 0.5, PL.T_LAND7 - 0.5))   # 空から見る間（まるロボは見えない）の向き直りの足音は鳴らさない
    after = CLOCK["T0"] >= PL.T_SKY7 - 0.2
    if after:
        for o in bpy.data.objects:
            if o.name.startswith("m4_") or o.name.startswith("dead_"): hide_key(o, T0c, True)
        for o in (G4["cab"], G4["roof1"]): _hide_all(o, T0c, True)
    fb = G4["field_b"]; field = G4["field"]
    fac_keys(fb.inputs["Emission Color"], [(PL.T_SKY7 - 0.3, (*srgb("#FF2A10")[:3], 1.0)), (PL.T_SKY7 - 0.1, (*srgb("#FF9A3C")[:3], 1.0))])   # 18-04 の赤から橙へもどす
    fac_keys(fb.inputs["Emission Strength"], [(PL.T_SKY7 - 0.3, 1.4), (PL.T_SKY7 - 0.1, 1.1)])
    if CLIPNAME in PL.SKY7:
        hide_key(field, T0c, False)
        fac_keys(G4["f_map"], [(T0c, 1.0)]); fac_keys(G4["f_line"], [(T0c, 1.0)])
        fac_keys(G4["f_map"], [(PL.T_DESC7 + 1.2, 1.0), (PL.T_DESC7 + 2.2, 0.0)])     # 下りる途中で、地図から白い床の線へ（確認役 v8 の 21：地図に寄りすぎて水の色のかたまり → 早める）
        fac_keys(G4["f_line"], [(PL.T_DESC7 + 1.2, 1.0), (PL.T_DESC7 + 2.2, 0.0)])
        # 四角の大きさ・まん中：言った時に段々に縮む（カメラは 20-05 まで止める）→ 20-06 で下りるカメラより速く縮み、まるロボの前の床へ寄る
        #   → 20-07 で、まるロボより小さな光の玉になって上がり、頭のスマホに入る（確認役 v8 の 1：敷物のように広がって消えるだけだった）
        S3 = PL.SQ_SIDE["109m"]
        pts = [(T0c, S3)]
        prev = S3
        for t_, sd in zip(PL.T_SH, PL.SH_SIDE):
            pts += [(t_, prev), (t_ + 0.6, sd)]; prev = sd
        pts += [(PL.T_DESC7, prev), (PL.T_DESC7 + 1.5, 40.0), (PL.T_DESC7 + 2.6, 2.0), (PL.T_DESC7 + 3.3, 0.5), (PL.T_LAND7 - 0.5, 0.14)]   # 3 回目：下りはじめに四角が 3 倍に見えた → 画面の大きさ（一辺÷カメラの距離）がいつも小さくなるよう   # 確認役 v8 の 2 回目 1：下りきってから 1.6 秒、まるロボの半分ほどの橙の板が床に残った → 下りきる前に玉の大きさへ   # 描いた絵：下りきる前（911.7 秒）に足もとで 1.5 m ほどの敷物に見えた → 先に小さく
        cxy0 = PL.SQ_C; cxy1 = PL.P_TILE7
        for t_, sd in pts:
            u = max(0.0, min(1.0, 1.0 - math.log(max(sd, 1.0)) / math.log(S3)))   # 小さくなるほど、まるロボの前へ寄る
            u = u ** 0.6
            x_, y_ = cxy0[0] + (cxy1[0] - cxy0[0]) * u, cxy0[1] + (cxy1[1] - cxy0[1]) * u
            key(field, "scale", t_, (sd / 2, sd / 2, 1.0))
            key(field, "location", t_, (x_, y_, 0.03))
        hide_key(field, PL.T_LAND7 - 0.45, True)
        # 光の玉：四角が縮みきった所から出て、まるロボの横で上がり、頭のスマホへ入る（体を通りぬけない）。組み立てた動画：頭より高く上げると右上の数の札の裏を通った → 札の下（proj7：y 231）
        bm = glow_obj_mat("ball7", "#FFA040", 6.0)                    # 確認役 v8 の 2 回目 1：白っぽく小さく、床の上で 7px → 四角と同じ橙で大きく
        bm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = srgb("#FF9A3C")
        ball = sphere(bm, (cxy1[0], cxy1[1], 0.07), 0.07, seg=16)   # 3 回目：390px で 15px・床に溶けた → 大きく明るく
        key(ball, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(ball, "scale", PL.T_LAND7 - 0.55, (0.001,) * 3); key(ball, "scale", PL.T_LAND7 - 0.4, (1, 1, 1))   # 四角が縮みきる所で玉に替わる（床の上で待つ）
        for t_, (x_, y_, z_) in ((PL.T_LAND7 - 0.55, (cxy1[0], cxy1[1], 0.05)), (PL.T_BALL7, (cxy1[0], cxy1[1], 0.05)), (PL.T_BALL7 + 0.9, (PL.P7[0] + 0.33, PL.P7[1] + 0.3, 0.47)), (PL.T_IN7 - 0.6, (PL.P7[0] + 0.17, PL.P7[1] + 0.15, 0.56)), (PL.T_IN7, (PL.P7[0], PL.P7[1], 0.5))):
            key(ball, "location", t_, (x_, y_, z_), "LINEAR")   # 確認役 6 回目：印の前後で遅くなり、0.6 秒止まって見えた → 同じ速さで
        key(ball, "scale", PL.T_IN7 - 0.1, (1, 1, 1)); key(ball, "scale", PL.T_IN7 + 0.05, (0.001,) * 3)
        vis(ball, None, PL.T_IN7 + 0.08)                         # 描いた絵：消す印だけを打ち、玉がはじめからずっと消えていた
        track("ball7", ball, 0.0)
        # 元の 13.5 km の四角を点線の枠で残す（その中で縮むのが分かるように。確認役 v8 の 5）。下りはじめに消す
        dm_ = glow_obj_mat("frame7", "#FFFFFF", 3.0)
        fr_ = _empty_fast((PL.SQ_C[0], PL.SQ_C[1], 0.0), "frame7")
        hs_ = S3 / 2; dash, gap, wd = 700.0, 450.0, 140.0
        for side in range(4):
            x_ = -hs_
            while x_ < hs_:
                ln = min(dash, hs_ - x_); c_ = x_ + ln / 2
                if side == 0: loc_, sz_ = (c_, -hs_, 6.0), (ln, wd, 4.0)
                elif side == 1: loc_, sz_ = (c_, hs_, 6.0), (ln, wd, 4.0)
                elif side == 2: loc_, sz_ = (-hs_, c_, 6.0), (wd, ln, 4.0)
                else: loc_, sz_ = (hs_, c_, 6.0), (wd, ln, 4.0)
                cube(dm_, loc_, sz_, parent=fr_)
                x_ += dash + gap
        vis(fr_, PL.T_SH[0] - 0.05, PL.T_DESC7)                         # 確認役 v8 の 2 回目 J：下りるカメラのそばを枠が通った → 下りはじめに消す
        for t_ in PL.T_SH: ev(t_, "swish", 0.2, "")
        ev(PL.T_DESC7 + 0.1, "zoom_in", 0.2, ""); ev(PL.T_BALL7 + 0.05, "float", 0.22, "")
    track("tile7", field, 0.0)
    # 20-07：スマホが白く光る（光が入った）。まるロボが驚いて目が明るく
    scr = None
    for o in ph.children_recursive:
        if o.type == "MESH" and o.material_slots and o.material_slots[0].material and o.material_slots[0].material.name.startswith("ph_scr"): scr = o.material_slots[0].material
    if scr is not None:
        es = scr.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        fac_keys(es, [(PL.T_IN7 - 0.05, 1.1), (PL.T_IN7 + 0.1, 14.0), (PL.T_IN7 + 0.9, 1.1), (PL.T_PUSH7 + 1.0, 1.1), (PL.T_PUSH7 + 3.0, 1.8)])
    ev(PL.T_IN7, "twinkle", 0.12, "phone"); ev(e("20-07") + 0.05, "jaan", 0.14, "")   # 通しの聞き取り（v8 の 3 回目）：「もどった！」の終わりで効果音が声と同じ大きさ → きらんを小さく、ジャンと驚く動き（音つき）は言い終えてから
    M.surprise(e("20-07") + 0.05); M.glow(PL.T_IN7 + 0.1, 1.4)
    # ---- 20-08：スマホが頭から体の前へすべり下りて、体にもたれて立つ（抱える）。目の光をやわらかく
    k_ = 1.0 / M.s
    # 確認役 v8 の 4：頭から宙へ大きく上がり（ひとりでに浮く）、最後は体から離れて床に立った → 頭の前のふちから、体の前の面を伝ってすべり下り、体にもたれる
    #   胴の中の場所（1/M.s 倍）。前は +y。体の半径は約 0.49。スマホの画面は自分の −y の面（z 180° 回して前へ向ける）
    def anc(loc, rot):
        o = empty((0, 0, 0)); o.parent = M.torso; o.location = loc; o.rotation_euler = rot; o.scale = (k_, k_, k_)
        return o
    a1 = anc((0.1, 0.36, 0.55), (R(-60), 0, R(180)))            # 頭の前のふちへすべる（画面が前の上を向く。4 回目：宙に浮いて見えた → 頭にふれたまま）
    am = anc((0.2, 0.57, 0.38), (R(-40), 0, R(174)))            # 顔の前の上（4 回目：頭の上から目の横へ 1 コマで飛んだ → あいだの点）
    a2 = anc((0.3, 0.68, 0.12), (R(-22), 0, R(168)))           # 顔の前を伝って下りる（probe7：0.62 では体に 4 点入った）
    hug = anc((0.42, 0.46, -0.3), (R(-14), 0, R(192)))           # 体の前の下・横寄りで、上のはしが体にもたれて立つ（画面がこちら）。描いた絵：まん中・少し横では、上からのカメラで上のはしが目の下にかかった → 体の前の横（probe7：すき間 1 cm）
    t0_ = PL.T_HUG7_0
    for tgt, t_a, t_b in ((a1, t0_, t0_ + 0.7), (am, t0_ + 0.7, t0_ + 1.2), (a2, t0_ + 1.2, t0_ + 1.7), (hug, t0_ + 1.7, PL.T_HUG7_1)):   # 確認役 v8 の 2 回目 4：0.25 秒でぱっと回った → ゆっくり
        c_ = ph.constraints.new("COPY_TRANSFORMS"); c_.target = tgt
        c_.influence = 0.0; c_.keyframe_insert("influence", frame=f(-100.0)); c_.keyframe_insert("influence", frame=f(t_a))
        c_.influence = 1.0; c_.keyframe_insert("influence", frame=f(t_b))
    ev(t0_ + 0.05, "float", 0.2, "phone")                       # 確認役 v8 の 24：絵コンテの「ふわっ」
    M.lean(t0_ + 0.8, PL.T_HUG7_1 + 0.2, 14.0, hold=60.0)        # 前へかたむいて体で支える（2 回目 4：抱えて見えるよう 14°）
    M.at(PL.T_HUG7_1 + 0.1, look=-8); M.glow(PL.T_HUG7_1, 0.75)
    track("phone7_scr", ph, 0.0)
    # 22-04「町1つ分」：スマホの画面を夜の空の色にして、まん中に光る町の四角（確認役 5 回目：2D の札では貼ったように見えた → 画面そのものを替える）
    tn = plane(glow_obj_mat("town7_bg", "#13224A", 0.8), (0, -PH_T / 2 - 0.0012, 0), (PH_W * 0.9, PH_H * 0.93), rot=(R(90), 0, 0), parent=ph)
    to_m = glow_obj_mat("town7_sq", "#FF9A3C", 0.0)
    to_ = plane(to_m, (0, -PH_T / 2 - 0.0018, 0.0), (PH_W * 0.5, PH_W * 0.5), rot=(R(90), 0, 0), parent=ph)
    for o in (tn, to_): vis(o, PL.T_TOWN7, None)
    emit_set(to_m, PL.T_TOWN7, 0.0); emit_set(to_m, PL.T_TOWN7 + 1.2, 6.0)
    track("hug7", hug, 0.0)
    # ---- S21：まるロボの前の床に、スイッチの模型（青緑の箱 → 粒）
    M.at(s("21-01") + 0.2, look=-4)
    M.confused(wp("21-02", "限界") + 0.2)
    M.surprise(PL.T_LEAK7 + 0.3)
    M.shake(PL.T_X7 + 0.2)
    M.nod(PL.T_ARR7 + 0.6, n=1)
    mx, my = PL.P_MOD7
    bm7 = _sm("box7", "#2FD9C8", 0.6)
    BX0 = mx + 0.14 * 1.6                                            # 箱の右はし（確認役 v8 の 15：右はしを止めて縮め、左はしが赤い線へ近づいて止まる。線はカメラから見て箱の向こう）
    broot = _empty_fast((BX0, my, 0.0), "box7_root")
    # 箱：2 つの台を細い首でつないだ形（今のスイッチの模型。いちばん細い所＝首）。右はしが根の所
    for x_, sx_ in ((-0.05, 0.1), (-0.23, 0.1)):
        cube(bm7, (x_, 0.0, 0.05), (sx_, 0.1, 0.1), bevel=0.006, parent=broot)
    cube(bm7, (-0.14, 0.0, 0.0495), (0.09, 0.035, 0.099), parent=broot)   # 首は 1 mm 低く（台の上の面と同じ高さで重なり、点滅した：zfight_check H21b）
    sc_ = [1.0, 0.8, 0.64, 0.52]
    key(broot, "scale", -100.0, (1.6, 1.6, 0.001), "CONSTANT"); key(broot, "scale", PL.T_BOX7, (1.6, 1.6, 0.001)); key(broot, "scale", PL.T_BOX7 + 0.45, (1.6, 1.6, 1.6))
    ev(PL.T_BOX7 + 0.2, "rise", 0.2, "box7")
    for k2, t_ in enumerate(PL.T_SHR7):
        a_, b_ = 1.6 * sc_[k2], 1.6 * sc_[k2 + 1]
        key(broot, "scale", t_, (a_,) * 3); key(broot, "scale", t_ + 0.25, (b_,) * 3)
        ev(t_ + 0.05, "pi", 0.2, "box7")
    lim = 1.6 * sc_[3]
    key(broot, "scale", PL.T_LIMIT7 - 0.2, (lim,) * 3); key(broot, "scale", PL.T_LIMIT7, (lim * 0.97, lim, lim)); key(broot, "scale", PL.T_LIMIT7 + 0.2, (lim,) * 3)   # 線に当たって止まる（少しだけ押して、はね返る）
    ev(PL.T_LIMIT7, "stop", 0.3, "box7")
    rm7 = glow_obj_mat("limit7", "#D81E14", 1.2)
    WX = BX0 - 0.28 * lim - 0.012                                    # 赤い線（限界）：限界の大きさの箱の左はしのすぐ左に立つ細い線（試しの絵：大きな板では箱の手前をふさいだ）
    fr7 = _empty_fast((WX, my, 0.0), "limit7_root")
    cube(rm7, (0.0, 0.0, 0.13), (0.028, 0.028, 0.26), parent=fr7)   # 3 回目：引きの絵で 390px 1.5px → 太く   # 立てた細い棒（描いた絵：0.2 m の板では、寄ったカットで大きな赤い板に見えた）
    cube(rm7, (0.0, 0.0, 0.002), (0.028, 0.3, 0.004), parent=fr7)  # 床の上の赤い線（箱の奥行きより長く）
    vis(fr7, PL.T_SHR7[0] - 0.3, s("21-03") + 0.1)
    if CLIPNAME == "H21b": hide_key(fr7, s("21-03") - 0.5, True)   # v9 のコメント「一瞬変な赤い棒3本映るのやめて」：21-03 の 0.1 秒あとに隠していて、次のカット（H21b、21-03 の 0.05 秒前から）の頭に棒が映った → H21b では最初から隠す（時刻を早めると、前のカット H21a の終わりの 0.1 秒前に消えた）
    track("box7", _empty_fast((mx, my, 0.0), "box7_c"), 0.09); track("limit7", fr7, 0.0); track("limit7_top", fr7, 0.3)
    # 21-03〜21-06：粒の模型（大きく見せる所。まるロボから 1.6 m 右の床。首の所を大きくした物）
    ax0, ay0 = mx - 1.9, my - 0.4
    am = _sm("atom7", "#7FD8F0", 0.15)
    nx, ny = 20, 13                                                 # 首の幅（y）を 28 個・長さ（x）13 個。両はしに広い台（確認役 v8 の 9：細い所が分かるよう、台を首の 2.5 倍の幅に）
    D_ = 0.045
    atoms = []
    asrc = sphere(am, (0, 0, -50), D_ * 0.48, seg=10); asrc.hide_render = True
    aroot = _empty_fast((0.0, 0.0, 0.0), "atoms7")
    def atom(x_, y_, z_, nm="a7"):
        """粒を 1 つ（見本の写し。ops を使わない）"""
        o = asrc.copy(); bpy.context.scene.collection.objects.link(o); o.location = (x_, y_, z_); o.hide_render = False; o.name = nm
        o.parent = aroot; atoms.append(o); return o
    neck = {}
    for i in range(-nx // 2, nx // 2):
        for j in range(-(ny // 2), ny // 2 + 1):
            for zl in (0, 1):
                o = atom(ax0 + j * D_, ay0 + (i + 0.5) * D_, D_ * 0.5 + zl * D_ * 0.86, nm="nk_%d_%d_%d" % (i, j, zl)); neck[(i, j, zl)] = o
    for side in (-1, 1):
        for i in range(-nx // 2 - 15, nx // 2 + 15):                  # 台は首より広く（首が「いちばん細い所」に見えるように）
            for j in range(ny // 2 + 1, ny // 2 + 21):   # 確認役 5 回目：台が細い帯で、首の方が広く見えた → 台を幅 50・奥行き 20 の広い板に（首は幅 20・長さ 13）
                for zl in (0, 1):
                    atom(ax0 + side * j * D_, ay0 + (i + 0.5) * D_, D_ * 0.5 + zl * D_ * 0.86, nm="pd_%d_%d_%d_%d" % (side, i, j, zl))
    vis(aroot, PL.T_ATOM7 - 0.05, PL.T_SINK7)
    # 21-04「いちばん細い所」：首のまわりを黄色い枠で光らせる（確認役 v8 の 9）
    nk_m = glow_obj_mat("neck7_frame", "#FFD23A", 5.0)
    nkr = _empty_fast((ax0, ay0, 0.0), "neck7_frame")
    hx_, hy_ = (ny // 2 + 0.7) * D_, (nx / 2 + 0.7) * D_
    for (x_, y_, sx_, sy_) in ((0, hy_, 2 * hx_, 0.008), (0, -hy_, 2 * hx_, 0.008), (hx_, 0, 0.008, 2 * hy_), (-hx_, 0, 0.008, 2 * hy_)):
        cube(nk_m, (x_, y_, D_ * 2.0), (sx_ + 0.008, sy_ + 0.008, 0.008), parent=nkr)
    vis(nkr, PL.T_NARROW7 - 0.05, s("21-05") - 0.2)                 # 確認役 v8 の 2 回目 E：次のカットの頭に、前の枠が黄色い筋で 2 コマ → 替わる前に消す
    # 21-04：首を横切る 1 列（j＝0 の上の段）が、はしから順に黄色く光る
    row = [neck[(i, 0, 1)] for i in range(-nx // 2, nx // 2)]
    for o in row: o.material_slots[0].link = "OBJECT"
    tr0, tr1 = PL.T_ROW7, PL.T_ROW7_1
    lit_m = [glow_obj_mat("atom7_l%d" % k2, "#FFD23A", 0.0) for k2 in range(len(row))]
    for k2, o in enumerate(row):
        o.material_slots[0].material = lit_m[k2]
        lit_m[k2].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = srgb("#7FD8F0")
        t_ = tr0 + (tr1 - tr0) * k2 / len(row)
        emit_set(lit_m[k2], t_, 9.0)                                   # 確認役 v8 の 2 回目 9：光る列が薄い
        fac_keys(lit_m[k2].node_tree.nodes["Principled BSDF"].inputs["Base Color"], [(t_ - 0.05, (*srgb("#7FD8F0")[:3], 1.0)), (t_, (*srgb("#FFD23A")[:3], 1.0))])
        if k2 % 4 == 0: ev(t_, "pi", 0.08, "")
    for m_ in lit_m: emit_set(m_, s("21-05") - 0.2, 0.0)              # 3 回目 E：次のカットの頭まで光る列が残った
    for m_ in lit_m: fac_keys(m_.node_tree.nodes["Principled BSDF"].inputs["Base Color"], [(s("21-05") - 0.25, (*srgb("#FFD23A")[:3], 1.0)), (s("21-05") - 0.2, (*srgb("#7FD8F0")[:3], 1.0))])
    track("row7_a", row[0], 0.03); track("row7_b", row[-1], 0.03); track("neck7", neck[(0, 0, 1)], 0.03)
    # 21-05：首の両はしの粒が消えて、もっと細く（28 → 8 個）。「オフ」の板（灰）が首の上に。黄色い点が通りぬける
    for (i, j, zl), o in neck.items():
        if abs(i + 0.5) > 4.0:
            dt_ = 0.09 * (nx // 2 - int(abs(i + 0.5)))                   # 確認役 v8 の 2 回目 F：内側から消えて穴に見えた → 両はしから 1 列ずつ
            key(o, "scale", PL.T_THIN7 + dt_, (1, 1, 1)); key(o, "scale", PL.T_THIN7 + dt_ + 0.2, (0.001,) * 3); hide_key(o, PL.T_THIN7 + dt_ + 0.25, True)   # 3 回目：消えた粒が細かい点の模様に残った（vis を使うと -100 秒の印を上書きして、粒の模型が 21-03 より前から映った）
    ev(PL.T_THIN7 + 0.1, "pop_many", 0.15, "neck7")
    gm_ = _m("gate7", "#8A94A6", rough=0.4, metal=0.3)               # 確認役 v8 の 10：「オフ」の灰色の棒が何か分からない → 首をふさぐ閉じた門（2 本の柱と、間の格子の板）
    gate = _empty_fast((ax0, ay0, 0.0), "gate7")
    for sy in (-1, 1): cube(gm_, (0.0, sy * D_ * 5.2, D_ * 2.2), (D_ * 0.9, D_ * 0.9, D_ * 4.4), parent=gate)
    for zl in range(4): cube(gm_, (0.0, 0.0, D_ * (0.7 + zl * 1.0)), (D_ * 0.4, D_ * 9.6, D_ * 0.3), parent=gate)
    for yl in range(-4, 5): cube(gm_, (0.0, yl * D_ * 1.1, D_ * 2.0), (D_ * 0.3, D_ * 0.25, D_ * 3.6), parent=gate)
    gate.scale = (1.6, 1.0, 1.8)                                    # 3 回目：暗い細い板に見えた → 明るく、高く・厚く
    key(gate, "location", -100.0, (ax0, ay0, -D_ * 5.0), "CONSTANT"); key(gate, "location", PL.T_OFF7 - 0.05, (ax0, ay0, -D_ * 5.0)); key(gate, "location", PL.T_OFF7 + 0.35, (ax0, ay0, 0.0))   # 床からせり上がって閉まる
    vis(gate, PL.T_OFF7 - 0.1, s("21-06") - 0.2)                    # flash_check：次の粒のカット（門のすぐそばのカメラ）の頭に、門の大写しが 0.1 秒映った → 替わる前に消す
    # 通しの聞き取り（v8）：門の「ガシャン」が「オフ」の声に重なった → 鳴らさない（「オフ」の札の音だけ）
    track("gate7", gate, 0.03); track("gate7_top", gate, D_ * 8.2)
    lk = glow_obj_mat("leak7", "#FFD23A", 12.0)                        # 4 回目：淡い青の上で目立たない → 大きく明るく
    o = sphere(lk, (ax0 - 0.5, ay0, D_ * 1.6), 0.048, seg=12)       # 確認役 v8 の 10：ばらばらの点がかぎに見えた → 1 つをゆっくり（門の左から右へ、すりぬける）
    t_ = PL.T_LEAK7
    key(o, "location", t_, (ax0 - 0.42, ay0, D_ * 1.6), "LINEAR"); key(o, "location", t_ + 1.1, (ax0 - 0.06, ay0, D_ * 1.6), "LINEAR")
    key(o, "location", t_ + 1.9, (ax0 + 0.06, ay0, D_ * 1.6), "LINEAR"); key(o, "location", t_ + 3.0, (ax0 + 0.42, ay0, D_ * 1.6), "LINEAR")
    vis(o, t_, min(t_ + 3.05, s("21-06") - 0.2))
    ev(t_ + 1.1, "chichi", 0.16, "neck7")                           # 通しの聞き取り 5 回目：震える音（buzz）が水もれの音に聞こえた → 電気の小さな「チチッ」
    # 21-06：粒 1 つだけ（まん中）が残り、ほかは消える
    one = neck[(0, 0, 1)]
    for o in atoms:
        if o is one: continue
        key(o, "scale", PL.T_ONE7, tuple(o.scale)); key(o, "scale", PL.T_ONE7 + 0.4, (0.001,) * 3)
    key(one, "scale", PL.T_ONE7, (1, 1, 1)); key(one, "scale", PL.T_ONE7 + 0.5, (2.2, 2.2, 2.2))
    one.material_slots[0].link = "OBJECT"; one.material_slots[0].material = am
    track("one7", one, 0.0)
    hide_key(aroot, s("21-07") - 0.1, True)
    # 21-07：今のスイッチの板が 1 枚ずつ積み上がる → 横に並べ直す（まるロボの前）
    tp_m, _, _, _ = _img_mat("plate7_top", "dots_all.png", rough=0.5)
    plates = []
    for k2, t_ in enumerate(PL.T_STACK7):
        pr = _empty_fast((mx, my, 0.0), "plate7_%d" % k2)
        cube(_m("plate7_side", "#2A2E36", rough=0.5), (0, 0, 0.012), (0.2, 0.2, 0.024), parent=pr)
        plane(tp_m, (0, 0, 0.0245), (0.19, 0.19), parent=pr)
        z1 = 0.03 * k2
        # 確認役 v8 の 11：空から落ちてくるように見えた → 横からすべりこんで、そっと置く（床の近く）
        key(pr, "location", -100.0, (mx - 0.75, my, z1 + 0.04), "CONSTANT"); key(pr, "location", t_ - 0.45, (mx - 0.75, my, z1 + 0.04)); key(pr, "location", t_ - 0.06, (mx, my, z1 + 0.025)); key(pr, "location", t_, (mx, my, z1), "LINEAR")   # 5 回目：まん中でいきなり出た → 画面の外からすべりこむ
        vis(pr, t_ - 0.47, PL.T_SINK7 + 1.0)
        ev(t_, "koto", 0.3, "plates7")   # 組み立て：目じるしのない名前で、映っていないとされ鳴らなかった
        plates.append(pr)
    vis(broot, PL.T_BOX7 - 0.05, PL.T_ATOM7 + 0.35)                 # 粒の模型（大きな物）に替わるつなぎの中で消す（目じるし：粒のカットの上のはしに箱が映った）
    # 並べ方：上の 2 枚を床の上で左右へ（確認役 v8 の 11：1 枚が宙に残った → どれも床に置く）
    for k2, dt_, xx in ((4, 0.0, 0.25), (3, 0.5, -0.25)):            # いちばん上の板から先に動かす（下の板が上の板を通りぬけない）
        pr = plates[k2]; t_ = PL.T_ARR7 + dt_; z0 = 0.03 * k2
        key(pr, "location", t_, (mx, my, z0)); key(pr, "location", t_ + 0.15, (mx, my, z0 + 0.04)); key(pr, "location", t_ + 0.5, (mx + xx, my, 0.04)); key(pr, "location", t_ + 0.65, (mx + xx, my, 0.0))
        ev(t_ + 0.65, "koto", 0.2, "plates7")
    for pr in plates:
        key(pr, ("location", 2), PL.T_SINK7, pr.location[2]); key(pr, ("location", 2), PL.T_SINK7 + 0.8, -0.2)
    track("plates7", plates[0], 0.08)
    # ---- S22：遠くを見る → 抱えたスマホを見下ろす → 目をやわらかく
    M.at(PL.T_FAR7, look=14)
    M.at(PL.T_DOWNL7, look=-12)
    M.at(PL.T_PUSH7 + 0.3, look=-6); M.glow(PL.T_PUSH7, 0.9)
    track("maru7", _empty_fast(PL.P7), 0.0)


def CF(fn, lens_fn=None, dt=0.1):
    """関数で動くカメラ：fn(t) → (場所, 見る点)。lens_fn(t) → レンズ。0.1 秒ごとに印（なめらかな関数を細かく打つ）"""
    def mk(t0):
        T1 = CLOCK["T1"]
        l0, g0 = fn(t0)
        c, tg = cam(l0, g0, lens_fn(t0) if lens_fn else 30)
        c.data.clip_end = 120000.0
        n = int((T1 - t0) / dt) + 2
        for i in range(n + 1):
            t = t0 + i * dt
            l, g = fn(t)
            key(c, "location", t, l, "LINEAR"); key(tg, "location", t, g, "LINEAR")
            if lens_fn:
                c.data.lens = lens_fn(t); c.data.keyframe_insert("lens", frame=f(t))
        return c, tg
    return mk


def _logh(anchors, t):
    """高さ：(時刻, 高さ) の間を、高さの対数でなめらかに"""
    if t <= anchors[0][0]: return anchors[0][1]
    for (ta, ha), (tb, hb) in zip(anchors, anchors[1:]):
        if t <= tb:
            u = _ss(ta, tb, t); return math.exp(math.log(ha) + (math.log(hb) - math.log(ha)) * u)
    return anchors[-1][1]


def cam_sky(t):
    """10-08〜11-06：1,000 台を斜め上から → 真上へ上がる（切らない）。まん中はまるロボの通り"""
    bx, by = PL.SQ_C
    t8 = s("10-08")
    if t < PL.T_RISE_SKY:
        u = (t - t8)
        return (bx + 0.0, by - 360.0 - u * 4.0, 430.0 + u * 12.0), (bx - 4.75, by + 10.0, 0.0)
    h = _logh([(PL.T_RISE_SKY, 430.0 + (PL.T_RISE_SKY - t8) * 12.0), (PL.T_1M + 0.3, 2900.0), (PL.T_10M + 0.8, 9000.0),
               (PL.T_109M - 1.6, 13000.0), (PL.T_109M + 0.4, 33000.0), (e("11-06") + 1.5, 34000.0)], t)
    b = _ss(PL.T_RISE_SKY, PL.T_RISE_SKY + 2.5, t)
    dy0 = 360.0 + (PL.T_RISE_SKY - t8) * 4.0
    dy = dy0 * (1 - b) + 0.03 * h * b
    k = _ss(9000.0, 30000.0, h)                       # 高い所では四角を画面の上寄りに（下のはしが字幕の帯に入らない）
    return (bx, by - dy - 1100.0 * k, h), (bx - 4.75 * (1 - b), by + 10.0 * (1 - b) - 1100.0 * k, 0.0)


def cam_down(t):
    """13-01：真上から、まるロボの所へ下りる（高さの対数で。最後はゆっくり着く）。下りきると、まるロボの斜め前・目の高さ"""
    bx, by = PL.SQ_C
    h = _logh([(PL.T_DOWN0, 26000.0), (PL.T_DOWN0 + 1.4, 300.0), (PL.T_DOWN1, 0.75)], t)   # 確認役：1.5 秒で着き急すぎた → 300 m まで速く、そこから 1.5 秒かけて着く
    b = 1.0 - min(1.0, max(0.0, (math.log(h) - math.log(1.0)) / (math.log(60.0) - math.log(1.0))))   # 60 m より下で、横向きへ
    b = b * b * (3 - 2 * b)
    # 2 回目の確認役：南から見下ろして、最後に西を向いたので、絵が 45° 回った・最後に機械のない床が映った
    #   → 東から見下ろし（絵の上＝西＝最後に見る向き）、通りのまん中（両側に機械）を同じ向きのまま下りる。最後は目の高さより上で止まる
    AY = PL.AISLE_Y
    end_l = (PL.MC_X + 2.2, AY, 0.75); end_g = (PL.P_AISLE[0], PL.P_AISLE[1], 0.35)   # 下りきると D13b と同じ
    k_ = _ss(60.0, 400.0, h)
    top_l = (bx + 0.03 * h * k_ + 2.2 * (1 - k_), AY + (by - AY) * k_, h); top_g = (bx, AY + (by - AY) * k_, 0.0)
    l = tuple(top_l[i] * (1 - b) + end_l[i] * b for i in range(2)) + (max(h, end_l[2]),)
    g = tuple(top_g[i] * (1 - b) + end_g[i] * b for i in range(3))
    return l, g


def cam_d12a(t):
    a = math.radians(-10.0 + 1.2 * (t - s("12-01")))
    return (PL.SQ_C[0] + 9000.0 * math.sin(a), PL.SQ_C[1] - 1600.0 - 9000.0 * math.cos(a), 34500.0 - 150.0 * (t - s("12-01"))), (PL.SQ_C[0], PL.SQ_C[1] - 1600.0, 0.0)   # 一覧：角が字幕の帯に 6 px 入った → 上寄りに


def cam_d12a2(t):
    """12-02：南西の斜め上から、地図の上の大きな四角（ゆっくり回る）"""
    a = math.radians(-35.0 + 1.5 * (t - s("12-02")))
    return (PL.SQ_C[0] + 26000.0 * math.sin(a), PL.SQ_C[1] - 26000.0 * math.cos(a), 14000.0), (PL.SQ_C[0], PL.SQ_C[1] - 1500.0, 0.0)


def cam_d12b(t):
    return (PL.SQ_C[0], PL.SQ_C[1] - 1900.0, 34500.0 - 100.0 * (t - s("12-03"))), (PL.SQ_C[0], PL.SQ_C[1] - 1100.0, 0.0)


def cam_d12c(t):
    return (PL.SQ_C[0] - 600.0, PL.SQ_C[1] - 2200.0, 31500.0 - 100.0 * (t - s("12-06"))), (PL.SQ_C[0] - 600.0, PL.SQ_C[1] - 1400.0, 0.0)   # 一覧：寄ると四角の下が字幕の帯に入った → 少し引いて上寄りに   # 確認役：輪に寄る（四角はまだ全部入る）


def cam_d12d(t):
    a = math.radians(0.8 * (t - s("12-07")) - 4.0)
    return (PL.SQ_C[0] + 22000.0 * math.sin(a), PL.SQ_C[1] - 22000.0 * math.cos(a), 27000.0), (PL.SQ_C[0], PL.SQ_C[1] - 3000.0, 0.0)   # 2 回目の確認役：四角の上が画面の外で台形に見えた → 高く   # 2 回目の一覧：まだ字幕の帯に入った → もっと手前。下書きの一覧：四角の手前が字幕の帯に入った → 見る点を手前に


def cam_orbit6(t0_, a0, rate, dist, h, dy=-1500.0):
    """6章：南の斜め上から、地図の上の光る四角（ゆっくり回る）。12-02 と同じ見え方"""
    def fn(t):
        a = math.radians(a0 + rate * (t - t0_))
        return (PL.SQ_C[0] + dist * math.sin(a), PL.SQ_C[1] - dist * math.cos(a), h), (PL.SQ_C[0], PL.SQ_C[1] + dy, 0.0)
    return fn


def cam_top6(t0_, h0, rate=100.0):
    """6章：真上（12-03 と同じ）。ゆっくり下りる（寄る）"""
    def fn(t):
        return (PL.SQ_C[0], PL.SQ_C[1] - 1900.0, h0 - rate * (t - t0_)), (PL.SQ_C[0], PL.SQ_C[1] - 1100.0, 0.0)
    return fn


def cam_top6b(t0_, h0=38000.0, rate=60.0):
    """6章の真上（2）：四角を画面の左寄り（まん中 x 510）に。組み立てた動画：四角の右上の角（ななめの線の終わり）が右上の数の札に隠れた"""
    def fn(t):
        h = h0 - rate * (t - t0_)
        return (PL.SQ_C[0] + 4600.0, PL.SQ_C[1] - 800.0, h), (PL.SQ_C[0] + 4600.0, PL.SQ_C[1], 0.0)
    return fn


def cam_to_top6(t0_, t1_):
    """17-05：斜め上から真上へ回る（切らない）"""
    A = cam_orbit6(t0_, -20.0, 1.0, 26000.0, 14000.0); B = cam_top6b(t1_, 38000.0, 200.0)   # 確認役：真上の四角が 15 秒動かない → ゆっくり寄る
    def fn(t):
        u = _ss(t0_, t1_, t)
        (la, ga), (lb, gb) = A(min(t, t1_)), B(max(t, t1_))
        return tuple(la[i] * (1 - u) + lb[i] * u for i in range(3)), tuple(ga[i] * (1 - u) + gb[i] * u for i in range(3))
    return fn


def cam_ff7(t):
    """20-01〜20-07（切らない）：南の斜め上から、縮む光る四角を追って下り、まるロボの頭の上のスマホの前へ。
    まん中（見る点）は、四角のまん中からまるロボの前へ。高さ・距離は対数でなめらかに"""
    R_ = _logh([(PL.T_SKY7, 29500.0), (PL.T_DESC7, 29500.0),
                (PL.T_DESC7 + 1.5, 1500.0), (PL.T_DESC7 + 2.6, 100.0), (PL.T_LAND7 - 0.8, 5.0), (PL.T_LAND7 + 0.5, 1.25)], t)   # 確認役 v8 の 2 回目 O：最後の寄りが 1 コマで大きく進んだ → 1.5 秒かけて   # 確認役 v8 の 5：下りながら寄ると、縮む合間に四角が大きくなって見えた → 20-05 まで止める。v8 の 1：最後の寄りが 1 コマで飛んだ → 1.4 秒かけて
    el = 28.0 + (62.0 - 28.0) * _ss(PL.T_DESC7, PL.T_DESC7 + 1.5, t) - (62.0 - 14.0) * _ss(PL.T_DESC7 + 2.5, PL.T_LAND7 + 0.5, t)   # 3 回目：地平が急に出た → ゆっくり起こす
    az = -35.0 + (14.0 + 35.0) * _ss(PL.T_DESC7, PL.T_LAND7, t)
    u = _ss(PL.T_DESC7 + 1.0, PL.T_LAND7, t)
    gx = PL.SQ_C[0] + (PL.P7[0] - PL.SQ_C[0]) * u; gy = PL.SQ_C[1] + (PL.P7[1] - 0.1 - PL.SQ_C[1]) * u
    gz = 0.38 * _ss(PL.T_DESC7 + 3.0, PL.T_LAND7, t)
    gy -= 1500.0 * (1.0 - _ss(PL.T_DESC7, PL.T_DESC7 + 1.5, t))                  # 高い所では四角を少し上寄りに（字幕の帯に入らない）。20-05 までは動かさない
    a, e_ = math.radians(az), math.radians(el)
    loc = (gx + R_ * math.cos(e_) * math.sin(a), gy - R_ * math.cos(e_) * math.cos(a), gz + R_ * math.sin(e_))
    return loc, (gx, gy, gz)


RUN_RANGES = []
QUIET_RANGES = []
STEP_MIN = []      # (始め, 終わり, いちばん小さい大きさ)：その間の足音を聞こえる大きさに（20本目 確認役 v8 の 24：19-03 の足音 0.02 が聞こえない）

# ======================================================================== カット割り：(名前, 舞台, 切り替わる時刻, カメラ, 親)
#   カメラの近さ：0.40 倍のまるロボからは 0.9 m 以上（camdist.py で数える）。顔の見える側から。同じ絵を 8 秒以上続けない
PHC = Vector(A_PH)
CUTS = [
    # ---- 冒頭 A：暗い所のスマホ
    ("A01", b_dark, 0.0, C((0.35, -0.9, 1.05), (A_PH[0], A_PH[1], A_PH[2] + 0.05), 50, (0.3, -0.75, 1.0), (A_PH[0], A_PH[1], A_PH[2] + 0.04), None, 3.0), "A"),   # v1 の文ごとの点検：左下にまるロボの頭のはしが白い丸で映った → 上へ向ける
    ("A01b", b_dark, s("01-02") - 0.1, C((0.32, -0.42, 0.72), (A_PH[0], A_PH[1], A_PH[2]), 50, (0.27, -0.3, 0.7), None, None, 6.0), "A"),
    ("A01c", b_dark, s("01-03"), C((0.98, -0.22, 0.5), (0.0, 0.2, 0.42), 32, (0.92, -0.18, 0.5)), "A"),
    ("A01d", b_dark, s("01-04"), CA(PL.T_DIVE0 - 0.3, PL.T_DIVE1, (-0.55, -0.75, 0.55), (0.05, 0.2, 0.5), 32, (A_PH[0], A_PH[1] - 0.2, A_PH[2]), (A_PH[0], A_PH[1], A_PH[2]), 32), "A"),
    # ---- スマホの中
    ("N01", b_in, PL.T_IN, CA(PL.T_IN, s("01-06"), (0.0, -1.2, 1.6), (0.0, 3.0, 0.7), 26, (0.0, 1.0, 1.2), (0.0, 5.5, 0.6), 28), "N"),
    ("N01b", b_in, s("01-06"), C((2.6, 2.2, 2.2), (0.0, 5.8, 0.5), 30, (2.4, 2.4, 2.1)), "N"),
    ("N01c", b_in, s("01-07") - 0.3, CA(s("01-07"), e("01-08"), (2.2, 3.2, 1.6), (0.0, 5.6, 0.6), 30, (0.9, 5.4, 1.35), (0.0, 6.4, 0.6), 34), "N"),
    ("N01d", b_in, s("01-09"), C((0.8, 5.2, 1.0), (0.0, 6.4, 0.6), 30, (0.75, 5.25, 0.98)), "N"),
    ("N01e", b_in, s("01-10"), C((0.0, 5.6, 1.3), (0.0, 6.6, 0.6), 28, (0.0, 5.65, 1.28)), "N"),
    ("N01f", b_in, s("01-11"), C((-1.6, 4.0, 1.3), (0.0, 5.6, 0.65), 28, (-1.5, 4.05, 1.28)), "N"),
    ("N01g", b_in, s("01-12"), CA(s("01-12"), PL.T_PULL1, (0.0, 5.9, 1.6), (0.0, 6.6, 0.6), 30, (0.0, 1.5, 6.0), (0.0, 6.0, 0.6), 30), "N"),
    # ---- 冒頭 A：外へ戻る → 題 → 頭脳の寄り → 問い
    ("A02", b_dark, s("02-01") - 0.5, C((0.98, -0.25, 0.5), (0.0, 0.2, 0.42), 32, (0.92, -0.2, 0.5)), "A"),
    ("A02b", b_dark, s("02-02"), C((0.35, -0.9, 0.95), (A_PH[0], A_PH[1], A_PH[2] + 0.06), 45, (0.33, -0.85, 0.93)), "A"),
    ("A02b2", b_dark, s("02-03"), C((0.75, -1.1, 0.75), (0.0, 0.2, 0.55), 30, (0.72, -1.05, 0.74)), "A"),   # 長いカットを分けた（同じ絵を 8 秒以上続けない）。v1 の確認役：まるロボの寄りで、光の点が大きくなりかけるのが見えなかった → 点とまるロボを 1 枚に
    ("N02", b_in, s("02-04"), C((2.6, 2.2, 2.2), (0.0, 5.8, 0.5), 30, (2.45, 2.4, 2.1)), "N"),
    ("N02b", b_in, s("02-05"), C((0.0, 5.6, 1.3), (0.0, 6.6, 0.6), 28, (0.0, 5.7, 1.25)), "N"),
    ("A02c", b_dark, s("02-06"), C((0.72, 0.42, 0.36), (A_MARU[0], A_MARU[1], 0.27), 38), "A"),
    ("A02d", b_dark, s("02-07"), C((1.05, -0.5, 0.7), (0.0, 0.2, 0.45), 30, (1.0, -0.45, 0.68)), "A"),
    # ---- 1章 B：白い床
    ("B03", b_floor, s("02-08") + 0.3, C((-1.4, -2.6, 1.3), (-1.2, 0.4, 0.2), 28, (-1.0, -2.5, 1.25), None, None, 9.0), "B"),
    ("B03b", b_floor, s("03-02"), C((1.2, 1.4, 0.6), (-0.4, 0.2, 0.2), 30), "B"),
    ("B03c", b_floor, s("03-03"), C((0.5, 1.55, 0.62), (0.0, 0.35, 0.15), 32, (0.46, 1.5, 0.6)), "B"),
    ("B03d", b_floor, s("03-04"), C((0.8, 1.6, 0.72), (0.0, 0.5, 0.3), 32), "B"),
    ("B03e", b_floor, s("03-06"), C((-0.8, 1.6, 0.72), (0.0, 0.5, 0.3), 32), "B"),
    ("B03f", b_floor, s("03-07"), C((0.45, 1.45, 0.58), (0.0, 0.6, 0.42), 36), "B"),
    ("B03g", b_floor, s("03-08"), C((0.0, -1.6, 0.9), (0.0, 0.5, 0.05), 30, (0.0, -1.5, 0.88)), "B"),
    ("B03g2", b_floor, s("03-09"), C((0.0, 0.05, 2.5), (0.0, 0.5, 0.0), 30), "B"),   # 2 回目の確認役：まだまん中のボタンが頭に半分隠れた → ほぼ真上から（左右はそのまま）   # 3 つのボタンの 8 通りを正面から。v1 の確認役：まん中のボタンがまるロボの体に隠れた → 上から見下ろして 3 つとも見せる
    ("B03h", b_floor, s("03-10"), CA(s("03-10"), e("03-12"), (0.0, -1.6, 0.9), (0.0, 0.8, 0.05), 30, (0.0, -3.4, 3.0), (0.0, 2.4, 0.0), 28), "B"),
    ("B03i", b_floor, s("03-11"), C((2.2, -1.6, 1.4), (0.0, 2.0, 0.0), 28, (2.0, -1.5, 1.35)), "B"),
    ("B03j", b_floor, s("03-12"), CA(s("03-12"), e("03-12"), (0.0, -2.0, 1.6), (0.0, 2.2, 0.0), 30, (0.0, -3.6, 3.4), (0.0, 2.6, 0.0), 28), "B"),
    ("B03k", b_floor, s("03-13"), C((0.9, -1.3, 0.6), (0.0, 0.4, 0.1), 30), "B"),
    ("B03l", b_floor, s("04-01"), C((0.6, 1.4, 0.45), (0.0, 0.3, 0.15), 32), "B"),
    ("B04", b_floor, s("04-02"), C((0.4, 1.35, 0.4), (0.0, 0.3, 0.22), 34), "B"),   # 下書きの点検：まるロボの頭が画面の上で切れ、「？」が顔にかかった
    ("B04b", b_floor, s("04-03"), C((0.55, 0.32, 0.15), (0.0, 0.45, 0.1), 42, (0.53, 0.33, 0.15)), "B"),
    ("B04c", b_floor, s("04-05"), C((0.6, 1.4, 0.4), (0.0, 0.3, 0.12), 32), "B"),
    ("B04c2", b_floor, s("04-09"), C((-0.6, 1.38, 0.4), (0.0, 0.3, 0.12), 32), "B"),
    ("B04d", b_floor, s("04-11"), C((0.55, 0.32, 0.15), (0.0, 0.45, 0.1), 42, (0.53, 0.33, 0.15)), "B"),
    ("B04e", b_floor, s("04-12"), C((0.55, 1.3, 0.4), (0.0, 0.35, 0.12), 34), "B"),
    ("B04f", b_floor, s("04-13"), C((1.3, 0.55, 0.45), (0.0, 0.3, 0.2), 34), "B"),   # 2 回目の確認役：すき間に見えた → 横に近い向きから（目も見える）   # v1 の 2 回目の点検：頭の上が画面の外で「！」が目にかかった → 少し上から。v1 の点検：近すぎて、まるロボの顔が画面の外。v1 の確認役：真横では目が見えない → 斜め前から（ふれる所も見える）
    ("B04g", b_floor, s("04-15"), C((0.3, 1.2, 0.3), (0.0, 0.35, 0.16), 36, (0.29, 1.17, 0.3)), "B"),   # v1 の確認役：左上にまるロボの体のはしが映った → 筒のうしろから。光る筒の向こうに、筒を見るまるロボの顔
    ("B04g2", b_floor, s("04-16"), C((0.6, 1.3, 0.4), (0.0, 0.3, 0.12), 32), "B"),   # v1 の確認役：04-14〜04-18 で撮る向きが毎回ひっくり返った → いつも右（+x）の側から
    ("B04g3", b_floor, s("04-17"), C((0.3, 1.2, 0.3), (0.0, 0.35, 0.16), 36, (0.29, 1.17, 0.3)), "B"),   # 同じ（筒のうしろから）
    ("B04h", b_floor, s("04-18"), C((0.7, 1.3, 0.5), (0.0, 0.25, 0.15), 32), "B"),
    ("B05", b_floor, s("05-01"), C((0.95, -0.5, 1.0), (-0.1, 1.0, 0.1), 30, (0.9, -0.45, 0.98)), "B"),   # 試しの絵：うしろからでは、まるロボの頭が手前で大きく切れた → 斜めから   # v1 の確認役：遠くて、昔のスイッチ・今のスイッチが小さかった → 寄る
    ("B05b", b_floor, s("05-02"), C((1.3, 0.1, 0.45), (PL.CNT_R[0], PL.CNT_R[1], 0.1), 34), "B"),
    ("B05c", b_floor, s("05-03"), C((-0.05, -0.5, 0.68), (-0.05, 0.85, 0.02), 28, (-0.05, -0.45, 0.66)), "B"),   # 2 回目の確認役：1 本が左下のはしで小さい → 下を少し向ける   # v1 の確認役：「ぽこっ」と出る 1 本が 5px ほど → 寄る
    ("B05c2", b_floor, s("05-04"), C((0.95, -0.95, 0.8), (0.0, 0.8, 0.1), 30, (0.9, -0.9, 0.78)), "B"),
    ("B05c3", b_floor, s("05-05"), C((-0.95, -0.9, 0.6), (0.0, 0.8, 0.15), 32), "B"),
    ("B05d", b_floor, s("05-06"), C((-1.15, -0.9, 0.72), (0.0, 0.6, 0.05), 30), "B"),
    ("B05e", b_floor, s("05-08"), C((0.95, -1.0, 0.62), (-0.3, 0.9, 0.15), 30), "B"),
    # ---- 2章 B：1 本ずつ → 早送り → 1 台
    ("B06", b_floor, s("06-01"), C((1.25, 0.85, 0.55), (-0.38, 0.95, 0.14), 30), "B"),   # 2 回目の点検：残した 1 本が左下のすみで小さい → 横から、まるロボと 1 本を左右に並べる   # v1 の確認役：06-01 に昔のスイッチが 1 本も映らなかった → 残した 1 本とまるロボを 1 枚に
    ("B06b", b_floor, s("06-03"), C((0.5, -0.51, 0.9), (0.0, 1.15, 0.18), 30, (0.45, -0.46, 0.88)), "B"),   # 2 回目の確認役：右上の数の札がまるロボの頭にかかった → 上を向けて、まるロボを下へ
    ("B06b2", b_floor, s("06-04"), C((0.3, -1.3, 1.6), (-0.05, 0.88, 0.18), 24), "B"),   # 3 回目：数の札が頭にかかる・机の点線が画面の外 → 引いて広いレンズで、両方入れる
    ("B06c", b_floor, s("06-05"), C((0.2, -0.91, 1.6), (0.0, 0.89, 0.0), 28, (0.2, -0.81, 1.55)), "B"),
    ("B06d", b_floor, s("06-07"), C((-1.55, 1.35, 0.42), (PL.slot(0)[0] + 0.06, PL.ROW_ORIGIN[1] + 0.36, 0.32), 30), "B"),   # 3 回目：右上の数の札が頭にかかった → 上を向けて、まるロボを下へ   # 2 回目の確認役：がっくり倒れると顔が手前の列に重なった → 列のない左の斜め前から（顔が見える）
    ("B06e", b_floor, s("06-08"), C((0.5, 0.89, 0.78), (PL.slot(5)[0], PL.ROW_ORIGIN[1] + 0.36, 0.42), 40), "B"),
    ("B06f", b_floor, s("06-09"), CA(s("06-09"), e("06-09") + 0.5, (0.2, 3.59, 1.6), (0.0, 0.99, 0.0), 26, (0.6, 7.79, 6.0), (0.0, -0.21, 0.0), 26), "B"),
    ("B07", b_floor, s("07-01"), CA(s("07-01"), PL.T_17K, (1.0, 5.29, 3.0), (2.5, -0.71, 0.0), 26, (2.0, 10.79, 9.0), (4.5, -3.71, 0.0), 26), "B"),
    ("B07a", b_floor, s("07-03"), CA(s("07-03"), PL.T_17K + 0.5, (-2.5, 5.79, 5.0), (4.0, -2.21, 0.0), 24, (-3.5, 7.79, 8.0), (4.5, -3.71, 0.0), 24), "B"),
    ("B07b", b_floor, s("07-05") - 0.3, CA(s("07-05"), e("07-06"), (4.5, 9.5, 6.5), (4.97, -8.26, 0.5), 26, (20.0, 10.0, 14.0), (4.97, -8.26, 0.5), 26), "B"),   # 3章：機械を奥 17.5 m にしたので引く。確認役：07-06 で機械の手前と右が切れた → もっと引いて 1 台の形を全部
    ("B07c", b_floor, s("07-07"), C((4.97, 4.19, 1.0), (4.97, -3.51, 1.3), 24, (4.97, 3.99, 1.0)), "B"),   # 確認役：奥を見ると時計の札がまるロボの頭にかかった → 2章の時と同じ向き
    ("B07d", b_floor, s("07-08"), C((6.55, 0.85, 0.5), (5.05, 1.49, 0.36), 30), "B"),
    # ---- 3章 C：昔のコンピューター 1 台の中（絵コンテ表 ../絵コンテ_3章.md）。まるロボの近さ 0.9 m 以上・顔の見える側・8 秒以上同じ絵にしない
    ("C08a", b_floor, s("08-01"), C((7.2, 2.9, 0.9), (4.6, -1.2, 0.5), 26, (7.0, 2.6, 0.85)), "B"),          # 確認役：まうしろからでは、背中が遠ざかるだけで、口から入る所が分からなかった → 斜めうしろから、口（棚のはし）をまたいで入る所
    ("C08b", b_floor, s("08-02"), C((7.2, -1.0, 0.5), (4.97, -0.3, 0.35), 26, (7.15, -0.95, 0.5)), "B"),        # 2 回目の確認役：うしろが外（白い床と空）に見えた → 横から、左の棚の全面を背に左右を見る顔
    ("C08c", b_floor, s("08-03"), C((5.9, 1.1, 0.4), (2.0, -3.5, 2.3), 18, (5.85, 1.05, 0.41)), "B"),           # 肩ごしに見上げる：左の棚の上から立ち上がるたば。確認役：たばが見えず、頭のてっぺんだけ → 太いたば・少し引く
    ("C08d", b_floor, s("08-04"), CA(s("08-04"), e("08-05"), (20.47, -8.26, 19.0), (4.97, -8.26, 3.0), 25, (19.6, -5.5, 20.5), (4.97, -8.26, 3.2), 25), "B"),   # 横の高い所から見下ろす（長い方が横）。確認役：途中でぱっと向きが変わった → 1 つのカットでゆっくり回る
    ("C08e", b_floor, s("08-06"), C((1.6, 0.3, 0.7), (4.2, -7.5, 0.6), 24, (1.65, 0.1, 0.7)), "B"),             # 左の棚のそば、低く奥を見る。試しの絵：奥を見ると、まるロボが画面の外だった → まるロボの方へ向ける
    ("C08f", b_floor, s("08-08"), C((6.5, -5.6, 0.95), (4.85, -4.2, 0.3), 32), "B"),   # 暑い：顔の寄り。3 回目の確認役：引きで小さい → 寄る
    ("C08g", b_floor, s("08-09"), C((1.9, -3.6, 1.0), (0.74, -4.6, 0.95), 32, (1.85, -3.7, 1.0)), "B"),           # 棚の筒の寄り
    ("C08h", b_floor, s("08-10"), C((9.0, 0.2, 3.0), (3.5, -10.0, 0.4), 22, (8.9, 0.0, 3.0)), "B"),              # 高い角から：全部の筒が光る
    ("C08i", b_floor, s("08-11"), C((5.5, -2.6, 0.3), (4.97, -6.5, 1.4), 20, (5.45, -2.65, 0.31)), "B"),         # 下から線のたばを見上げる。2 回目の確認役：まるロボの目に字幕がかかった → 少し下を向けて上へ
    ("C08j", b_floor, s("08-12"), C((17.0, 11.0, 12.0), (8.7, -10.2, 0.0), 24, (16.7, 10.7, 12.0)), "B"),            # 外の高い所から 1 台の全体（家 50 軒の図は右）。確認役：角の寄りで、機械の形が分からなかった
    ("C08k", b_floor, s("08-13"), C((21.5, -6.0, 24.0), (3.0, -16.0, -5.0), 20, (21.3, -6.3, 24.0)), "B"),      # 上から 1 台の全体。確認役：左の表が機械のはしを隠し、上も切れた → 引く
    ("C09a", b_floor, s("09-01"), C((5.45, 3.2, 0.7), (4.97, 0.3, 0.6), 28, (5.4, 3.1, 0.7)), "B"),              # 外の正面：機械を背に
    ("C09b", b_floor, s("09-02"), C((5.45, 2.5, 0.9), (5.25, 0.95, 0.45), 36, (5.43, 2.45, 0.9)), "B"),          # 頭の上のスマホの寄り。3 回目の確認役：スマホが上で切れた → 少し引いて上も入れる
    ("C09c", b_floor, s("09-03"), C((15.0, 10.0, 10.0), (3.5, -7.0, 0.0), 26, (14.8, 9.8, 10.0)), "B"),          # 1 台の全体とまるロボ。確認役：内側の角の寄りで 1 台の形もまるロボも分からず、8 秒同じ絵
    ("C09c2", b_floor, s("09-04"), C((5.7, 2.7, 0.6), (5.6, 0.8, 0.38), 30, (5.68, 2.65, 0.6)), "B"),          # まるロボの正面（右）と、わり算の図（左）
    ("C09d", b_floor, s("09-05"), C((5.25, 2.25, 0.5), (5.45, 0.95, 0.36), 30), "B"),                              # まるロボの正面の寄り。確認役：顔が右で半分切れた → 少し引いて
    ("C09e", b_floor, s("09-07"), C((6.6, 0.75, 0.42), (4.97, 0.75, 0.22), 30), "B"),                       # 横から全身：うしろへ倒れる
    ("C09e2", b_floor, s("09-08"), C((4.97, -0.75, 0.95), (4.97, 0.65, 0.12), 32), "B"),                              # 倒れたまるロボを、上を向いた目の側から（目の光が弱くなるのが見える）。2 回目の確認役：横からはレンズがふたに見えた
    ("C09f", b_floor, s("09-09"), C((5.3, 0.95, 2.1), (4.97, 0.6, 0.1), 30, (5.3, 0.97, 2.15)), "B"),            # 倒れたまるロボの顔（暗くなった目）を口の外の上から。3 回目の確認役：うしろからでは顔が見えない。4 回目の点検：機械の中（格子の下）から撮ると、09-10 で格子の下から上へ抜けた
    ("C09g", b_floor, s("09-10"), CA3([PL.T_RISE_CAM0, PL.T_RISE_CAM0 + 1.6, PL.T_RISE_CAM1], [(5.3, 0.97, 2.15), (6.0, 5.0, 9.0), (16.0, 18.0, 24.0)], [(4.97, 0.6, 0.1), (4.97, -1.0, 0.0), (4.97, -7.0, 0.0)], 30, 26), "B"),   # 09-09 と同じ所から、口の外（格子より手前）をうしろ上へ上がってから回る
    # ---- 4章（S10〜S13。絵コンテ表 ../絵コンテ_4章.md）：機械を並べる → 空へ（切らない）→ 東京の真ん中 → 地上へ戻る
    ("D10a", b_floor, s("10-01"), C((6.0, 2.6, 0.75), (4.97, 0.75, 0.25), 30, (5.95, 2.55, 0.74)), "B"),   # 斜め前：起き上がる顔（目の光がもどる）・スマホが頭へ。確認役：真横からは目の光もスマホも見えなかった
    ("D10b", b_floor, s("10-02"), C((PL.MC_X + 2.6, PL.P_AISLE[1] + 0.35, 0.55), (PL.MC_X, PL.P_AISLE[1], 0.3), 28, (PL.MC_X + 2.5, PL.P_AISLE[1] + 0.3, 0.55)), "B"),   # 通りの先から、歩いて来て向くまるロボの顔
    ("D10c", b_floor, s("10-03"), C((PL.MC_X + 16.0, PL.P_AISLE[1] + 44.0, 24.0), (PL.MC_X, PL.P_AISLE[1] - 3.0, 0.0), 24, (PL.MC_X + 15.5, PL.P_AISLE[1] + 43.0, 23.5)), "B"),   # 斜め上：10 台が全部入る。確認役：低い所からでは 1 台目ばかりで 10 台を数えられなかった（2 回目の試しの絵でも近かった → 引く）
    ("D10d", b_floor, s("10-04"), C((PL.MC_X + 6.0, PL.AISLE_Y - 50.0, 24.0), (PL.MC_X, PL.AISLE_Y + 2.0, 0.0), 26, (PL.MC_X + 5.0, PL.AISLE_Y - 48.5, 23.5)), "B"),   # 斜め上：10 台と体育館の点線。試しの絵：42 m の高さでは機械が平たいかごに見えた → 低く
    ("D10e", b_floor, s("10-05"), CA(s("10-05"), e("10-05") + 0.8, (PL.MC_X + 10.0, PL.AISLE_Y - 34.0, 24.0), (PL.MC_X, PL.AISLE_Y, 0.0), 24, (PL.MC_X + 30.0, PL.AISLE_Y - 120.0, 75.0), (PL.MC_X, PL.AISLE_Y, 0.0), 24), "B"),   # 100 台が外へ広がる。引く
    ("D10f", b_floor, s("10-06"), C((PL.MC_X - 2.3, PL.P_AISLE[1] + 0.75, 0.6), (PL.MC_X + 60.0, PL.P_AISLE[1] + 0.3, 1.4), 26, (PL.MC_X - 1.9, PL.P_AISLE[1] + 0.75, 0.6), None, None, 6.0), "B"),   # まるロボの肩ごし：通りの先まで列。試しの絵：近すぎてまるロボが画面をふさいだ → 離す
    ("D10g", b_floor, s("10-07"), CA3([s("10-07") + 0.1, PL.T_1000 - 0.1, e("10-07") + 0.6], [(PL.MC_X - 2.3, PL.P_AISLE[1] + 0.75, 0.6), (PL.MC_X - 6.0, PL.AISLE_Y, 10.0), (PL.MC_X - 30.0, PL.AISLE_Y - 150.0, 110.0)], [(PL.MC_X + 60.0, PL.P_AISLE[1] + 0.3, 1.4), (PL.MC_X + 40.0, PL.AISLE_Y, 0.0), (PL.MC_X, PL.AISLE_Y, 0.0)], 26, 24), "B"),   # 1,000 台：通りの真上をまっすぐ上がってから引く。確認役：まるロボのすぐ横と機械の格子の中を抜けた
    ("D10h", b_floor, s("10-08"), CF(cam_sky, lambda t: 26.0 + 4.0 * _ss(PL.T_RISE_SKY, PL.T_RISE_SKY + 2.5, t)), "B"),       # 10-08〜11-06：斜め上 → 真上へ上がる（切らない）
    ("D12a", b_floor, s("12-01"), CF(cam_d12a, lambda t: 30.0), "B"),   # 東京の地図の上の大きな四角（ゆっくり回る）
    ("D12a2", b_floor, s("12-02"), CF(cam_d12a2, lambda t: 28.0), "B"),   # 確認役：真上の四角の絵が長く続いた → 斜めから、地図の上に大きな四角が乗っている所
    ("D12b", b_floor, s("12-03"), CF(cam_d12b, lambda t: 30.0), "B"),   # 真上：13.5 km の辺・歩く点・180 平方 km
    ("D12c", b_floor, s("12-06"), CF(cam_d12c, lambda t: 30.0), "B"),   # 真上（輪に寄る）：山手線の輪
    ("D12d", b_floor, s("12-07"), CF(cam_d12d, lambda t: 30.0), "B"),   # 斜めから：重さ・スカイツリー
    ("D13a", b_floor, s("13-01"), CF(cam_down, lambda t: 30.0, dt=0.05), "B"),                                                 # 地上へ下りる（切らない）
    ("D13b", b_floor, s("13-02"), C((PL.MC_X + 2.2, PL.AISLE_Y, 0.75), (PL.MC_X, PL.P_AISLE[1], 0.35), 30, (PL.MC_X + 2.0, PL.AISLE_Y + 0.05, 0.72)), "B"),   # 前（通りの上）：スマホを見上げ・列の方を向く。2 回目の確認役：片側だけの列・低くてスマホが板に見えた → 通りのまん中・少し高く
    ("D13c", b_floor, s("13-03"), C((PL.MC_X + 1.6, PL.P_AISLE[1] + 0.6, 0.22), (PL.MC_X - 20.0, PL.P_AISLE[1] + 0.8, 2.2), 22, (PL.MC_X + 1.5, PL.P_AISLE[1] + 0.75, 0.22), None, None, 4.0), "B"),   # サムネの絵：前の低い所から、見上げる顔と、うしろへ両側に続く列。2 回目の確認役：背中しか見えなかった
    ("D13d", b_floor, s("13-04"), C((PL.MC_X - 0.9, PL.P_AISLE[1] + 1.5, 0.95), (PL.MC_X + 5.0, PL.P_AISLE[1] - 3.5, -0.6), 22, (PL.MC_X - 0.85, PL.P_AISLE[1] + 1.55, 0.95)), "B"),   # 一覧：まるロボが右のはしで切れた → 見る向きを右へ。斜めうしろ上：全身と頭のスマホ・通りの先の列
    ("D13e", b_floor, s("13-05"), C((PL.MC_X + 1.5, PL.P_AISLE[1] + 0.3, 0.45), (PL.MC_X, PL.P_AISLE[1], 0.33), 30, (PL.MC_X + 1.45, PL.P_AISLE[1] + 0.3, 0.45)), "B"),   # 正面：首をかしげる・うなずく。2 回目の確認役：真横では動きが見えなかった
    # ---- 5章（絵コンテ表 ../絵コンテ_5章.md）。E14 は想像の場面（日本の夜の地図）で、3D を描かない（組み立ての道具が 2D で描く）
    ("F14a", b_floor, s("14-01"), C((PL.MC_X + 2.1, PL.P_AISLE[1] + 1.25, 0.55), (PL.MC_X + 0.55, PL.P_AISLE[1], 0.28), 28, (PL.MC_X + 2.0, PL.P_AISLE[1] + 1.2, 0.55)), "B"),   # 斜め前の低い所：まるロボ・せり上がるスイッチ・うしろの列。確認役：390px で 25px と小さい → 寄せる
    ("F14b", b_floor, s("14-02"), C((PL.MC_X - 1.8, PL.P_AISLE[1] + 1.0, 0.8), (PL.MC_X + 60.0, PL.P_AISLE[1] + 0.5, -3.0), 24, (PL.MC_X - 1.65, PL.P_AISLE[1] + 1.0, 0.8)), "B"),   # まるロボの肩ごし：通りの先へ光が走る。--track：近いと、まるロボの体が字幕の帯（y 560 より下）に入った → 離して下を向ける（proj で足もと y 540・頭 352）
    ("F14c", b_floor, PL.T_JOY5 - 0.35, CA3([PL.T_UP5, PL.T_UP5 + 0.55, PL.T_E0 + 0.6], [(PL.MC_X + 2.4, PL.P_AISLE[1] + 0.9, 0.5), (PL.MC_X + 6.0, PL.AISLE_Y, 4.2), (PL.MC_X + 22.0, PL.AISLE_Y, 20.0)],
                                                                   [(PL.P_BIG[0], PL.P_BIG[1], 0.3), (PL.MC_X - 10.0, PL.AISLE_Y, 0.0), (PL.MC_X - 70.0, PL.AISLE_Y, 0.0)], 26, 26), "B"),   # 3 回目の確認役：低い所で棚の柱の間を通り、1 コマで真上へ飛んだ → 引きながら棚より上（4.2 m）へ、そこから同じ向きのままゆっくり上がる   # 2 回目の確認役：まるロボの頭の横と棚の間を低く抜けた → まず通りのまん中をうしろへ引き、通りの真上を上がる   # 確認役：跳ねる喜びが背中しか見えない → 前から跳ねる顔、そのまま光った列の上へ（通りの上。機械の外）
    ("E14", b_floor, PL.T_E0, C((0.0, 0.0, 50.0), (0.0, 0.0, 0.0), 30), "E"),   # 想像の場面（2D。描かない）
    ("P14m", b_floor, PL.T_E0 + 0.2, C((PL.P_BIG[0] + 1.3, PL.P_BIG[1] + 0.75, 0.5), (PL.P_BIG[0], PL.P_BIG[1], 0.33), 30), "B"),   # 小窓だけ：スイッチの上のまるロボの顔（想像の場面の間の反応）
    ("F15a", b_floor, PL.T_E1, C((PL.MC_X + 2.4, PL.P_AISLE[1] + 1.5, 0.6), (PL.MC_X + 0.4, PL.P_AISLE[1], 0.28), 28, (PL.MC_X + 1.75, PL.P_AISLE[1] + 1.05, 0.5), None, None, 7.5), "B"),   # 斜め前：あわてて降りる → ふう。確認役：ため息が小さく見えない → 14-16 へ向けてゆっくり寄る
    # ---- 6章（絵コンテ表 ../絵コンテ_6章.md）。G＝6章のカット。空（PL.SKY6）・白い床（PL.DEMO6）・地上（機械の中）
    ("G15a", b_floor, s("15-01") - 0.08, CF(cam_orbit6(s("15-01"), -35.0, 1.2, 26000.0, 14000.0), lambda t: 28.0), "B"),   # 空：南西の斜め上から、光る四角
    ("G15b", b_floor, s("15-03") - 0.05, C((PL.MC_X + 2.55, 6.3, 0.55), (PL.MX6, PL.P6_1[1], 0.3), 30, (PL.MC_X + 2.75, 5.9, 0.5)), "B"),   # 地上：機械の中、まるロボの前（奥）から。首をふる
    ("G16a", b_floor, s("16-01") - 0.05, C((PL.MC_X + 3.3, PL.P6_1[1] + 1.05, 1.1), (PL.MX6 + 0.05, PL.P6_1[1], 0.3), 30, (PL.MC_X + 3.2, PL.P6_1[1] + 1.25, 1.12)), "B"),   # T1 が切れる
    ("G16a2", b_floor, s("16-02") - 0.05, C((PL.MC_X + 3.45, PL.P6_1[1] + 1.9, 0.45), (PL.MX6 + 0.1, PL.P6_1[1] + 0.1, 0.38), 28, (PL.MC_X + 3.4, PL.P6_1[1] + 1.75, 0.42)), "B"),   # 確認役：同じ絵が 10 秒 → 棚に沿って低く（光る筒の列と、切れた 1 本）
    ("G16b", b_floor, s("16-03") - 0.05, C((PL.MC_X + 1.2, 12.0, 1.3), (PL.MC_X + 3.2, 4.2, 0.45), 28, (PL.MC_X + 1.3, 11.6, 1.25)), "B"),   # 2 回目：口の外からでは、筒がまるロボのうしろ → 機械の奥から口の方を見る   # 試しの絵：まるロボが画面の外 → 右の棚へ向ける   # 通りから 1 台の口の中を見る（光る棚の中の 1 本）
    ("G16c", b_floor, s("16-04") - 0.05, C((PL.MC_X + 3.3, PL.P6_1[1] + 1.0, 1.05), (PL.MX6 + 0.08, PL.P6_1[1], 0.3), 30), "B"),   # 頭で押しこむ
    ("G16d", b_floor, s("16-05") - 0.05, CA3([s("16-05"), s("16-05") + 0.9, s("16-06") + 0.4], [(PL.MC_X + 1.5, PL.AISLE_Y, 1.3), (PL.MC_X + 1.0, PL.AISLE_Y, 5.0), (PL.MC_X - 15.0, PL.AISLE_Y, 30.0)],
                                              [(PL.MC_X + 60.0, PL.AISLE_Y, 0.5), (PL.MC_X + 60.0, PL.AISLE_Y, 0.0), (PL.MC_X + 120.0, PL.AISLE_Y, 0.0)], 26, 26), "B"),   # 通りの上へ上がる（光る列）
    ("G16e", b_floor, s("16-06") - 0.05, CF(cam_top6b(s("16-06"), 38000.0, 80.0), lambda t: 30.0), "B"),   # 空：真上。あちこちで切れる
    ("G16f", b_floor, s("16-08") - 0.05, C((PL.MC_X + 2.3, 2.9, 0.7), (PL.XA6, 5.6, 0.4), 26, (PL.MC_X + 2.35, 3.1, 0.7)), "B"),   # 確認役：奥から撮ると走りが小さく分からない → うしろ斜めから、棚に沿って走る所と先の棚   # 機械の奥から口の方：走ってきて押しこむ。うしろで切れる
    ("G16g", b_floor, s("16-10") - 0.05, C((PL.MC_X + 2.95, PL.P6_2[1] + 1.3, 0.55), (PL.MX6 + 0.05, PL.P6_2[1], 0.3), 30, (PL.MC_X + 2.7, PL.P6_2[1] + 2.3, 0.85), None, None, 6.0), "B"),   # がっくり（ゆっくり引く）
    ("G17a", b_floor, s("17-01") - 0.05, CF(cam_orbit6(s("17-01"), 5.0, 1.0, 22000.0, 27000.0, -3000.0), lambda t: 30.0), "B"),   # 空：南の斜め上から四角の全体
    ("G17b", b_floor, s("17-02") - 0.05, C((PL.P_DEMO[0], PL.P_DEMO[1] - 2.0, 0.85), (PL.P_DEMO[0], PL.P_DEMO[1], 0.0), 30, (PL.P_DEMO[0] + 0.1, PL.P_DEMO[1] - 1.85, 0.8)), "B"),   # 白い床：ボタン 3 つ
    ("G17c", b_floor, s("17-04") - 0.05, C((PL.P_DEMO[0] + 0.45, PL.P_DEMO[1] - 1.9, 0.75), (PL.P_DEMO[0] + 0.45, PL.P_DEMO[1], 0.0), 30, (PL.P_DEMO[0] + 0.5, PL.P_DEMO[1] - 1.8, 0.72)), "B"),   # まん中と右の寄り
    ("G17d", b_floor, s("17-05") - 0.05, CF(cam_to_top6(s("17-05"), e("17-05")), lambda t: 30.0), "B"),   # 空：斜め上 → 真上
    ("G17e", b_floor, s("17-09") - 0.05, CF(cam_top6b(s("17-09"), 35600.0, 150.0), lambda t: 30.0), "B"),   # 空：真上（少し寄る）
    ("G17g", b_floor, s("17-11") - 0.05, C((PL.P_DEMO[0], PL.P_DEMO[1] - 2.2, 0.9), (PL.P_DEMO[0], PL.P_DEMO[1], 0.0), 30, (PL.P_DEMO[0], PL.P_DEMO[1] - 2.0, 0.85)), "B"),   # 白い床：待っている
    ("G18a2", b_floor, s("18-02") - 0.05, C((PL.MC_X + 3.45, PL.P6_2[1] + 1.9, 0.45), (PL.MX6 + 0.1, PL.P6_2[1] + 0.1, 0.38), 28, (PL.MC_X + 3.4, PL.P6_2[1] + 1.75, 0.42)), "B"),   # 確認役：同じ絵が 11 秒 → 棚に沿って低く
    ("G18a", b_floor, s("18-01") - 0.05, C((PL.MC_X + 2.75, PL.P6_2[1] + 1.75, 0.55), (PL.MX6 + 0.05, PL.P6_2[1], 0.32), 30, (PL.MC_X + 2.85, PL.P6_2[1] + 1.45, 0.52)), "B"),   # 地上：T2 の前のまるロボ（暑い）
    ("G18b", b_floor, s("18-03") - 0.05, CF(cam_orbit6(s("18-03"), 30.0, 1.0, 26000.0, 14000.0), lambda t: 28.0), "B"),   # 空：南東の斜め上。空気がゆらぐ
    ("G18c", b_floor, s("18-04") - 0.05, CF(cam_orbit6(s("18-04"), -10.0, 0.8, 24000.0, 24000.0, -2500.0), lambda t: 30.0), "B"),   # 空：引いて、赤くなる四角とストーブ
    ("G18d", b_floor, s("18-05") - 0.05, C((PL.MC_X + 2.6, PL.P6_2[1] + 1.9, 0.7), (PL.MX6, PL.P6_2[1], 0.3), 30, (PL.MC_X + 2.7, PL.P6_2[1] + 1.65, 0.62)), "B"),   # 確認役：寄りすぎて札が体にかかった → 少しだけ寄る   # 地上：3 つの札・うつむく
    # ---- 7章・まとめ（絵コンテ表 ../絵コンテ_7章.md）。H＝7章のカット。機械の中（S19）・白い床の模型（PL.DEMO7）・空から下りる（PL.SKY7）・白い床のまるロボ（S20 の終わり〜S22）
    ("H19a", b_floor, s("19-01") - 0.05, C((PL.MC_X + 3.0, PL.P6_2[1] + 1.45, 0.62), (PL.MX6, PL.P6_2[1], 0.4), 30, (PL.MC_X + 2.95, PL.P6_2[1] + 1.32, 0.6)), "B"),   # 前の上から：顔を上げ、頭のスマホを見上げる（確認役 v8 の 2 回目 R：低いと頭のスマホが細い線 → 上から）
    ("H19b", b_floor, s("19-02") - 0.05, C((PL.MX6 - 0.75, PL.P6_2[1] + 1.15, 1.2), (PL.MX6, PL.P6_2[1] + 0.05, 0.38), 30, (PL.MX6 - 0.7, PL.P6_2[1] + 1.1, 1.15)), "B"),   # 確認役 v8 の 14：うしろからでは首をかしげるのとスマホが見えない → 顔の見える斜め前の上から（頭のスマホの画面が見える）
    ("H19c", b_floor, s("19-03") - 0.05, C((PL.MX6 - 1.0, PL.P7[1] + 1.2, 1.0), (PL.MX6, (PL.P6_2[1] + PL.P7[1]) / 2 + 0.1, 0.32), 30, (PL.MX6 - 0.95, PL.P7[1] + 1.1, 0.95)), "B"),   # 確認役 v8 の 14：横からでは首をふるのが見えない → 斜め前の上から（歩いて近づき、首をふる）
    ("H19d", b_floor, s("19-04") - 0.05, C((PL.MC_X + 2.7, PL.P7[1] + 1.6, 0.6), (PL.MX6 + 0.25, PL.P7[1], 0.34), 30, (PL.MC_X + 2.8, PL.P7[1] + 1.4, 0.58)), "B"),   # 目じるし：まるロボが x 500 で左の札にかかった → 右へ   # 前：うなずく。左に 3 つの札
    ("H19e", b_floor, s("19-05") - 0.05, C((PL.P_DEMO7[0] - 0.95, PL.P_DEMO7[1] - 2.6, 2.3), (PL.P_DEMO7[0] - 0.95, PL.P_DEMO7[1] - 0.3, 0.2), 30, (PL.P_DEMO7[0] - 0.94, PL.P_DEMO7[1] - 2.52, 2.24)), "B"),   # 白い床：奥に遠い 2 つ・手前に近い 2 つ（確認役 v8 の 2。proj7：遠い列 x 548〜932・y 343、近い列 x 712〜805・y 457。左の札・右上の小窓・字幕をよける）
    ("H19f", b_floor, s("19-06") - 0.05, C((PL.P_CMP7[0] - 0.42, PL.P_CMP7[1] - 0.78, 0.42), (PL.P_CMP7[0] + 0.02, PL.P_CMP7[1], 0.05), 30, (PL.P_CMP7[0] - 0.4, PL.P_CMP7[1] - 0.74, 0.41)), "B"),   # 確認役 v8 の 3：昔の筒を手前に大きく、今のスイッチ（点）は奥に小さく。2 回目 G：2 行の字幕が筒の台にかかった → 見る点を下げて上へ
    ("H19g", b_floor, s("19-07") - 0.05, C((PL.P_CMP7[0] + 0.12, PL.P_CMP7[1] - 0.7, 0.3), (PL.P_CMP7[0] - 0.13, PL.P_CMP7[1] - 0.08, 0.08), 30, (PL.P_CMP7[0] + 0.1, PL.P_CMP7[1] - 0.65, 0.29), (PL.P_CMP7[0] - 0.13, PL.P_CMP7[1] - 0.08, 0.08)), "B"),   # 3 回目：今のスイッチが右はしで切れた・字幕が筒の台にふれた → 内側・上へ   # 確認役 v8 の 3：筒に寄る（右前から）。2 回目 H：左の札が筒にかかった → 筒を右へ（x 約 710）
    ("H19h", b_floor, s("19-08") - 0.05, C((PL.P_CMP7[0] + 0.08, PL.P_CMP7[1] + 0.12 - 0.75, 0.6), (PL.P_CMP7[0] + 0.08, PL.P_CMP7[1] + 0.12, 0.0), 30, (PL.P_CMP7[0] + 0.09, PL.P_CMP7[1] + 0.12 - 0.68, 0.55)), "B"),   # 3 回目 I：左の札がまだ板の角に 20px → もっと右へ   # 今のスイッチ（奥の点）の所の 10×10 の板。確認役 v8 の 2 回目 I：左の札が板の左の列にかかった → 板を右へ
    ("H19i", b_floor, s("19-09") - 0.05, C((PL.MC_X + 3.2, PL.P7[1] + 1.25, 0.42), (PL.MX6, PL.P7[1], 0.38), 30, (PL.MC_X + 3.15, PL.P7[1] + 1.15, 0.42)), "B"),   # 前：うなずく
    ("P19m", b_floor, s("19-05") + 0.1, C((PL.MX6 - 0.12, PL.P7[1] + 0.95, 0.4), (PL.MX6, PL.P7[1], 0.3), 42), "B"),   # 小窓だけ：模型の間のまるロボ。確認役 v8 の 7：顔が 390px で 12px・横向き → 正面から顔の寄り（小窓で顔のまわりを切り抜く）
    ("P21m", b_floor, s("21-03") + 0.1, C((PL.P7[0] + 0.12, PL.P7[1] - 0.95, 0.42), (PL.P7[0], PL.P7[1], 0.32), 34), "B"),   # 小窓だけ：粒の模型の間のまるロボ（確認役 v8 の 10：97〜120 秒まるロボが出ない）
    ("H20a", b_floor, s("20-01") - 0.05, CF(cam_ff7, lambda t: 28.0, dt=0.05), "B"),   # 空 → 下りて、まるロボの頭のスマホ（切らない）
    ("H20b", b_floor, s("20-08") - 0.05, C((PL.P7[0] + 0.25, PL.P7[1] - 1.35, 0.9), (PL.P7[0], PL.P7[1] - 0.15, 0.22), 30, (PL.P7[0] + 0.2, PL.P7[1] - 1.28, 0.86)), "B"),   # 前の上：スマホを抱える。確認役 v8 の 4：スマホの下が字幕に重なった → 上から見下ろして、頭（y 118）から床の近くのスマホ（下のはし y 518）まで入れる（proj7）
    ("H21a", b_floor, s("21-01") - 0.05, C((PL.P7[0] + 0.55, PL.P7[1] - 1.75, 0.62), (PL.P7[0] - 0.3, PL.P7[1] - 0.5, 0.28), 26, (PL.P7[0] + 0.48, PL.P7[1] - 1.68, 0.6), (PL.P7[0] - 0.33, PL.P7[1] - 0.55, 0.27)), "B"),   # 確認役 v8 の 16：まるロボが遠い → 寄る（proj7：アンテナの先 y 113＝右上の数の札の下・箱の下 y 504）
    ("H21b", b_floor, s("21-03") - 0.05, C((PL.P_MOD7[0] - 0.6, PL.P_MOD7[1] + 0.4, 0.35), (PL.P_MOD7[0], PL.P_MOD7[1], 0.05), 30, (PL.P_MOD7[0] - 0.3, PL.P_MOD7[1] + 0.2, 0.2), (PL.P_MOD7[0], PL.P_MOD7[1], 0.05), 45, PL.T_ATOM7 - s("21-03")), "B"),   # 箱に寄る → 首の所へぐっと寄って、粒の模型へ（確認役 v8 の 2 回目 M：箱が粒になったと分からない → 箱の中へ入るように寄ってから替える）
    ("H21c", b_floor, PL.T_ATOM7 - 0.3, C((PL.P_MOD7[0] - 1.9 + 0.5, PL.P_MOD7[1] - 0.4 - 2.0, 1.65), (PL.P_MOD7[0] - 1.9, PL.P_MOD7[1] - 0.4 + 0.05, 0.0), 30, (PL.P_MOD7[0] - 1.9 + 0.35, PL.P_MOD7[1] - 0.4 - 1.85, 1.5)), "B"),   # 粒の模型の全体（箱と同じ H の形）。確認役 4 回目：寄りでは粒が一面に広がるだけで、箱と結びつかない → 引いて形を見せる
    ("H21d", b_floor, s("21-04") - 0.05, C((PL.P_MOD7[0] - 1.9 + 0.1, PL.P_MOD7[1] - 0.4 - 1.75, 1.35), (PL.P_MOD7[0] - 1.9, PL.P_MOD7[1] - 0.4 + 0.05, 0.0), 30, (PL.P_MOD7[0] - 1.9 + 0.08, PL.P_MOD7[1] - 0.4 - 1.65, 1.3)), "B"),   # 首を横切る 1 列。確認役 v8 の 2・3 回目 9：枠が広い面に見えた → 斜め上から、両はしの台まで入れる（首は長さ 1.4 m・台を入れて 2 m）
    ("H21e", b_floor, s("21-05") - 0.05, C((PL.P_MOD7[0] - 1.9 + 0.25, PL.P_MOD7[1] - 0.4 - 1.0, 0.62), (PL.P_MOD7[0] - 1.9, PL.P_MOD7[1] - 0.4, 0.03), 30, (PL.P_MOD7[0] - 1.9 + 0.22, PL.P_MOD7[1] - 0.4 - 0.94, 0.6)), "B"),   # 細くなる・閉じた門・すりぬける。描いた絵：真上からでは門が線にしか見えない → 斜め前の上から
    ("H21f", b_floor, s("21-06") - 0.05, C((PL.P_MOD7[0] - 1.9 + 0.45, PL.P_MOD7[1] - 0.4 + 0.3, 0.3), (PL.P_MOD7[0] - 1.9, PL.P_MOD7[1] - 0.4 + 0.02, 0.08), 30), "B"),   # 粒 1 つ（まるロボの側から）
    ("H21g", b_floor, s("21-07") - 0.05, C((PL.P7[0] + 0.55, PL.P7[1] - 1.75, 0.62), (PL.P7[0] - 0.3, PL.P7[1] - 0.5, 0.28), 26, (PL.P7[0] + 0.48, PL.P7[1] - 1.68, 0.6), (PL.P7[0] - 0.33, PL.P7[1] - 0.55, 0.27)), "B"),   # 積み上げる・並べ方。確認役 v8 の 11・描いた絵：板とまるロボが遠く小さい → 21-01 と同じ寄り（アンテナは右上の数の札の下）
    ("H22a", b_floor, s("22-01") - 0.05, C((PL.P7[0] - 1.0, PL.P7[1] - 0.9, 0.42), (PL.P7[0] - 0.05, PL.P7[1] - 0.2, 0.26), 30, (PL.P7[0] - 0.95, PL.P7[1] - 0.82, 0.42)), "B"),   # 確認役 v8 の 22：うしろからではスマホが 5 秒映らない → 斜め前から（遠くを見る顔と、抱えたスマホ）
    ("H22b", b_floor, s("22-02") - 0.05, C((PL.P7[0] + 0.95, PL.P7[1] - 0.9, 0.62), (PL.P7[0] - 0.1, PL.P7[1] - 0.1, 0.22), 30, (PL.P7[0] + 0.78, PL.P7[1] - 1.08, 0.62)), "B"),   # 確認役 v8 の 12：真横ではスマホが黒い棒 → 画面の見える斜め前から（ゆっくり回る）。まるロボは右（左に小窓と「動かない」）
    ("H22c", b_floor, s("22-03") - 0.05, C((PL.P7[0] + 0.25, PL.P7[1] - 1.15, 0.95), (PL.P7[0], PL.P7[1] - 0.1, 0.18), 30, (PL.P7[0] + 0.2, PL.P7[1] - 1.05, 0.9)), "B"),   # 前の上：抱えたスマホを見下ろす（目じるし：スマホが字幕の帯に入った → 上から。proj7：スマホの下 y 522）
    ("H22d", b_floor, s("22-04") - 0.05, C((PL.P7[0] + 0.05, PL.P7[1] - 1.55, 0.66), (PL.P7[0] - 0.08, PL.P7[1] - 0.2, 0.24), 26, (PL.P7[0] + 0.0, PL.P7[1] - 1.3, 0.6), (PL.P7[0] - 0.08, PL.P7[1] - 0.2, 0.22), 34, 5.5), "B"),   # 確認役 v8 の 13：寄ると目が右上の数の札の裏・字幕がスマホに重なった。描いた絵：42 mm でも目の上が切れて札にかかった → 探した寄り（proj7：目の上 y 175・スマホの下 y 529）
    ("P16m", b_floor, s("16-06") + 0.1, C((PL.MC_X + 2.95, PL.P6_1[1] + 1.05, 0.52), (PL.MX6 + 0.05, PL.P6_1[1], 0.33), 30), "B"),   # 小窓だけ：T1 の前のまるロボ
    ("P17m", b_floor, s("17-05") + 0.1, C((PL.MC_X + 2.9, PL.P6_2[1] + 1.05, 0.52), (PL.MX6 + 0.05, PL.P6_2[1], 0.33), 30), "B"),   # 小窓だけ：T2 の前のまるロボ
]
CUTS = [c for c in CUTS if c[3] is not None]
END_T = e("22-04") + 2.5                     # 動画の終わり（22-04 のあと 2.5 秒。timing.END と同じ）
CUTS.sort(key=lambda c: c[2])
CLIPS = {}
PIP_CUTS = {"P14m": e("14-14") + 0.6, "P16m": e("16-07") + 0.6, "P17m": e("18-04") + 0.6, "P19m": e("19-08") + 0.6, "P21m": e("21-06") + 0.6}   # 5章：想像の場面の間の、まるロボの小窓    # 小窓だけに使うカット：終わりの時刻（つなぎの順には入れない）。v4 のコメント：右下のまるロボの小窓（P11m）は 11-05 の文と一緒に消した
_MAIN = [c for c in CUTS if c[0] not in PIP_CUTS]
for i, (nm, fn, tc, cm, par) in enumerate(_MAIN):
    t0 = max(0.0, tc - 0.1)
    t1 = (_MAIN[i + 1][2] + 0.75) if i + 1 < len(_MAIN) else END_T
    CLIPS[nm] = (fn, t0, t1, cm, par)
for (nm, fn, tc, cm, par) in CUTS:
    if nm in PIP_CUTS: CLIPS[nm] = (fn, max(0.0, tc - 0.1), PIP_CUTS[nm], cm, par)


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
            if os.environ.get("MARU_PLANLOG"): print("MARU_LOG", json.dumps([x for m_ in MARU_ALL for x in m_.log if x[0] >= float(os.environ["MARU_PLANLOG"])]))   # 5章：遅れの原因を見るため（予定の時刻・動き・始められた時刻）
            sys.exit(0)
        bake_maru(t0, t1)
        if fn is b_dark: after_dark(M_)
        EVENTS[:] = [x for x in EVENTS if not any(x[1] == k_ and a_ <= x[0] <= b_ for k_, a_, b_ in NO_SOUND)]
        EVENTS[:] = [(x[0], x[1], round(x[2] * next((g_ for k_, a_, b_, g_ in GAIN5 if x[1] == k_ and a_ <= x[0] <= b_), 1.0), 3), x[3]) for x in EVENTS]   # 5章：声がそのまま言う動き（「ふう」のため息）は、電子音を鳴らさない
        if QUIET_RANGES: EVENTS[:] = [x for x in EVENTS if not (x[1] in ("step", "step_turn") and any(a_ <= x[0] <= b_ for a_, b_ in QUIET_RANGES))]
        if STEP_MIN: EVENTS[:] = [(a, k, (max([g] + [m_ for x, y, m_ in STEP_MIN if x <= a <= y]) if k in ("step", "step_turn") else g), sr) for (a, k, g, sr) in EVENTS]
        if RUN_RANGES: EVENTS[:] = [(a, k, (max(g, 0.2) if k == "step" and any(x <= a <= y for x, y in RUN_RANGES) else g), sr) for (a, k, g, sr) in EVENTS]   # 走る所の足音は 0.2 以上（SKILL §6）
        if cm is not None: cm(t0)
        FRS = tuple(int(x) for x in _opt("--frames", 2, ())) or None
        render_clip(CLIPNAME, t0, t1, OUTDIR, SAMPLES, RES, 1 if FRS else STEP, fr=FRS, stills=STILLS or None)
