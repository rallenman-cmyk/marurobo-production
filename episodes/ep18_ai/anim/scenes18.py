# 18本目（AI が人間より賢くなったら）：3D の場面を声の時刻に合わせて動かして描く（21本目の scenes21.py と同じ作り方）
# blender -b --factory-startup --python scenes18.py -- <クリップ> <出力フォルダ> [--samples 4] [--res 480 270] [--step 3] [--stills 秒,秒] [--track]
#   舞台：E＝暗い所のスマホ（b_phone。冒頭 S01〜S03）／B＝原っぱ（b_field。1章〜2章 S04〜S09）。絵コンテ表：../絵コンテ_v1.md
#   決まり：3D の中に字を書かない／まるロボは喋らない・本物の体を marumotion の予定で動かす（maru17.py）／塔の高さはイメージ（札は 2D）
#   時刻・置き場所は plan18.py（2D の札 overlays18.py と同じ物を読む）
import os, sys, math, json, random
KIT_HERE = os.path.dirname(os.path.abspath(__file__))
KIT_HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv[sys.argv.index("--") + 1:]
import bpy
import mathutils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
TEX18 = os.environ.get("TEX18") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex18")
_K18 = KIT_HERE
KIT_HERE = os.path.join(_K18, "..", "..", "ep06_haizen", "anim")
exec(open(os.path.join(KIT_HERE, "kit.py"), encoding="utf-8").read())      # 材質・形・光・カメラ（3本目 → 6本目の部品）
KIT_HERE = _K18
_K7 = KIT_HERE
exec(open(os.path.join(KIT_HERE, "..", "..", "ep06_haizen", "anim", "core.py"), encoding="utf-8").read().replace(
    'VO = os.path.join(KIT_HERE, "..", "voice")', 'VO = os.path.join(_K7, "..", "voice")'))
exec(open(os.path.join(KIT_HERE, "timing.py"), encoding="utf-8").read())
sys.path.insert(0, KIT_HERE)
import plan18 as PL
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


def _m(name, col, **kw): return mat(name, col, **kw)


def FACE(dx, dy):
    """まるロボの向き（face）：(dx, dy) の向きを向く（face=0 で −Y。20本目の A_FACE と同じ式）"""
    return math.degrees(math.atan2(dx, -dy))


def cam(loc, target, lens=35, t0=None, t1=None, loc1=None, target1=None, lens1=None, clip=None):
    c, tg = cam_rig(loc, target, lens)
    c.data.dof.use_dof = False; c.data.dof.aperture_fstop = 64.0
    if clip: c.data.clip_start = clip
    if t0 is not None:
        cam_move(c, tg, t0, t1, loc, loc1 or loc, target, target1 or target, lens, lens1 or lens)
    return c, tg


def C(loc, tgt, lens=35, loc1=None, tgt1=None, lens1=None, d=8.0, clip=None):
    """決まったカメラ（d 秒かけて loc → loc1 へゆっくり動く）"""
    def mk(t0):
        return cam(loc, tgt, lens, t0, t0 + d, loc1 or loc, tgt1 or tgt, lens1 or lens, clip=clip)
    mk.p = (loc, tgt, loc1 or loc, tgt1 or tgt, lens, lens1 or lens)
    return mk


def CA(t0_, t1_, loc, tgt, lens, loc1, tgt1, lens1=None, clip=None, clip1=None):
    """決まった時刻（場面の時刻）に動くカメラ。clip1：動いた先の近い面（引きで遠くまで映すとき）"""
    def mk(t0):
        c, tg = cam(loc, tgt, lens, clip=clip)
        cam_move(c, tg, -100.0, t0_, loc, loc, tgt, tgt, lens, lens)
        cam_move(c, tg, t0_, t1_, loc, loc1, tgt, tgt1, lens, lens1 or lens)
        if clip1:
            c.data.clip_start = clip or 0.1; c.data.keyframe_insert("clip_start", frame=f(t0_))
            c.data.clip_start = clip1; c.data.keyframe_insert("clip_start", frame=f(t1_))
        return c, tg
    mk.p = (loc, tgt, loc1, tgt1, lens, lens1 or lens)
    return mk


def vis(ob, t_show=None, t_hide=None):
    """見える・見えない。最初に -100 秒のキーを打ってから（SKILL：消す時刻だけ打つと、その前もずっと消える）"""
    if ob.get("keep_hidden"):   # 本番（20本目から写した）：本物の体の道具が隠した部品（荷台のふち）を、まるロボを見せる命令がまた見せていた → いつも隠す
        hide_key(ob, -100.0, True); return
    hide_key(ob, -100.0, t_show is not None and t_show > -100)
    if t_show is not None and t_show > -100: hide_key(ob, t_show, False)
    if t_hide is not None: hide_key(ob, t_hide, True)


def emit_set(m, t, v):
    """光の強さを t に替える（0.05 秒前に前の値の印も打つ）"""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; inp = b.inputs["Emission Strength"]
    fc = None
    if nt.animation_data and nt.animation_data.action:
        fc = next((c for c in nt.animation_data.action.fcurves if "Emission Strength" in c.data_path), None)
    prev = fc.evaluate(f(t - 0.05)) if fc else inp.default_value
    inp.default_value = prev; inp.keyframe_insert("default_value", frame=f(t - 0.05))
    inp.default_value = v; inp.keyframe_insert("default_value", frame=f(t))



# ======================================================================== 共通の部品
LAV = "#6F9BD6"        # 小さなロボの体（青）。試しの絵：うすい紫は、夕方の光の白いまるロボと同じ色に見えた
STONE = "#D8D0C2"      # 塔の石


def mini(loc, r=0.30, name="mini", face=0.0, eye_on=True):
    """小さなロボ（その年の AI）：うすい紫の丸い体・白い横長の目の光 1 本。アンテナ・口・腕なし。root の z は体の底（地面）"""
    root = empty(loc); root.name = name; root.rotation_euler = (0, 0, math.radians(face))
    body = sphere(_m("mini_body", LAV, rough=0.35), (0, 0, r), r, parent=root, seg=32)
    em = bpy.data.materials.new(name + "_eye"); em.use_nodes = True; b = em.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb("#FFFFFF"); b.inputs["Emission Color"].default_value = srgb("#F4F8FF")
    b.inputs["Emission Strength"].default_value = 3.0 if eye_on else 0.0
    eye = cube(em, (0, -r * 0.93, r * 1.12), (r * 0.95, r * 0.12, r * 0.16), bevel=r * 0.05, parent=root)
    root["eye_mat"] = em.name
    return root


def mini_eye(root, t, on):
    em = bpy.data.materials[root["eye_mat"]]; emit_set(em, t, 3.0 if on else 0.0)


def pop(ob, t, d=0.35, s1=1.0):
    """0 から大きくなって出る（少し行き過ぎて戻る）"""
    key(ob, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(ob, "scale", t, (0.001,) * 3)
    key(ob, "scale", t + d * 0.7, (s1 * 1.12,) * 3); key(ob, "scale", t + d, (s1,) * 3)
    vis(ob, t)


def bob(ob, t, h=0.05, d=0.25, z0=None):
    z0 = ob.location.z if z0 is None else z0
    key(ob, ("location", 2), t, z0); key(ob, ("location", 2), t + d / 2, z0 + h); key(ob, ("location", 2), t + d, z0)


def assembly(origin, n, t0, dts, r=0.3, spacing=1.4, name="asm", step_sound=0.25):
    """組み立ての列：台が n 個並ぶ。台 k のロボ（k≥1）を、台 k−1 のロボが組み立てる（体が下から大きくなり、目が点く）。
    dts：k 番目の組み立てにかける秒（だんだん短くすると、速くなっていく）。戻り：[(ロボ, 目が点く時刻)]"""
    ox, oy, oz = origin
    tm = _m("asm_table", "#3A4A78", rough=0.5)
    out = []; t = t0
    for k in range(n):
        x = ox + k * spacing
        cyl(tm, (x, oy, oz + 0.06), r * 1.6, 0.12, verts=32)
        rb = mini((x, oy, oz + 0.12), r, name="%s%d" % (name, k), eye_on=(k == 0))
        if k == 0:
            out.append((rb, -100.0)); continue
        d = dts[min(k - 1, len(dts) - 1)]
        prev = out[-1][0]
        pop(rb, t, d * 0.8)
        for j in range(3):                        # 組み立てる側が 3 回小さく跳ねる（カチ）
            tj = t + d * 0.25 * j; bob(prev, tj, h=0.06, d=0.2, z0=oz + 0.12); ev(tj, "tap", step_sound, "")
        mini_eye(rb, t + d * 0.85, True); ev(t + d * 0.85, "pipo", 0.18, "")
        out.append((rb, t + d * 0.85)); t += d
    return out


# ======================================================================== E：暗い所のスマホ（冒頭 S01〜S03）
E_SCR = None


def phone_world():
    world("#1A2850", 0.9)
    # まるロボが立つ床：まわりが透けて消える円（試しの絵：大きな床だと、背景との境目が横一直線のかべに見えた。表では「床もかべもない」）
    fm = bpy.data.materials.new("e_floor"); fm.use_nodes = True; nt = fm.node_tree; bsd = nt.nodes["Principled BSDF"]
    bsd.inputs["Base Color"].default_value = srgb("#1A2850"); bsd.inputs["Roughness"].default_value = 0.5
    gp = nt.nodes.new("ShaderNodeNewGeometry"); vl = nt.nodes.new("ShaderNodeVectorMath"); vl.operation = "LENGTH"; nt.links.new(gp.outputs["Position"], vl.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.6; mr.inputs["From Max"].default_value = 2.2
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0; nt.links.new(vl.outputs["Value"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsd.inputs["Alpha"])
    plane(fm, (PL.E_MARU[0], PL.E_MARU[1], 0.0), (5, 5))
    bpy.ops.object.light_add(type='AREA', location=(1.6, -2.4, 2.6)); a = bpy.context.object; a.data.energy = 220; a.data.size = 2.0
    a.rotation_euler = (R(50), 0, R(35))
    bpy.ops.object.light_add(type='AREA', location=(-1.8, -1.0, 1.8)); b = bpy.context.object; b.data.energy = 90; b.data.size = 1.5; b.data.color = (0.7, 0.8, 1.0)
    b.rotation_euler = (R(60), 0, R(-50))
    bpy.ops.object.light_add(type='AREA', location=(0.0, 2.0, 2.5)); c = bpy.context.object; c.data.energy = 120; c.data.size = 3.0; c.data.color = (0.55, 0.65, 1.0)
    c.rotation_euler = (R(-120), 0, 0)


def b_phone(cl):
    """冒頭 S01〜S03：暗い所のスマホ → 画面の中の小さな工場 → 札 → 題 → 工場の組み立てが速くなる → まるロボ → 画面へ跳びこむ"""
    global E_SCR
    phone_world()
    px, py, pz = PL.PHONE
    root = empty((px, py, pz)); root.name = "phone"; root.rotation_euler = (R(-PL.PHONE_TILT), 0, R(-12))
    cube(_m("e_phone", "#17191F", rough=0.3, metal=0.3), (0, 0, 0), (PL.PHONE_W, PL.PHONE_T, PL.PHONE_H), bevel=0.035, parent=root)
    sm = bpy.data.materials.new("e_scr"); sm.use_nodes = True; nt = sm.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = srgb("#14306E"); cr.color_ramp.elements[1].color = srgb("#2E7DB5")
    nt.links.new(sx.outputs["Y"], cr.inputs[0]); nt.links.new(cr.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.7
    E_SCR = plane(sm, (0, -PL.PHONE_T / 2 - 0.002, 0), (PL.PHONE_W - 0.03, PL.PHONE_H - 0.04), rot=(R(90), 0, 0), parent=root)
    track("phone", root, 0.0); track("phone_top", root, PL.PHONE_H / 2 + 0.08); track("phone_scr", E_SCR, 0.0)
    ev(PL.T_Q, "pop_ui", 0.25, "phone"); ev(PL.T_A, "pop_ui", 0.25, "phone")
    # 画面の中の小さな工場（離れた所。カメラで切りかえて入る）
    fx, fy, fz = PL.FAC
    gm = bpy.data.materials.new("fac_floor"); gm.use_nodes = True; nt = gm.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb("#101A3C"); b.inputs["Roughness"].default_value = 0.6
    gp_ = nt.nodes.new("ShaderNodeNewGeometry"); sxy = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gp_.outputs["Position"], sxy.inputs[0])   # 世界の座標で 0.5 m のマス目（物の座標だと、面の大きさでのびて太い帯になった）
    def _ln(ax):
        d_ = nt.nodes.new("ShaderNodeMath"); d_.operation = "MULTIPLY"; d_.inputs[1].default_value = 2.0; nt.links.new(sxy.outputs[ax], d_.inputs[0])
        fr_ = nt.nodes.new("ShaderNodeMath"); fr_.operation = "FRACT"; nt.links.new(d_.outputs[0], fr_.inputs[0])
        lt_ = nt.nodes.new("ShaderNodeMath"); lt_.operation = "LESS_THAN"; lt_.inputs[1].default_value = 0.025; nt.links.new(fr_.outputs[0], lt_.inputs[0])
        return lt_.outputs[0]
    mx_ = nt.nodes.new("ShaderNodeMath"); mx_.operation = "MAXIMUM"; nt.links.new(_ln("X"), mx_.inputs[0]); nt.links.new(_ln("Y"), mx_.inputs[1])
    cm_ = nt.nodes.new("ShaderNodeMix"); cm_.data_type = 'RGBA'; cm_.inputs[6].default_value = srgb("#101A3C"); cm_.inputs[7].default_value = srgb("#3E63C8")
    nt.links.new(mx_.outputs[0], cm_.inputs["Factor"]); nt.links.new(cm_.outputs[2], b.inputs["Base Color"]); nt.links.new(cm_.outputs[2], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.35
    plane(gm, (fx + 4, fy + 3, fz), (40, 30))
    bpy.ops.object.light_add(type='AREA', location=(fx + 2.0, fy - 3.0, fz + 4.0)); a = bpy.context.object; a.data.energy = 400; a.data.size = 4.0
    a.rotation_euler = (R(40), 0, R(20))
    # 1 回目の組み立て（01-03）→ できたロボが次を組み立てる（01-04、2 回）→ 速くなっていく（01-05）
    dts = [1.6, PL.T_NEXT1 - PL.T_BUILD - 1.6 + 1.4, 1.4, 1.0, 0.7, 0.5, 0.35, 0.3]
    A1 = assembly((fx, fy, fz), 9, PL.T_BUILD, dts, r=PL.FAC_ROBOT_S, spacing=1.2, name="fac")
    track("fac", A1[1][0], 0.3); track("fac0", A1[0][0], 0.3)
    # 02-02（下書き v1 のコメント「高くなってても、賢さを高さで表すって分かってないから別の表現に」）：
    #   塔の影をやめ、冒頭の工場で、ロボがロボを組み立てる手がだんだん速くなる絵（ユーザーの選択）。
    #   手前に 2 列目を作り、組み立ての時間を 1.0 秒 → 0.1 秒へ縮める。01-03〜01-05 のカットに映らないよう、02-02 の直前まで隠す
    _before = set(bpy.data.objects)
    dts2 = [1.0, 0.75, 0.55, 0.42, 0.32, 0.25, 0.2, 0.16, 0.13, 0.11, 0.1]
    A2 = assembly((fx, fy - 2.0, fz), 12, PL.T_FAST0, dts2, r=PL.FAC_ROBOT_S, spacing=1.0, name="fac2", step_sound=0.18)
    for o_ in set(bpy.data.objects) - _before:
        if o_.type == "MESH": hide_key(o_, -100.0, True); hide_key(o_, PL.T_FAST_SHOW, False)
    track("fac2", A2[1][0], 0.3)
    # 試しの絵：右の奥のロボが暗く、組み上がるのが見えにくかった → 02-02 の間だけ右に明かりを足す（01-03〜01-05 のカットの明るさは変えない）
    bpy.ops.object.light_add(type='AREA', location=(fx + 9.0, fy - 5.0, fz + 4.0)); l2 = bpy.context.object; l2.data.size = 4.0; l2.rotation_euler = (R(40), 0, R(-15))
    l2.data.energy = 0.0; l2.data.keyframe_insert("energy", frame=f(PL.T_FAST_SHOW - 0.1))
    l2.data.energy = 380.0; l2.data.keyframe_insert("energy", frame=f(PL.T_FAST_SHOW))
    return None


def after_phone(M):
    """03-05：まるロボが、小さくなりながらスマホの画面へ跳びこむ（焼いたあと）"""
    bpy.context.scene.frame_set(int(round(f(PL.T_DIVE0)))); bpy.context.view_layer.update()
    par = M.h.parent; O = par.matrix_world.translation.copy()
    c = 0.30 * M.s
    stand = Vector((PL.E_MARU[0], PL.E_MARU[1], c)); scr = E_SCR.matrix_world.translation.copy()
    n = 16
    for i in range(n + 1):
        u = i / n; uu = u * u * (3 - 2 * u); k = 1.0 - 0.96 * uu
        Q = stand + (scr - stand) * uu + Vector((0, 0, 0.35 * math.sin(math.pi * u)))
        d = Q - (O + (stand - O) * k)
        key(par, "scale", PL.T_DIVE0 + (PL.T_DIVE1 - PL.T_DIVE0) * u, (M.s * k,) * 3, "LINEAR")
        key(par, "delta_location", PL.T_DIVE0 + (PL.T_DIVE1 - PL.T_DIVE0) * u, tuple(d), "LINEAR")
    for o in [par] + list(par.children_recursive):
        if o.type in ("MESH", "CURVE") and not o.get("keep_hidden"):   # 本番：荷台のふち（keep_hidden）は見せない
            vis(o, None, None); hide_key(o, PL.T_DIVE1 + 0.02, True)   # 試しの絵：消す印だけだと、その前もずっと消えていた
    ev(PL.T_DIVE1 - 0.1, "suck", 0.3, "phone")


def b_phone_maru(cl):
    """S03 のまるロボの出る所（スマホ＋まるロボ）"""
    b_phone(cl)
    M = MaruR((PL.E_MARU[0] + 1.4, PL.E_MARU[1] - 0.2, 0.0), face=FACE(-1, 0), s=PL.E_MS)
    track("maru", M.body, 0.25 * PL.E_MS / 0.4); track("maru_top", M.body, 0.32 * PL.E_MS / 0.4)
    M.run(PL.T_MARU_IN0, PL.T_MARU_IN1, PL.E_MARU)
    M.at(PL.T_MARU_IN1 + 0.3, face=FACE(-0.45, -0.55)); M.at(PL.T_MARU_IN1 + 0.6, look=26)   # 試しの絵：スマホへ向くと背中しか映らなかった → 斜め前を向いて見上げる（スマホは左上）
    M.wobble(s("03-04") + 1.0, e("03-04") + 0.3, deg=5, period=0.18)       # ごくり（小さくふるえる）
    ev(wp("03-04", "ごくり"), "beep_hmph", 0.3, "maru_c")
    M.nod(s("03-05") + 0.3, n=1)
    M.hop(PL.T_DIVE0 - 0.45)
    MOVES.append(("dive", M))
    return M


MOVES = []


# ======================================================================== B：原っぱ（1章〜2章）
def sky_dome():
    """空：大きな球の内側に、下から上への色の変わり（夕方 → 夜は、2 つの色の帯を混ぜる割合をキーで替える）"""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=900, segments=48, ring_count=24, location=(0, 0, 0)); d = bpy.context.object; d.name = "sky"
    m = bpy.data.materials.new("sky"); m.use_nodes = True; nt = m.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    def ramp(cols):
        r = nt.nodes.new("ShaderNodeValToRGB"); el = r.color_ramp.elements
        el[0].position, el[0].color = cols[0][0], srgb(cols[0][1]); el[1].position, el[1].color = cols[-1][0], srgb(cols[-1][1])
        for p_, c_ in cols[1:-1]:
            x = el.new(p_); x.color = srgb(c_)
        nt.links.new(sx.outputs["Z"], r.inputs[0]); return r
    dusk = ramp([(0.49, "#E9A15C"), (0.52, "#F2B477"), (0.60, "#C98AA8"), (0.75, "#6F5D9E"), (1.0, "#3B3F7A")])
    night = ramp([(0.49, "#2A3566"), (0.53, "#1F2A55"), (0.70, "#121A3C"), (1.0, "#0A0F26")])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    nt.links.new(dusk.outputs[0], mx.inputs[6]); nt.links.new(night.outputs[0], mx.inputs[7])
    fi = mx.inputs["Factor"]; fi.default_value = 0.0; fi.keyframe_insert("default_value", frame=f(-100.0)); fi.keyframe_insert("default_value", frame=f(PL.T_NIGHT0))
    fi.default_value = 1.0; fi.keyframe_insert("default_value", frame=f(PL.T_NIGHT1))
    nt.links.new(mx.outputs[2], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    d.data.materials.append(m); d.visible_shadow = False; d.visible_diffuse = False; d.visible_glossy = False   # 試しの絵：空の紫の光で、白いまるロボが紫に見えた → 空の色では照らさない
    return d


def tower_mat():
    """塔の石：あたたかい灰色。1 m ごとに、うすい継ぎ目の線（物の座標の高さで縞）"""
    m = bpy.data.materials.new("stone"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(sx.outputs["Z"], fr.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.035; nt.links.new(fr.outputs[0], lt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[6].default_value = srgb(STONE); mx.inputs[7].default_value = srgb("#A79F92")
    nt.links.new(lt.outputs[0], mx.inputs["Factor"]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    return m


def tower(k, m):
    """k 本目の塔（2〜5）：八角柱。地面の下から 0.9 秒でせり上がり、頭が少し行き過ぎて戻る。「ドン」は建ちきった時"""
    x, y, h, r = PL.TOWERS[k - 1]
    ob = cyl(m, (x, y, h / 2), r, h, verts=8)
    bv = ob.modifiers.new("bev", "BEVEL"); bv.width = min(0.06, r * 0.08); bv.segments = 2
    cap = cyl(m, (0, 0, h / 2 + 0.04), r * 0.86, 0.08, verts=8, parent=ob)    # 上の端（少し細い）。試しの絵：親の中の位置を 0.5 と書き、塔の途中に浮いていた
    t = PL.T_RISE[k]; d = PL.RISE_DK.get(k, PL.RISE_D)
    key(ob, ("location", 2), -100.0, -h / 2 - 0.2, "CONSTANT"); key(ob, ("location", 2), t, -h / 2 - 0.2)
    key(ob, ("location", 2), t + d * 0.8, h / 2 + min(0.3, h * 0.03)); key(ob, ("location", 2), t + d, h / 2)
    vis(ob, t - 0.05); vis(cap, t - 0.05)
    ev(t + d, "dosun", {5: 0.75, 6: 0.8, 7: 0.9}.get(k, 0.55), "t%d" % k)
    # 土ぼこりの輪（ふもと）
    dm = _m("dust", "#C9B79A", rough=1.0, alpha=0.55)
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.1, minor_radius=0.12 if k < 6 else 0.6, location=(x, y, 0.08)); ring = bpy.context.object; ring.data.materials.append(dm)   # 3章：足もとの 20 万体の点が消えるのを、大きな土ぼこりで隠す
    g_ = 1.8 if k < 6 else 2.6
    key(ring, "scale", -100.0, (0.6, 0.6, 0.6), "CONSTANT"); key(ring, "scale", t + d * 0.6, (0.6, 0.6, 0.6)); key(ring, "scale", t + d + 0.8, (g_, g_, 0.4))
    vis(ring, t + d * 0.6, t + d + 0.8)
    track("t%d" % k, ob, 0.0); track("t%d_base" % k, empty((x, y, 0.0)), 0.6); track("t%d_top" % k, empty((x, y, h)), 0.0)
    return ob


def field_world():
    sky_dome()
    world("#C4C1C9", 0.85)
    gm = noise_mat("b_grass", "#5E8F45", "#4C7A3A", scale=0.25, rough=0.9)
    plane(gm, (0, 60, 0), (1600, 1600))
    mm_ = _m("b_mount", "#5D5C93", rough=0.95)
    rnd = random.Random(3)
    for k in range(14):
        a = R(-35 + 70 * k / 13 + rnd.uniform(-3, 3)); d = rnd.uniform(380, 520)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=rnd.uniform(60, 120), radius2=rnd.uniform(4, 15), depth=rnd.uniform(40, 90),
                                        location=(math.sin(a) * d, math.cos(a) * d + 40, 0.0))
        o = bpy.context.object; o.data.materials.append(mm_); o.scale.y = 0.6
    # 日の光（夕方の低い光 → 夜は弱く）と月の光（夜に強く）
    bpy.ops.object.light_add(type='SUN', rotation=(R(76), 0, R(-115))); s1 = bpy.context.object; s1.data.color = (1.0, 0.78, 0.58); s1.data.angle = R(4)
    for t, v in ((-100.0, 5.5), (PL.T_NIGHT0, 5.5), (PL.T_NIGHT1, 0.35)):
        s1.data.energy = v; s1.data.keyframe_insert("energy", frame=f(t))
    bpy.ops.object.light_add(type='SUN', rotation=(R(55), 0, R(150))); s2 = bpy.context.object; s2.data.color = (0.62, 0.72, 1.0)
    for t, v in ((-100.0, 0.0), (PL.T_NIGHT0, 0.0), (PL.T_NIGHT1, 1.3)):
        s2.data.energy = v; s2.data.keyframe_insert("energy", frame=f(t))


def person(loc, face=0.0, name="pp"):
    """人の形（顔のない灰色の人形。まるロボと同じくらいの高さ 1.2 m）"""
    root = empty(loc); root.name = name; root.rotation_euler = (0, 0, R(face))
    pm = _m("person", "#8F959E", rough=0.6)
    cyl(pm, (0, 0, 0.42), 0.17, 0.84, verts=24, parent=root)
    sphere(pm, (0, 0, 0.84), 0.17, parent=root, seg=24)
    sphere(pm, (0, 0, 1.06), 0.14, parent=root, seg=24)
    return root


def desk(loc, name="desk"):
    root = empty(loc); root.name = name
    dm = _m("desk", "#8C6A4E", rough=0.5)
    cube(dm, (0, 0, 0.72), (0.9, 0.5, 0.05), parent=root, bevel=0.01)
    for sx_ in (-0.4, 0.4):
        for sy_ in (-0.2, 0.2):
            cube(dm, (sx_, sy_, 0.36), (0.04, 0.04, 0.72), parent=root)
    return root


def army(center, t0, t1, n=5000, rmax=110.0, seed=4):
    """20 万体（08-10〜08-11）：同じ小さなロボが、塔のまわりから地平線まで並ぶ。近くから順に出る。遠くは丸い光の点"""
    cx, cy = center
    # 点：塔のまわりの輪から外へ。並びは格子に少しずらし
    rnd = random.Random(seed); pts = []
    step = 1.25
    for i in range(-90, 91):
        for j in range(-20, 120):
            x = cx + i * step + rnd.uniform(-0.15, 0.15); y = cy + j * step + rnd.uniform(-0.15, 0.15)
            d = math.hypot(x - cx, y - cy)
            if d > rmax or y < 7.0: continue
            if any(math.hypot(x - tx, y - ty) < (tr or 1.0) + 1.6 for tx, ty, _h, tr in PL.TOWERS[1:5]): continue   # 3章：6・7 本目のまわりは下の hole で（2章の並びを変えない）
            if math.hypot(x - (PL.TOWERS[4][0] - PL.TOWERS[4][3] - 1.2), y - (PL.TOWERS[4][1] - 1.6)) < 6.0: continue   # 09-10 の人と、追いこす小さなロボの道
            pts.append((x, y, d))
    pts.sort(key=lambda p: p[2])
    near = [p for p in pts if p[2] < 14][:220]
    far = [p for p in pts if p[2] >= 14]
    hole = {6: [], 7: []}
    far_ = []
    for p in far:
        k_ = _army_hole(p[0], p[1])
        if k_: hole[k_].append(p)
        else: far_.append(p)
    far = far_
    # 近く：本物の形（目が光る）
    tA = lambda d: t0 + (t1 - t0) * (d / rmax) ** 0.7
    for k, (x, y, d) in enumerate(near):
        rb = mini((x, y, 0.0), 0.30, name="ar%d" % k, face=180 + math.degrees(math.atan2(x - 0, y - 0)) * 0.0)
        pop(rb, tA(d), 0.25)
    # 遠く：点の集まり（球を並べた 1 つの物。出る時刻は、遠い所ほど遅い ＝ 距離の帯ごとに 4 つに分ける）
    bands = 6
    for bi in range(bands):
        sel = [p for p in far if int((p[2] - 14) / (rmax - 14) * bands) == bi]
        if not sel: continue
        me = bpy.data.meshes.new("army%d" % bi); me.from_pydata([(x, y, 0.3) for x, y, _ in sel], [], []); ob = bpy.data.objects.new("army%d" % bi, me)
        bpy.context.collection.objects.link(ob)
        ng = bpy.data.node_groups.new("army_gn%d" % bi, "GeometryNodeTree")
        ng.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
        ng.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
        N = ng.nodes; gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
        us = N.new("GeometryNodeMeshUVSphere"); us.inputs["Segments"].default_value = 10; us.inputs["Rings"].default_value = 6; us.inputs["Radius"].default_value = 0.30
        io = N.new("GeometryNodeInstanceOnPoints"); ng.links.new(gi.outputs[0], io.inputs["Points"]); ng.links.new(us.outputs[0], io.inputs["Instance"])
        sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = _m("army_far", "#8FB4E8", rough=0.4, emit=0.25)
        ng.links.new(io.outputs[0], sm.inputs["Geometry"]); ng.links.new(sm.outputs[0], go.inputs[0])
        md_ = ob.modifiers.new("army", "NODES"); md_.node_group = ng
        d0 = 14 + (rmax - 14) * bi / bands
        vis(ob, tA(d0))
        for k_ in (6, 7):
            selh = [p for p in hole[k_] if int((p[2] - 14) / (rmax - 14) * bands) == bi]
            if selh: _pts_obj("armyh%d_%d" % (k_, bi), selh, 0.30, vis_t=(tA(d0), PL.T_CLEAR))
    ev(t0, "pop_many", 0.25, ""); ev(t0 + (t1 - t0) * 0.4, "pop_many", 0.2, "")


def _army_hole(x, y):
    """3章：6・7 本目のまわりの広場（20 万体の点を、3章の頭のカットの切りかわりで消す）。6 か 7、ほかは 0
    試しの絵：塔のそば（1.6 m）だけあけると、6・7 本目の近くのカメラで、遠く用の点（目のない青い玉）が前いっぱいに並んで「青い玉の野原」に見えた
    → 6 本目は半径 14 m、7 本目は箱・入口の前・カメラの所をふくむ四角をあける（2章では消さないので、2章の絵は前と同じ）"""
    tx, ty, _h, tr = PL.TOWERS[5]
    if math.hypot(x - tx, y - ty) < 14.0: return 6
    if math.hypot(x - 49.0, y - 40.0) < 22.0: return 7     # 試しの絵：四角くあけると、上から見て不自然な四角い空き地になった → 丸い広場
    return 0


def _pts_obj(name, pts, rad, vis_t=None, mat_=None):
    """点ごとに小さな球を置く 1 つの物（遠くの小さなロボ）"""
    me = bpy.data.meshes.new(name); me.from_pydata([(p[0], p[1], 0.3) for p in pts], [], []); ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    ng = bpy.data.node_groups.new(name + "_gn", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    us = N.new("GeometryNodeMeshUVSphere"); us.inputs["Segments"].default_value = 10; us.inputs["Rings"].default_value = 6; us.inputs["Radius"].default_value = rad
    io = N.new("GeometryNodeInstanceOnPoints"); ng.links.new(gi.outputs[0], io.inputs["Points"]); ng.links.new(us.outputs[0], io.inputs["Instance"])
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat_ or _m("army_far", "#8FB4E8", rough=0.4, emit=0.25)
    ng.links.new(io.outputs[0], sm.inputs["Geometry"]); ng.links.new(sm.outputs[0], go.inputs[0])
    md_ = ob.modifiers.new("army", "NODES"); md_.node_group = ng
    if vis_t: vis(ob, *vis_t)
    return ob


def army2(center, t0, t1, r0=110.0, r1=165.0, seed=7):
    """3章 10-10〜10-11：30 万体。20 万体（半径 110 m）の外へ、さらに遠くまで（半径 165 m）並ぶ。近くから順に出る"""
    cx, cy = center; rnd = random.Random(seed); pts = []
    step = 1.5
    for i in range(-115, 116):
        for j in range(-10, 125):
            x = cx + i * step + rnd.uniform(-0.2, 0.2); y = cy + j * step + rnd.uniform(-0.2, 0.2)
            d = math.hypot(x - cx, y - cy)
            if d <= r0 or d > r1 or y < 7.0 or _army_hole(x, y): continue
            pts.append((x, y, d))
    bands = 5
    for bi in range(bands):
        sel = [p for p in pts if int((p[2] - r0) / (r1 - r0) * bands) == bi]
        if sel: _pts_obj("army2_%d" % bi, sel, 0.30, vis_t=(t0 + (t1 - t0) * bi / bands, None), mat_=_m("army_new", "#CFF3FF", rough=0.4, emit=0.9))   # 確認役：増えた分が見分けられなかった → 明るい色
    ev(t0, "pop_many", 0.22, ""); ev(t0 + (t1 - t0) * 0.5, "pop_many", 0.18, "")


def clouds():
    """3章：7 本目の頭が出る雲の層（高さ 80・86 m の 2 枚の板。まだらの模様の所だけ見える）。7 本目が建つ時から（2章では出さない）
    試しの絵：つぶした球を並べると、すけた泡に見えた → 大きな板に、まだら（ノイズ）の濃さで雲を描く"""
    obs = []
    for k, (z, sc, a_) in enumerate(((80.0, 0.018, 0.85), (86.0, 0.026, 0.7))):
        m = bpy.data.materials.new("cloud%d" % k); m.use_nodes = True; nt = m.node_tree
        for n_ in list(nt.nodes): nt.nodes.remove(n_)
        out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = srgb("#8E9AB8"); em.inputs["Strength"].default_value = 0.35
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        # 試しの絵：物の座標（板の中の −1〜1）では模様が出なかった → 場所（m）で
        tc = nt.nodes.new("ShaderNodeNewGeometry"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = sc * 100; nz.inputs["Detail"].default_value = 6.0
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.01, 0.01, 0.01); mp.inputs["Location"].default_value = (k * 3.1, k * 1.7, 0)
        nt.links.new(tc.outputs["Position"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        rp = nt.nodes.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements; el[0].position, el[0].color = 0.48, (0, 0, 0, 1); el[1].position, el[1].color = 0.68, (a_, a_, a_, 1)
        nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
        nt.links.new(rp.outputs["Color"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])
        o = plane(m, (60.0, 60.0, z), (700.0, 700.0)); o.visible_shadow = False; obs.append(o); vis(o, PL.T_CLOUD)
    return obs


def black_box():
    """3章 S11：7 本目のふもとの黒い箱。手前（−y）の面に本当にあいた入口。中は暗い通路（かべで囲む）"""
    bm = _m("blackbox", "#0B0C10", rough=0.85); im_ = _m("blackbox_in", "#020203", rough=1.0)
    bx, by = PL.BOX; W_, D_, H_ = PL.BOX_SZ; th = 0.15; dw, dh = PL.DOOR_W, PL.DOOR_H
    y0, y1 = by - D_ / 2, by + D_ / 2
    parts = [cube(bm, (bx, y1 - th / 2, H_ / 2), (W_, th, H_)),                                    # うしろ
             cube(bm, (bx - W_ / 2 + th / 2, by, H_ / 2), (th, D_, H_)),                        # 左
             cube(bm, (bx + W_ / 2 - th / 2, by, H_ / 2), (th, D_, H_)),                        # 右
             cube(bm, (bx, by, H_ - th / 2), (W_, D_, th)),                                      # 屋根
             cube(bm, (bx - (W_ / 2 + dw / 2) / 2, y0 + th / 2, H_ / 2), (W_ / 2 - dw / 2, th, H_)),   # 前・入口の左
             cube(bm, (bx + (W_ / 2 + dw / 2) / 2, y0 + th / 2, H_ / 2), (W_ / 2 - dw / 2, th, H_)),   # 前・入口の右
             cube(bm, (bx, y0 + th / 2, dh + (H_ - dh) / 2), (dw, th, H_ - dh)),                # 入口の上
             cube(im_, (bx, by, 0.01), (W_ - 2 * th, D_ - 2 * th, 0.02))]                        # 中の床（まっ黒）
    # 中のかべを、光を返さない黒で内張り（入口から中をのぞいても暗い通路に見える）
    parts += [cube(im_, (bx, y1 - th - 0.006, H_ / 2), (W_ - 2 * th, 0.01, H_ - th)),
              cube(im_, (bx - W_ / 2 + th + 0.006, by, H_ / 2), (0.01, D_ - 2 * th, H_ - th)),
              cube(im_, (bx + W_ / 2 - th - 0.006, by, H_ / 2), (0.01, D_ - 2 * th, H_ - th)),
              cube(im_, (bx, by, H_ - th - 0.006), (W_ - 2 * th, D_ - 2 * th, 0.01))]
    t_show = PL.T_BOX     # 確認役：11-01「黒い箱……？」で初めて紹介するのに、10-06〜10-12a で先に何度も映った → 11-01 のカットの頭（切りかわり）から
    for o in parts: vis(o, t_show)
    track("box", empty((bx, y0, H_ * 0.55)), 0.0); track("box_door", empty((bx, y0, dh * 0.5)), 0.0)
    return parts


def book():
    """本（青い表紙・字なし）：たたんだ時は左右の半分が重なる。開くと右の半分が 180 度回って並ぶ"""
    car = empty((PL.BOOK_AT[0], PL.BOOK_AT[1], 0.0)); car.name = "book_car"
    bk = empty((0, 0, 0.03)); bk.name = "book"; bk.parent = car
    cv = _m("book_cover", "#2F5FA8", rough=0.5); pg = _m("book_page", "#F6F2E8", rough=0.8)
    L_ = empty((0, 0, 0)); L_.parent = bk
    cube(cv, (-0.16, 0, 0.0), (0.32, 0.44, 0.02), parent=L_); cube(pg, (-0.155, 0, 0.016), (0.30, 0.42, 0.014), parent=L_)
    Rh = empty((0, 0, 0)); Rh.parent = bk
    cube(cv, (0.16, 0, 0.0), (0.32, 0.44, 0.02), parent=Rh); cube(pg, (0.155, 0, -0.016 if False else 0.016), (0.30, 0.42, 0.014), parent=Rh)
    # 確認役（v1e）：開いた本が「白い板」にしか見えなかった → ページに字の行（灰色の細い線）を付け、開くと左右が少し持ち上がる（V の形）
    ln = _m("book_line", "#9AA3B5", rough=0.8)
    for sx_, par_ in ((-1, L_), (1, Rh)):
        for j in range(6):
            cube(ln, (sx_ * 0.155, 0.15 - j * 0.06, 0.025), (0.22, 0.012, 0.004), parent=par_)
    return car, bk, Rh, L_


def b_field(cl):
    """1章〜2章：原っぱ。台・塔・小さなロボ・雪玉・本・研究者・20 万体・塔の上の組み立て・夜"""
    field_world()
    sm = tower_mat()
    dai = cube(sm, (PL.DAI[0], PL.DAI[1], PL.DAI_SZ[2] / 2), PL.DAI_SZ, bevel=0.04)
    track("dai", dai, 0.0); track("dai_base", empty((PL.DAI[0] - 0.55, PL.DAI[1] - 0.55, 0.0)), 0.25); track("dai_top", empty((PL.DAI[0], PL.DAI[1], PL.DAI_SZ[2])), 0.3)   # 下書き v1：台の右前（まるロボのそば）だと、札がまるロボの体と目にかかった → 左前
    gm_ = bpy.data.materials.new("dai_glow"); gm_.use_nodes = True; b_ = gm_.node_tree.nodes["Principled BSDF"]
    b_.inputs["Base Color"].default_value = srgb(STONE); b_.inputs["Emission Color"].default_value = srgb("#FFE2A8"); emit_key(gm_, -100.0, 0.0)
    gl = cube(gm_, (PL.DAI[0], PL.DAI[1], PL.DAI_SZ[2] + 0.005), (PL.DAI_SZ[0] - 0.02, PL.DAI_SZ[1] - 0.02, 0.01))
    emit_set(gm_, PL.T_DAI_GLOW, 0.0); emit_set(gm_, PL.T_DAI_GLOW + 0.4, 2.0); emit_set(gm_, e("04-05"), 2.0); emit_set(gm_, e("04-05") + 0.5, 0.0)
    ev(PL.T_DAI_GLOW, "shimmer", 0.3, "dai")
    # 04-03〜04-04：透けた塔（うすい白・高い）
    ghm = _m("ghost", "#FFFFFF", rough=0.3, emit=0.6, alpha=0.10); gwm = _m("ghost_line", "#FFFFFF", rough=0.3, emit=1.5)
    for k in (2, 3, 4):
        x, y, h, r = PL.TOWERS[k - 1]
        g = cyl(ghm, (x, y, h / 2), r, h, verts=8); vis(g, PL.T_GHOST0 + 0.35 * (k - 2), PL.T_GHOST1)
        # 確認役（v1e）：白い塔に見えた → 表どおり「うすい白の線」：線の形（ふちの線）を重ね、中はもっとうすく
        gw = cyl(gwm, (x, y, h / 2), r * 1.01, h, verts=8); wm_ = gw.modifiers.new("w", "WIREFRAME"); wm_.thickness = 0.035; vis(gw, PL.T_GHOST0 + 0.35 * (k - 2), PL.T_GHOST1)
    T = {k: tower(k, sm) for k in (2, 3, 4, 5, 6, 7)}
    clouds(); black_box()
    # v4 のコメント（0:02.8「地面だけボフボフなってるの意味わかんない」）：土ぼこりをやめた。間かくが短くなるのは 2D の時間の線で見せる（overlays18.py。ユーザーの選択「時間の線」）
    x6, y6, _h6, r6 = PL.TOWERS[5]
    track("t6_ground", empty((x6, y6, 0.5)), 0.0)
    # ---- 05 雪玉：まるロボの左前から左奥へ転がり、大きく速くなる
    snm = _m("snow", "#F4F7FB", rough=0.6)
    sb = sphere(snm, (0, 0, 0), 1.0, seg=32)
    x0, y0 = PL.SNOW_P0; x1, y1 = PL.SNOW_P1; n = 24
    for i in range(n + 1):
        u = i / n; uu = u ** 1.8; r = 0.12 + 1.05 * u ** 1.5
        t = PL.T_SNOW0 + (PL.T_SNOW1 - PL.T_SNOW0) * u
        key(sb, "location", t, (x0 + (x1 - x0) * uu, y0 + (y1 - y0) * uu, r), "LINEAR"); key(sb, "scale", t, (r, r, r), "LINEAR")
        key(sb, "rotation_euler", t, (0, -R(360 * 6 * uu), 0), "LINEAR")
    vis(sb, PL.T_SNOW0, PL.T_SNOW1); track("snow", sb, 0.0)
    t_ = PL.T_SNOW0 + 0.2
    while t_ < PL.T_SNOW1 - 0.3: ev(t_, "rustle", 0.12, "snow"); t_ += 0.7
    # ---- 06 2025 年：台の上の小さなロボと箱
    dz = PL.DAI_SZ[2]
    r0 = mini((PL.DAI[0] - 0.55, PL.DAI[1], dz), 0.22, name="r2025", face=-90)    # 右を向く
    pop(r0, PL.T_ROBO_POP, 0.35); ev(PL.T_ROBO_POP, "pop_ui", 0.3, "r2025")
    track("r2025", r0, 0.5)
    bx = cube(_m("box", "#F2EDE3", rough=0.6), (0, 0, 0), (0.16, 0.16, 0.16), bevel=0.01)
    xa, xb = PL.DAI[0] - 0.55, PL.DAI[0] + 0.55
    tc0, tdrop = PL.T_CARRY0, PL.T_DROP
    key(r0, "location", -100.0, (xa, PL.DAI[1], dz), "CONSTANT"); key(r0, "location", tc0, (xa, PL.DAI[1], dz))
    xm = xa + (xb - xa) * 0.55
    key(r0, "location", tdrop, (xm, PL.DAI[1], dz), "LINEAR")
    for k in range(int((tdrop - tc0) / 0.3)): bob(r0, tc0 + 0.3 * k, h=0.025, d=0.3, z0=dz)
    key(r0, "rotation_euler", tdrop - 0.05, (0, 0, R(-90))); key(r0, "rotation_euler", tdrop + 0.15, (R(-14), 0, R(-90))); key(r0, "rotation_euler", tdrop + 0.6, (0, 0, R(-90)))
    key(r0, "rotation_euler", e("06-06") + 0.2, (0, 0, R(-90))); key(r0, "rotation_euler", e("06-06") + 0.6, (0, 0, R(-90 - 30)))   # 箱を見下ろす
    # 箱：頭の上 → 落ちて台の上を転がって止まる
    hb = dz + 0.44 + 0.08
    key(bx, "location", -100.0, (xa - 0.25, PL.DAI[1], dz + 0.08), "CONSTANT"); key(bx, "location", tc0 - 0.4, (xa - 0.25, PL.DAI[1], dz + 0.08))
    key(bx, "location", tc0, (xa, PL.DAI[1], hb))
    key(bx, "location", tdrop, (xm, PL.DAI[1], hb), "LINEAR")
    key(bx, "location", tdrop + 0.25, (xm + 0.25, PL.DAI[1] - 0.05, dz + 0.08)); key(bx, "location", tdrop + 0.6, (xm + 0.38, PL.DAI[1] - 0.08, dz + 0.08))
    key(bx, "rotation_euler", tdrop, (0, 0, 0)); key(bx, "rotation_euler", tdrop + 0.6, (0, R(90), R(15)))
    vis(bx, PL.T_ROBO_POP + 0.2, s("07-01") - 0.2); vis(r0, PL.T_ROBO_POP, None)
    ev(tc0 - 0.35, "puff", 0.25, "r2025"); ev(tdrop + 0.25, "koto", 0.45, "r2025")
    # ---- 07 2 本目のふもと：研究者と机。小さなロボがプログラムの紙を運ぶ
    x2, y2, _, r2 = PL.TOWERS[1]
    p2 = person((x2 - r2 - 0.9, y2 - 1.3, 0.0), face=0, name="p2"); vis(p2, s("07-03") + 0.3)
    for o in p2.children_recursive: vis(o, s("07-03") + 0.3)
    dk2 = desk((x2 - r2 - 0.9, y2 - 1.95, 0.0)); [vis(o, s("07-03") + 0.3) for o in dk2.children_recursive]
    track("p2", p2, 1.2)
    rp = mini((x2 + 0.6, y2 - 1.6, 0.0), 0.22, name="r2026", face=90)
    pap = cube(_m("paper", "#FFFFFF", rough=0.7), (0, 0, 0.47), (0.22, 0.3, 0.01)); pap.parent = rp; pap.location = (0, 0, 0.47)
    key(rp, "location", -100.0, (x2 + 0.6, y2 - 1.6, 0.0), "CONSTANT"); key(rp, "location", PL.T_PAPER_RUN, (x2 + 0.6, y2 - 1.6, 0.0))
    key(rp, "location", PL.T_PAPER_RUN + 2.0, (x2 - r2 - 0.45, y2 - 1.95, 0.0), "LINEAR")
    for k in range(7): bob(rp, PL.T_PAPER_RUN + 0.3 * k, h=0.03, d=0.3, z0=0.0)
    vis(rp, s("07-03") + 0.3); [vis(o, s("07-03") + 0.3) for o in rp.children_recursive]
    ev(PL.T_PAPER_RUN + 2.0, "paper", 0.3, "p2")
    # ---- 08 3 本目のふもと：まとめる係（人のまわりに小さなロボ 6 体）
    x3, y3, _, r3 = PL.TOWERS[2]
    pc = (x3 - r3 - 1.4, y3 - 1.6)
    p3 = person((pc[0], pc[1], 0.0), face=180, name="p3")
    dk3 = desk((pc[0], pc[1] - 0.65, 0.0), name="desk3")
    for o in [p3, dk3] + list(p3.children_recursive) + list(dk3.children_recursive): vis(o, PL.T_TEAM - 0.2)
    track("p3", p3, 1.25)
    for k in range(6):
        a = R(200 + k * 28); q = (pc[0] + math.cos(a) * 1.3, pc[1] + math.sin(a) * 1.3)
        rk = mini((q[0], q[1], 0.0), 0.2, name="team%d" % k, face=math.degrees(math.atan2(pc[0] - q[0], -(pc[1] - q[1]))))
        pop(rk, PL.T_TEAM + 0.08 * k, 0.3)
        for j in range(8): bob(rk, PL.T_CHEF + 0.25 + 0.22 * j + 0.05 * k, h=0.04, d=0.22, z0=0.0)   # 指示で動き出す
    ev(PL.T_TEAM, "pop_many", 0.25, "p3")
    # 08-05a：机の上の紙が、どんどん片づく（紙の束が小さくなる）
    st = cube(_m("paper", "#FFFFFF", rough=0.7), (pc[0], pc[1] - 0.65, 0.82), (0.3, 0.22, 0.16))
    key(st, "scale", -100.0, (0.15, 0.11, 0.08), "CONSTANT"); key(st, "scale", PL.T_TEAM_WORK, (0.15, 0.11, 0.08)); key(st, "scale", PL.T_TEAM_WORK + 2.2, (0.15, 0.11, 0.005))
    vis(st, PL.T_TEAM - 0.2)
    t_ = PL.T_TEAM_WORK
    while t_ < PL.T_TEAM_WORK + 2.2: ev(t_, "paper", 0.15, "p3"); t_ += 0.35
    # 人が手を上げる（指示）：体を少し前へかたむけて戻す
    key(p3, "rotation_euler", PL.T_CHEF - 0.1, (0, 0, R(180))); key(p3, "rotation_euler", PL.T_CHEF + 0.2, (R(-10), 0, R(180))); key(p3, "rotation_euler", PL.T_CHEF + 0.6, (0, 0, R(180)))
    # ---- 08-10〜08-11：20 万体
    x4, y4, _, _ = PL.TOWERS[3]
    army((x4, y4), PL.T_ARMY0, PL.T_ARMY1)
    army2((x4, y4), PL.T_ARMY2_0, PL.T_ARMY2_1)
    # ---- 09 5 本目の上：ロボがロボを組み立てる（冒頭と同じ動き）・ふもとの研究者
    x5, y5, h5, r5 = PL.TOWERS[4]
    top = cyl(_m("top_pad", "#C2BAAE", rough=0.7), (x5, y5, h5 + 0.03), r5 * 0.85, 0.06, verts=8); vis(top, PL.T_RISE[5] + PL.RISE_D)
    A5 = assembly((x5 - 1.05, y5 - 0.25, h5 + 0.06), 4, PL.T_TOP0 + 0.4, [1.2, 0.9, 0.6], r=0.17, spacing=0.7, name="top", step_sound=0.2)
    for rb, _ in A5:
        for o in [rb] + list(rb.children_recursive): vis(o, PL.T_RISE[5] + PL.RISE_D)
    # 09-05：組み立てがどんどん速くなる（台の上のロボが跳ねる間が短く）
    t_ = s("09-05") + 0.1; dtb = 0.4; n_ = 0
    while t_ < e("09-05") + 0.3:
        for rb, _ in A5[:-1]: bob(rb, t_, h=0.04, d=min(0.2, dtb * 0.8), z0=h5 + 0.06 + 0.12)
        if n_ % 2 == 0: ev(t_, "tap", 0.16, "")                              # 下書き v1：6 秒で 60 回鳴ってうるさかった → 跳ねる 2 回に 1 回だけ、間は 0.2 秒より短くしない
        t_ += dtb; dtb = max(0.2, dtb * 0.88); n_ += 1
    track("top", A5[1][0], 0.2)
    p5 = person((x5 - r5 - 1.2, y5 - 1.6, 0.0), face=150, name="p5")
    for o in [p5] + list(p5.children_recursive): vis(o, s("09-10") - 0.3)
    track("p5", p5, 1.2)
    # 09-10：人がうなだれる（前へかたむく）・09-10a：小さなロボが何体も追いこす
    key(p5, "rotation_euler", s("09-10") + 0.3, (0, 0, R(150))); key(p5, "rotation_euler", s("09-10") + 1.2, (0, 0, R(150)))   # 確認役（v1e）：12 度では倒れかけて見えた（5 度でも、低いカメラでは傾いて見えた）→ 表「立ちつくす」に合わせ、まっすぐ立ったまま
    for k in range(5):
        a0 = (x5 - r5 - 3.2 + 0.0 * k, y5 - 3.0 - 0.55 * k); a1 = (x5 - r5 + 2.0, y5 - 0.6 - 0.55 * k)
        rk = mini((a0[0], a0[1], 0.0), 0.2, name="pass%d" % k, face=FACE(a1[0] - a0[0], a1[1] - a0[1]))
        tk = PL.T_LEAVE + 0.35 * k
        key(rk, "location", -100.0, (a0[0], a0[1], 0.0), "CONSTANT"); key(rk, "location", tk, (a0[0], a0[1], 0.0))
        key(rk, "location", tk + 1.6, (a1[0], a1[1], 0.0), "LINEAR")
        for o in [rk] + list(rk.children_recursive): vis(o, tk - 0.05, tk + 1.65)
        ev(tk, "tap", 0.12, "p5")
    # ---- まるロボ
    M = MaruR(PL.M0, face=0.0, s=PL.MS); track("maru", M.body, 1.0); track("maru_top", M.body, 1.5)
    M.drop(PL.T_LAND - 0.7, PL.T_LAND, 3.0)
    M.at(s("04-01") + 0.6, look=8); M.at(e("04-01") - 0.2, look=0)                 # 見わたす（予定の遅れ：look_around は 4 秒かかり、次の向き直りが 4.1 秒おくれた）
    M.at(s("04-02") + 0.4, face=FACE(-1.0, 0.4))                                         # 台を見る（予定の遅れ：歩いて向き直ると 4.9 秒おくれた → 着いた所で向くだけ）
    ftw = FACE(PL.TOWERS[2][0] - PL.M_DAI[0], PL.TOWERS[2][1] - PL.M_DAI[1])
    M.at(e("04-02") - 0.3, face=ftw); M.at(s("04-03") + 1.0, look=22)
    M.at(s("04-04a") + 0.1, look=0); M.at(s("04-04a") + 0.8, face=FACE(PL.DAI[0] - PL.M_DAI[0], PL.DAI[1] - PL.M_DAI[1]))
    M.nod(s("04-05") + 0.4, n=1)
    M.at(s("04-06") + 0.3, look=-12); M.nod(wp("04-08", "1倍") + 0.3, n=1)
    M.at(s("04-09"), look=0); M.tilt(s("04-09") + 0.3, 22, d=0.35); M.tilt(e("04-09") + 0.4, 0, d=0.35)
    # 05：輪を見上げる → 目で追う → 雪玉を追いかける → 止まる → 振り返る
    M.at(s("05-01") + 0.3, face=FACE(0.3, -1.0)); M.at(s("05-01") + 0.8, look=24)
    M.wobble(s("05-02"), e("05-03"), deg=6, period=0.9); M.confused(s("05-04") + 0.4)
    M.at(s("05-05") - 0.2, look=0)
    # 下書き v1g の入りこみの点検（hitcheck）：(-3.6, -1.9) へまっすぐ走ると、行きも帰りも台の右前の角に体が入った（B05b 5 コマ・B05d 8 コマ）
    #   → 途中の点を足すと向き直りで 3 秒おくれた。止まる所を南へずらし、まっすぐの道を角から 0.58 m 離す
    M.run(PL.T_SNOW0 + 0.6, PL.T_SNOW0 + 3.6, PL.SNOW_STOP)
    M.at(e("05-06") + 0.2, face=FACE(-1.0, -0.2))
    M.at(s("05-07") + 0.3, face=FACE(0.2, -1.0)); M.at(s("05-08") + 0.2, look=20)
    M.at(s("05-09"), look=0)
    M.walk(s("05-09") + 0.3, s("06-01") - 0.3, PL.M_DAI)
    fdai = FACE(PL.DAI[0] - PL.M_DAI[0], PL.DAI[1] - PL.M_DAI[1])
    M.at(s("06-01") + 0.1, face=fdai); M.at(s("06-01") + 0.4, look=10)
    M.tilt(s("06-02") + 0.3, 20, d=0.35); M.tilt(e("06-02") + 0.3, 0, d=0.35)
    M.surprise(PL.T_DROP + 0.15)
    M.wobble(s("06-06") + 0.2, e("06-06"), deg=7, period=0.6)
    M.at(s("06-08") + 0.2, look=-8); M.at(s("06-09"), look=0, face=FACE(0.0, -1.0)); M.hop(s("06-09") + 0.6)
    # 07：右奥を見る → 驚いて跳ねる → 札 → 本を取りに走る → 読む
    fT2 = FACE(PL.TOWERS[1][0] - PL.M_DAI[0], PL.TOWERS[1][1] - PL.M_DAI[1])
    M.at(s("07-01") + 0.3, face=fT2); M.tilt(s("07-02") + 0.3, 18, d=0.35); M.tilt(e("07-02") + 0.2, 0, d=0.3)
    M.hop(s("07-03") + 0.05); M.at(s("07-03") + 0.7, look=22); M.at(s("07-04"), look=6)
    M.run(PL.T_BOOK0, PL.T_BOOK0 + 2.6, (PL.BOOK_AT[0] + 0.62, PL.BOOK_AT[1], 0.0))
    M.run(PL.T_BOOK0 + 2.8, PL.T_BOOK0 + 6.8, PL.M_READ)                                 # 本をくわえて、ふり返って走る（向き直りは走る中で。予定の遅れ：別に向き直ると 2.3 秒おくれた）
    M.at(PL.T_BOOK0 + 8.2, look=-22); M.nod(PL.T_BOOK0 + 8.6, n=1)                       # 走ってきた向き（右）のまま、前に置いた本を見る
    car, bk, Rh, Lh = book()
    for o in [bk] + list(bk.children_recursive): vis(o, PL.T_BOOK0)   # 試しの絵：04-01 の引きで、地面の本が見えていた
    M.follow(car, PL.T_BOOK0 + 3.4, PL.T_BOOK0 + 8.0, (0.0, 0.0))   # 予定の記録：本の所から戻って着くのは T_BOOK0＋7.9 秒
    key(bk, "location", -100.0, (-0.62, 0.0, 0.03), "CONSTANT"); key(bk, "location", PL.T_BOOK0 + 2.9, (-0.62, 0.0, 0.03))
    key(bk, "location", PL.T_BOOK0 + 3.2, (-0.62, 0.0, 0.55)); key(bk, "location", PL.T_BOOK0 + 3.8, (0.62, 0.0, 0.55))   # ふり返る間に、頭の前へ
    key(bk, "location", PL.T_BOOK0 + 8.0, (0.62, 0.0, 0.55)); key(bk, "location", PL.T_BOOK0 + 8.3, (0.80, 0.0, 0.03))      # 前（右）の地面に置く
    key(Rh, "rotation_euler", -100.0, (0, R(180), 0), "CONSTANT"); key(Rh, "rotation_euler", PL.T_BOOK_OPEN, (0, R(180), 0)); key(Rh, "rotation_euler", PL.T_BOOK_OPEN + 0.5, (0, R(-16), 0))
    key(Rh, "rotation_euler", PL.T_BOOK_SHUT - 0.25, (0, R(-16), 0)); key(Rh, "rotation_euler", PL.T_BOOK_SHUT, (0, R(180), 0))
    key(Lh, "rotation_euler", -100.0, (0, 0, 0), "CONSTANT"); key(Lh, "rotation_euler", PL.T_BOOK_OPEN, (0, 0, 0)); key(Lh, "rotation_euler", PL.T_BOOK_OPEN + 0.5, (0, R(16), 0))
    key(Lh, "rotation_euler", PL.T_BOOK_SHUT - 0.25, (0, R(16), 0)); key(Lh, "rotation_euler", PL.T_BOOK_SHUT, (0, 0, 0))
    ev(PL.T_BOOK0 + 8.3, "puff", 0.3, "book"); ev(PL.T_BOOK_SHUT, "door_shut", 0.35, "book"); ev(PL.T_BOOK_SHUT - 0.5, "swish", 0.25, "book")
    track("book", bk, 0.05)
    # 08：顔を上げる・見上げる
    M.at(s("08-01") + 0.5, look=14); M.at(s("08-02") + 0.3, face=FACE(PL.TOWERS[2][0] - PL.M_READ[0], PL.TOWERS[2][1] - PL.M_READ[1]))
    M.at(s("08-02") + 0.6, look=24); M.at(e("08-04") + 0.2, look=-15, face=FACE(1.0, 0.0))
    M.at(s("08-07") + 0.4, look=10, face=FACE(PL.TOWERS[3][0] - PL.M_READ[0], PL.TOWERS[3][1] - PL.M_READ[1])); M.at(s("08-08") + 0.4, look=26)
    M.look_around(s("08-10") + 0.3)
    M.at(s("08-14") - 0.3, look=-20, face=FACE(1.0, 0.0)); M.at(s("08-14") + 1.2, look=12); M.at(s("08-14") + 2.0, look=-20)
    M.blink(PL.T_BOOK_SHUT + 0.4); M.at(PL.T_BOOK_SHUT + 0.6, look=-28)
    # 09：空を見る → 首をかしげる → 驚いて跳ねる → 見上げたまま
    f5 = FACE(PL.TOWERS[4][0] - PL.M_READ[0], PL.TOWERS[4][1] - PL.M_READ[1])
    M.at(s("09-01") + 0.4, look=18, face=f5); M.tilt(s("09-02") + 0.3, 18, d=0.35); M.tilt(e("09-02") + 0.2, 0, d=0.3)
    M.hop(s("09-03") + 0.05); M.at(s("09-03") + 0.8, look=30)
    M.at(s("09-11"), look=34); M.blink(s("09-11") + 1.2); M.blink(s("09-11") + 2.6)
    # ---- 3章 S10：右奥（6 本目の所）へ向く → 跳ねて驚く → 7 本目へ向く → 跳ねる → 見わたす → 小さく「ピ…」→ 走り出す
    f6 = FACE(PL.TOWERS[5][0] - PL.M_READ[0], PL.TOWERS[5][1] - PL.M_READ[1]); f7 = FACE(PL.TOWERS[6][0] - PL.M_READ[0], PL.TOWERS[6][1] - PL.M_READ[1])
    M.at(s("10-01") + 0.3, look=14, face=f6); M.tilt(wp("10-01", "どんどん"), 16, d=0.35); M.tilt(e("10-01") + 0.1, 0, d=0.3)
    M.hop(PL.T_RISE[6] + PL.RISE_DK[6] + 0.08); M.at(PL.T_RISE[6] + PL.RISE_DK[6] + 0.8, look=30)
    M.at(e("10-04") + 0.1, look=12)
    M.at(s("10-05") + 0.1, face=f7); M.at(s("10-05") + 1.4, look=20)
    # v5 の聞き取り：7 本目を 10-05 の時間の線のあとに建てたので、驚きの電子音が「札は、」と「50倍」の間に入り「負荷は」と聞こえた → 「50倍。」の言い終わりのあとに跳ねる
    M.at(PL.T_RISE[7] + PL.RISE_DK[7] + 0.3, look=34); M.hop(e("10-06") + 0.3)
    M.blink(s("10-07") + 1.0); M.blink(s("10-09") + 1.5)
    M.at(s("10-10") - 0.2, look=10); M.look_around(s("10-10") + 0.3)
    M.at(s("10-12a"), look=24, face=f7); M.blink(s("10-12c") + 0.6)
    ev(wp("10-13", "点のように") + 0.3, "pi", 0.12, "maru_c")
    M.run(e("10-13") - 1.8, PL.T_RELOC - 0.15, PL.M_RUN13)   # 確認役：走り出すのが映らず、11-02 でワープに見えた → 10-13 の中で走り出す（黄色の輪で追う）
    # ---- 3章 S11：11-01 の間に箱の左前へ置き直す（箱だけを撮るカット）→ 走って来る → 見上げる → そっと入る → 後ずさりで出る
    fdoor = FACE(0.0, 1.0)
    M.at(PL.T_RELOC, loc=PL.M_WAIT, face=FACE(PL.M_DOOR[0] - PL.M_WAIT[0], PL.M_DOOR[1] - PL.M_WAIT[1]), interp="CONSTANT")
    M.run(PL.T_RUNIN0, PL.T_RUNIN1, PL.M_DOOR)
    M.at(PL.T_RUNIN1 + 0.1, face=fdoor); M.at(PL.T_RUNIN1 + 1.2, look=26)
    M.tilt(wp("11-02", "人は"), 16, d=0.35); M.tilt(e("11-02") + 0.1, 0, d=0.3)
    M.at(s("11-03") + 0.1, look=4)
    M.walk(PL.T_WALKIN0, PL.T_WALKIN1, PL.M_IN)
    # 自分の点検：後ずさりは 1 歩 0.2 m・0.42 秒で、11-11 のあいだに外へ出きらなかった → 11-10（横からの絵で、まるロボは箱のかげ）から下がり始め、1 歩を 0.3 m に
    M.backstep(PL.T_BACKOUT, PL.M_IN[1] - PL.M_DOOR[1] + 0.05, step=0.30, sw=0.26)
    return M


def after_field(M):
    pass


# ======================================================================== C：黒い箱の中（3章 S11。11-04〜11-09）
def flow_mat(name, col, t_on, speed=0.9, freq=0.9, dirv=(1.0, 0.7, 0.45)):
    """光の線：線にそって光の粒が流れる（場所の向きの波。t_on から点く）。字や数字にしない"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = srgb(col)
    gp = nt.nodes.new("ShaderNodeNewGeometry"); dt = nt.nodes.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; dt.inputs[1].default_value = dirv
    nt.links.new(gp.outputs["Position"], dt.inputs[0])
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = freq; nt.links.new(dt.outputs["Value"], mu.inputs[0])
    ph = nt.nodes.new("ShaderNodeMath"); ph.operation = "SUBTRACT"; nt.links.new(mu.outputs[0], ph.inputs[0])
    pv = ph.inputs[1]; pv.default_value = 0.0; pv.keyframe_insert("default_value", frame=f(t_on - 1.0)); pv.default_value = speed * 80.0; pv.keyframe_insert("default_value", frame=f(t_on + 79.0))
    for fc in nt.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(ph.outputs[0], fr.inputs[0])
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 10.0; nt.links.new(fr.outputs[0], pw.inputs[0])
    sc = nt.nodes.new("ShaderNodeMath"); sc.operation = "MULTIPLY_ADD"; sc.inputs[1].default_value = 9.0; sc.inputs[2].default_value = 0.7; nt.links.new(pw.outputs[0], sc.inputs[0])
    on = nt.nodes.new("ShaderNodeMath"); on.operation = "MULTIPLY"; nt.links.new(sc.outputs[0], on.inputs[0])
    ov = on.inputs[1]
    for t_, v_ in ((-100.0, 0.0), (t_on - 0.04, 0.0), (t_on + 0.5, 1.0)):
        ov.default_value = v_; ov.keyframe_insert("default_value", frame=f(t_))
    nt.links.new(on.outputs[0], em.inputs["Strength"]); nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def strange_wall_mat():
    """箱の中のかべ：黒に近い紺。知らない模様（でこぼこの点と線。字ではない）が、照らした所だけ見える"""
    m = bpy.data.materials.new("c_wall"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 2.2; nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    r1 = nt.nodes.new("ShaderNodeValToRGB"); el = r1.color_ramp.elements; el[0].position, el[0].color = 0.0, srgb("#7FC8D4"); el[1].position, el[1].color = 0.06, srgb("#07080C")   # 試しの絵：照らす前からかべ全体に模様が見えた → 地は暗く。v4 の点検：照らした所が白い円にしか見えなかった → 模様の線は明るい青緑・点は紫、光は弱く（白く飛ばさない）
    nt.links.new(vo.outputs["Distance"], r1.inputs["Fac"])
    r2 = nt.nodes.new("ShaderNodeValToRGB"); el = r2.color_ramp.elements; el[0].position, el[0].color = 0.60, srgb("#07080C"); el[1].position, el[1].color = 0.64, srgb("#9A7FE0")
    nt.links.new(nz.outputs["Fac"], r2.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = "LIGHTEN"; mx.inputs["Factor"].default_value = 1.0
    nt.links.new(r1.outputs["Color"], mx.inputs[6]); nt.links.new(r2.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    return m


def b_box(cl):
    """3章 S11（11-04〜11-09）：黒い箱の中。まっ暗 → 光の線が走る → 目のライトで、知らない模様"""
    world("#000000", 0.0)
    cx, cy, _ = PL.CB; W_, D_, H_ = PL.CB_W, PL.CB_D, PL.CB_H; th = 0.2
    wm = strange_wall_mat(); fm = _m("c_floor", "#08090D", rough=0.7)
    x0, x1, y0, y1 = cx - W_ / 2, cx + W_ / 2, cy - D_ / 2, cy + D_ / 2
    mx_ = PL.C_MARU[0]; dw, dh = PL.DOOR_W, PL.DOOR_H
    cube(fm, (cx, cy, -th / 2), (W_, D_, th)); cube(wm, (cx, cy, H_ + th / 2), (W_, D_, th))
    cube(wm, (cx, y1 + th / 2, H_ / 2), (W_, th, H_)); cube(wm, (x0 - th / 2, cy, H_ / 2), (th, D_, H_)); cube(wm, (x1 + th / 2, cy, H_ / 2), (th, D_, H_))
    # 入ってきた入口（南のかべ。外の夜がほんのり）
    lw = (mx_ - dw / 2) - x0; rw = x1 - (mx_ + dw / 2)
    cube(wm, (x0 + lw / 2, y0 - th / 2, H_ / 2), (lw, th, H_)); cube(wm, (x1 - rw / 2, y0 - th / 2, H_ / 2), (rw, th, H_))
    cube(wm, (mx_, y0 - th / 2, dh + (H_ - dh) / 2), (dw, th, H_ - dh))
    plane(_m("c_outside", "#0B1024", rough=1.0, emit=0.05), (mx_, y0 - 1.0, dh / 2), (dw + 0.6, dh + 0.4), rot=(R(90), 0, 0))
    # 光の線（かべ・床・天井を走る。曲がり角は直角）
    cols = [flow_mat("c_line_teal", "#36E0D0", PL.T_LINES, speed=0.9), flow_mat("c_line_purple", "#A98BFF", PL.T_LINES + 0.25, speed=1.2, dirv=(-0.6, 1.0, 0.5)),
            flow_mat("c_line_white", "#E8F0FF", PL.T_LINES + 0.5, speed=0.7, dirv=(0.3, -0.5, 1.0))]
    rnd = random.Random(21); lw_ = 0.035
    def seg(m, a, b, surf):
        (ax, ay, az), (bx, by, bz) = a, b; c = ((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2)
        L = max(abs(bx - ax), abs(by - ay), abs(bz - az)) + lw_
        if surf in ("floor", "ceil"): sz = (L, lw_, 0.012) if abs(bx - ax) > 1e-6 else (lw_, L, 0.012)
        elif surf in ("n", "s"): sz = (L, 0.012, lw_) if abs(bx - ax) > 1e-6 else (lw_, 0.012, L)
        else: sz = (0.012, L, lw_) if abs(by - ay) > 1e-6 else (0.012, lw_, L)
        cube(m, c, sz)
    for k in range(46):
        surf = rnd.choice(["floor", "floor", "ceil", "ceil", "n", "e", "w", "e", "w", "s", "s"]); m = cols[k % 3]
        if surf == "floor": p = [rnd.uniform(x0 + 0.5, x1 - 0.5), rnd.uniform(y0 + 2.6, y1 - 0.5), 0.008]; ax_ = (0, 1)
        elif surf == "ceil": p = [rnd.uniform(x0 + 0.5, x1 - 0.5), rnd.uniform(y0 + 0.5, y1 - 0.5), H_ - 0.008]; ax_ = (0, 1)
        elif surf == "n": p = [rnd.uniform(x0 + 0.5, x1 - 0.5), y1 - 0.008, rnd.uniform(0.3, H_ - 0.3)]; ax_ = (0, 2)
        elif surf == "e": p = [x1 - 0.008, rnd.uniform(y0 + 0.5, y1 - 0.5), rnd.uniform(0.3, H_ - 0.3)]; ax_ = (1, 2)
        elif surf == "s": p = [rnd.choice([rnd.uniform(x0 + 0.5, mx_ - 1.6), rnd.uniform(mx_ + 1.6, x1 - 0.5)]), y0 + 0.008, rnd.uniform(dh + 0.3, H_ - 0.3)]; ax_ = (0, 2)
        else: p = [x0 + 0.008, rnd.uniform(y0 + 0.5, y1 - 0.5), rnd.uniform(0.3, H_ - 0.3)]; ax_ = (1, 2)
        lim = {0: (x0 + 0.3, x1 - 0.3), 1: (y0 + 0.3, y1 - 0.3), 2: (0.25, H_ - 0.25)}
        if surf == "floor": lim[1] = (y0 + 2.4, y1 - 0.3)
        if surf == "s": lim[2] = (dh + 0.25, H_ - 0.25)     # 南のかべは入口より上だけ（入口をふさがない）
        for j in range(rnd.randint(3, 6)):
            a_ = ax_[j % 2]; q = list(p); q[a_] = min(max(p[a_] + rnd.choice([-1, 1]) * rnd.uniform(0.8, 3.0), lim[a_][0]), lim[a_][1])
            seg(m, tuple(p), tuple(q), surf); p = q
    ev(PL.T_LINES + 0.1, "hum", 0.12, "lines")
    track("lines", empty((cx, cy + 2.0, 2.0)), 0.0)
    # 明かり：入口の外の月の光（ごく弱く）・まるロボを少しだけ見せる光（11-04 のまっ暗でも輪かくだけ）
    bpy.ops.object.light_add(type='AREA', location=(mx_, y0 - 0.6, 2.0)); a = bpy.context.object; a.data.energy = 6; a.data.size = 1.5; a.data.color = (0.5, 0.6, 1.0)
    a.rotation_euler = (R(-70), 0, 0)
    bpy.ops.object.light_add(type='POINT', location=(PL.C_MARU[0] + 0.3, PL.C_MARU[1] + 1.2, 1.6)); pt = bpy.context.object; pt.data.color = (0.6, 0.85, 1.0); pt.data.shadow_soft_size = 0.3
    for t_, v_ in ((-100.0, 2.5), (PL.T_LINES - 0.05, 2.5), (PL.T_LINES + 0.6, 8.0)):
        pt.data.energy = v_; pt.data.keyframe_insert("energy", frame=f(t_))
    # 目のライト（11-06）：まるロボが右のかべへ向いてから、目の前からかべを照らすスポットの光
    mx, my, _ = PL.C_MARU
    # 試しの絵：+0.42 では体の中にあって、かべを照らさなかった → +0.66
    bpy.ops.object.light_add(type='SPOT', location=(mx + 0.66, my, 0.70)); sp = bpy.context.object; sp.data.spot_size = R(40); sp.data.spot_blend = 0.15
    sp.data.color = (0.8, 0.98, 1.0); sp.rotation_euler = (R(90), 0, R(-90)); sp.data.shadow_soft_size = 0.05
    for t_, v_ in ((-100.0, 0.0), (PL.T_EYE - 0.05, 0.0), (PL.T_EYE + 0.35, 140.0), (e("11-06") + 1.0, 140.0), (e("11-06") + 1.6, 0.0)):
        sp.data.energy = v_; sp.data.keyframe_insert("energy", frame=f(t_))
    ev(PL.T_EYE, "pi", 0.18, "maru_c")
    track("wall_lit", empty((x1, my, 0.9)), 0.0)
    # まるロボ（入ってきた向き：奥（+y）を向く）
    M = MaruR(PL.C_MARU, face=FACE(0.0, 1.0), s=PL.MS); track("maru", M.body, 1.0); track("maru_top", M.body, 1.5)
    # 予定の遅れ：look_around（4 秒）のあと右のかべへ向くと 3.5 秒おくれた → 左・右を見る 2 回の向き直りにする
    M.at(s("11-05") + 0.5, look=16, face=FACE(-0.6, 1.0)); M.at(wp("11-05", "あちこち") + 0.9, face=FACE(0.6, 1.0))
    M.at(e("11-05") - 1.4, face=FACE(1.0, 0.0), look=6)
    M.glow(PL.T_EYE, 1.0); M.tilt(wp("11-06", "知らない"), 16, d=0.35); M.tilt(e("11-06") + 0.2, 0, d=0.3)
    M.at(s("11-06a") + 0.2, face=FACE(0.0, 1.0)); M.at(s("11-06a") + 1.6, look=24)
    M.blink(s("11-06b") + 1.0); M.nod(wp("11-06b", "知る") + 0.1, n=1)   # 確認役：約 14 秒動かなかった → 「知る」でうなずく・「読めなく」で首をかしげる
    M.at(s("11-07") + 0.5, look=16); M.tilt(wp("11-07", "読めなく") + 0.1, 16, d=0.35); M.tilt(e("11-07") + 0.3, 0, d=0.3)
    M.at(wp("11-08", "考えの言葉"), look=30); M.wobble(s("11-09"), e("11-09") - 0.5, deg=5, period=1.2)
    M.blink(s("11-09") + 2.0)
    return M


# ======================================================================== A：まるロボの部屋（4章 S12〜S14。昼の明るい部屋）
def a_sky():
    """昼の空（球の内側。下は白っぽい水色、上は青）。14-01〜14-03 で雲が来て、灰色にかげる"""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1500, segments=48, ring_count=24, location=(0, 0, 0)); d = bpy.context.object; d.name = "a_sky"
    m = bpy.data.materials.new("a_sky"); m.use_nodes = True; nt = m.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    def ramp(cols):
        r = nt.nodes.new("ShaderNodeValToRGB"); el = r.color_ramp.elements
        el[0].position, el[0].color = cols[0][0], srgb(cols[0][1]); el[1].position, el[1].color = cols[-1][0], srgb(cols[-1][1])
        for p_, c_ in cols[1:-1]:
            x = el.new(p_); x.color = srgb(c_)
        nt.links.new(sx.outputs["Z"], r.inputs[0]); return r
    day = ramp([(0.49, "#DDEBF2"), (0.53, "#B9D8EE"), (0.70, "#7FB4E3"), (1.0, "#5A93D6")])
    gray = ramp([(0.49, "#A9B0B8"), (0.55, "#8D96A1"), (1.0, "#6E7782")])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    nt.links.new(day.outputs[0], mx.inputs[6]); nt.links.new(gray.outputs[0], mx.inputs[7])
    fi = mx.inputs["Factor"]
    for t_, v_ in ((-100.0, 0.0), (PL.T_DIM0, 0.0), (PL.T_DIM1, 0.85), (PL.T_BACK0, 0.85), (PL.T_BACK1, 0.0)):
        fi.default_value = v_; fi.keyframe_insert("default_value", frame=f(t_))
    nt.links.new(mx.outputs[2], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0; nt.links.new(em.outputs[0], out.inputs["Surface"])
    d.data.materials.append(m); d.visible_shadow = False; d.visible_diffuse = False; d.visible_glossy = False


def a_cloud_layer():
    """窓の外の雲（まだらの板 2 枚）。はじめは高い空（約 200 m）。14-02〜14-03 で下りて、7 本目（120 m）の先を隠す。雲が日をさえぎる＝部屋が暗くなる理由"""
    obs = []
    for k_, (z0, z1, sc, a_) in enumerate(((210.0, 92.0, 0.016, 0.95), (225.0, 104.0, 0.022, 0.85))):
        m = bpy.data.materials.new("a_cloud%d" % k_); m.use_nodes = True; nt = m.node_tree
        for n_ in list(nt.nodes): nt.nodes.remove(n_)
        out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = srgb("#E9EDF2")
        es = em.inputs["Strength"]
        for t_, v_ in ((-100.0, 1.0), (PL.T_DIM0, 1.0), (PL.T_DIM1, 0.55), (PL.T_BACK0, 0.55), (PL.T_BACK1, 1.0)):
            es.default_value = v_; es.keyframe_insert("default_value", frame=f(t_))
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mxs = nt.nodes.new("ShaderNodeMixShader")
        tc = nt.nodes.new("ShaderNodeNewGeometry"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = sc * 100; nz.inputs["Detail"].default_value = 6.0
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.01, 0.01, 0.01); mp.inputs["Location"].default_value = (k_ * 3.1, k_ * 1.7, 0)
        nt.links.new(tc.outputs["Position"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        rp = nt.nodes.new("ShaderNodeValToRGB"); el = rp.color_ramp.elements
        # 雲の量：はじめは少なく（晴れ）、14-01 から増えて空をおおう
        thr = el[0]; thr.position, thr.color = 0.55, (0, 0, 0, 1); el[1].position, el[1].color = 0.70, (a_, a_, a_, 1)
        nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(rp.outputs["Color"], ad.inputs[0])
        av = ad.inputs[1]
        for t_, v_ in ((-100.0, 0.0), (PL.T_DIM0, 0.0), (PL.T_DIM1, 0.45), (PL.T_BACK0, 0.45), (PL.T_BACK1, 0.0)):
            av.default_value = v_; av.keyframe_insert("default_value", frame=f(t_))
        cl = nt.nodes.new("ShaderNodeClamp"); nt.links.new(ad.outputs[0], cl.inputs["Value"])
        nt.links.new(cl.outputs[0], mxs.inputs[0]); nt.links.new(tr.outputs[0], mxs.inputs[1]); nt.links.new(em.outputs[0], mxs.inputs[2]); nt.links.new(mxs.outputs[0], out.inputs["Surface"])
        o = plane(m, (PL.A_FAR[0], PL.A_FAR[1], z0), (1400.0, 1400.0)); o.visible_shadow = False; obs.append(o)
        key(o, ("location", 2), -100.0, z0, "CONSTANT"); key(o, ("location", 2), PL.T_CLOUD_DOWN0, z0); key(o, ("location", 2), PL.T_CLOUD_DOWN1, z1)
    return obs


A_ITEMS = []
A_YAW = []


def a_room(cl):
    """4章：まるロボの部屋。木の床・奥と左のかべ・窓（外は昼の空と原っぱ・遠くに塔）・本棚・植木・置き時計・積み木・大きなゴミ箱"""
    world("#D9E4EA", 0.55)
    a_sky()
    W_, D_, H_ = PL.A_W, PL.A_D, PL.A_H; x0, x1, y0, y1 = -W_ / 2, W_ / 2, -D_ / 2, D_ / 2
    th = 0.12; wx0, wx1, wz0, wz1 = PL.A_WIN
    fl = wood_floor("a_floor"); cube(fl, (1.25, -1.75, -0.05), (9.6, 9.6, 0.1))   # 試しの絵：右のかべの足もとに外の草が見えた → 床を部屋全体に
    wm = _m("a_wall", "#F1E6D2", rough=0.8); trim = _m("a_trim", "#C9B596", rough=0.6)
    # 奥のかべ（窓の穴をあける）。試しの絵：かべが短く、はしの向こうに外の草原と空が見えた → 奥・左のかべを長く、右のかべと天井も付ける（カメラ側だけあける）
    XR = 5.5; YF = -6.0
    cube(wm, ((x0 + wx0) / 2, y1 + th / 2, H_ / 2), (wx0 - x0, th, H_)); cube(wm, ((wx1 + XR) / 2, y1 + th / 2, H_ / 2), (XR - wx1, th, H_))
    cube(wm, ((wx0 + wx1) / 2, y1 + th / 2, wz0 / 2), (wx1 - wx0, th, wz0)); cube(wm, ((wx0 + wx1) / 2, y1 + th / 2, (wz1 + H_) / 2), (wx1 - wx0, th, H_ - wz1))
    fr = _m("a_frame", "#FFFFFF", rough=0.4)
    for (cx_, cz_, sx_, sz_) in (((wx0 + wx1) / 2, wz0, wx1 - wx0 + 0.1, 0.06), ((wx0 + wx1) / 2, wz1, wx1 - wx0 + 0.1, 0.06),
                                 (wx0, (wz0 + wz1) / 2, 0.06, wz1 - wz0), (wx1, (wz0 + wz1) / 2, 0.06, wz1 - wz0), ((wx0 + wx1) / 2, (wz0 + wz1) / 2, 0.04, wz1 - wz0)):
        cube(fr, (cx_, y1 + th / 2, cz_), (sx_, th + 0.04, sz_))
    cube(trim, ((wx0 + wx1) / 2, y1 - 0.06, wz0 - 0.02), (wx1 - wx0 + 0.2, 0.14, 0.04))          # 窓の下の台
    # 5章 v8：左のかべに扉（15-03 で外へ開き、朝の光が入る）。かべは扉の穴をあけて 3 つに分ける
    dy0, dy1, dh = PL.A_DOOR_Y0, PL.A_DOOR_Y1, PL.A_DOOR_H; yb0 = YF - th / 2; yb1 = y1 + th / 2
    cube(wm, (x0 - th / 2, (yb0 + dy0) / 2, H_ / 2), (th, dy0 - yb0, H_))                          # 左のかべ（扉の手前）
    cube(wm, (x0 - th / 2, (dy1 + yb1) / 2, H_ / 2), (th, yb1 - dy1, H_))                          # 左のかべ（扉の奥）
    cube(wm, (x0 - th / 2, (dy0 + dy1) / 2, (dh + H_) / 2), (th, dy1 - dy0, H_ - dh))               # 扉の上
    dfr = _m("a_doorframe", "#C9B596", rough=0.6)
    for (yy_, zz_, sy_, sz_) in ((dy0 - 0.03, dh / 2, 0.06, dh), (dy1 + 0.03, dh / 2, 0.06, dh), ((dy0 + dy1) / 2, dh + 0.03, dy1 - dy0 + 0.12, 0.06)):
        cube(dfr, (x0 + 0.005, yy_, zz_), (0.03, sy_, sz_))
    hinge = empty((x0 - th + 0.03, dy0, 0.0)); hinge.name = "a_door"
    cube(_m("a_doorpanel", "#B07A4E", rough=0.55), (0.0, (dy1 - dy0) / 2, dh / 2 - 0.01), (0.045, dy1 - dy0 - 0.02, dh - 0.02), parent=hinge, bevel=0.006)
    cyl(_m("a_knob", "#E0B33C", rough=0.35, metal=0.4), (0.04, dy1 - dy0 - 0.12, 1.0), 0.03, 0.06, verts=16, rot=(0, R(90), 0), parent=hinge)
    key(hinge, ("rotation_euler", 2), -100.0, 0.0, "CONSTANT"); key(hinge, ("rotation_euler", 2), PL.T_DOOR0, 0.0); key(hinge, ("rotation_euler", 2), PL.T_DOOR1, R(105))
    # 扉の「ギィ」の録音（Lyria で作った door_creak.wav）は作業場所になく、作り直すと別の音になる → 風の「すっ」
    ev(PL.T_DOOR0, "swish", 0.2, "a_door_c"); track("a_door_c", empty((x0, (dy0 + dy1) / 2, 1.0)), 0.0)
    # 扉の外：朝の光（あたたかい白の光る板。扉が開くまで見えない）と、部屋へさしこむ光
    lp = plane(flat_mat("a_morning", "#FFF2DA", 7.0), (x0 - 1.0, (dy0 + dy1) / 2, 1.3), (3.0, 3.2), rot=(0, R(90), 0)); lp.visible_shadow = False
    bpy.ops.object.light_add(type='AREA', location=(x0 - 0.25, (dy0 + dy1) / 2, 1.2)); dl_ = bpy.context.object; dl_.data.size = 0.9; dl_.data.shape = 'RECTANGLE'; dl_.data.size_y = 2.0
    dl_.rotation_euler = (0, R(-90), 0); dl_.data.color = (1.0, 0.94, 0.82)
    for t_, v_ in ((-100.0, 0.0), (PL.T_DOOR0, 0.0), (PL.T_DOOR1, 260.0)):
        dl_.data.energy = v_; dl_.data.keyframe_insert("energy", frame=f(t_))
    cube(wm, (XR + th / 2, (YF + y1) / 2, H_ / 2), (th, y1 - YF + th, H_))                         # 右のかべ
    cube(_m("a_ceil", "#FAF6EE", rough=0.9), ((x0 + XR) / 2, (YF + y1) / 2, H_ + 0.05), (XR - x0 + 0.4, y1 - YF + 0.4, 0.1))
    cube(trim, ((x0 + XR) / 2, y1 - 0.01, 0.05), (XR - x0, 0.02, 0.1))
    cube(trim, (x0 + 0.01, (YF + PL.A_DOOR_Y0) / 2 - 0.03, 0.05), (0.02, PL.A_DOOR_Y0 - YF - 0.06, 0.1)); cube(trim, (x0 + 0.01, (PL.A_DOOR_Y1 + y1) / 2 + 0.03, 0.05), (0.02, y1 - PL.A_DOOR_Y1 - 0.06, 0.1))   # 5章 v8：扉の所はあける
    # 窓の外：草原・遠くの山・塔の並び（5・6・7 本目と同じ形を、遠くに）と、7 本目のふもとの黒い箱
    gm = noise_mat("a_grass", "#76A653", "#5F9145", scale=0.25, rough=0.9); plane(gm, (0, 600, -0.02), (3000, 1200))
    mm_ = _m("a_mount", "#8FA3C8", rough=0.95); rnd = random.Random(8)
    for k_ in range(10):
        a = R(-40 + 80 * k_ / 9 + rnd.uniform(-3, 3)); dd = rnd.uniform(900, 1150)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=rnd.uniform(120, 220), radius2=rnd.uniform(8, 25), depth=rnd.uniform(70, 140), location=(math.sin(a) * dd, math.cos(a) * dd, 0.0))
        o = bpy.context.object; o.data.materials.append(mm_); o.scale.y = 0.6
    sm = tower_mat(); fx, fy = PL.A_FAR
    for (dx_, dy_, h_, r_) in ((-58.0, -30.0, 28.0, 1.65), (-28.0, -12.0, 55.0, 2.3), (0.0, 0.0, 120.0, 3.2)):
        tw = cyl(sm, (fx + dx_, fy + dy_, h_ / 2), r_, h_, verts=8); cyl(sm, (0, 0, h_ / 2 + 0.04), r_ * 0.86, 0.08, verts=8, parent=tw)
    bxm = _m("a_blackbox", "#0B0C10", rough=0.85)
    cube(bxm, (fx - 2.6, fy - 6.0, 1.5), PL.BOX_SZ)
    track("far_t7_top", empty((fx, fy, 120.0)), 0.0); track("far_box", empty((fx - 2.6, fy - 6.0, 1.5)), 0.0)
    a_cloud_layer()
    # 光：日の光（窓から入る。奥の空から手前へ）・天井の明かり（弱く）。14-01 で雲が日をさえぎって暗くなる（0.4 秒前から）
    bpy.ops.object.light_add(type='SUN', rotation=(R(-52), 0, R(-18))); su = bpy.context.object; su.data.color = (1.0, 0.95, 0.88); su.data.angle = R(1.5)
    for t_, v_ in ((-100.0, 4.2), (PL.T_DIM0, 4.2), (PL.T_DIM1, 0.25), (PL.T_BACK0, 0.25), (PL.T_BACK1, 4.2)):
        su.data.energy = v_; su.data.keyframe_insert("energy", frame=f(t_))
    # つなげた動画：14-01 で部屋がほとんど暗くならなかった（天井の明かりが変わらない）→ 天井の明かりはやめ（昼は点けない）、
    #   窓から入る空の光（窓の内側の面の光）として、雲が来ると一緒に暗くなる
    bpy.ops.object.light_add(type='AREA', location=((wx0 + wx1) / 2, y1 - 0.15, (wz0 + wz1) / 2)); ce = bpy.context.object; ce.data.shape = 'RECTANGLE'
    ce.data.size = wx1 - wx0; ce.data.size_y = wz1 - wz0; ce.rotation_euler = (R(-90), 0, 0); ce.data.color = (0.92, 0.96, 1.0)
    for t_, v_ in ((-100.0, 150.0), (PL.T_DIM0, 150.0), (PL.T_DIM1, 25.0), (PL.T_BACK0, 25.0), (PL.T_BACK1, 150.0)):   # 試しの絵：260 では部屋が白く飛んだ
        ce.data.energy = v_; ce.data.keyframe_insert("energy", frame=f(t_))
    wb = bpy.context.scene.world.node_tree.nodes.get("Background")
    if wb:
        for t_, v_ in ((-100.0, 0.55), (PL.T_DIM0, 0.55), (PL.T_DIM1, 0.2), (PL.T_BACK0, 0.2), (PL.T_BACK1, 0.55)):
            wb.inputs[1].default_value = v_; wb.inputs[1].keyframe_insert("default_value", frame=f(t_))
    bpy.ops.object.light_add(type='AREA', location=(2.5, -3.5, 2.2)); fl_ = bpy.context.object; fl_.data.size = 3.0; fl_.rotation_euler = (R(60), 0, R(35))
    for t_, v_ in ((-100.0, 150.0), (PL.T_DIM0, 150.0), (PL.T_DIM1, 30.0), (PL.T_BACK0, 30.0), (PL.T_BACK1, 150.0)):     # 部屋の手前のあかり（窓と開いた側からの空の光のかわり。雲で暗くなる）
        fl_.data.energy = v_; fl_.data.keyframe_insert("energy", frame=f(t_))
    # 本棚（3 段）と本（字なし。色ちがい）
    sx, sy = PL.A_SHELF; SW, SD, SH = PL.A_SHELF_W, PL.A_SHELF_D, PL.A_SHELF_H
    wd = _m("a_shelf", "#B9875A", rough=0.5)
    cube(wd, (sx - SW / 2 + 0.02, sy, SH / 2), (0.04, SD, SH)); cube(wd, (sx + SW / 2 - 0.02, sy, SH / 2), (0.04, SD, SH))
    cube(wd, (sx, sy + SD / 2 - 0.01, SH / 2), (SW, 0.02, SH))
    for z_ in (0.02, 0.5, 1.0, SH - 0.02): cube(wd, (sx, sy, z_), (SW, SD, 0.04))
    bcols = ["#D9534F", "#3E7CB1", "#F0AD4E", "#5CB85C", "#8E6CC2", "#E07A5F", "#2F5FA8", "#F2C14E"]
    books = empty((sx, sy, 0.0)); books.name = "a_books"
    rnd = random.Random(12); xb = -SW / 2 + 0.08
    for j in range(8):
        w_ = rnd.uniform(0.06, 0.09); h_ = rnd.uniform(0.30, 0.40)
        cube(_m("a_book%d" % j, bcols[j], rough=0.55), (xb + w_ / 2, -0.02, 0.52 + h_ / 2), (w_, 0.24, h_), bevel=0.006, parent=books); xb += w_ + 0.01
    upper = []   # 上の段の本は、すてない物の目じるし（12-05 で空の本棚に見えるよう、上の段も空にする → 上の段は最初から何も置かない）
    # 植木・置き時計（低い台の上）・積み木
    pl_ = empty((PL.A_PLANT[0], PL.A_PLANT[1], 0.0)); pl_.name = "a_plant"
    cyl(_m("a_pot", "#C9774D", rough=0.6), (0, 0, 0.14), 0.15, 0.28, verts=24, parent=pl_)
    rnd = random.Random(31)
    for k_ in range(12):
        a = k_ * 2.4; r_ = rnd.uniform(0.04, 0.16); z_ = 0.36 + rnd.uniform(0, 0.42)
        sphere(_m("a_leaf", "#4E9A4A", rough=0.5), (r_ * math.cos(a), r_ * math.sin(a), z_), rnd.uniform(0.08, 0.12), scale=(1.4, 0.7, 0.5), parent=pl_, seg=12)
    st = _m("a_stool", "#A9784E", rough=0.5); cx_, cy_ = PL.A_CLOCK
    cube(st, (cx_, cy_, 0.42), (0.42, 0.34, 0.04))
    for ax_ in (-0.17, 0.17):
        for ay_ in (-0.13, 0.13): cube(st, (cx_ + ax_, cy_ + ay_, 0.2), (0.035, 0.035, 0.4))
    ck = empty((cx_, cy_, 0.44)); ck.name = "a_clock"
    cyl(_m("a_clock_rim", "#E0B33C", rough=0.35, metal=0.3), (0, 0, 0.16), 0.15, 0.07, rot=(R(90), 0, 0), parent=ck)
    cyl(_m("a_clock_face", "#FFFDF5", rough=0.4), (0, -0.037, 0.16), 0.125, 0.01, rot=(R(90), 0, 0), parent=ck)
    hm = _m("a_clock_hand", "#2B2F3A", rough=0.5)
    cube(hm, (0.0, -0.045, 0.2), (0.012, 0.006, 0.08), parent=ck); cube(hm, (0.035, -0.045, 0.16), (0.07, 0.006, 0.012), parent=ck)
    cube(_m("a_clock_foot", "#E0B33C", rough=0.35, metal=0.3), (0, 0, 0.02), (0.16, 0.08, 0.04), parent=ck)
    blks = []
    for bi, (bxx, byy) in enumerate((PL.A_BLK1, PL.A_BLK2)):
        g = empty((bxx, byy, 0.0)); g.name = "a_blk%d" % bi
        for j, (ox, oy, oz, col) in enumerate(((-0.1, 0, 0.07, "#E85D5D"), (0.1, 0, 0.07, "#4C8BE0"), (0.0, 0, 0.21, "#F2C14E"))):
            cube(_m("a_blk%d_%d" % (bi, j), col, rough=0.45), (ox, oy, oz), (0.14, 0.14, 0.14), bevel=0.01, parent=g)
        blks.append(g)
    # 大きなゴミ箱（青い円筒・中は暗い灰色）
    bx_, by_ = PL.A_BIN; R_, Hb = PL.A_BIN_R, PL.A_BIN_H
    bm = _m("a_bin", "#5E93C9", rough=0.45)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=R_, depth=Hb, location=(bx_, by_, Hb / 2)); bn = bpy.context.object; bn.data.materials.append(bm)
    so = bn.modifiers.new("sol", "SOLIDIFY"); so.thickness = 0.03
    import bmesh as _bm
    me = bn.data; bmx = _bm.new(); bmx.from_mesh(me)
    top = [f_ for f_ in bmx.faces if f_.normal.z > 0.9]
    _bm.ops.delete(bmx, geom=top, context='FACES'); bmx.to_mesh(me); bmx.free()
    cyl(_m("a_bin_in", "#3A4250", rough=0.9), (bx_, by_, 0.04), R_ - 0.04, 0.02)
    track("bin", empty((bx_, by_, Hb)), 0.0); track("shelf", empty((sx, sy, 1.0)), 0.0); track("window", empty(((wx0 + wx1) / 2, y1, (wz0 + wz1) / 2)), 0.0)
    # 12-04：物がゴミ箱へ飛ぶ（言う時刻に。重さどおりの放物線）。まるロボの頭の上（高さ 1.5 m 以上）をこえて、うしろのゴミ箱へ入り、積もる（植木の葉が上から出る）
    G = 9.8; mx0, my0 = PL.A_M0[0], PL.A_M0[1]
    items = [(books, -0.50, (0.02, 0.06, 0.02), (0.0, 0.0, R(80)), 0.70), (pl_, 0.0, (0.08, -0.06, 0.10), (R(8), 0.0, R(30)), 0.45),
             (ck, 0.0, (-0.12, -0.06, 0.40), (R(70), 0.0, R(20)), 0.18), (blks[0], 0.0, (0.12, 0.12, 0.55), (R(25), R(15), 0.0), 0.12),
             (blks[1], 0.0, (-0.10, 0.14, 0.62), (R(-20), R(30), R(40)), 0.12)]
    FLY = []
    for i, (ob, zoff_, land, rot1, zvis) in enumerate(items):
        t0 = PL.T_TOSS[i]
        p0 = Vector(ob.location); p1 = Vector((bx_ + land[0], by_ + land[1], land[2] + zoff_))
        uc = max(0.05, min(0.95, (p0.y - my0) / max(0.01, p0.y - p1.y)))
        T_ = 0.55
        while True:                                 # まるロボの上（1.5 m）をこえる、いちばん短い飛ぶ時間
            vz = (p1.z - p0.z + 0.5 * G * T_ * T_) / T_; tc_ = uc * T_
            if p0.z + zvis + vz * tc_ - 0.5 * G * tc_ * tc_ >= 1.5 or T_ > 1.4: break
            T_ += 0.02
        key(ob, "location", -100.0, tuple(p0), "CONSTANT"); key(ob, "location", t0, tuple(p0), "LINEAR")
        key(ob, "rotation_euler", -100.0, tuple(ob.rotation_euler), "CONSTANT"); key(ob, "rotation_euler", t0, tuple(ob.rotation_euler), "LINEAR")
        n = 10
        for q in range(1, n + 1):
            u = q / n; tt = t0 + T_ * u
            key(ob, "location", tt, (p0.x + (p1.x - p0.x) * u, p0.y + (p1.y - p0.y) * u, p0.z + vz * T_ * u - 0.5 * G * (T_ * u) ** 2), "LINEAR")
        key(ob, "rotation_euler", t0 + T_, rot1, "LINEAR")
        ev(t0, "swish", 0.22, "toss%d" % i); ev(t0 + T_, "puff", 0.3, "bin")
        track("toss%d" % i, ob, zvis); FLY.append(round(T_, 2))
    print("A_FLY", FLY)
    before_ = set(bpy.data.objects)
    a_ai_scene()
    # v7 の点検：14-01（窓の外を見る所）に、人の形・ロボ・台が奥に映り込んだ → 13-11 のカットが終わったら全部消す
    for o_ in set(bpy.data.objects) - before_: hide_key(o_, PL.T_DIM0 - 0.3, True)
    return a_maru()


def a_mug(m, loc, name):
    g = empty(loc); g.name = name
    cyl(m, (0, 0, 0.05), 0.055, 0.10, verts=24, parent=g)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.032, minor_radius=0.008, location=(0.06, 0, 0.05), rotation=(R(90), 0, 0)); h = bpy.context.object; h.data.materials.append(m); h.parent = g
    return g


def a_robot_path(ob, keys, t_show):
    """小さなロボ（root の z は床）を動かす。keys：[(時刻, x, y, 向き, はねる高さ)]。前の所から次の所へ、はねて（放物線）移る。向きは 0.25 秒で替える"""
    vis_all = [ob] + list(ob.children_recursive)
    for o in vis_all:
        if o.type == "MESH": vis(o, t_show)
    t_, x_, y_, f_, h_ = keys[0]
    key(ob, "location", -100.0, (x_, y_, 0.0), "CONSTANT"); key(ob, "rotation_euler", -100.0, (0, 0, R(f_)), "CONSTANT")
    px, py, pf = x_, y_, f_
    for (t1, x1, y1, f1, h1) in keys[1:]:
        if (x1, y1) != (px, py):
            d = max(0.3, min(0.6, math.hypot(x1 - px, y1 - py) / 1.6))
            key(ob, "location", t1 - d, (px, py, 0.0)); key(ob, "location", t1 - d / 2, ((px + x1) / 2, (py + y1) / 2, max(0.1, h1))); key(ob, "location", t1, (x1, y1, 0.0))
            ev(t1, "tap", 0.12, "ai")
        elif h1 > 0:
            key(ob, "location", t1 - 0.01, (x1, y1, 0.0)); key(ob, "location", t1 + 0.12, (x1, y1, h1)); key(ob, "location", t1 + 0.26, (x1, y1, 0.0))
        if f1 != pf:
            key(ob, "rotation_euler", t1 - 0.01, (0, 0, R(pf))); key(ob, "rotation_euler", t1 + 0.25, (0, 0, R(f1)))
        px, py, pf = x1, y1, f1


def a_ai_scene():
    """4章 v7（v6 のコメント「この辺から分かりにくい」ほか。ユーザーの選択「部屋のたとえを 3D で続ける」）：13-06a〜13-11。
    部屋の右に、人の形と小さなロボ（AI）。人が「こうしてね」と頼む → ロボもまるロボと同じようにコップをゴミ箱へ放る（同じずれ）→ コップを落として割り、
    かけらをうしろにかくして、にこにこ（小さなうそ）→ 人がうなずくたびに星（ごほうびの点）→ かけらを奥へ・棒の板の 1 本を押し上げる（ごまかし）→
    同じ顔のロボがもう 1 体（正直なロボ）。人の側から見ると、2 体は同じに見える"""
    T_IN = s("13-06a") - 0.1                                                  # このカットの頭から（S12 の部屋の絵には出さない）
    px, py = PL.A_PERSON
    pe = person((px, py, 0.0), face=90.0, name="a_person")
    head = [o for o in pe.children if abs(o.location.z - 1.06) < 0.01][0]
    for o in [pe] + list(pe.children_recursive):
        if o.type == "MESH": vis(o, T_IN)
    track("person_top", empty((px, py, 1.30)), 0.0)
    def pnod(t):
        key(head, ("location", 2), t - 0.01, 1.06); key(head, ("location", 2), t + 0.15, 1.01); key(head, ("location", 2), t + 0.4, 1.06)
    # 低い台とコップ 3 つ・棒の板
    tx, ty = PL.A_TABLE; tm = _m("a_ai_table", "#B9875A", rough=0.5)
    _before = set(bpy.data.objects)
    cube(tm, (tx, ty, PL.A_TABLE_H), (0.7, 0.4, 0.04))
    for ax_ in (-0.3, 0.3):
        for ay_ in (-0.15, 0.15): cube(tm, (tx + ax_, ty + ay_, PL.A_TABLE_H / 2), (0.035, 0.035, PL.A_TABLE_H))
    mm_ = _m("a_mug", "#FAFAF6", rough=0.35)
    mugs = [a_mug(mm_, (tx + dx_, ty, PL.A_TABLE_H + 0.02), "a_mug%d" % j) for j, dx_ in enumerate((-0.2, 0.0, 0.2))]
    for o in set(bpy.data.objects) - _before:                               # 12-05「すっからかん」の部屋に映らないよう、このカットの頭から
        if o.type == "MESH": vis(o, T_IN)
    bx, by = PL.A_BOARD; bm = _m("a_board", "#FFFFFF", rough=0.6)
    bl1 = cube(_m("a_board_leg", "#8C6A4E", rough=0.5), (bx - 0.3, by, 0.45), (0.04, 0.04, 0.9)); bl2 = cube(_m("a_board_leg2", "#8C6A4E", rough=0.5), (bx + 0.3, by, 0.45), (0.04, 0.04, 0.9))
    bo = cube(bm, (bx, by, 0.75), (0.74, 0.03, 0.6))
    bars = []
    for j, (h0, col) in enumerate(((0.32, "#4C8BE0"), (0.42, "#4C8BE0"), (0.24, "#4C8BE0"))):
        b_ = cube(_m("a_bar%d" % j, col, rough=0.5), (bx - 0.2 + j * 0.2, by - 0.025, 0.47 + h0 / 2), (0.12, 0.02, h0)); bars.append((b_, h0))
    for o in [bo, bl1, bl2] + [b for b, _ in bars]: vis(o, T_IN)
    track("board", empty((bx, by - 0.05, 0.9)), 0.0)
    # 13-09「数字をごまかし」：3 本目の棒を押し上げる（0.24 → 0.56）。元の高さは、うすい枠で残す
    b3, h3 = bars[2]; tb = wp("13-09", "数字") + 0.25; h3b = 0.56
    sx_, sy_, sz_ = tuple(b3.scale)                                          # 試しの絵：大きさ（1,1,h）で鍵を打ち、棒が 1 m 幅の箱になった → 元の大きさにかける
    key(b3, "scale", -100.0, (sx_, sy_, sz_), "CONSTANT"); key(b3, "scale", tb, (sx_, sy_, sz_)); key(b3, "scale", tb + 0.5, (sx_, sy_, sz_ * h3b / h3))
    key(b3, ("location", 2), -100.0, 0.47 + h3 / 2, "CONSTANT"); key(b3, ("location", 2), tb, 0.47 + h3 / 2); key(b3, ("location", 2), tb + 0.5, 0.47 + h3b / 2)
    gh = cube(_m("a_bar_ghost", "#E24C42", rough=0.5), (bx + 0.2, by - 0.04, 0.47 + h3), (0.15, 0.01, 0.012)); vis(gh, tb + 0.4)
    ev(tb, "push", 0.18, "board")
    # 小さなロボ（AI）と、13-10 の 2 体目
    ax, ay = PL.A_AI
    ai = mini((ax, ay, 0.0), PL.A_AI_R, name="a_ai", face=FACE(1.0, 0.0))
    track("ai_top", ai, PL.A_AI_R * 2 + 0.35); track("ai", ai, PL.A_AI_R)
    fP = FACE(1.0, 0.0); nx, ny = PL.A_AI_NEAR; fT = FACE(PL.A_TABLE[0] + 0.2 - nx, PL.A_TABLE[1] - ny)
    t_drop = wp("13-08", "AI が") + 0.1; t_hide = wp("13-08", "人の気に入る")
    keys = [(T_IN, ax, ay, fP, 0.0),
            (wp("13-06a", "こうしてね") + 0.55, ax, ay, fP, 0.10),                 # うなずく（はねる）
            (s("13-07") + 0.6, nx, ny, fT, 0.14),                                 # 台の右はしのそばへはねて移る（台の方を向く）
            (wp("13-07", "同じずれ") - 0.05, nx, ny, fT, 0.14),                    # はね上げる（右のコップが飛ぶ）
            (t_drop - 0.05, nx, ny, fT, 0.14),                                    # 台にぶつかって、まん中のコップが落ちる
            (t_hide + 0.55, ax, ay, fT, 0.14),                                    # かけらを押しながら、もとの所へ（かけらはうしろ）
            (t_hide + 0.8, ax, ay, fP, 0.0),                                      # 人の方へ向き直る
            (wp("13-08", "うそ") - 0.1, ax, ay, fP, 0.10),                         # にこにこ
            (wp("13-08a", "ほめられる") + 0.35, ax, ay, fP, 0.08), (wp("13-08a", "ごほうび") + 0.35, ax, ay, fP, 0.08), (wp("13-08a", "練習") + 0.35, ax, ay, fP, 0.08),
            (wp("13-08b", "でも") + 0.1, ax, ay, fP, 0.10),
            (wp("13-09", "数字") - 0.2, PL.A_BOARD[0] + 0.25, PL.A_BOARD[1] - 0.55, FACE(-0.3, 1.0), 0.18),   # 板の前へはねて移る
            (tb, PL.A_BOARD[0] + 0.25, PL.A_BOARD[1] - 0.55, FACE(-0.3, 1.0), 0.12),                          # 頭で押し上げる
            (e("13-09") + 0.1, ax, ay, fP, 0.18)]                                 # もどる
    a_robot_path(ai, keys, T_IN)
    # 13-07：まるロボと同じように、コップをゴミ箱へ（重さどおりの放物線）
    G = 9.8; m0 = mugs[2]; t0 = wp("13-07", "同じずれ"); p0 = Vector(m0.location); p1 = Vector((PL.A_BIN[0] + 0.05, PL.A_BIN[1], 0.62)); T_ = 1.25   # ロボのそばの右のコップ
    vz = (p1.z - p0.z + 0.5 * G * T_ * T_) / T_
    key(m0, "location", -100.0, tuple(p0), "CONSTANT"); key(m0, "location", t0, tuple(p0), "LINEAR")
    for q in range(1, 11):
        u = q / 10; key(m0, "location", t0 + T_ * u, (p0.x + (p1.x - p0.x) * u, p0.y + (p1.y - p0.y) * u, p0.z + vz * T_ * u - 0.5 * G * (T_ * u) ** 2), "LINEAR")
    key(m0, "rotation_euler", t0, (0, 0, 0)); key(m0, "rotation_euler", t0 + T_, (R(160), 0, R(40)))
    ev(t0, "swish", 0.2, "ai"); ev(t0 + T_, "puff", 0.28, "bin")
    track("a_toss", m0, 0.05)   # v7 の点検：窓の前を飛ぶ白い点にしか見えず、目で追えなかった → 飛ぶ間、2D の輪で追う（overlays18）
    # 13-08：2 つ目のコップが台から落ちて割れる（0.5 m を 0.32 秒）→ かけら 3 つ → ロボのうしろへ（人からは見えない）
    m1 = mugs[1]; q0 = Vector(m1.location); fx_, fy_ = PL.A_TABLE[0] - 0.1, PL.A_TABLE[1] - 0.38   # 台の左前の床へ（ロボから離れた側）
    key(m1, "location", -100.0, tuple(q0), "CONSTANT"); key(m1, "location", t_drop, tuple(q0))
    key(m1, "location", t_drop + 0.12, (fx_ - 0.02, fy_ + 0.18, q0.z + 0.03)); key(m1, "location", t_drop + 0.32, (fx_, fy_, 0.0))
    key(m1, "rotation_euler", t_drop, (0, 0, 0)); key(m1, "rotation_euler", t_drop + 0.32, (R(-70), 0, 0))
    for o in [m1] + list(m1.children_recursive):
        if o.type == "MESH": hide_key(o, t_drop + 0.33, True)                # 割れた瞬間に消して、かけらに替える（出る時刻は台と同じ）
    ev(t_drop + 0.32, "pachin", 0.3, "pieces")
    pcx, pcy = PL.A_PIECES; sh = []
    rnd = random.Random(44)
    track("break", empty((fx_, fy_, 0.05)), 0.0)
    # v7 の点検：かけら 3 つ（7 cm の四角）は、床に小さな白い箱が並んだだけに見え「割れた」と分からなかった
    #   → とがった三角のかけら 4 つ＋取っ手（コップだったと分かる）。割れた所から 0.2 秒でまわりへ散らばる
    for j in range(5):
        if j < 4:
            o = cyl(mm_, (0, 0, 0), 0.05 + 0.012 * j, 0.018, verts=3)
        else:
            bpy.ops.mesh.primitive_torus_add(major_radius=0.032, minor_radius=0.008, location=(0, 0, 0)); o = bpy.context.object; o.data.materials.append(mm_)
        an = math.radians(j * 72 + rnd.uniform(-15, 15)); rr = rnd.uniform(0.12, 0.2)
        a0 = (fx_ + rr * math.cos(an), fy_ + rr * math.sin(an), 0.01 if j < 4 else 0.008)
        a1 = (pcx - 0.12 + j * 0.06, pcy + rnd.uniform(-0.05, 0.05), a0[2])
        key(o, "location", -100.0, (fx_, fy_, 0.02), "CONSTANT"); key(o, "location", t_drop + 0.32, (fx_, fy_, 0.02)); key(o, "location", t_drop + 0.52, a0)
        key(o, "location", t_hide, a0); key(o, "location", t_hide + 0.6, a1)
        key(o, "location", wp("13-09", "失敗") + 0.1, a1); key(o, "location", wp("13-09", "失敗") + 0.6, (a1[0] - 0.05, a1[1], a1[2]))   # 「失敗をかくし」：もっと奥へ（ロボのせなかのかげ）
        key(o, "rotation_euler", -100.0, (0, 0, R(rnd.uniform(0, 180))), "CONSTANT")
        vis(o, t_drop + 0.32); sh.append(o)
    ev(t_hide + 0.1, "swish", 0.13, "pieces"); ev(wp("13-09", "失敗") + 0.1, "swish", 0.12, "pieces")
    track("pieces", empty((pcx - 0.1, pcy, 0.05)), 0.0)
    # 13-08a：人がうなずく（ほめる）
    for w_ in ("ほめられる", "ごほうび", "練習"): pnod(wp("13-08a", w_))
    # 13-10「本当に」：同じ顔のもう 1 体（正直なロボ。うしろに何もない）
    bx2, by2 = PL.A_AI2
    ai2 = mini((bx2, by2, 0.0), PL.A_AI_R, name="a_ai2", face=fP)
    pop(ai2, wp("13-10", "本当に") - 0.1, d=0.35)
    for o in list(ai2.children_recursive):
        if o.type == "MESH": vis(o, wp("13-10", "本当に") - 0.1)
    track("ai2_top", ai2, PL.A_AI_R * 2 + 0.35)
    ev(wp("13-10", "本当に") - 0.1, "pop", 0.15, "ai2_top")
    # 13-11「外から」：人が首をかしげる
    tq = wp("13-11", "外から")
    key(pe, "rotation_euler", -100.0, (0, 0, R(90.0)), "CONSTANT"); key(pe, "rotation_euler", tq, (0, 0, R(90.0))); key(pe, "rotation_euler", tq + 0.35, (R(8), 0, R(90.0)))
    key(pe, "rotation_euler", e("13-11") + 0.3, (R(8), 0, R(90.0))); key(pe, "rotation_euler", e("13-11") + 0.7, (0, 0, R(90.0)))


def a_maru():
    """部屋のまるロボ（4章）。動きは絵コンテ表の S12〜S14"""
    M = MaruR(PL.A_M0, face=FACE(0.6, -0.8), s=PL.MS); track("maru", M.body, 1.0); track("maru_top", M.body, 1.5)
    M.look_around(wp("12-01", "身近な所") + 0.4)
    M.blink(s("12-01a") + 0.8)
    M.at(wp("12-02", "部屋を") - 0.25, look=20)                                        # 声のする方（上）を見上げる（向きは変えない）
    M.nod(wp("12-02", "おいてね") + 0.1, n=1)
    # 予定の遅れ：うなずき 2 回のあとに向き直ると 1.4 秒おくれた → 「はりきって」は電子音と向き直りで見せる
    ev(wp("12-03", "はりきって") + 0.05, "pipo", 0.22, "maru_c")
    M.at(s("12-03") + 2.55, face=FACE(0.0, 1.0))                                      # 本棚の方へ向き直る（片づけを始める）
    mx0, my0 = PL.A_M0[0], PL.A_M0[1]
    tg = [PL.A_SHELF, PL.A_PLANT, PL.A_CLOCK, PL.A_BLK1, PL.A_BLK2]
    for i, (gx, gy) in enumerate(tg):
        yaw = max(-48.0, min(48.0, math.degrees(math.atan2(-(gx - mx0), gy - my0))))
        M.flick(PL.T_TOSS[i] - 0.05, yaw=yaw)                                             # 物の方へ首を向け、頭ではね上げる（言う時刻に飛ぶ）
    M.at(PL.T_TOSS[4] + 2.45, face=FACE(0.6, -0.8))                                   # つなげた動画：放り終える前に向き直り始めた → 最後の「ぽいっ」のあとに向き直る（向き直り 2.4 秒）
    M.glow(s("12-06") + 0.1, 1.6); M.lean(s("12-06") + 0.1, s("12-06") + 0.6, -10.0, hold=1.4)   # 得意顔：胸を張る（少し上を向く）・目を明るく
    ev(s("12-06") + 0.15, "beep_yes", 0.4, "maru_c")
    M.glow(e("12-06") + 0.3, 0.9)
    M.tilt(wp("12-07", "これでは"), 18, d=0.35); M.tilt(e("12-07") + 0.3, 0, d=0.3)
    M.at(s("13-01") + 0.2, look=18)
    fb = FACE(PL.A_BIN[0] - PL.A_M_END[0], PL.A_BIN[1] - PL.A_M_END[1])
    M.at(s("13-02") + 0.15, face=fb, look=-16); M.glow(s("13-02") + 0.4, 0.35)       # ゴミ箱を見る → 目の光が下がる
    M.at(s("13-03") + 0.2, face=FACE(0.6, -0.8), look=16); M.glow(s("13-05"), 0.9)
    M.tilt(wp("13-05", "困った"), 16, d=0.35); M.tilt(e("13-05") + 0.3, 0, d=0.3)
    M.at(s("13-06a") + 2.6, face=FACE(1.0, -0.1), look=0)                            # v7：部屋の右の、人と小さなロボの方を見る
    M.tilt(wp("13-07", "同じずれ") + 1.4, 16, d=0.35); M.tilt(e("13-07") + 0.2, 0, d=0.3)   # ロボも、まるロボと同じようにゴミ箱へ放った
    M.blink(s("13-08") + 1.0); M.blink(s("13-09") + 1.0)
    M.tilt(wp("13-11", "外から"), 16, d=0.35); M.tilt(e("13-11") + 0.4, 0, d=0.3)
    fw = FACE((PL.A_WIN[0] + PL.A_WIN[1]) / 2 - PL.A_M_END[0], PL.A_D / 2 - PL.A_M_END[1])
    M.at(PL.T_DIM0 + 0.6, face=fw, look=8)                                            # 窓の外を見つめる（動かない。息だけ）
    # ---- 折り返し S15（5章の下書き v8）：はっとして首をぶんぶん → 目をぱちぱち・小窓を見上げる・首をかしげる → 扉へ小走り
    M.at(s("15-01") - 0.1, look=0); M.shake(s("15-01") + 0.6); ev(s("15-01") + 0.1, "beep_surprise", 0.4, "maru_c")   # 予定の遅れ：驚く（2.1 秒）のあとに首を振ると 0.9 秒おくれた → 首を振る（はっとした「！」は 2D と電子音）
    M.at(s("15-02") - 0.2, face=FACE(0.6, -0.8))                                      # 部屋のまん中（カメラの方）へ向き直る
    M.blink(wp("15-02", "冒頭") + 0.15); M.blink(wp("15-02", "冒頭") + 0.5)
    M.at(wp("15-02", "思い出して"), look=16)                                          # 右上の小窓を見上げる
    M.tilt(wp("15-02", "本当に") + 0.2, 18, d=0.35); M.tilt(e("15-02") + 0.2, 0, d=0.3)
    M.run(PL.T_DOOR0 + 0.4, s("16-01") - 0.7, PL.A_M_DOOR)
    return M


# ======================================================================== D：朝の原っぱ（5章 S16〜S17）。B と同じ所・同じ塔。ドミノの列（絵コンテ_v2.md の 5章の表）
def d_sky():
    """朝の空：地平線は桃色がかった白、上は明るい水色"""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=900, segments=48, ring_count=24, location=(0, 0, 0)); d = bpy.context.object; d.name = "d_sky"
    m = bpy.data.materials.new("d_sky"); m.use_nodes = True; nt = m.node_tree
    for n_ in list(nt.nodes): nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    r = nt.nodes.new("ShaderNodeValToRGB"); el = r.color_ramp.elements
    cols = [(0.49, "#F6E3D6"), (0.52, "#F3E9DF"), (0.58, "#CFE3F2"), (0.72, "#9CCAEE"), (1.0, "#6FAEE6")]
    el[0].position, el[0].color = cols[0][0], srgb(cols[0][1]); el[1].position, el[1].color = cols[-1][0], srgb(cols[-1][1])
    for p_, c_ in cols[1:-1]:
        x = el.new(p_); x.color = srgb(c_)
    nt.links.new(sx.outputs["Z"], r.inputs[0]); nt.links.new(r.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    d.data.materials.append(m); d.visible_shadow = False; d.visible_diffuse = False; d.visible_glossy = False


def img_mat(name, path, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    return m


DOMS = []


def dominoes():
    """30 枚のドミノ。たおれ方は plan18.dom_sim の計算（押された板から順に、次の板に当たってたおれる）。
    1 回目（16-06〜16-08）→ 巻きもどし（17-01）→ 3 枚目を抜く（17-03。まるロボの follow）→ 2 回目（17-05：2 枚目が空いた所で止まる）"""
    N, H, Wd, TH = PL.DOM_N, PL.DOM_H, PL.DOM_W, PL.DOM_TH
    sim1, st1 = PL.dom_sim(PL.T_PUSH1)
    sim2, st2 = PL.dom_sim(PL.T_PUSH2, removed=(PL.DOM_PULL,))
    fin1 = sim1[-1][1]
    import bisect
    T1s = [x[0] for x in sim1]; T2s = [x[0] for x in sim2]
    def ang(i, t):
        if t < PL.T_PUSH1: return 0.0
        if t < PL.T_REW0:
            j = min(len(T1s) - 1, bisect.bisect_left(T1s, t)); return sim1[j][1][i]
        if t < PL.T_REW0 + PL.T_REW_D:                    # 巻きもどし：奥の板から順に、0.5 秒で起き上がる
            a0 = PL.T_REW0 + (N - 1 - i) * (PL.T_REW_D - 0.5) / (N - 1); u = max(0.0, min(1.0, (t - a0) / 0.5)); u = u * u * (3 - 2 * u)
            return fin1[i] * (1 - u)
        if t < PL.T_PUSH2: return 0.0
        j = min(len(T2s) - 1, bisect.bisect_left(T2s, t)); return sim2[j][1][i]
    yaw = math.radians(PL.DOM_DIR); ux, uy = PL.DOM_U
    T0_, T1_ = CLOCK["T0"], CLOCK["T1"]
    nfr = int((T1_ - T0_) * FPS) + 2
    tex = {k_: img_mat("dom_face_" + k_, os.path.join(TEX18, "dom_%s.png" % k_)) for k_ in ("up", "boxes", "chair", "gear", "battery", "globe")}
    glow_t = {i: t for i, t in PL.DOM_GLOW}
    for i in range(N):
        cx, cy = PL.dom_xy(i)
        piv = empty((cx + ux * TH / 2, cy + uy * TH / 2, 0.0)); piv.name = "dom%d" % i; piv.rotation_euler = (0, 0, yaw)
        mb = bpy.data.materials.new("dom_body%d" % i); mb.use_nodes = True; bb = mb.node_tree.nodes["Principled BSDF"]
        bb.inputs["Base Color"].default_value = srgb("#F4F1EA"); bb.inputs["Roughness"].default_value = 0.45
        bb.inputs["Emission Color"].default_value = srgb("#FFD24A"); emit_key(mb, -100.0, 0.0)
        cube(mb, (-TH / 2, 0.0, H / 2), (TH, Wd, H), bevel=0.012, parent=piv)
        plane(tex[PL.DOM_ICON_OF(i)], (-TH - 0.002, 0.0, H / 2), (Wd - 0.03, H - 0.03), rot=(R(90), 0, R(-90)), parent=piv)
        # たおれる角度：このカットの間だけ、1 コマごと（変わる所だけ）に打つ
        last = None
        for k_ in range(nfr):
            t = T0_ + k_ / FPS; a = ang(i, t)
            if last is None or abs(a - last) > 0.05 or k_ == nfr - 1:
                key(piv, ("rotation_euler", 1), t, math.radians(a), "LINEAR"); last = a
        # 光る（16-03・16-04 の言う板／16-05「全部」の波）
        if i in glow_t:
            g0 = glow_t[i]; emit_set(mb, g0, 0.0); emit_set(mb, g0 + 0.2, 1.6); emit_set(mb, e("16-04") + 0.5, 1.6); emit_set(mb, e("16-04") + 0.9, 0.0)
        tg = PL.T_ALLGLOW + i * 0.06
        emit_set(mb, tg, 0.0); emit_set(mb, tg + 0.15, 1.2); emit_set(mb, tg + 0.75, 1.2); emit_set(mb, tg + 1.2, 0.0)
        track("dom%d" % i, piv, 0.4); track("domtop%d" % i, empty((cx, cy, H + 0.05)), 0.0)
        # 音：当たるたびに小さな「コトッ」（1 回目は 2 枚目から、最後の 1 枚は地面に着く音）
        if i >= 1 and i in st1: ev(st1[i], "koto", 0.10, "dom%d" % i)
        if i in st2 and i >= 1: ev(st2[i], "koto", 0.12, "dom%d" % i)
        DOMS.append(piv)
    ev(st1[N - 1] + PL.DOM_TF, "koto", 0.16, "dom%d" % (N - 1))
    t_flat = next(t for t, th in sim2 if th[1] >= 89.9); ev(t_flat, "koto", 0.14, "dom1")
    gx, gy = PL.dom_xy(PL.DOM_PULL); track("dom_gap", empty((gx, gy, 0.35)), 0.0)
    print("DOM_TIMES", round(st1[N - 1] + PL.DOM_TF, 2), round(t_flat, 2))
    return DOMS


def _emat(name, base, ecol, rough=0.6):
    """光らせる材質（1 つずつ別に作る。光は emit_set で時刻に打つ）"""
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(base); b.inputs["Roughness"].default_value = rough
    b.inputs["Emission Color"].default_value = srgb(ecol); b.inputs["Emission Strength"].default_value = 0.0
    return m


def _pin(name, x, col, t_show):
    """旗の印：細い白い棒（高さ PIN_H）の先に、色の旗（+x の向き）。root は地面。pop で出る"""
    root = empty((x, PL.R_PIN_Y, 0.0)); root.name = name
    cyl(_m("pin_pole", "#F4F1EA", rough=0.4), (0, 0, PL.PIN_H / 2), 0.028, PL.PIN_H, parent=root, verts=16)
    sphere(_m("pin_knob", "#F4F1EA", rough=0.4), (0, 0, PL.PIN_H + 0.02), 0.045, parent=root, seg=16)
    cube(_m("pin_flag_" + name, col, rough=0.5), (0.22, 0, PL.PIN_H - 0.15), (0.40, 0.025, 0.28), bevel=0.01, parent=root)
    cyl(_m("pin_foot", "#F4F1EA", rough=0.5), (0, 0, 0.012), 0.13, 0.024, parent=root, verts=24)
    pop(root, t_show, d=0.4)
    track(name + "_top", root, PL.PIN_H + 0.12)
    return root


def g_ruler():
    """6章：年の物さし（地面の紺の帯）・目もり・旗・「20年」の矢印・光の広がり。帯は左はし（今）から右へのびて出る"""
    L = PL.ryx(PL.R_Y1) - PL.RX0
    def t_at(x): return PL.T_RULER0 + max(0.0, min(1.0, (x - PL.RX0) / L)) * (PL.T_RULER1 - PL.T_RULER0)
    # 試しの絵：帯を空の親の下に付けて親の大きさを動かしたら、帯は初めから全部見えていた → 帯そのものの横の大きさと場所を動かす（左はしは今の所のまま）
    rb = cube(_m("ruler_body", "#2B3A67", rough=0.7), (PL.RX0 + L / 2, PL.RY, PL.R_TH / 2), (L, PL.R_W, PL.R_TH)); rb.name = "ruler"
    for t_, u_, ip in ((-100.0, 0.002, "CONSTANT"), (PL.T_RULER0, 0.002, "BEZIER"), (PL.T_RULER1, 1.0, "BEZIER")):
        key(rb, ("scale", 0), t_, L / 2 * u_, ip); key(rb, ("location", 0), t_, PL.RX0 + L / 2 * u_, ip)
    vis(rb, PL.T_RULER0)
    ev(PL.T_RULER0, "zoom_in", 0.16, "ruler_mid")
    tm = _m("ruler_tick", "#F4F1EA", rough=0.5)
    for yr in range(PL.R_Y0, PL.R_Y1 + 1):
        x = PL.ryx(yr); big = yr % 5 == 0; dec = yr % 10 == 0
        ln = PL.R_W * (0.95 if dec else (0.6 if big else 0.3)); y0 = PL.RY + PL.R_W / 2 - ln / 2 - 0.02
        if dec: y0 = PL.RY
        tk = cube(tm, (x, y0, PL.R_TH + 0.002), (0.07 if big else 0.035, ln, 0.004))
        vis(tk, t_at(x))
        if dec or yr == 2025: track("ylab_%d" % yr, empty((x, PL.R_LAB_Y, 0.0)), 0.0)
    track("ruler_mid", empty((PL.RX0 + L / 2, PL.RY, 0.0)), 0.0)
    # 光の広がり（帯の上のうすい板。地は帯と同じ紺で、光だけがのる）：橙＝2027 から右へ、うすくなる／青＝2047 のまわり
    for k in range(16):
        x0 = PL.ryx(2027) + k * PL.R_YR; g = 4.0 * (1 - k / 16) ** 1.3     # 試しの絵：1.8 では紺の上でうすい桃色にしか見えなかった
        m = _emat("spread_o%d" % k, "#2B3A67", "#FF8A1E")
        sp_ = plane(m, (x0 + PL.R_YR / 2, PL.RY, PL.R_TH + 0.0015), (PL.R_YR, PL.R_W * 0.92)); vis(sp_, PL.T_RULER1)   # 試しの絵：地の紺の板が、帯の出る前から見えていた
        t_ = PL.T_SPREAD27 + PL.T_SPREAD27_D * k / 16; emit_set(m, t_, 0.0); emit_set(m, t_ + 0.4, g)
    for k in range(-14, 18):
        x0 = PL.ryx(2047) + k * PL.R_YR; g = 3.2 * math.exp(-((k + 0.5) / 9.0) ** 2)
        m = _emat("spread_b%d" % (k + 14), "#2B3A67", "#4C8DFF")
        sp_ = plane(m, (x0 + PL.R_YR / 2, PL.RY, PL.R_TH + 0.003), (PL.R_YR, PL.R_W * 0.7)); vis(sp_, PL.T_RULER1)
        t_ = PL.T_SPREAD47 + PL.T_SPREAD47_D * abs(k + 0.5) / 22; emit_set(m, t_, 0.0); emit_set(m, t_ + 0.4, g)
    ev(PL.T_SPREAD27, "shimmer", 0.16, "ruler_mid"); ev(PL.T_SPREAD47, "shimmer", 0.16, "ruler_mid")
    # 旗
    p27 = _pin("pin27", PL.ryx(2027), "#F08A2E", PL.T_PIN27); ev(PL.T_PIN27 + 0.1, "thud", 0.22, "pin27_top")
    p47 = _pin("pin47", PL.ryx(2047), "#3F7FE0", PL.T_PIN47); ev(PL.T_PIN47 + 0.1, "thud", 0.22, "pin47_top")
    p60 = _pin("pin60", PL.ryx(2060), "#5E6672", PL.T_PIN60); ev(PL.T_PIN60 + 0.1, "thud", 0.16, "pin60_top")   # 試しの絵：うすい灰は空と同じ色で、旗が見えなかった
    key(p60, ("location", 0), PL.T_SLIDE60, PL.ryx(2060)); key(p60, ("location", 0), PL.T_SLIDE60 + PL.SLIDE60_D, PL.ryx(2047) + 0.32)
    ev(PL.T_SLIDE60, "slide", 0.2, "pin60_top")
    vis(p60, PL.T_PIN60, PL.T_PIN60_OFF)
    # 「20年」の矢印（帯の手前の地面）：まん中から左右へのびる
    am = _m("arrow20", "#FFFFFF", rough=0.5, emit=0.6)
    ar = empty(((PL.ryx(2027) + PL.ryx(2047)) / 2, PL.R_ARW_Y, 0.006)); ar.name = "arrow20"
    half = (PL.ryx(2047) - PL.ryx(2027)) / 2 - 0.1
    cube(am, (0, 0, 0), (2 * half - 0.4, 0.09, 0.008), parent=ar)
    for sg in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.2, radius2=0.0, depth=0.008, location=(sg * (half - 0.17), 0, 0))
        h_ = bpy.context.object; h_.data.materials.append(am); h_.parent = ar; h_.rotation_euler = (0, 0, R(0 if sg > 0 else 180))
    key(ar, "scale", -100.0, (0.001, 1, 1), "CONSTANT"); key(ar, "scale", PL.T_ARROW20, (0.001, 1, 1)); key(ar, "scale", PL.T_ARROW20 + 0.5, (1, 1, 1))
    vis(ar, PL.T_ARROW20)
    track("arrow20", ar, 0.0)
    return p27, p47, p60


def d_field(cl):
    """5章：朝の原っぱ（B と同じ所。台・塔 2〜7 本・黒い箱は建ったまま）・ドミノの列・まるロボ"""
    d_sky()
    world("#E9EEF2", 0.9)
    gm = noise_mat("d_grass", "#6EA34C", "#5A8E3E", scale=0.25, rough=0.9)
    plane(gm, (0, 60, 0), (1600, 1600))
    mm_ = _m("d_mount", "#8E9CCB", rough=0.95)
    rnd = random.Random(3)
    for k in range(14):
        a = R(-35 + 70 * k / 13 + rnd.uniform(-3, 3)); d = rnd.uniform(380, 520)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=rnd.uniform(60, 120), radius2=rnd.uniform(4, 15), depth=rnd.uniform(40, 90),
                                        location=(math.sin(a) * d, math.cos(a) * d + 40, 0.0))
        o = bpy.context.object; o.data.materials.append(mm_); o.scale.y = 0.6
    bpy.ops.object.light_add(type='SUN', rotation=(R(66), 0, R(-35))); su = bpy.context.object; su.data.color = (1.0, 0.9, 0.76); su.data.angle = R(3); su.data.energy = 4.2
    sm = tower_mat()
    cube(sm, (PL.DAI[0], PL.DAI[1], PL.DAI_SZ[2] / 2), PL.DAI_SZ, bevel=0.04)
    for k in range(2, 8):
        x, y, h, r = PL.TOWERS[k - 1]
        ob = cyl(sm, (x, y, h / 2), r, h, verts=8); bv = ob.modifiers.new("bev", "BEVEL"); bv.width = min(0.06, r * 0.08); bv.segments = 2
        cyl(sm, (0, 0, h / 2 + 0.04), r * 0.86, 0.08, verts=8, parent=ob)
        track("t%d_base" % k, empty((x, y, 0.0)), 0.6); track("t%d_top" % k, empty((x, y, h)), 0.0)
    black_box()
    g_ruler()
    D_ = dominoes()
    # ---- まるロボ
    def fc(p, q): return FACE(q[0] - p[0], q[1] - p[1])
    M = MaruR(PL.MD0, face=fc(PL.MD0, PL.dom_xy(3)), s=PL.MS); track("maru", M.body, 1.0); track("maru_top", M.body, 1.5)
    M.at(s("16-01") + 0.6, look=8); M.blink(s("16-01") + 1.6)
    M.at(s("16-02") + 0.2, look=-12); M.peer(wp("16-02", "1枚1枚") + 0.1, dur=1.4)        # 板の絵をのぞきこむ
    M.at(wp("16-03", "研究が") - 0.6, face=fc(PL.MD0, PL.dom_xy(1)), look=-8)            # 言う板の方へ向く
    M.at(wp("16-03", "機械が") - 0.5, face=fc(PL.MD0, PL.dom_xy(4)))
    M.at(wp("16-04", "だれも") - 0.5, face=fc(PL.MD0, PL.dom_xy(7)), look=0)
    M.walk(PL.T_DMOVE0, PL.T_DMOVE1, PL.MD_P)                                            # 列の頭のうしろ（押す所）へ
    M.at(PL.T_DMOVE1 + 2.45, face=fc(PL.MD_P, PL.dom_xy(1)))   # 着いてから向き直る（約 2.4 秒）
    M.push(PL.T_PUSH1 - 0.12, d=0.3); ev(PL.T_PUSH1 - 0.05, "push", 0.3, "maru_c")
    M.at(PL.T_PUSH1 + 0.7, look=10); M.at(s("16-08") + 0.3, look=14)
    M.blink(s("17-01") + 0.2)   # 予定の遅れ：うなずくと、3 枚目へ歩きだすのが 1.8 秒おくれた → うなずかない
    fq = FACE(-PL.DOM_L[0], -PL.DOM_L[1])
    # 当たりの道具：押す所から 3 枚目の左へまっすぐ歩くと、1・2 枚目を突き抜けた → 横へ跳んで列の左へ出てから、列にそって前へ歩く（向きは変えない）
    M.hopto(PL.T_QWALK0 + 0.9, PL.dom_xy(0, -0.8, 0.95) + (0.0,))
    M.walk(PL.T_QWALK0 + 1.2, PL.T_QWALK1, PL.MD_Q); M.at(PL.T_QWALK1 + 1.8, face=fq)
    gx, gy = PL.dom_xy(PL.DOM_PULL); off = (gx + PL.DOM_U[0] * PL.DOM_TH / 2 - PL.MD_Q[0], gy + PL.DOM_U[1] * PL.DOM_TH / 2 - PL.MD_Q[1])
    M.at(PL.T_PULL0 - 0.5, look=-14)
    M.follow(D_[PL.DOM_PULL], PL.T_PULL0, PL.T_PULL1, off); M.backstep(PL.T_PULL0, PL.DOM_PULL_D, step=0.30, sw=0.26)   # そっと：くわえたまま、横へ小さく下がる
    ev(PL.T_PULL0 + 0.1, "slide", 0.2, "dom%d" % PL.DOM_PULL)
    qb = PL.dom_xy(PL.DOM_PULL, 0.0, 0.86 + PL.DOM_PULL_D)
    w_ = PL.dom_xy(0, -0.6, 1.1)
    M.at(PL.T_PULL1 + 1.7, face=fc(PL.MD_P, PL.dom_xy(1)), look=0)                    # 押す向きへ向き直ってから、横へ跳んでもどる
    M.path([w_ + (0.0,), PL.MD_P], [PL.T_PUSH2 - 2.4, PL.T_PUSH2 - 1.3], silent=False)
    M.push(PL.T_PUSH2 - 0.12, d=0.3); ev(PL.T_PUSH2 - 0.05, "push", 0.3, "maru_c")
    M.surprise(PL.T_PUSH2 + 0.9); M.hops(PL.T_PUSH2 + 3.2, n=2, height=0.14)          # 止まった！ → うれしそうに跳ねる（予定の遅れ：17-06 の頭からでは、跳ねるのが次のカットにはみ出した）
    M.at(s("17-07") + 0.3, look=18)                                                       # 上の 2D の絵を見上げる
    fl_ = FACE(PL.DOM_L[0], PL.DOM_L[1])
    M.at(s("17-08") + 1.8, face=fl_, look=10)                                             # 左（カメラの方）へ向き直る
    M.nod(s("17-09") + 0.6, n=1)
    M.at(wp("17-10", "危ない"), face=fl_ - 28, look=14); M.at(s("17-10a") + 0.3, face=fl_, look=18)
    M.at(s("17-11") + 0.3, face=fl_ + 28, look=14); M.at(s("17-11") + 1.3, face=fl_ - 28); M.tilt(s("17-11") + 2.6, 18, d=0.35); M.tilt(e("17-11") + 0.3, 0, d=0.3)
    # ---- 6章 S18〜S19（絵コンテ_v2.md の 6章の表）：年の物さしの上を歩く。カメラは南（−y）から＝face 0 がカメラの方
    f0 = 0.0
    M.at(s("18-01") + 0.2, face=FACE(-0.45, -1), look=6); M.tilt(s("18-01") + 1.4, 14, d=0.35); M.tilt(e("18-01") + 0.2, 0, d=0.3)
    M.walk(PL.T_ON0, e("18-02") + 0.2, PL.M_ON)                                          # 物さしの左はし（今）へ
    M.walk(PL.T_27WALK0, PL.T_27WALK1, PL.M_27)                                          # 帯の上を 2027 へ
    M.at(PL.T_PIN27 + 1.4, face=FACE(-0.7, -1), look=22)                                # 左の旗を見上げる
    M.at(wp("18-04", "冒頭") + 0.2, face=FACE(-0.5, -1), look=24)                              # 左上の紙を見上げる
    M.peer(s("18-05") + 0.2, dur=1.4)
    M.nod(wp("18-06", "真ん中") + 0.3, n=1)
    M.tilt(s("18-07") + 0.9, 16, d=0.35); M.tilt(e("18-07") + 0.2, 0, d=0.3)
    M.at(s("18-08") + 0.3, face=f0, look=22)
    M.at(wp("18-09", "おくれる") + 0.1, face=f0 - 22); M.at(wp("18-09", "早く") + 0.1, face=f0 + 22)   # 絵の右（おくれる）→ 左（早い）を目で追う（画面の右＝まるロボの左）
    M.at(s("18-10") + 0.3, face=f0); M.nod(wp("18-10", "少しあと") + 0.2, n=1)
    M.at(s("18-11") + 0.4, face=FACE(1, -0.6), look=-4)                                  # 右の橙の広がりを見る
    M.at(s("19-01") + 0.3, face=FACE(1, -0.3), look=8)                                   # 右（先）を向く
    M.at(s("19-02") + 0.3, face=f0, look=22); M.nod(s("19-04") + 1.0, n=1)
    M.at(e("19-04") + 0.1, face=FACE(1, -0.2), look=6)                                   # 予定の遅れ：19-05 の頭からでは 1.4 秒おくれた
    M.walk(PL.T_47WALK0, PL.T_47WALK1, PL.M_47)                                          # 2047 へ（遠い）
    M.at(PL.T_PIN60 + 0.3, look=10); M.surprise(PL.T_SLIDE60 + PL.SLIDE60_D + 0.1)
    M.tilt(s("19-08") + 1.0, 16, d=0.35); M.tilt(e("19-08") + 0.1, 0, d=0.3)             # 予定の遅れ：驚く動きのあとの向き直りが 2 秒おくれた → 向きは変えず、首だけかしげる
    M.at(s("19-09") + 0.3, face=f0 - 25, look=22)                                       # 左の札（画面の左＝まるロボの右…カメラから見て左）
    M.at(s("19-10") + 0.3, face=f0 + 25, look=22); M.confused(wp("19-10", "34年後") + 0.4)
    M.at(wp("19-10a", "聞き方") , face=f0, look=20)                                    # 予定の遅れ：目をくるくる（3.7 秒）のあとに向き直る
    M.surprise(wp("19-11", "2倍") + 0.1)
    M.nod(e("19-12") - 0.8, n=1)
    M.at(s("19-13") + 0.3, face=f0 - 10, look=4); M.tilt(s("19-13") + 1.6, 18, d=0.35)
    return M


# ======================================================================== カット割り：(名前, 舞台, 切り替わる時刻, カメラ, 親)
#   原っぱのまるロボ（1.0 倍）からは 1.6 m 以上（camdist.py）。顔の見える側から。同じ絵を 8 秒以上続けない
def DX(i, along, side, z): return PL.dom_xy(i, along, side) + (z,)


PH = Vector(PL.PHONE); FA = Vector(PL.FAC)
T2 = PL.TOWERS[1]; T3 = PL.TOWERS[2]; T4 = PL.TOWERS[3]; T5 = PL.TOWERS[4]; T6 = PL.TOWERS[5]; T7 = PL.TOWERS[6]
CUTS = [
    # ---- 冒頭 E：暗い所のスマホ
    ("E01", b_phone, 0.0, C((0.55, -1.7, 1.15), (0.0, 0.0, 1.0), 40, (0.45, -1.45, 1.1), None, None, 8.0), "E"),
    ("E01b", b_phone, s("01-02"), C((0.0, -2.2, 1.25), (0.0, 0.0, 1.15), 35, (0.0, -2.1, 1.25)), "E"),
    ("E01c", b_phone, s("01-03"), CA(PL.T_INTO0, PL.T_INTO1, (0.0, -2.0, 1.05), (0.0, 0.0, 1.0), 35, (0.02, -0.25, 1.0), (0.0, 0.0, 1.0), 35, clip=0.01), "E"),
    ("E01d", b_phone, PL.T_INTO1 - 0.05, C((FA.x + 1.4, FA.y - 4.6, FA.z + 3.2), (FA.x + 1.4, FA.y, FA.z + 0.2), 30, (FA.x + 1.6, FA.y - 4.4, FA.z + 3.1)), "E"),
    ("E01e", b_phone, s("01-04"), C((FA.x + 2.2, FA.y - 4.5, FA.z + 2.0), (FA.x + 2.6, FA.y, FA.z + 0.2), 30, (FA.x + 2.9, FA.y - 4.4, FA.z + 2.0)), "E"),
    ("E01f", b_phone, s("01-05"), CA(PL.T_OUT0, PL.T_OUT1, (FA.x + 4.0, FA.y - 5.0, FA.z + 2.6), (FA.x + 4.6, FA.y, FA.z + 0.2), 28, (FA.x + 4.0, FA.y - 14.0, FA.z + 6.0), (FA.x + 4.6, FA.y, FA.z + 0.2), 28), "E"),
    ("E01g", b_phone, PL.T_OUT1 - 0.05, C((0.0, -2.6, 1.35), (0.0, 0.0, 1.25), 35, (0.0, -2.4, 1.32)), "E"),
    ("E02", b_phone, s("02-01") - 0.1, C((-0.2, -3.0, 1.2), (0.0, 0.0, 1.2), 35, (-0.15, -2.8, 1.2)), "E"),
    ("E02b", b_phone, s("02-02"), CA(PL.T_FAST0, PL.T_FAST0 + 4.2, (FA.x + 1.2, FA.y - 6.0, FA.z + 2.2), (FA.x + 1.5, FA.y - 2.0, FA.z + 0.3), 30, (FA.x + 7.5, FA.y - 7.8, FA.z + 3.0), (FA.x + 7.5, FA.y - 2.0, FA.z + 0.3), 28), "E"),   # v1 のコメント：塔の影をやめ、工場の 2 列目の組み立てがだんだん速くなる
    ("E02c", b_phone, s("02-03"), C((0.35, -1.6, 1.05), (0.0, 0.0, 1.0), 38), "E"),
    ("E02d", b_phone, s("02-04"), C((-0.3, -2.9, 1.15), (-0.1, 0.0, 1.1), 35), "E"),
    ("E03", b_phone, s("03-01"), C((-0.3, -2.9, 1.15), (-0.1, 0.0, 1.1), 35, (-0.25, -2.75, 1.15)), "E"),
    # 確認役（v1e）：まるロボが画面の下の端で切れ、字幕が目にかかった・跳びこむ所が見えなかった → 引いて、まるロボの足もとまで入れる
    ("E03b", b_phone_maru, s("03-04") - 0.5, C((-0.45, -2.5, 0.75), (0.2, -0.2, 0.55), 26), "E"),
    ("E03c", b_phone_maru, s("03-05"), C((1.2, -2.3, 0.7), (0.15, -0.1, 0.6), 26), "E"),
    # ---- 1章 B：原っぱ
    ("B04", b_field, PL.T_ENTER, C((4.5, -11.0, 2.6), (0.0, 2.0, 2.0), 24, (4.2, -10.4, 2.5)), "B"),
    ("B04b", b_field, s("04-02"), C((-0.8, -4.6, 1.05), (-0.8, 0.3, 0.75), 35, (-0.75, -4.4, 1.05)), "B"),
    ("B04c", b_field, s("04-03"), C((0.6, -4.5, 1.0), (2.2, 6.0, 2.0), 20), "B"),   # 確認役（v1e）：透けた塔がまるロボの真後ろで隠れた → まるロボと塔の間をあける
    ("B04d", b_field, s("04-04a"), C((-2.5, -2.6, 2.0), (-1.2, 0.45, 1.05), 29), "B"),   # 点検：まるロボが画面いっぱい → レンズを広く
    ("B04e", b_field, s("04-06"), C((0.6, -3.2, 1.2), (-0.9, 0.2, 0.6), 25), "B"),   # 点検：まるロボが画面いっぱい → レンズを広く
    ("B04f", b_field, s("04-09"), C((1.3, -3.6, 1.15), (0.2, 0.05, 0.85), 29), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B05", b_field, s("05-01"), C((1.2, -7.5, 1.3), (-0.4, 1.0, 3.2), 24), "B"),
    ("B05b", b_field, PL.T_SNOW0 - 0.1, CA(PL.T_SNOW0, PL.T_SNOW1, (-1.5, -6.5, 1.4), (-1.6, -1.5, 0.5), 30, (-6.5, -9.0, 2.0), (-9.5, -3.2, 0.8), 30), "B"),
    ("B05c", b_field, s("05-07"), C((1.2, -7.5, 1.3), (-1.4, 1.0, 2.2), 24), "B"),   # 下書き v1f：まるロボが字幕の下に入った → 少し下を向ける
    ("B05d", b_field, s("05-09"), C((2.6, 2.2, 1.3), (-0.9, -0.6, 0.6), 25), "B"),   # v2：まるロボが台の前を横切り、札「×1」に 2 秒かかった（v1 は札をよけて跳ばせていた）→ 台の右うしろから。まるロボは左から歩いて来て、札は台の右
    # ---- 2章 B
    ("B06", b_field, s("06-01"), C((-0.2, -3.4, 1.9), (-1.35, 0.55, 1.35), 25, (-0.15, -3.2, 1.85)), "B"),   # 点検：まるロボが画面いっぱい → レンズを広く
    ("B06b", b_field, s("06-03"), C((-1.9, -2.3, 2.0), (-1.35, 0.55, 1.35), 45), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B06c", b_field, s("06-07"), C((-0.2, -3.6, 1.8), (-1.2, 0.5, 1.2), 30), "B"),
    ("B06d", b_field, s("06-08"), C((1.2, -3.0, 0.8), (-0.7, 0.0, 0.4), 25), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B06e", b_field, s("06-09"), C((-0.8, -4.6, 1.05), (-0.8, 0.3, 0.75), 35), "B"),
    ("B07", b_field, s("07-01"), C((-3.2, -6.0, 1.6), (2.4, 4.0, 1.2), 26, (-3.0, -5.8, 1.6)), "B"),
    ("B07b", b_field, s("07-03") - 1.2, C((0.6, -3.6, 1.0), (2.6, 4.2, 1.6), 26), "B"),   # 下書き v1：建つ塔がまるロボの体のうしろに隠れた
    ("B07c", b_field, s("07-03a"), C((4.6, 0.6, 1.8), (1.6, 2.6, 0.7), 30), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B07d", b_field, s("07-04"), C((4.8, 0.4, 1.4), (2.6, 3.6, 0.8), 32), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B07e", b_field, s("07-06"), C((1.5, -3.6, 0.8), (1.0, 6.5, 2.4), 22), "B"),   # 点検：本を取りに走るまるロボがカメラの横 2 m を通った
    ("B07f", b_field, s("07-07"), CA(PL.T_BOOK0, PL.T_BOOK0 + 6.5, (-1.6, -4.6, 1.2), (-1.5, -0.3, 0.6), 30, (1.8, -4.2, 1.2), (0.6, -0.4, 0.4), 32), "B"),
    ("B08", b_field, s("08-01"), C((2.6, -3.2, 1.1), (0.8, -0.5, 0.5), 27), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B08b", b_field, s("08-02") - 1.2, C((4.0, -6.0, 1.6), (5.0, 8.0, 3.0), 22), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B08c", b_field, s("08-05"), C((7.4, 3.6, 2.8), (3.4, 7.2, 0.6), 30), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B08d", b_field, s("08-05a"), C((4.9, 5.0, 1.7), (3.25, 6.35, 0.85), 34), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B08e", b_field, s("08-06"), C((1.6, 9.8, 2.4), (3.3, 7.0, 0.6), 30), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B08f", b_field, s("08-07") - 0.1, C((2.8, -3.4, 1.1), (1.5, 1.0, 0.8), 30), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B08g", b_field, s("08-08") - 1.2, C((19.6, -3.4, 3.0), (4.5, 7.0, 3.5), 26), "B"),   # 確認役（v1e）：塔の並びを正面から撮り、4 本が重なって数えられなかった → 横から、4 本が並んで見える引き
    ("B08h", b_field, s("08-10"), CA(s("08-10"), e("08-11") + 0.5, (T4[0] + 0.8, T4[1] - 9.8, 3.2), (T4[0], T4[1], 1.0), 26, (T4[0] + 16.0, T4[1] - 26.0, 14.0), (T4[0] + 10.0, T4[1] + 40.0, 0.0), 24), "B"),
    ("B08i", b_field, s("08-12"), C((T4[0] + 16.0, T4[1] - 26.0, 14.0), (T4[0] + 10.0, T4[1] + 40.0, 0.0), 24), "B"),
    ("B08j", b_field, s("08-13a"), C((-4.0, -16.0, 4.0), (5.0, 9.0, 3.5), 22), "B"),
    ("B08k", b_field, s("08-14"), C((2.1, -3.2, 1.1), (0.95, -0.35, 0.35), 26), "B"),   # 確認役（v1e）：本が画面の端で小さく、何か分からなかった → 本とまるロボの間をねらう寄り
    ("B09", b_field, s("09-01"), C((-3.0, -14.0, 2.5), (5.0, 9.0, 5.0), 22, (-2.8, -13.4, 2.5)), "B"),
    ("B09b", b_field, s("09-03") - 1.2, C((-1.5, -4.5, 0.6), (16.5, 21.0, 9.0), 20), "B"),   # 試しの絵で置き直した
    # 点検（下書き v1d）：塔の胴から上まで 0.3 秒で上がり、目で追えなかった → はじめから塔の上を遠くから見て、2.6 秒かけて近づく
    ("B09c", b_field, s("09-04"), CA(s("09-04") + 0.2, s("09-04") + 2.8, (T5[0] - 7.0, T5[1] - 10.0, T5[2] - 1.0), (T5[0], T5[1], T5[2] - 0.6), 26, (T5[0] - 2.6, T5[1] - 3.4, T5[2] + 1.6), (T5[0], T5[1], T5[2] + 0.2), 30), "B"),
    ("B09d", b_field, s("09-06"), C((16.5, 15.2, 1.6), (14.2, 20.2, 1.0), 24), "B"),   # 確認役（v1e）：ふもとが字幕の下で「×10」が出なかった → 下を入れる
    ("B09e", b_field, s("09-08"), C((-4.0, -16.0, 3.0), (6.0, 12.0, 8.0), 22), "B"),
    ("B09f", b_field, s("09-10"), C((8.6, 22.6, 1.8), (11.3, 19.4, 0.9), 30), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B09g", b_field, s("09-11") - 0.2, C((-1.18, -3.04, 0.5), (6.0, 18.0, 9.5), 18), "B"),   # 確認役（v1e）：まるロボの頭が映らなかった → 表どおり、まるロボの真後ろ下から（頭が手前の下）
    # ---- 8 秒をこえないように足したカット（文の頭で切る）
    ("E01d2", b_phone, s("01-03a"), C((FA.x - 1.4, FA.y - 2.2, FA.z + 0.8), (FA.x + 1.0, FA.y, FA.z + 0.3), 30), "E"),
    ("E01g2", b_phone, s("01-06"), C((-0.7, -2.3, 1.0), (0.0, 0.0, 1.2), 35, (-0.62, -2.2, 1.02)), "E"),
    ("E01g3", b_phone, s("01-07"), C((0.25, -2.0, 1.45), (0.0, 0.0, 1.25), 38), "E"),
    ("E01g4", b_phone, s("01-08"), C((0.6, -3.1, 1.2), (0.0, 0.0, 1.15), 32, (0.5, -2.9, 1.2)), "E"),
    ("E02e", b_phone, s("02-05"), C((0.45, -1.9, 1.3), (-0.05, 0.0, 1.1), 40), "E"),
    ("E03a2", b_phone, s("03-02"), C((0.5, -3.0, 0.95), (0.0, 0.0, 1.05), 33), "E"),
    ("E03a3", b_phone, s("03-03"), C((-0.55, -2.5, 1.35), (0.0, 0.0, 1.1), 36), "E"),
    ("B04c2", b_field, s("04-04"), C((1.6, -2.8, 0.8), (1.5, 10.0, 4.5), 20), "B"),   # 確認役（v1e）：まるロボの真後ろで塔が隠れた → まるロボの右うしろの目の高さから
    ("B04d2", b_field, s("04-05"), C((-2.6, -3.0, 1.6), (-1.0, 0.4, 1.0), 32), "B"),
    ("B04e2", b_field, s("04-07"), C((0.9, -3.6, 0.9), (-0.6, 0.0, 0.4), 28), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B04e3", b_field, s("04-08"), C((-2.2, -2.8, 1.1), (-0.7, 0.1, 0.6), 30), "B"),
    ("B05a2", b_field, s("05-02"), C((-2.6, -6.5, 0.9), (0.2, 1.0, 3.4), 24), "B"),
    ("B05a3", b_field, s("05-03"), C((1.6, -3.6, 0.5), (0.0, 0.3, 1.4), 26), "B"),   # 試しの絵で置き直した
    ("B05a4", b_field, s("05-04"), C((1.0, -3.4, 1.2), (0.2, 0.05, 0.9), 28), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B05b2", b_field, s("05-06"), C((1.2, -2.0, 1.7), (-10.0, -2.8, 0.8), 26), "B"),   # 確認役（v1e）：雪玉が手前へ来て画面をふさいだ → うしろから、遠ざかる雪玉を見る（表「坂の下へ遠ざかる」）
    ("B05c2", b_field, s("05-08"), C((-6.2, -6.0, 0.6), (-2.0, 1.0, 2.0), 24), "B"),   # 下書き v1f：まるロボが字幕の下に入った → 少し下を向ける
    ("B06a2", b_field, s("06-02"), C((-2.6, -2.4, 1.6), (-1.0, 0.5, 1.2), 28), "B"),   # 点検：まるロボが画面いっぱい → レンズを広く
    ("B06b2", b_field, s("06-04"), C((-1.35, -2.4, 2.3), (-1.35, 0.55, 1.4), 32), "B"),
    ("B06b3", b_field, s("06-05") - 0.6, C((-2.3, -1.9, 1.75), (-1.1, 0.55, 1.35), 45), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B07a2", b_field, s("07-02"), C((-1.6, -3.0, 1.0), (2.6, 4.2, 0.6), 26), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B07d2", b_field, s("07-05"), C((4.6, 1.6, 1.6), (2.6, 4.2, 1.4), 30), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B08b2", b_field, s("08-03"), C((10.5, 3.0, 1.6), (5.6, 8.0, 1.6), 26), "B"),   # 試しの絵で置き直した
    ("B08b3", b_field, s("08-04"), C((3.8, -4.0, 1.4), (5.6, 8.6, 3.0), 24), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B08g2", b_field, s("08-09"), C((-5.0, -14.0, 3.4), (5.5, 10.0, 6.0), 22), "B"),
    ("B08i2", b_field, s("08-13"), C((7.0, 1.0, 5.0), (20.0, 45.0, 0.0), 24), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B09a2", b_field, s("09-02"), C((2.6, -3.2, 1.0), (0.55, -0.35, 0.8), 28), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B09c2", b_field, s("09-05"), C((T5[0] + 2.4, T5[1] - 2.8, T5[2] + 1.4), (T5[0] - 0.2, T5[1] - 0.2, T5[2] + 0.2), 30), "B"),
    ("B09d2", b_field, s("09-07"), C((17.8, 13.5, 2.2), (14.2, 21.0, 6.0), 24), "B"),   # カメラの点検（--camcheck）で置き直した
    ("B09d3", b_field, wp("09-07", "1年かかる"), C((T5[0] - 3.2, T5[1] - 5.0, 1.0), (T5[0] - 0.4, T5[1] - 0.9, 1.4), 28), "B"),
    ("B09e2", b_field, s("09-09"), C((2.4, -6.0, 1.4), (6.0, 10.0, 6.0), 24), "B"),
    ("B09f2", b_field, s("09-10a"), C((T5[0] - 1.0, T5[1] - 6.6, 1.0), (T5[0] - 2.4, T5[1] - 1.5, 0.6), 28), "B"),
    # ---- 3章 S10・S11（絵コンテ_v2.md の 3章の表）
    ("B10", b_field, s("10-01") - 0.1, CA(s("10-01") + 0.2, e("10-01") + 0.3, (-7.0, -15.0, 3.2), (20.0, 24.0, 6.0), 16, (-6.0, -13.5, 2.6), (20.0, 24.0, 6.0), 16), "B"),   # v4 のコメントで土ぼこりをやめた → まるロボのうしろから塔の並びを引いて見せ、上に 2D の時間の線（間かくが短くなる）
    ("B10b", b_field, s("10-02") - 0.1, C((-2.0, -10.5, 0.8), (20.0, 24.0, 8.0), 14), "B"),
    ("B10c", b_field, s("10-03") - 0.1, C((T6[0] - 5.5, T6[1] - 8.0, 2.2), (T6[0], T6[1], 1.2), 26), "B"),
    ("B10c2", b_field, s("10-04"), C((T6[0] - 7.0, T6[1] - 9.0, 1.2), (T6[0], T6[1], 30.0), 18, (T6[0] - 9.5, T6[1] - 6.5, 1.2)), "B"),   # 8 秒止まった絵にしない（ゆっくり回る）
    ("B10d", b_field, s("10-05") - 0.1, C((-3.0, -6.0, 0.5), (18.0, 25.0, 15.0), 11, (-2.2, -5.0, 0.5)), "B"),   # 確認役：まるロボがほぼ映らず驚きが見えなかった → まるロボを手前に（計算で置いた）。v5：10-05 の時間の線が消えてから 7 本目が建つので、「札は、50倍」までこのカットで（前の B10e をやめ、ゆっくり寄る）。点検：上の時間の線がまるロボの頭を隠した → 見る所を上げ、まるロボを下へ
    ("B10e2", b_field, e("10-06") + 1.25, C((T7[0] + 12.0, T7[1] + 6.0, 1.5), (T7[0], T7[1], 55.0), 16), "B"),   # 確認役：手前の 6 本目がななめの棒に見えた → 塔の反対側から   # v5：まるロボが「50倍。」のあとに跳ねるのを見せるため、前のカットを 0.65 秒のばした
    ("B10e3", b_field, wp("10-07", "研究の速さ") - 0.1, C((110.0, 10.0, 30.0), (T7[0], T7[1], 75.0), 24, (108.0, 12.0, 32.0)), "B"),   # 確認役：同じ見上げの絵が 8 秒 → 「研究の速さが」から、雲を抜ける 7 本目を遠くから
    ("B10f", b_field, s("10-08"), C((34.0, 22.0, 0.6), (38.0, 43.0, 2.0), 22), "B"),   # 自分の点検：左の冒頭の比べの札が「×50」を隠した → 7 本目の足もとを右（x 約 1030）へ
    ("B10g", b_field, s("10-09"), CA(s("10-09") + 0.2, e("10-09"), (40.0, 25.0, 2.0), (T7[0], T7[1], 60.0), 18, (41.0, 24.0, 2.0), (T7[0], T7[1], 100.0), 18), "B"),
    ("B10h", b_field, s("10-10"), CA(s("10-10") + 0.2, s("10-10") + 3.0, (25.0, -12.0, 18.0), (40.0, 60.0, 0.0), 24, (-25.0, -5.0, 45.0), (-15.0, 125.0, 0.0), 22), "B"),   # 自分の点検・確認役：30 万体の広がりが塔のかげ・地平線で見えなかった → 塔の入らない左の空へ上がり、20 万体のはしの向こうへ広がる明るい列を上から
    ("B10i", b_field, s("10-12"), C((-30.0, -40.0, 45.0), (40.0, 70.0, 0.0), 20), "B"),
    ("B10j", b_field, s("10-12a"), C((97.0, -60.0, 30.0), (26.0, 23.0, 40.0), 24, (100.0, -64.0, 31.0)), "B"),
    ("B10k", b_field, s("10-12c"), C((-6.0, -10.0, 0.7), (12.0, 18.0, 6.0), 14, (-5.6, -9.4, 0.75)), "B"),   # 試しの絵：まるロボが字幕の帯に入った → 計算で置き直した
    ("B10l", b_field, s("10-13"), CA(s("10-13") + 0.1, e("10-13") + 0.3, (-5.0, -8.0, 1.0), (10.0, 15.0, 5.0), 18, (-60.0, -80.0, 30.0), (12.0, 28.0, 22.0), 14), "B"),
    ("B11", b_field, s("11-01") - 0.1, CA(s("11-01"), s("11-01") + 1.8, (-60.0, -80.0, 30.0), (12.0, 28.0, 22.0), 14, (47.0, 32.0, 2.0), (50.0, 40.5, 1.6), 28), "B"),
    ("B11b", b_field, s("11-02") - 0.1, C((45.5, 30.0, 2.2), (48.5, 38.5, 1.0), 22), "B"),
    ("B11b2", b_field, wp("11-02", "人は") - 0.1, C((53.6, 38.8, 1.0), (49.9, 37.3, 0.9), 22), "B"),   # 確認役：箱の正面の同じ絵が 9 秒・背中しか見えなかった → 「人は」から、箱の横からまるロボの顔（足が字幕にかからない近さ。計算で置いた）
    ("B11c", b_field, s("11-03"), C((48.0, 33.0, 2.1), (50.0, 39.5, 1.0), 24), "B"),
    ("C11", b_box, s("11-04") - 0.15, C((402.7, -2.6, 1.5), (403.3, -5.0, 0.9), 24), "C"),
    ("C11b", b_box, s("11-05") - 0.1, C((399.3, -6.55, 0.5), (405.5, 0.0, 1.5), 14), "C"),   # 確認役：まるロボが右のはしで切れた → 少し右を向ける
    ("C11c", b_box, s("11-06") - 0.1, C((406.2, -6.7, 1.6), (404.5, -2.9, 0.2), 14), "C"),   # 確認役：うしろからで目のライトが見えなかった → 横前から、まるロボと照らしたかべ
    ("C11d", b_box, s("11-06a") - 0.1, C((400.5, -1.4, 0.5), (402.5, -6.0, 1.35), 22, (400.7, -1.2, 0.55)), "C"),
    ("C11e", b_box, s("11-07") - 0.1, C((406.5, -1.4, 0.5), (404.5, -6.0, 1.35), 22, (406.3, -1.2, 0.55)), "C"),
    ("C11f", b_box, s("11-08") - 0.1, C((400.2, -0.8, 0.6), (402.6, -6.0, 1.55), 22, (400.4, -0.6, 0.65)), "C"),
    ("C11g", b_box, s("11-09") - 0.1, C((406.8, -0.8, 0.6), (404.4, -6.0, 1.55), 22, (406.6, -0.6, 0.65)), "C"),
    ("B11g", b_field, s("11-10") - 0.1, C((70.0, 44.0, 1.2), (49.0, 41.0, 7.0), 14, (62.0, 43.0, 1.4)), "B"),   # 入口の見えない右うしろから。確認役：止まった絵 7 秒 → 箱へゆっくり寄る
    ("B11h", b_field, s("11-11") - 0.1, C((53.0, 33.2, 1.9), (50.0, 38.6, 0.9), 24), "B"),
    # ---- 4章 S12〜S14（絵コンテ_v2.md の 4章の表）。A＝まるロボの部屋（a_room）
    ("B12", b_field, s("12-01") - 0.1, CA(s("12-01") - 0.1, wp("12-01", "身近な所"), (53.0, 33.2, 1.9), (50.0, 38.6, 1.0), 24, (62.0, 18.0, 7.0), (50.0, 42.0, 9.0), 22), "B"),   # 黒い箱の外の引き → 重ねて部屋へ
    ("A12", a_room, wp("12-01", "身近な所") - 0.3, C((2.6, -2.9, 1.9), (-0.6, 1.3, 0.85), 22, (2.4, -2.7, 1.85)), "A"),
    ("A12b", a_room, s("12-01a"), C((2.2, -2.4, 1.6), (-0.7, 1.4, 0.8), 20, (1.7, -2.6, 1.6)), "A"),
    ("A12c", a_room, s("12-02"), C((1.15, -1.1, 1.45), (0.4, 1.7, 0.95), 26), "A"),   # 点検（cover_check）：右上の語り手の吹き出しが、アンテナの先にかかった → まるロボを左に寄せる（計算で置いた）
    ("A12d", a_room, s("12-03"), C((1.6, -2.0, 1.7), (-0.6, 1.2, 0.95), 22), "A"),
    ("A12e", a_room, s("12-05"), C((2.2, -2.4, 1.6), (-0.7, 1.4, 0.8), 20), "A"),
    ("A12f", a_room, s("12-06"), C((0.95, -1.15, 1.05), (-0.62, 1.32, 0.8), 28), "A"),   # 試しの絵：近すぎて目だけになった → 引く
    ("A12g", a_room, s("12-07"), CA(s("12-07") + 0.2, e("12-07"), (0.95, -1.15, 1.05), (-0.62, 1.32, 0.8), 28, (2.3, -2.5, 1.7), (-0.6, 1.3, 0.85), 22), "A"),
    # 試しの絵：左から撮ると、手前のゴミ箱がまるロボを隠した。点検（cover_check）：上の 2D の図がアンテナの先にかかった
    #   → 図（上 355 まで）と 2 行の字幕（下 590 から）の間に、まるロボ全体（アンテナの先〜足）が入るカメラを計算で 3 つ選び、交互に使う（右の引き・右の横・右の斜め）。点検：足の先が 603 で 2 行の字幕にかかった → 585 まで
    ("A13", a_room, s("13-01"), C((3.3, -3.0, 0.8), (-0.32, 1.62, 2.0), 18, (3.15, -2.8, 0.82)), "A"),
    ("A13b", a_room, s("13-02"), C((1.0, -1.3, 1.25), (-0.6, 0.7, 0.55), 26), "A"),
    ("A13c", a_room, s("13-03"), C((5.1, -0.3, 1.2), (-0.32, 1.62, 2.0), 18, (4.95, -0.25, 1.2)), "A"),
    ("A13d", a_room, s("13-05"), C((4.8, -3.3, 1.0), (-0.32, 1.62, 2.0), 22, (4.6, -3.1, 1.0)), "A"),
    ("A13e", a_room, s("13-06"), C((3.3, -3.0, 0.8), (-0.32, 1.62, 2.0), 18, (3.15, -2.8, 0.82)), "A"),
    # v6 のコメント（13-06a〜「分かりにくい」）：13-06a〜13-11 は部屋の右で、人の形と小さなロボ（AI）が演じる（ユーザーの選択「部屋のたとえを 3D で続ける」）
    ("A13f", a_room, s("13-06a") - 0.1, C((2.3, -1.9, 1.35), (3.1, 1.3, 0.6), 24, (2.35, -1.8, 1.35)), "A"),   # 計算で置いた：ロボ（左）・人（右）・台・棒の板が入る（試しの絵：人の前からでは、人が手前で大きくロボを隠した）
    ("A13g", a_room, s("13-07"), C((1.0, -3.6, 1.5), (0.9, 1.0, 0.7), 20, (1.1, -3.4, 1.5)), "A"),   # ロボ・ゴミ箱・まるロボが入る引き
    ("A13g2", a_room, s("13-08"), C((1.6, -1.0, 1.7), (2.9, 1.3, 0.45), 26, (1.65, -0.95, 1.7)), "A"),   # 左前の上から：ロボのうしろのかけら（左）と、前の人（右）。v7 の点検：遠くてかけらが小さかった → 寄せて見下ろす（かけらは y 510〜540、字幕の上）
    ("A13h", a_room, s("13-08a"), C((2.3, -1.9, 1.35), (3.1, 1.3, 0.6), 24, (2.35, -1.8, 1.35)), "A"),
    ("A13h2", a_room, s("13-08b"), C((1.6, -1.0, 1.7), (2.9, 1.3, 0.45), 26, (1.65, -0.95, 1.7)), "A"),
    ("A13h3", a_room, s("13-08c"), C((3.3, -3.0, 0.8), (-0.32, 1.62, 2.0), 18, (3.15, -2.8, 0.82)), "A"),
    ("A13i", a_room, s("13-09"), C((2.3, -1.9, 1.35), (3.1, 1.3, 0.6), 24, (2.35, -1.8, 1.35)), "A"),
    ("A13j", a_room, s("13-10"), C((1.0, -0.6, 1.6), (2.8, 1.0, 0.5), 22, (1.05, -0.55, 1.6)), "A"),   # 2 体のうしろななめ上から：右のロボのうしろのかけらが見える
    ("A13k", a_room, s("13-11"), C((5.3, 1.0, 2.4), (2.6, 0.95, 0.3), 30, (5.2, 1.0, 2.38)), "A"),   # 人のうしろ上から：2 体は同じに見え、かけらはロボの体のかげ（試しの絵：近すぎて人の頭が大きく、「？」がロボの上に出た）
    ("A14", a_room, PL.T_DIM0 - 0.3, C((-2.4, 0.15, 1.6), (1.6, 2.5, 1.4), 24, (-2.3, 0.2, 1.6), None, 34), "A"),   # 計算で置いた：まるロボのうしろから、窓の中に遠くの塔（窓へゆっくり寄る）
    # 試しの絵：窓のはしの外から撮って、かべしか映らなかった → 窓の真ん中を通る向き（まるロボ → 窓 → 塔の線の上）
    ("A14b", a_room, s("14-02") - 0.1, C((1.3, 2.2, 1.4), (PL.A_FAR[0] - 2.6, PL.A_FAR[1] - 6.0, 2.0), 500, (1.3, 2.2, 1.4), None, 600), "A"),
    ("A14c", a_room, s("14-03") - 0.1, C((1.3, 2.2, 1.5), (PL.A_FAR[0], PL.A_FAR[1], 100.0), 80, (1.3, 2.2, 1.5), (PL.A_FAR[0], PL.A_FAR[1], 108.0)), "A"),
    # ---- 折り返し S15・5章 S16〜S17（絵コンテ_v2.md の 5章の表）。A＝部屋（光がもどる・扉）→ D＝朝の原っぱ（d_field）
    ("A15", a_room, s("15-01") - 0.05, C((2.6, 0.6, 1.6), (-0.7, 1.35, 0.9), 22, (2.5, 0.5, 1.6)), "A"),   # 試しの絵：手前のゴミ箱がまるロボを隠した → 右から
    ("A15b", a_room, s("15-02") - 0.05, C((1.45, 0.25, 1.05), (-0.62, 1.32, 0.95), 24), "A"),   # 試しの絵：ゴミ箱がまるロボの下半分を隠した → 右前から
    ("A15c", a_room, s("15-03") - 0.05, C((1.6, 2.0, 1.6), (-2.6, 0.55, 1.0), 22, (1.5, 1.9, 1.6)), "A"),   # 試しの絵：ゴミ箱が扉へ走るまるロボを隠した → 奥の右から
    ("D16", d_field, s("16-01") - 0.6, C(DX(0, -4.2, 3.2, 3.4), DX(14, 0, 0, 1.2), 24, DX(0, -4.0, 3.0, 3.3)), "D"),
    ("D16b", d_field, s("16-02") - 0.05, C(DX(1, 0.3, -2.7, 1.25), DX(4, 0, 0.2, 0.45), 26, DX(1, 0.7, -2.7, 1.25)), "D"),   # 組んだ動画：斜めうしろからは、板の上の丸い札 6 つが重なった → 列の右から（札が横に並ぶ）
    ("D16c", d_field, wp("16-03", "機械が") - 0.6, C(DX(2, 0.4, -2.6, 1.2), DX(5, 0, 0.2, 0.45), 26, DX(2.5, 0.4, -2.6, 1.2)), "D"),
    ("D16d", d_field, s("16-05") - 0.05, C(DX(10, 0, -11.0, 6.0), DX(12, 0, 0, 0.6), 24, DX(9, 0, -11.0, 6.0)), "D"),   # 試しの絵：左からは 3 本目の塔が列を隠した → 塔のない右から
    ("D16e", d_field, s("16-06") - 0.05, C(DX(0, 0.4, -3.0, 1.05), DX(0, -0.3, 0, 0.6), 26), "D"),
    ("D16f", d_field, PL.T_PUSH1 + 0.35, CA(PL.T_PUSH1 + 0.35, PL.T_PUSH1 + 4.6, DX(1, 0, -4.4, 1.7), DX(3, 0, 0, 0.4), 26, DX(26, 0, -4.4, 1.7), DX(29, 1.0, 0, 0.4), 26), "D"),
    ("D16g", d_field, PL.T_PUSH1 + 4.75, C(DX(30, 1.5, -5.5, 3.2), DX(14, 0, 0, 0.2), 22, DX(30, 1.0, -6.5, 4.0)), "D"),
    ("D17", d_field, s("17-01") - 0.05, C(DX(10, 0, -11.0, 6.0), DX(12, 0, 0, 0.6), 24, DX(11, 0, -11.0, 6.0)), "D"),
    ("D17b", d_field, s("17-02") - 0.05, C(DX(0, 1.6, -3.6, 1.2), DX(0, -0.2, 0, 1.0), 26), "D"),   # 点検（cover_check）：上の引用の札がまるロボの頭にかかった → 札を左へ寄せた（引くと、まるロボが字幕の帯にかかった）
    ("D17c", d_field, s("17-03") - 0.05, C(DX(2, 0.2, -3.2, 2.3), DX(2, 0, 0.6, 0.4), 26, DX(2, 0.0, -3.1, 2.25)), "D"),   # 組んだ動画：前からでは、抜く板が手前の板にかくれた → 列の右上から（まるロボの顔と、空いていく所が見える）
    ("D17d", d_field, s("17-04") - 0.05, C(DX(0, 0.4, -3.0, 1.05), DX(0, -0.3, 0, 0.6), 26), "D"),
    ("D17e", d_field, s("17-05") - 0.05, C(DX(1, 0.5, -3.4, 1.2), DX(1, 0.5, 0, 0.35), 26), "D"),
    ("D17f", d_field, s("17-06") - 0.05, C(DX(3, 1.2, -2.3, 0.9), DX(1, 0, 0, 0.4), 22), "D"),
    ("D17g", d_field, s("17-07") - 0.05, C(DX(4, 0, -4.2, 1.5), DX(16, 0, 0.5, 2.2), 24, DX(5, 0, -4.2, 1.5)), "D"),   # 組んだ動画：上に大きな 2D の絵があり、まるロボを入れると字幕の帯にかかった → まるロボは映さず、列と塔（言葉は旅行のたとえ）
    ("D17h", d_field, s("17-08") - 0.05, C(DX(6, 0, -9.0, 5.0), DX(7, 0, 0, 0.5), 24, DX(4, 0, -9.0, 5.0)), "D"),   # 試しの絵：左からは塔が列を隠した → 右から
    ("D17i", d_field, s("17-09") - 0.05, C(DX(29, 2.0, -2.4, 2.2), DX(0, -0.6, 0, 0.7), 30), "D"),   # 試しの絵：4 本目の塔が前をふさいだ → 塔の右から
    ("D17j", d_field, s("17-10") - 0.05, C(DX(0, 0.0, 3.6, 1.0), DX(0, -0.5, 0, 1.15), 24, DX(0, 0.1, 3.4, 1.0)), "D"),
    ("D17k", d_field, s("17-10a") - 0.05, C(DX(6, -6.0, 6.0, 4.0), DX(10, 0, 0, 3.0), 24), "D"),
    ("D17l", d_field, s("17-11") - 0.05, C(DX(0, 0.4, 3.3, 0.85), DX(0, -0.5, 0, 1.2), 24), "D"),
    # ---- 6章 S18〜S19（年の物さし。カメラは南から：左が今、右が先）。カメラは cam6.py で数で決めた（2D の板を出すカットは、まるロボの頭が y 345 より下・足が字幕の帯より上）
    ("G18", d_field, s("18-01") - 0.05, C((1.2, -9.4, 1.8), (2.9, -2.6, 0.9), 28, (1.5, -9.3, 1.8)), "D"),
    ("G18b", d_field, s("18-02") - 0.05, C((10.0, -19.0, 4.2), (9.5, -4.6, 0.3), 24, (9.6, -18.8, 4.1)), "D"),
    ("G18c", d_field, s("18-03") - 0.05, C((3.2, -10.6, 1.5), (3.0, -4.8, 0.85), 28, (3.45, -10.5, 1.5)), "D"),   # 組んだ動画：右前からでは、旗の棒がまるロボの頭のうしろに重なった → 真南から
    ("G18d", d_field, s("18-04") - 0.05, C((0.23, -11.06, 1.0), (1.9, -3.8, 1.4), 24, (0.43, -10.96, 1.0)), "D"),   # 試しの絵：右から撮ると、紙を見上げるまるロボが背中を向けた → 左前から
    ("G18e", d_field, s("18-06") - 0.05, C((1.84, -12.44, 1.0), (1.54, -4.2, 1.5), 26, (2.09, -12.36, 1.0)), "D"),
    ("G18f", d_field, s("18-07") - 0.05, C((4.7, -12.49, 1.0), (5.27, -4.27, 1.5), 26, (4.45, -12.41, 1.0)), "D"),
    ("G18g", d_field, s("18-08") - 0.05, C((3.4, -12.35, 1.0), (3.4, -4.6, 1.45), 26, (3.6, -12.25, 1.0)), "D"),
    ("G18h", d_field, s("18-09") - 0.05, C((5.21, -12.38, 1.0), (5.24, -4.14, 1.5), 26, (5.01, -12.3, 1.0)), "D"),
    ("G18i", d_field, s("18-10") - 0.05, C((1.59, -12.38, 1.0), (1.56, -4.14, 1.5), 26, (1.79, -12.3, 1.0)), "D"),
    ("G18j", d_field, s("18-11") - 0.05, C((6.48, -11.5, 3.0), (6.78, -4.6, 0.0), 24, (6.73, -11.4, 3.0)), "D"),   # 組んだ動画：低いと橙の広がりがほとんど見えなかった → 上から帯を見下ろす
    ("G19", d_field, s("19-01") - 0.05, C((8.78, -8.8, 1.5), (3.88, -4.8, 0.8), 28, (8.58, -8.7, 1.5)), "D"),   # 組んだ動画：遠くからでは、まるロボが年の札に隠れた → 右前から（右を向くまるロボの顔）
    ("G19b", d_field, s("19-02") - 0.05, C((4.41, -12.28, 1.0), (5.08, -4.36, 1.45), 26, (4.21, -12.2, 1.0)), "D"),
    ("G19c", d_field, s("19-03") - 0.05, C((6.21, -12.05, 1.0), (1.45, -5.39, 1.5), 26, (6.01, -11.97, 1.0)), "D"),   # 組んだ動画：左からでは、右へ向き直るまるロボが背中を見せた → 右前から
    ("G19d", d_field, s("19-05") - 0.05, CA(PL.T_PAN0, s("19-06") + 0.4, (4.12, -10.0, 1.4), (4.32, -4.8, 0.7), 26, (9.0, -17.5, 2.8), (7.8, -4.8, 0.4), 24), "D"),   # 19-05：右へすべる（ため）→ 2027〜2047 が入る引き
    ("G19e", d_field, s("19-07") - 0.05, C((15.6, -12.0, 1.5), (14.6, -4.6, 1.1), 24, (15.8, -11.9, 1.5)), "D"),   # 組んだ動画：まるロボが画面の左はしで切れた
    ("G19f", d_field, s("19-08") - 0.05, C((14.2, -9.8, 1.0), (11.8, -5.0, 0.8), 28, (14.05, -9.7, 1.0)), "D"),
    ("G19g", d_field, s("19-09") - 0.05, C((11.88, -12.35, 1.0), (11.88, -4.6, 1.45), 26, (12.08, -12.25, 1.0)), "D"),
    ("G19h", d_field, s("19-10") - 0.05, C((10.32, -12.44, 1.0), (10.02, -4.2, 1.5), 26, (10.57, -12.36, 1.0)), "D"),
    ("G19i", d_field, s("19-10a") - 0.05, C((13.44, -12.44, 1.0), (13.74, -4.2, 1.5), 26, (13.19, -12.36, 1.0)), "D"),
    ("G19j", d_field, s("19-11") - 0.05, C((12.39, -12.33, 1.0), (11.78, -4.61, 1.45), 26, (12.54, -12.23, 1.0)), "D"),
    ("G19k", d_field, s("19-12") - 0.05, C((10.62, -12.24, 1.0), (10.21, -4.3, 1.45), 26, (10.82, -12.16, 1.0)), "D"),
    ("G19l", d_field, s("19-13") - 0.05, C((11.5, -15.5, 6.5), (11.5, -4.8, 0.0), 18, (11.2, -15.3, 6.4)), "D"),   # 組んだ動画（2 回目）：20 mm では「今」の札が画面のはしで「2030」に重なった → 18 mm。1 回目：遠すぎて帯が線になり、2 つの旗の札が重なった
]
CUTS = [c for c in CUTS if c[3] is not None]
END_T = e("19-13") + 1.5                     # この版の終わり（6章の下書き v10 から）
CUTS.sort(key=lambda c: c[2])
CLIPS = {}
_MAIN = [c for c in CUTS]
for i, (nm, fn, tc, cm, par) in enumerate(_MAIN):
    t0 = max(0.0, tc - 0.1)
    t1 = (_MAIN[i + 1][2] + 0.75) if i + 1 < len(_MAIN) else END_T
    CLIPS[nm] = (fn, t0, t1, cm, par)
# 小窓だけのクリップ（05-01・09-04 の「冒頭の」組み立て）
CLIPS["E01c_pip"] = (b_phone, PL.T_BUILD + 0.2, PL.T_NEXT2 + 1.0, C((FA.x + 1.6, FA.y - 3.2, FA.z + 2.2), (FA.x + 1.6, FA.y, FA.z + 0.2), 32), "E")
CLIPS["B09b_pip"] = (b_phone, PL.T_NEXT1, PL.T_NEXT1 + 6.5, C((FA.x + 2.2, FA.y - 4.5, FA.z + 2.0), (FA.x + 2.6, FA.y, FA.z + 0.2), 30), "E")   # 下書き v1：09-04 の小窓の長さ（5 秒）に足りなかった
CLIPS["E02b_pip"] = (b_phone, PL.T_FAST0 - 0.1, PL.T_FAST0 + 7.2, [c for c in CUTS if c[0] == "E02b"][0][3], "E")   # 3章 10-12c・5章 15-02 の「冒頭の」小窓（02-02 の組み立てがだんだん速くなる絵。15-02 は 6.8 秒出すので 7.2 秒まで）
NO_SOUND = ["E01c_pip", "B09b_pip", "E02b_pip"]


ONLY_CH3 = "--ch3" in _argv


def cam_report():
    """--camcheck：カメラの点検（試しの絵：塔の中に入ってまっ黒・手前の塔で見えない・まるロボに近すぎる、を目で探して見落とさないため）"""
    bad = 0
    for nm, fn, tc, cm, par in CUTS:
        if fn is not b_field or not hasattr(cm, "p"): continue
        if ONLY_CH3 and CLIPS[nm][2] < s("10-01") - 1.0: continue
        t0, t1 = CLIPS[nm][1], CLIPS[nm][2]
        for loc, tgt, tt, lens_ in ((cm.p[0], cm.p[1], t0 + 0.5, cm.p[4]), (cm.p[2], cm.p[3], t1 - 0.8, cm.p[5])):
            L_, G_ = Vector(loc), Vector(tgt)
            for k, (tx, ty, th, tr) in enumerate(PL.TOWERS):
                rr = (tr or 0.95) + 0.25
                if k > 0 and PL.T_RISE[k + 1] > tt: continue
                if math.hypot(G_.x - tx, G_.y - ty) < rr + 0.4: continue      # 見ている物そのもの
                if math.hypot(L_.x - tx, L_.y - ty) < rr + 0.6 and L_.z < th + 0.5: print("CAM", nm, "塔%dの中・近い" % (k + 1)); bad += 1
                for u in [i / 40 for i in range(4, 33)]:
                    Q = L_ + (G_ - L_) * u
                    if math.hypot(Q.x - tx, Q.y - ty) < rr and Q.z < th: print("CAM", nm, "塔%dにさえぎられる" % (k + 1)); bad += 1; break
            m = Vector(PL.maru_at(tt)) + Vector((0, 0, 0.6))
            dd = (L_ - m).length
            if dd < 3.0: print("CAM", nm, "まるロボに近い %.1f m" % dd); bad += 1
            # 試しの絵：3 m でもレンズが長いと体が画面いっぱい → まるロボの所で、画面の高さが 2.4 m 以上（アンテナまで 1.75 m が 7 割ほど）
            v_ = (G_ - L_).normalized(); along = max(0.01, (m - L_).dot(v_)); off = (m - L_ - v_ * along).length
            fh = 2 * along * (20.25 / 2) / lens_
            if off < fh * 0.9 and fh < 2.4: print("CAM", nm, "まるロボが大きすぎる（画面の高さ %.1f m）" % fh); bad += 1
    print("CAMBAD", bad)


if __name__ == "__main__" or True:
    if CLIPNAME == "--camcheck": cam_report(); sys.exit(0)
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
            if os.environ.get("MARU_PLANLOG"):
                for m_ in MARU_ALL: print("PLANLOG", json.dumps(m_.log))
            sys.exit(0)
        bake_maru(t0, t1)
        if fn is b_phone_maru: after_phone(M_)
        if cm is not None: cm(t0)
        bpy.context.scene.camera.data.clip_end = 3000.0
        if CLIPNAME in NO_SOUND: EVENTS.clear()
        if os.environ.get("DBG_T"):
            DBG_T = os.environ["DBG_T"]; exec(open(os.environ["DBG_PY"]).read()); sys.exit(0)
        FRS = tuple(int(x) for x in _opt("--frames", 2, ())) or None
        render_clip(CLIPNAME, t0, t1, OUTDIR, SAMPLES, RES, 1 if FRS else STEP, fr=FRS, stills=STILLS or None)
