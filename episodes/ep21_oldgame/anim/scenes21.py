# 21本目（昔のゲームの小ささ）：3D の場面を声の時刻に合わせて動かして描く（20本目の scenes20.py と同じ作り方）
# blender -b --factory-startup --python scenes21.py -- <クリップ> <出力フォルダ> [--samples 4] [--res 480 270] [--step 3] [--stills 秒,秒] [--track]
#   舞台：A＝まるロボの部屋（b_room。冒頭 S01〜S03）／G＝ゲームの世界・比べる広場（b_game。1章〜2章 S04〜S10）
#   舞台の組み立て（b_*）は、その舞台の動きを全部作り、カメラだけをクリップごとに選ぶ。絵コンテ表：../絵コンテ_v1.md
#   決まり：3D の中に字を書かない／まるロボは喋らない・本物の体を marumotion の予定で動かす（maru17.py）／動きは言い終えてから
#   本物のゲームに似せない：土管・コイン・キノコ・赤いレンガ・「？」の箱・ひげの人を作らない。雲は 5 つのこぶ（目なし）
#   時刻・数・置き場所は plan21.py（2D の札 overlays21.py と同じ物を読む）
import os, sys, math, json, random
KIT_HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv[sys.argv.index("--") + 1:]
import bpy
import mathutils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
TEX21 = os.environ.get("TEX21") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex21")
_K21 = KIT_HERE
KIT_HERE = os.path.join(_K21, "..", "..", "ep06_haizen", "anim")
exec(open(os.path.join(KIT_HERE, "kit.py"), encoding="utf-8").read())      # 材質・形・光・カメラ（3本目 → 6本目の部品）
KIT_HERE = _K21
_K7 = KIT_HERE
exec(open(os.path.join(KIT_HERE, "..", "..", "ep06_haizen", "anim", "core.py"), encoding="utf-8").read().replace(
    'VO = os.path.join(KIT_HERE, "..", "voice")', 'VO = os.path.join(_K7, "..", "voice")'))
exec(open(os.path.join(KIT_HERE, "timing.py"), encoding="utf-8").read())
sys.path.insert(0, KIT_HERE)
import plan21 as PL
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
    return mk


def vis(ob, t_show=None, t_hide=None):
    """見える・見えない。最初に -100 秒のキーを打ってから（SKILL：消す時刻だけ打つと、その前もずっと消える）"""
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


def grain_mat(name="grain", tile=0.32):
    """つぶの面：小さなサイコロがぎっしりの模様（grain.png。世界の位置で貼るので、物の大きさで模様がのびない）。tile：模様 1 枚の大きさ（m）"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(TEX21, "grain.png")); tx.projection = 'BOX'; tx.projection_blend = 0.3
    mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1 / tile)
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], tx.inputs[0]); nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = 0.35
    nt.links.new(tx.outputs["Color"], bn.inputs["Height"]); nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.55
    return m


def img_tex_mat(name, img, scale=(1, 1, 1), rough=0.5, coords="UV", emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(os.path.join(TEX21, img)); mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs[coords], mp.inputs[0]); nt.links.new(mp.outputs[0], tx.inputs[0]); nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


def cone_pile(name, loc, r, h, m, t0=None, t1=None, dome=False):
    """つぶの山（かたむき 30 度の円すい。底が地面）。t0〜t1 で 0 から大きくなる（ふって積もる）。
    dome：半分の楕円の丸い山（下書き v1 の見直し：41 立方 cm の円すいは幅 8 cm で、たまご（長さ 5.7 cm）より大きく見えた）"""
    if dome:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1.0, location=(0, 0, 0))
        ob = bpy.context.object; ob.name = name; ob.data.materials.append(m)
        import bmesh as _bm
        bm = _bm.new(); bm.from_mesh(ob.data)
        _bm.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context="VERTS")
        bm.to_mesh(ob.data); bm.free()
        for v in ob.data.vertices: v.co.x *= r; v.co.y *= r; v.co.z *= h
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r, radius2=r * 0.04, depth=h, location=(0, 0, 0))
        ob = bpy.context.object; ob.name = name; ob.data.materials.append(m)
        for v in ob.data.vertices: v.co.z += h / 2          # 底を原点に
    bpy.ops.object.shade_smooth()
    ob.location = (loc[0], loc[1], loc[2] if len(loc) > 2 else 0.0)
    if t0 is not None:
        key(ob, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(ob, "scale", t0, (0.001,) * 3)
        key(ob, "scale", t1, (1.0, 1.0, 1.0))
        vis(ob, t0)
    return ob


# ------------------------------------------------------------------------ つぶの雨（ジオメトリノード。毎コマ計算で決まる：場面の時刻だけで位置が決まる）
def rain(name, area, z_top, speed, density, size, m, t0, t1, level_ob=None, z_floor=0.0, seed=1, out=None, slide=0.0, vs=0.05):
    """area＝(x0, y0, x1, y1)。z_top から speed（m/秒）で落ちる。t0 にふり始め、t1 で止む（止んだあとは残りが落ちきる）。
    level_ob：その高さ（location.z）より下へ落ちたつぶは消す（積もった面に入る）。無ければ z_floor
    out＝(dx, dy)：落ちる前に、その向きへ slide（m）だけ vs（m/秒）ですべり出る（v3 のコメント「上から溢れる感じに」：入れ物の上の山から、ふちをこえてこぼれる）"""
    x0, y0, x1, y1 = area
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, z_top)); ob = bpy.context.object; ob.name = name
    ob.data.transform(mathutils.Matrix.Diagonal((x1 - x0, y1 - y0, 1, 1)))   # 面の形を大きくする（物の大きさで引きのばすと、つぶものびる）
    ng = bpy.data.node_groups.new(name + "_gn", "GeometryNodeTree")
    ng.interface.new_socket(name="Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; Lk = ng.links.new
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    dist = N.new("GeometryNodeDistributePointsOnFaces"); dist.inputs["Density"].default_value = density / max(1e-6, (x1 - x0) * (y1 - y0))   # density＝つぶの数（全部）
    dist.inputs["Seed"].default_value = seed
    Lk(gi.outputs[0], dist.inputs["Mesh"])
    def M_(op, a=None, b=None, va=None, vb=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        if a is not None: Lk(a, n.inputs[0])
        else: n.inputs[0].default_value = va
        if b is not None: Lk(b, n.inputs[1])
        elif vb is not None: n.inputs[1].default_value = vb
        return n.outputs[0]
    st = N.new("GeometryNodeInputSceneTime")
    tt = M_("ADD", st.outputs["Seconds"], None, vb=CLOCK["T0"])          # 場面の時刻
    rv = N.new("FunctionNodeRandomValue"); rv.data_type = 'FLOAT'
    rv.inputs["Seed"].default_value = seed + 7
    H = z_top - z_floor; Ts = (slide / vs) if out else 0.0; Tp = Ts + H / speed
    ph = M_("MULTIPLY", rv.outputs["Value"], None, vb=Tp)               # 出る時刻のずれ（0〜Tp）
    a_ = M_("SUBTRACT", tt, ph); a_ = M_("SUBTRACT", a_, None, vb=t0)   # tt − t0 − ph
    md = M_("FLOORED_MODULO", a_, None, vb=Tp)                          # 最後に出てからの秒
    fall = M_("MULTIPLY", M_("MAXIMUM", M_("SUBTRACT", md, None, vb=Ts), None, vb=0.0), None, vb=speed)   # すべる間（Ts 秒）は落ちない
    sl = M_("MINIMUM", M_("MULTIPLY", md, None, vb=vs), None, vb=slide) if out else None
    # 出た時刻 te ＝ tt − md。まだ出ていない（a_ < 0）・止んだあとに出た（te > t1）物は消す
    notyet = M_("LESS_THAN", a_, None, vb=0.0)
    te = M_("SUBTRACT", tt, md); late = M_("GREATER_THAN", te, None, vb=t1)
    # 面より下は消す
    z = M_("SUBTRACT", None, fall, va=z_top)
    if level_ob is not None:
        oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = level_ob
        sx = N.new("ShaderNodeSeparateXYZ"); Lk(oi.outputs["Location"], sx.inputs[0])
        under = N.new("ShaderNodeMath"); under.operation = "LESS_THAN"; Lk(z, under.inputs[0]); Lk(sx.outputs["Z"], under.inputs[1]); under = under.outputs[0]
    else:
        under = M_("LESS_THAN", z, None, vb=z_floor)
    o1 = M_("MAXIMUM", notyet, late); o2 = M_("MAXIMUM", o1, under); dele = M_("GREATER_THAN", o2, None, vb=0.5)
    cx = N.new("ShaderNodeCombineXYZ"); neg = M_("MULTIPLY", fall, None, vb=-1.0); Lk(neg, cx.inputs["Z"])
    if out:
        Lk(M_("MULTIPLY", sl, None, vb=out[0]), cx.inputs["X"]); Lk(M_("MULTIPLY", sl, None, vb=out[1]), cx.inputs["Y"])
    sp = N.new("GeometryNodeSetPosition"); Lk(dist.outputs["Points"], sp.inputs["Geometry"]); Lk(cx.outputs[0], sp.inputs["Offset"])
    dl = N.new("GeometryNodeDeleteGeometry"); dl.domain = 'POINT'; Lk(sp.outputs[0], dl.inputs["Geometry"]); Lk(dele, dl.inputs["Selection"])
    cb = N.new("GeometryNodeMeshCube"); cb.inputs["Size"].default_value = (size, size, size)
    rr = N.new("FunctionNodeRandomValue"); rr.data_type = 'FLOAT_VECTOR'; rr.inputs["Seed"].default_value = seed + 3
    for nm_, v_ in (("Min", (0, 0, 0)), ("Max", (6.3, 6.3, 6.3))):
        for s_ in rr.inputs:
            if s_.name == nm_ and s_.type == 'VECTOR': s_.default_value = v_
    io = N.new("GeometryNodeInstanceOnPoints"); Lk(dl.outputs[0], io.inputs["Points"]); Lk(cb.outputs[0], io.inputs["Instance"])
    Lk(next(s_ for s_ in rr.outputs if s_.type == 'VECTOR'), io.inputs["Rotation"])
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = m; Lk(io.outputs[0], sm.inputs["Geometry"])
    Lk(sm.outputs[0], go.inputs[0])
    md_ = ob.modifiers.new("rain", "NODES"); md_.node_group = ng
    vis(ob, t0 - 0.05, t1 + Tp + 0.1)
    return ob


_BASE = {}


def kscale(ob, t, k, interp="BEZIER"):
    """大きさのキーを、作ったときの大きさにかけて打つ（cube() は大きさを scale で持つ。1 倍と打つと 2 m の箱になった：試しの絵）"""
    b = _BASE.setdefault(ob.name, tuple(ob.scale))
    k = k if isinstance(k, (tuple, list)) else (k, k, k)
    key(ob, "scale", t, tuple(b[i] * k[i] for i in range(3)), interp)


def box(m, c, sz, parent=None, bevel=0.0):
    return cube(m, c, sz, bevel=bevel, parent=parent)


# ======================================================================== A：まるロボの部屋（冒頭 S01〜S03）
A_FACE0 = FACE(PL.CON[0] - PL.A_START[0], PL.CON[1] - PL.A_START[1])
A_SCR = (PL.TV[0], PL.TV[1] - PL.TV_T / 2 - 0.004, PL.TV[2])         # 画面の前の点（中へ入る所）
MOVES = []


def room_world():
    world("#BFD6E6", 0.15)
    x0, x1 = PL.ROOM_X; y0, y1 = PL.ROOM_Y; H = PL.ROOM_H; W_ = x1 - x0; D_ = y1 - y0
    fl = plane(wood_floor("a_floor"), ((x0 + x1) / 2, (y0 + y1) / 2, 0.0), (W_, D_))
    wm = _m("a_wall", "#B7D3E4", rough=0.8)
    plane(wm, ((x0 + x1) / 2, y1, H / 2), (W_, H), rot=(R(90), 0, 0))        # 奥のかべ
    plane(wm, (x0, (y0 + y1) / 2, H / 2), (D_, H), rot=(R(90), 0, R(90)))    # 左のかべ
    plane(wm, (x1, (y0 + y1) / 2, H / 2), (D_, H), rot=(R(90), 0, R(90)))    # 右のかべ
    plane(wm, ((x0 + x1) / 2, y0, H / 2), (W_, H), rot=(R(90), 0, 0))        # 手前のかべ（引きのカメラはこの内側）
    plane(_m("a_ceil", "#F2F4F6", rough=0.9), ((x0 + x1) / 2, (y0 + y1) / 2, H), (W_, D_))
    cube(_m("a_skirt", "#A88B6E", rough=0.6), ((x0 + x1) / 2, y1 - 0.01, 0.04), (W_, 0.02, 0.08))
    # 窓（奥のかべの左。外は昼の空）
    plane(img_tex_mat("a_sky", "sky_win.png", emit=1.2), (-1.25, y1 - 0.005, 1.35), (0.9, 0.75), rot=(R(90), 0, 0))
    for (cx, cz, w, h) in ((-1.25, 1.35 + 0.39, 0.98, 0.04), (-1.25, 1.35 - 0.39, 0.98, 0.04), (-1.25 - 0.47, 1.35, 0.04, 0.82), (-1.25 + 0.47, 1.35, 0.04, 0.82), (-1.25, 1.35, 0.03, 0.75)):
        cube(_m("a_frame", "#F7F7F5", rough=0.5), (cx, y1 - 0.02, cz), (w, 0.04, h))
    # 明かり：天井の丸い明かり＋窓の光
    bpy.ops.object.light_add(type='AREA', location=(0.0, 0.4, H - 0.05)); a = bpy.context.object; a.data.energy = 85; a.data.size = 1.4; a.data.shape = 'DISK'
    bpy.ops.object.light_add(type='AREA', location=(-1.25, y1 - 0.3, 1.35)); b = bpy.context.object; b.data.energy = 35; b.data.size = 0.9
    b.rotation_euler = (R(90), 0, 0); b.data.color = (0.85, 0.92, 1.0)
    bpy.ops.object.light_add(type='AREA', location=(1.2, -1.2, 1.8)); c = bpy.context.object; c.data.energy = 45; c.data.size = 1.5
    c.rotation_euler = (R(55), 0, R(40))
    return fl


def tv_screen_mat():
    """テレビの画面（12本目の決まり：地の色は黒・つやなし。絵は自分で光るだけ）：消えている → 今のゲームの絵（T_TV_ON）→ 例のゲーム（T_TV_GAME。1 秒 24 コマの連番）"""
    m = bpy.data.materials.new("tv_scr"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0; b.inputs["Coat Weight"].default_value = 0.0
    t1 = nt.nodes.new("ShaderNodeTexImage"); t1.image = bpy.data.images.load(os.path.join(TEX21, "tv_now.png"))
    t2 = nt.nodes.new("ShaderNodeTexImage"); im = bpy.data.images.load(os.path.join(TEX21, "game", "g_0001.png")); im.source = 'SEQUENCE'; t2.image = im
    n_seq = len([x for x in os.listdir(os.path.join(TEX21, "game")) if x.endswith(".png")])
    iu = t2.image_user; iu.frame_duration = n_seq; iu.frame_start = f(PL.T_GS); iu.frame_offset = 0; iu.use_auto_refresh = True
    # 例のゲームが動き出す前（T_TV_GAME〜T_G0）は、1 枚目で止まっている（frame_start より前は 1 枚目）
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; nt.links.new(t1.outputs["Color"], mx.inputs[6]); nt.links.new(t2.outputs["Color"], mx.inputs[7])
    fi = mx.inputs["Factor"]; fi.default_value = 0.0; fi.keyframe_insert("default_value", frame=f(-100.0)); fi.keyframe_insert("default_value", frame=f(PL.T_TV_GAME - 0.1))
    fi.default_value = 1.0; fi.keyframe_insert("default_value", frame=f(PL.T_TV_GAME))
    nt.links.new(mx.outputs[2], b.inputs["Emission Color"])
    es = b.inputs["Emission Strength"]
    es.default_value = 0.0; es.keyframe_insert("default_value", frame=f(-100.0)); es.keyframe_insert("default_value", frame=f(PL.T_TV_ON - 0.05))
    es.default_value = 1.1; es.keyframe_insert("default_value", frame=f(PL.T_TV_ON + 0.15))
    return m


def b_room(cl):
    """冒頭 S01〜S03：部屋。テレビ・ゲーム機 → 1 つぶ → ボタンにぴょん → つぶの雨で部屋がうまる → もどる → 例のゲーム → 画面へ飛び込む"""
    room_world()
    # テレビの台・テレビ
    cube(_m("a_stand", "#8C6A4E", rough=0.45), PL.STAND, PL.STAND_SZ, bevel=0.01)
    tv = cube(_m("a_tv", "#15171B", rough=0.35, metal=0.2), PL.TV, (PL.TV_W, PL.TV_T, PL.TV_H), bevel=0.012)
    cube(_m("a_tvleg", "#22252B", rough=0.4), (PL.TV[0], PL.TV[1], PL.STAND[2] + PL.STAND_SZ[2] / 2 + 0.02), (0.30, 0.16, 0.04), bevel=0.006)
    cube(_m("a_tvleg", "#22252B", rough=0.4), (PL.TV[0], PL.TV[1], PL.STAND[2] + PL.STAND_SZ[2] / 2 + 0.06), (0.05, 0.04, 0.08))
    scr = plane(tv_screen_mat(), A_SCR, (PL.TV_W * 0.93, PL.TV_H * 0.90), rot=(R(90), 0, 0))
    track("tv", tv, 0.0); track("tv_top", tv, PL.TV_H / 2 + 0.03)
    ev(PL.T_TV_ON, "pop_ui", 0.3, "tv"); ev(PL.T_TV_GAME, "pop_ui", 0.3, "tv")
    # ゲーム機（白い箱・丸いボタン 1 つ・小さなランプ。字・印なし）
    cx, cy, _ = PL.CON
    con = cube(_m("a_con", "#EEF1F4", rough=0.35), (cx, cy, PL.CON_SZ[2] / 2), PL.CON_SZ, bevel=0.012)
    cube(_m("a_con2", "#C9CED6", rough=0.4), (cx, cy + PL.CON_SZ[1] / 2 - 0.03, PL.CON_SZ[2] + 0.002), (PL.CON_SZ[0] * 0.8, 0.03, 0.006))
    btn = cyl(_m("a_btn", "#3E8FD8", rough=0.3), (PL.BTN[0], PL.BTN[1], PL.BTN[2] + PL.BTN_H / 2), PL.BTN_R, PL.BTN_H, verts=40)
    lm = bpy.data.materials.new("a_lamp"); lm.use_nodes = True; lb = lm.node_tree.nodes["Principled BSDF"]
    lb.inputs["Base Color"].default_value = srgb("#2FD9C8"); lb.inputs["Emission Color"].default_value = srgb("#2FD9C8"); emit_key(lm, -100.0, 0.0)
    sphere(lm, (cx + PL.CON_SZ[0] / 2 - 0.04, cy - PL.CON_SZ[1] / 2 + 0.002, PL.CON_SZ[2] * 0.6), 0.008, seg=16)
    emit_set(lm, PL.T_TV_ON, 4.0)
    track("console", con, PL.CON_SZ[2] / 2); track("console_top", con, PL.CON_SZ[2] / 2 + 0.12); track("btn", btn, 0.0)
    # 01-06：まるロボの目の前に 1 つぶ（部屋の雨と同じ大きさ。見えるように 1.2cm）
    gm = grain_mat("a_grain", 0.6)
    g1p = (PL.A_START[0], PL.A_START[1] + 0.22, 0.006)
    g1 = cube(gm, (g1p[0], g1p[1], 0.006), (0.012, 0.012, 0.012), bevel=0.0015)
    key(g1, "location", -100.0, (g1p[0], g1p[1], 0.30), "CONSTANT"); key(g1, "location", PL.T_DROP1 - 0.25, (g1p[0], g1p[1], 0.30))
    key(g1, "location", PL.T_DROP1, (g1p[0], g1p[1], 0.006), "LINEAR")
    vis(g1, PL.T_DROP1 - 0.25, PL.T_RAIN0 + 1.0)
    track("grain1", g1, 0.0); ev(PL.T_DROP1, "potn", 0.35, "grain1")
    # つぶの面（積もる）：部屋いっぱいの面が、LEVEL の高さへ上がる
    x0, x1 = PL.ROOM_X; y0, y1 = PL.ROOM_Y
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=54, size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 0.0))
    sand = bpy.context.object; sand.name = "sand"; sand.scale = (x1 - x0 - 0.01, y1 - y0 - 0.01, 1); sand.data.materials.append(gm)
    rnd = random.Random(5)
    for v in sand.data.vertices: v.co.z = 0.012 * math.sin(v.co.x * 23 + 1.3) * math.cos(v.co.y * 19) + rnd.uniform(-0.004, 0.004)
    for t, z in PL.LEVEL:
        key(sand, ("location", 2), t, z - 0.01, "LINEAR")
    for k in range(0, 200):   # なめらかに：上がる所に、細かいキー（LEVEL の曲線）
        t = PL.T_RAIN0 + (PL.T_SUCK1 - PL.T_RAIN0) * k / 199; key(sand, ("location", 2), t, PL.level(t) - 0.01, "LINEAR")
    vis(sand, PL.T_RAIN0 + 0.3, PL.T_SUCK1 + 0.1)
    track("sand", sand, 0.0)
    # つぶの雨：弱い雨（02-02 から）と強い雨（「ざあっ」から）
    area = (x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05)
    rain("rain_a", area, PL.ROOM_H - 0.02, 3.0, 1600, 0.012, gm, PL.T_RAIN0, PL.T_RAIN1, level_ob=sand, seed=3)
    rain("rain_b", area, PL.ROOM_H - 0.02, 3.4, 5200, 0.012, gm, PL.T_RAIN_HEAVY, PL.T_RAIN1 - 0.4, level_ob=sand, seed=9)
    t_ = PL.T_RAIN0
    while t_ < PL.T_RAIN1: ev(t_, "sand_soft", 0.25, ""); t_ += 2.6       # 雨の音：3 秒の音を 2.6 秒ごとに重ねて続ける
    t_ = PL.T_RAIN_HEAVY
    while t_ < PL.T_RAIN1 - 0.4: ev(t_, "sand_heavy", 0.3, ""); t_ += 2.6
    ev(PL.T_SUCK0, "suck", 0.35, "console")
    # まるロボ
    M = MaruR(PL.A_START, face=A_FACE0, s=PL.MS); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    M.at(PL.T_TV_ON + 0.3, look=10); M.at(e("01-02") + 0.1, look=0)
    M.nod(s("01-04") + 0.5, n=1)
    M.peer(s("01-05") + 0.2, dur=1.4)
    M.at(PL.T_DROP1 + 0.1, look=-8); M.at(e("01-06") + 0.3, look=0)
    M.at(s("01-07") + 0.3, look=6); M.at(e("01-07"), look=0)
    # 02-01：ボタンに跳び乗る（「ぴょん」で着く）
    M.jump(PL.T_HOP_BTN, (PL.BTN[0], PL.BTN[1], PL.BTN[2] + PL.BTN_H))
    key(btn, ("location", 2), -100.0, PL.BTN[2] + PL.BTN_H / 2, "CONSTANT"); key(btn, ("location", 2), PL.T_HOP_BTN - 0.05, PL.BTN[2] + PL.BTN_H / 2)
    key(btn, ("location", 2), PL.T_HOP_BTN, PL.BTN[2] + PL.BTN_H / 2 - 0.012)
    ev(PL.T_HOP_BTN, "click", 0.45, "btn")
    M.at(PL.T_RAIN0 + 0.4, look=14); M.at(e("02-02"), look=0)
    M.wobble(s("02-03") + 0.1, e("02-03") + 0.3, deg=10, period=0.4)
    # 02-04：跳び降りて、逃げようと歩く（足がうまる）
    M.jump(PL.T_OFF_CON + 0.7, PL.A_RUN)
    M.wobble(PL.T_OFF_CON + 1.0, e("02-04") + 0.3, deg=8, period=0.3)     # 足がうまって、もがく
    M.blink(wp("02-05", "うもれて") + 0.5); M.blink(wp("02-05", "うもれて") + 1.0)
    # うまったあとは、つぶの面に押し上げられて、頭だけ出したまま上がる → もどるときに下がる
    z_b = PL.BURY_Z
    M.carry(PL.T_BURY, PL.T_SUCK1 + 0.05, lambda t: (0.0, 0.0, max(0.0, PL.level(t) - z_b)))
    M.wobble(PL.T_SUCK1 + 0.1, PL.T_SUCK1 + 0.5, deg=12, period=0.25)          # ぷるぷる
    # 03-02：テレビの前へ歩いて見上げる
    #   下書き v1 の点検（hitcheck）：まっすぐ歩くと、ゲーム機の角に足が入りこんだ（17 コマ）→ ゲーム機の手前の角を回る。2 回に分けると間に合わないので、着くのを 03-03 の頭まで遅らせる
    M.walk(PL.T_SUCK1 + 0.5, PL.T_SUCK1 + 3.2, (-0.08, 0.66, 0.0)); M.walk(PL.T_SUCK1 + 3.2, e("03-02") + 2.7, PL.A_TV)
    M.at(e("03-02") + 3.8, face=FACE(PL.TV[0] - PL.A_TV[0], PL.TV[1] - PL.A_TV[1])); M.at(s("03-04"), look=12)
    M.wobble(s("03-06") + 0.3, e("03-06"), deg=9, period=0.5)
    M.tilt(wp("03-07", "どれくらい") - 0.4, 22, d=0.35); M.tilt(e("03-07") + 0.1, 0, d=0.35)
    M.at(s("03-08") + 0.4, look=-5); M.at(s("03-09") + 0.2, look=14)
    # 03-10：ぴょんと跳んで、小さくなりながら画面へ（焼いたあと）
    M.at(PL.T_DIVE0 - 0.9, look=0)
    M.hop(PL.T_DIVE0 - 0.45)
    MOVES.append(("dive", M))
    ev(PL.T_DIVE0, "shimmer", 0.35, "maru_c")
    # 2D の札が指す所
    track("a_data", con, PL.CON_SZ[2] / 2 + 0.28)
    return M


def after_room(M):
    """b_room を焼いたあと：03-10 で小さくなりながら画面へ入る"""
    bpy.context.scene.frame_set(int(round(f(PL.T_DIVE0)))); bpy.context.view_layer.update()
    c = 0.30 * M.s
    stand = Vector((PL.A_TV[0], PL.A_TV[1], c)); scr = Vector(A_SCR)
    par = M.h.parent; O = par.matrix_world.translation.copy()
    n = 16
    for i in range(n + 1):
        u = i / n; uu = u * u * (3 - 2 * u); k = 1.0 - 0.96 * uu
        Q = stand + (scr - stand) * uu + Vector((0, 0, 0.25 * math.sin(math.pi * u)))
        d = Q - (O + (stand - O) * k)
        key(par, "scale", PL.T_DIVE0 + (PL.T_DIVE1 - PL.T_DIVE0) * u, (M.s * k,) * 3, "LINEAR")
        key(par, "delta_location", PL.T_DIVE0 + (PL.T_DIVE1 - PL.T_DIVE0) * u, tuple(d), "LINEAR")
    for o in [par] + list(par.children_recursive):
        if o.type in ("MESH", "CURVE"):
            vis(o, None, None); hide_key(o, PL.T_DIVE1 + 0.02, True)


# ======================================================================== G：ゲームの世界・比べる広場（1章〜2章）
def cloud(loc, s_, col, name="cloud"):
    """5 つのこぶの丸い形（雲・草むらで同じ形。色だけ変える）。顔・目は付けない"""
    root = empty(loc); root.name = name
    m = _m(name + "_m", col, rough=0.9)
    for (dx, dz, r) in ((-0.38, 0.0, 0.55), (-0.18, 0.18, 0.7), (0.05, 0.25, 0.8), (0.27, 0.12, 0.7), (0.43, 0.0, 0.52)):
        sphere(m, (dx * s_ * 2, 0, dz * s_), r * s_ * 0.55, scale=(1, 0.75, 1), parent=root, seg=24)
    return root


def game_world():
    world("#8CCBF2", 0.95)
    gm_ = img_tex_mat("g_ground", "ground.png", scale=(1, 1, 1), rough=0.85, coords="Object")
    gr = plane(gm_, (0, 0, 0), (600, 600))   # 3章：3 枚の方眼紙が x 233 m まで届くので 400 → 600（1m の目盛りは同じ）
    # 地面の模様は 1m ごと：物の座標で貼る（plane の大きさを scale で持つので、世界の 1m に合わせる）
    mp = next(n for n in gm_.node_tree.nodes if n.type == 'MAPPING'); mp.inputs["Scale"].default_value = (600, 600, 1)
    bpy.ops.object.light_add(type='SUN', rotation=(R(40), 0, R(32))); s_ = bpy.context.object
    s_.data.energy = 3.4; s_.data.color = srgb("#FFF6EA")[:3]; s_.data.angle = R(5)
    rnd = random.Random(21)
    for (x, y, z, sc) in ((-6, 26, 9, 2.4), (4, 34, 12, 3.0), (14, 24, 8, 2.2), (24, 40, 13, 3.2), (-16, 38, 11, 2.8), (34, 30, 10, 2.6), (-26, 30, 9, 2.4), (8, 18, 6.5, 1.6)):
        cloud((x, y, z), sc, "#FBFCFF", "cloud")
    for (x, y, sc) in ((-5.5, 9, 0.9), (-3.5, 12, 1.1), (14.5, 10, 1.0), (17, 13, 1.2), (-8, 14, 1.3), (20, 9, 0.9)):
        cloud((x, y, 0.15 * sc), sc, "#4FA84A", "bush")
    sm = _m("g_stone", "#9AA0AA", rough=0.6)
    for (x, y, k) in ((-7.5, 6.0, 2), (-7.0, 6.0, 1), (16.0, 6.5, 2), (16.5, 6.5, 1), (12.5, 13.0, 3)):
        for j in range(k): cube(sm, (x, y, 0.25 + 0.5 * j), (0.5, 0.5, 0.5), bevel=0.06)


def b_game(cl):
    """1章〜2章：ゲームの世界の比べる広場"""
    game_world()
    gm = grain_mat("g_grain", 0.32)
    gm_big = grain_mat("g_grain_big", 0.32)
    # 下書き v1 の見直し：空で集まるサイコロの底が、地面の緑を映して緑に見えた（地面のサイコロと色がちがう）→ 模様の色で少し光らせる
    _b = gm_big.node_tree.nodes["Principled BSDF"]; _tx = [n_ for n_ in gm_big.node_tree.nodes if n_.type == "TEX_IMAGE"][0]
    gm_big.node_tree.links.new(_tx.outputs["Color"], _b.inputs["Emission Color"]); _b.inputs["Emission Strength"].default_value = 0.45
    M = MaruR(PL.G_LAND, face=0.0, s=PL.MS); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    maru_cap(M, PL.T_FALL1 + 0.25)   # 2026-12-06 ユーザー「全体通して赤い帽子をまるロボに被せたい」（質問の画面で：赤い帽子＋まるロボの印・ゲームの世界に入ってから）
    # 04-01：空から降りて着く
    M.drop(PL.T_ENTER + 0.05, PL.T_FALL1, 6.0)   # 下書き v1：G04 の頭（T_ENTER）で、まるロボがもう地面に立っていた → 画面に入ったときから空にいて、ふわっと降りる
    M.look_around(PL.T_FALL1 + 0.5)
    M.walk(s("04-02") + 0.2, s("04-03") + 0.3, PL.P_TALK)
    M.at(s("04-03") + 2.1, face=FACE(PL.GRAIN[0] - PL.P_TALK[0], PL.GRAIN[1] - PL.P_TALK[1]))
    # ---- 1 つぶ・定規
    gx, gy, _ = PL.GRAIN
    g1 = cube(gm, (gx, gy, 0.0005), (0.001, 0.001, 0.001), bevel=0.0001)
    key(g1, "location", -100.0, (gx, gy, 0.25), "CONSTANT"); key(g1, "location", PL.T_GRAIN - 0.22, (gx, gy, 0.25))
    key(g1, "location", PL.T_GRAIN, (gx, gy, 0.0005), "LINEAR"); vis(g1, PL.T_GRAIN - 0.22)
    track("grain", g1, 0.0); track("grain_top", g1, 0.006); ev(PL.T_GRAIN, "potn", 0.35, "grain")
    M.peer(PL.T_GRAIN + 0.2, dur=1.6)
    rl = cube(img_tex_mat("g_ruler", "ruler.png", rough=0.5), (PL.RULER[0], PL.RULER[1], 0.0015), (PL.RULER_L, 0.03, 0.003), bevel=0.0006)
    key(rl, "location", -100.0, (PL.RULER[0] + 0.5, PL.RULER[1], 0.0015), "CONSTANT"); key(rl, "location", PL.T_RULER, (PL.RULER[0] + 0.5, PL.RULER[1], 0.0015))
    key(rl, "location", PL.T_RULER + 0.6, (PL.RULER[0], PL.RULER[1], 0.0015)); vis(rl, PL.T_RULER)
    ev(PL.T_RULER + 0.6, "koto", 0.3, "grain")
    # 04-05：つぶが一瞬すきとおる（形がない、の合図）
    track("ruler_mm", rl, 0.004)
    M.tilt(s("04-05") + 0.3, 20, d=0.35); M.tilt(e("04-05") + 0.2, 0, d=0.35); M.nod(s("04-06") + 0.4, n=1)
    hide_key(g1, PL.T_GHOST0, True); hide_key(g1, PL.T_GHOST0 + 0.25, False); hide_key(g1, PL.T_GHOST0 + 0.5, True); hide_key(g1, PL.T_GHOST1, False)
    # ---- 05-01：1,000 つぶ → 1cm のサイコロ（つぶの上に、さらさらと積もって固まる）
    # v1 のコメント（2:18「つぶが定規を貫通してる」）：サイコロのまん中を 1 つぶの所（定規の前のふちから 1.5 mm）に置き、奥の 3.5 mm が定規に入りこんでいた
    #   → 奥の面を定規の前のふち（y 0.12）から 1 mm 手前に、左の面をゼロの目もり（x 0.266）にそろえる。つぶがふる所も同じに
    gx, gy = 0.266 + 0.005, PL.RULER[1] - 0.015 - 0.001 - 0.005
    k1 = cube(gm, (gx, gy, 0.005), (0.01, 0.01, 0.01), bevel=0.0008)
    kscale(k1, -100.0, 0.1, "CONSTANT"); kscale(k1, PL.T_K0, 0.1); kscale(k1, PL.T_K1, 1.0)
    vis(k1, PL.T_K0); track("cube1cm", k1, 0.006)
    rain("rain_k", (gx - 0.004, gy - 0.004, gx + 0.004, gy + 0.004), 0.06, 0.25, 60, 0.001, gm, PL.T_K0, PL.T_K1 - 0.2, z_floor=0.004, seed=4)
    ev(PL.T_K0, "sand_soft", 0.15, "cube1cm"); ev(PL.T_K1, "koto", 0.25, "cube1cm")
    M.peer(PL.T_K0 + 0.2, dur=1.6)
    M.nod(wp("05-03", "キロは") + 0.2, n=1)
    M.at(PL.T_STAIRS[0] - 0.3, look=10); M.at(e("05-04") + 0.2, look=0)
    # ---- 05-05〜05-06：1m のサイコロ（空でつぶが集まって大きくなる → ドスン）
    cx_, cy_, _ = PL.CUBE1
    big = cube(gm_big, (cx_, cy_, 0.5), (1, 1, 1), bevel=0.02)
    for t_, p_, s__ in ((-100.0, (cx_, cy_, 4.2), 0.25), (PL.T_GATHER0, (cx_, cy_, 4.2), 0.25), (PL.T_DOSUN - 0.55, (cx_, cy_, 4.2), 1.0)):
        key(big, "location", t_, p_, "CONSTANT" if t_ < -50 else "LINEAR"); kscale(big, t_, s__, "CONSTANT" if t_ < -50 else "LINEAR")   # 試しの絵：小さすぎて空の点にしか見えなかった
    key(big, "location", PL.T_DOSUN, (cx_, cy_, 0.5), "LINEAR")
    vis(big, PL.T_GATHER0)
    rain("rain_big", (cx_ - 0.6, cy_ - 0.6, cx_ + 0.6, cy_ + 0.6), 9.0, 6.0, 900, 0.05, gm, PL.T_GATHER0, PL.T_DOSUN - 0.6, z_floor=4.0, seed=6)
    track("cube1m", big, 0.0); track("cube1m_top", big, 0.62)
    ev(PL.T_GATHER0, "sand_heavy", 0.25, ""); ev(PL.T_DOSUN, "dosun", 0.55, "cube1m")
    M.at(PL.T_GATHER0 + 0.3, look=16)
    M.hop(PL.T_DOSUN + 0.02); M.at(e("05-07"), look=12); M.at(e("05-08"), look=0)
    # 05-08：黒板の 1m の定規（立てる）
    bx_, by_, _ = PL.BOARD
    br = cube(img_tex_mat("g_rulerm", "ruler_m.png", rough=0.5), (bx_, by_, 0.5), (1.0, 0.012, 0.06), bevel=0.003)
    br.rotation_euler = (0, R(-90), 0)          # 横長の定規を立てる（目もりの絵は長い向きに付いているので、物ごと回す）
    kscale(br, -100.0, (0.001, 1, 1), "CONSTANT"); kscale(br, PL.T_BOARD, (0.001, 1, 1)); kscale(br, PL.T_BOARD + 0.35, 1.0)
    vis(br, PL.T_BOARD, PL.T_SLIDE0)
    track("board", br, 0.0); track("board_top", br, 0.6); ev(PL.T_BOARD, "koto", 0.3, "board")
    # 05-09：サイコロの横を短く歩く
    M.walk(s("05-09") + 0.4, e("05-09"), (0.25, -0.35, 0.0))
    # ---- 06：教室の枠（白い線）・100 個のサイコロ
    x0, y0, x1, y1 = PL.CLS; H = PL.CLS_H
    lm = _m("g_cls", "#FFFFFF", rough=0.5, emit=0.6)
    croot = empty(((x0 + x1) / 2, (y0 + y1) / 2, 0)); croot.name = "classroom"
    th = 0.035
    edges = []
    for (xa, ya, xb, yb) in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
        for z in (0.01, H):
            edges.append((((xa + xb) / 2, (ya + yb) / 2, z), (abs(xb - xa) + th, abs(yb - ya) + th, th)))
    for (x, y) in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        edges.append(((x, y, H / 2), (th, th, H)))
    # 黒板（左のかべ。暗い緑の板）・机の列（手前の半分。白い線の四角）
    for c_, sz_ in edges:
        o = cube(lm, (c_[0] - croot.location[0], c_[1] - croot.location[1], c_[2]), sz_, parent=croot)
    bb = cube(_m("g_board", "#2F5A45", rough=0.7), (x0 + 0.02 - croot.location[0], 2.2 - croot.location[1], 1.45), (0.02, 3.2, 1.1), parent=croot)
    dm = _m("g_desk", "#FFFFFF", rough=0.5, emit=0.4)
    for i in range(5):
        for j in range(2):
            dx_, dy_ = x0 + 1.6 + i * 1.4, y0 + 1.3 + j * 1.2
            for (ox, oy, w_, d_) in ((0, -0.25, 0.6, 0.02), (0, 0.25, 0.6, 0.02), (-0.3, 0, 0.02, 0.5), (0.3, 0, 0.02, 0.5)):
                cube(dm, (dx_ + ox - croot.location[0], dy_ + oy - croot.location[1], 0.7), (w_, d_, 0.02), parent=croot)
    key(croot, "scale", -100.0, (0.001, 0.001, 0.001), "CONSTANT"); key(croot, "scale", PL.T_CLASS - 0.05, (0.001, 0.001, 0.001)); key(croot, "scale", PL.T_CLASS + 0.35, (1, 1, 1))
    for o in [croot] + list(croot.children): vis(o, PL.T_CLASS - 0.05)
    track("cls", croot, H + 0.3); track("cls_c", croot, 1.5); ev(PL.T_CLASS, "pop", 0.35, "cls_c")
    M.at(s("06-03") + 0.2, face=FACE(1.0, 0.4))
    # 100 個：1 つ目は 1m のサイコロがすべって奥へ。残りは上から落ちて積もる
    slots = PL.cube_slots(); times = PL.cube_times()
    key(big, "location", PL.T_SLIDE0, (cx_, cy_, 0.5)); key(big, "location", PL.T_SLIDE1, slots[0], "BEZIER")
    ev(PL.T_SLIDE0 + 0.1, "slide", 0.3, "cube1m")
    cubes = [big]
    for k in range(1, PL.CUBES_N):
        p = slots[k]; t = times[k]
        o = cube(gm_big, p, (0.995, 0.995, 0.995), bevel=0.02)
        key(o, "location", -100.0, (p[0], p[1], p[2] + 6.0), "CONSTANT"); key(o, "location", t - 0.42, (p[0], p[1], p[2] + 6.0))
        key(o, "location", t, p, "LINEAR")
        vis(o, t - 0.42); cubes.append(o)
    track("cubes_top", cubes[-1], 0.6); track("cubes_c", cubes[40], 0.0)
    for k, t in enumerate(times):
        if k in (1, 2): ev(t, "dosun", 0.5, "")   # 声がまねする「ドスン、ドスン」は必ず鳴らす（下書き v1：落ちる所が画面の上の外で、鳴らなかった）
        elif k >= 3 and k % 6 == 0: ev(t, "dosun", 0.12, "cubes_c")
    ev(times[-1], "dosun", 0.45, "cubes_c")
    M.at(PL.T_D1 + 0.1, look=14); M.backstep(PL.T_D2 + 0.2, 0.12); M.surprise(wp("06-06", "うまって") + 0.1); M.at(e("06-08") + 0.2, look=0)
    # ---- 2章：07 写真 1 枚（3 リットル）・ペットボトル 2 本
    M.walk(s("07-01") + 0.2, e("07-01") + 0.5, PL.P_M7)
    M.at(e("07-01") + 1.6, face=FACE(PL.PHOTO[0] - PL.P_M7[0], PL.PHOTO[1] - PL.P_M7[1]))
    ph = cone_pile("photo", PL.PHOTO, PL.PHOTO_R, PL.PHOTO_H, gm, PL.T_PH0, PL.T_PH1)
    rain("rain_ph", (PL.PHOTO[0] - 0.12, PL.PHOTO[1] - 0.12, PL.PHOTO[0] + 0.12, PL.PHOTO[1] + 0.12), 2.6, 3.0, 500, 0.006, gm, PL.T_PH0, PL.T_PH1 - 0.3, z_floor=0.03, seed=8)
    track("photo", ph, PL.PHOTO_H + 0.06); ev(PL.T_PH0 + 0.2, "sand_soft", 0.3, "photo")
    bm = _m("g_bottle", "#D8EEF6", rough=0.05, trans=0.85, alpha=0.5); cm_ = _m("g_cap", "#2E6FD0", rough=0.4)
    fills = []
    for i, bp in enumerate(PL.BOTTLES):
        broot = empty(bp); broot.name = "bottle%d" % i
        cyl(bm, (0, 0, PL.BOT_H * 0.42), PL.BOT_R, PL.BOT_H * 0.84, parent=broot, verts=40)
        sphere(bm, (0, 0, PL.BOT_H * 0.84), PL.BOT_R, scale=(1, 1, 0.55), parent=broot, seg=32)
        cyl(cm_, (0, 0, PL.BOT_H * 0.97), PL.BOT_R * 0.38, PL.BOT_H * 0.06, parent=broot, verts=24)
        fl_ = cyl(gm, (0, 0, PL.BOT_H * 0.40), PL.BOT_R * 0.92, PL.BOT_H * 0.80, parent=broot, verts=32)
        fl_.location.z = 0.0; fl_.data.transform(mathutils.Matrix.Translation((0, 0, PL.BOT_H * 0.40)))
        key(fl_, "scale", -100.0, (1, 1, 0.001), "CONSTANT"); key(fl_, "scale", PL.T_BF0, (1, 1, 0.001)); key(fl_, "scale", PL.T_BF1, (1, 1, 1))
        key(broot, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(broot, "scale", PL.T_BOT + 0.25 * i, (0.001,) * 3); key(broot, "scale", PL.T_BOT + 0.25 * i + 0.3, (1, 1, 1))
        for o in [broot] + list(broot.children): vis(o, PL.T_BOT + 0.25 * i)
        ev(PL.T_BOT + 0.25 * i, "pop", 0.3, "bottle%d" % i); track("bottle%d" % i, broot, PL.BOT_H + 0.04)
    track("bottles", empty(((PL.BOTTLES[0][0] + PL.BOTTLES[1][0]) / 2, PL.BOTTLES[0][1], 0)), PL.BOT_H + 0.06)
    M.nod(s("07-05") + 0.6, n=1); M.hop(s("07-06") + 0.5)
    # ---- 08 動画 1 分（170 リットル）・おふろ
    M.walk(s("08-01") - 0.9, s("08-01") + 1.2, (-0.42, 0.62, 0.0)); M.walk(s("08-01") + 1.2, e("08-01") + 1.2, PL.P_M8)   # 下書き v1 の見直し：まっすぐ歩くと、ペットボトルに体が入りこんだ → ボトルの右を回る
    M.at(e("08-01") + 2.6, face=FACE(PL.VIDEO[0] - PL.P_M8[0], PL.VIDEO[1] - PL.P_M8[1]))
    vp = cone_pile("video", PL.VIDEO, PL.VIDEO_R, PL.VIDEO_H, gm, PL.T_V0, PL.T_V1)
    rain("rain_v", (PL.VIDEO[0] - 0.45, PL.VIDEO[1] - 0.45, PL.VIDEO[0] + 0.45, PL.VIDEO[1] + 0.45), 3.5, 3.5, 2500, 0.01, gm, PL.T_V0, PL.T_V1 - 0.3, z_floor=0.1, seed=10)
    track("video", vp, PL.VIDEO_H + 0.1); ev(PL.T_V0 + 0.2, "sand_heavy", 0.3, "video")
    tx, ty, _ = PL.TUB; ow, od, oh = PL.TUB_OUT; iw, id_, ih = PL.TUB_IN
    troot = empty((tx, ty, 0)); troot.name = "tub"
    tm = _m("g_tub", "#F4F6F8", rough=0.25, coat=0.4)
    wt = (ow - iw) / 2
    # 板を重ねない組み方（くりぬき（Boolean）はうまくいかず、ふたの付いた箱になった。重ねると角がちらついた：試しの絵）
    cube(tm, (0, 0, (oh - ih) / 2), (iw, id_, oh - ih), parent=troot)                                   # 底（中の広さだけ）
    for sy in (1, -1): cube(tm, (0, sy * (od - wt) / 2, oh / 2), (ow, wt, oh), parent=troot)          # 長いかべ 2 枚（はしからはしまで）
    for sx in (1, -1): cube(tm, (sx * (ow - wt) / 2, 0, oh / 2), (wt, od - 2 * wt, oh), parent=troot)  # 短いかべ 2 枚（長いかべの間）
    inner = None
    tfill = cube(gm, (0, 0, (oh - ih) + 0.005), (iw - 0.01, id_ - 0.01, 0.01), parent=troot)
    tfill.data.transform(mathutils.Matrix.Translation((0, 0, 1.0))); tfill.location.z = (oh - ih)   # 底を原点に（形は −1〜1 の箱：上へ 1 ずらす）
    kscale(tfill, -100.0, (1, 1, 1), "CONSTANT"); kscale(tfill, PL.T_POUR0, (1, 1, 1)); kscale(tfill, PL.T_POUR1, (1, 1, PL.TUB_FILL / 0.01))
    key(troot, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(troot, "scale", PL.T_TUB, (0.001,) * 3); key(troot, "scale", PL.T_TUB + 0.35, (1, 1, 1))
    for o in [troot] + list(troot.children): vis(o, PL.T_TUB)
    track("tub", troot, oh + 0.1); ev(PL.T_TUB, "pop", 0.35, "tub")
    # 山のつぶが、おふろへ流れこむ：山は小さくなり、おふろの中が上がる（流れは山からおふろへの雨で見せる）
    key(vp, "scale", PL.T_POUR0, (1, 1, 1)); key(vp, "scale", PL.T_POUR1, (0.001,) * 3); hide_key(vp, PL.T_POUR1 + 0.05, True)
    rain("rain_pour", (tx - iw / 2 + 0.05, ty - id_ / 2 + 0.05, tx + iw / 2 - 0.05, ty + id_ / 2 - 0.05), 1.4, 3.0, 2200, 0.008, gm, PL.T_POUR0, PL.T_POUR1 - 0.3, z_floor=0.12, seed=12)
    ev(PL.T_POUR0 + 0.1, "sand_heavy", 0.3, "tub")
    M.at(PL.T_POUR0 + 0.4, look=-8); M.at(e("08-04") + 0.2, look=0)
    # ---- 09 昔のゲーム（4 万つぶ）・探す・たまご
    M.walk(s("09-01") - 0.3, e("09-01") + 0.4, PL.P_M9)
    M.at(s("09-02") + 0.9, face=FACE(0.3, 0.6)); M.at(s("09-03") - 0.1, look=16)
    old = cone_pile("old", PL.OLD, PL.OLD_R, PL.OLD_H, gm, PL.T_OLD - 0.05, PL.T_OLD + 0.35, dome=True)
    track("old", old, 0.015); track("old_top", old, 0.06);   # v1 のコメント（4:59「矢印の向きズレてる」）：山は高さ 3 cm（丸い山にした）なのに、指す点を 5〜9 cm 上にしていて、矢印が山の上の空を指した
    ev(PL.T_OLD, "sand_soft", 0.18, "")
    M.confused(s("09-04") + 0.3); M.at(e("09-04") + 0.1, look=0)
    M.walk(s("09-05") + 0.1, s("09-06") + 0.3, PL.P_S1)              # 0.4 倍は 0.9 m に約 4.6 秒（予定の記録）→ 探す所は 1 回だけ歩く
    M.at(s("09-06") + 1.9, face=FACE(-0.6, 0.55))                    # おふろの方をのぞく
    M.at(s("09-07") + 1.8, face=FACE(PL.OLD[0] - PL.P_S1[0], PL.OLD[1] - PL.P_S1[1])); M.at(s("09-07") + 2.4, look=-14)
    M.surprise(e("09-07") + 0.1)
    egg = sphere(_m("g_egg", "#F6EFE2", rough=0.35), (0, 0, 0), 0.5, scale=(PL.EGG_L, PL.EGG_W, PL.EGG_W), seg=48)
    ex_, ey_, _ = PL.EGG
    key(egg, "location", -100.0, (ex_ - 0.35, ey_ - 0.05, PL.EGG_W / 2), "CONSTANT"); key(egg, "location", PL.T_EGG0, (ex_ - 0.35, ey_ - 0.05, PL.EGG_W / 2))
    key(egg, "location", PL.T_EGG1, (ex_, ey_, PL.EGG_W / 2))
    key(egg, "rotation_euler", PL.T_EGG0, (R(-360 * 2.2), 0, 0)); key(egg, "rotation_euler", PL.T_EGG1, (0, 0, 0))
    vis(egg, PL.T_EGG0); track("egg", egg, 0.05); ev(PL.T_EGG0 + 0.1, "roll", 0.25, "egg"); ev(PL.T_EGG1, "koto", 0.3, "egg")
    M.surprise(wp("09-09", "大きい") - 0.1)
    M.peer(s("09-12") + 0.3, dur=1.6)
    # ---- 10 75 個の小さな山（写真の山の手前）
    G75 = PL.grid75(); n75 = len(G75)
    for k, p in enumerate(G75):
        t = PL.T_G75_0 + (PL.T_G75_1 - PL.T_G75_0) * k / (n75 - 1)
        cone_pile("g75_%d" % k, p, PL.OLD_R, PL.OLD_H, gm, t, t + 0.12, dome=True)
    track("g75", empty((PL.GRID75["x0"] + PL.GRID75["d"] * 7, PL.GRID75["y0"] + PL.GRID75["d"] * 2, 0)), 0.08)
    ev(PL.T_G75_0, "pop_many", 0.25, ""); ev(PL.T_G75_1 + 0.1, "pop", 0.35, "")
    M.walk(s("10-02") + 0.2, s("10-03") + 0.2, PL.P_M10)   # 10-02・10-03 は写真の山の方を映す（まるロボは映らない）間に、たまごの左へ
    M.hop(s("10-03") + 0.6)
    M.at(PL.T_PULL1 + 1.6, face=FACE(1.0, 0.1)); M.at(PL.T_PULL1 + 4.4, face=FACE(PL.OLD[0] - PL.P_M10[0], PL.OLD[1] - PL.P_M10[1]))
    M.at(PL.T_PULL1 + 4.6, look=-10)
    M.confused(wp("10-08", "どうして") + 0.3)
    build_ch3(M, gm)
    build_ch4(M, gm)
    build_ch5(M)
    build_ch6(M)
    build_ch7(M, gm)
    return M


def sheet_mat(name, k):
    """方眼紙の画面（3章）。UV のマス（256 × 240）ごとに、ぬったか（番号 < ぬった数）で、例のゲームの絵か白いマスかを選ぶ。
    ref：お手本の絵の濃さ（12-01〜12-03 は絵が見える → 12-04 で消える）。grid：マスの線の濃さ（12-03 から）"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    b.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sp.inputs[0])
    def mth(op, a_, b_=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    u = sp.outputs["X"]; v = sp.outputs["Y"]
    col = mth("FLOOR", mth("MULTIPLY", u, float(PL.SC_W))); row = mth("FLOOR", mth("MULTIPLY", mth("SUBTRACT", 1.0, v), float(PL.SC_H)))
    idx = mth("ADD", mth("MULTIPLY", row, float(PL.SC_W)), col)
    nv = nt.nodes.new("ShaderNodeValue"); nv.name = "painted"
    pnt = mth("LESS_THAN", idx, nv.outputs[0])
    rv = nt.nodes.new("ShaderNodeValue"); rv.name = "ref"; gv = nt.nodes.new("ShaderNodeValue"); gv.name = "grid"
    show = mth("MAXIMUM", pnt, rv.outputs[0])
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(TEX21, "screen4.png")); tx.interpolation = 'Closest'; L(tc.outputs["UV"], tx.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0.97, 0.97, 0.96, 1); L(tx.outputs["Color"], mx.inputs[7]); L(show, mx.inputs["Factor"])
    # マスの線：マスのはしの 7 % を灰色に
    fu = mth("FRACT", mth("MULTIPLY", u, float(PL.SC_W))); fv = mth("FRACT", mth("MULTIPLY", v, float(PL.SC_H)))
    edge = mth("MAXIMUM", mth("LESS_THAN", fu, 0.07), mth("LESS_THAN", fv, 0.07))
    gl = mth("MULTIPLY", edge, gv.outputs[0])
    mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = 'RGBA'; L(mx.outputs[2], mx2.inputs[6]); mx2.inputs[7].default_value = (0.55, 0.58, 0.62, 1); L(gl, mx2.inputs["Factor"])
    L(mx2.outputs[2], b.inputs["Base Color"]); L(mx2.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.25
    return m, nv, rv, gv


def _keyval(node, pts, interp="LINEAR"):
    """シェーダーの値のノードに、(時刻, 値) のキーを打つ"""
    for t_, v_ in pts:
        node.outputs[0].default_value = v_; node.outputs[0].keyframe_insert("default_value", frame=f(t_))
    ad = node.id_data.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = interp


def build_ch3(M, gm):
    """3章（S11〜S13）：入れ物・方眼紙の画面 3 枚・色えんぴつ。まるロボの動き（絵コンテ表 3章）"""
    # ---- 入れ物（透明な箱）と、中のつぶ
    cx, cy, _ = PL.CONT; A = PL.CONT_A; wt = 0.0015; inner = A - 2 * wt
    croot = empty((cx, cy, 0.0)); croot.name = "container"
    glass = _m("g_cont", "#BFDCE6", rough=0.05, trans=0.6, alpha=0.5)   # 見直し：すきとおりすぎて、何か分からなかった → ふちが見える濃さに
    cube(glass, (0, 0, wt / 2), (A, A, wt), parent=croot)
    for (dx, dy, sx, sy) in ((0, (A - wt) / 2, A, wt), (0, -(A - wt) / 2, A, wt), ((A - wt) / 2, 0, wt, A - 2 * wt), (-(A - wt) / 2, 0, wt, A - 2 * wt)):
        cube(glass, (dx, dy, A / 2), (sx, sy, A), parent=croot)
    fill = cube(gm, (0, 0, wt + inner / 2), (inner * 0.995, inner * 0.995, inner), parent=croot); fill.name = "cont_fill"
    # たまった高さ：fill を底から伸ばす（scale z と location z）。0.25 秒ごとにキー
    lvl = empty((cx, cy, wt)); lvl.name = "cont_level"
    t_a, t_b = PL.T_HOPS[3] - 0.2, PL.T_SPILL + 0.1
    tt = t_a; ks = []
    while tt <= t_b + 1e-6:
        fr_ = min(1.0, PL.grains(tt) / PL.CONT_N); ks.append((tt, fr_)); tt += 0.25
    for t_, fr_ in [(-100.0, 0.0)] + ks:
        h_ = max(0.0004, inner * fr_)
        kscale(fill, t_, (1.0, 1.0, h_ / inner), "LINEAR"); key(fill, "location", t_, (0, 0, wt + h_ / 2), "LINEAR"); key(lvl, "location", t_, (cx, cy, wt + h_), "LINEAR")
    vis(croot, PL.T_CONT); kscale(croot, -100.0, 0.001, "CONSTANT"); kscale(croot, PL.T_CONT, 0.001); kscale(croot, PL.T_CONT + 0.3, 1.0)
    for o in croot.children: vis(o, PL.T_CONT)
    track("cont", croot, A + 0.01); track("cont_c", croot, A / 2)
    ev(PL.T_CONT, "pop", 0.3, "cont_c")
    # 早送りの間、上からつぶがふって入る（中の面より下は消す）
    rain("rain_c", (cx - inner / 2, cy - inner / 2, cx + inner / 2, cy + inner / 2), A + 0.05, 0.25, 30, 0.0012, gm, PL.T_FF0, PL.T_SPILL + 0.6, level_ob=lvl, seed=31)   # 上からふるのは、まるロボがかぶさる前に止む（試しの絵：かぶさった顔からつぶがしたたって見えた）。こぼれるのは上の山から続く
    # あふれる（v3 のコメント 6:56「溢れ方は上から溢れる感じにして」：前は 4 つの面の外に、つぶが浮いてふっていた）
    #   ① 入れ物の上に、つぶの山がもり上がる ② 山のすそから、ふちをこえてすべり出て、外の面にそって落ちる ③ 下に山ができ、大きくなる
    top = cone_pile("spilltop", (cx, cy, A), inner * 0.62, 0.008, gm, PL.T_SPILL - 0.2, PL.T_SPILL + 0.5, dome=True)
    for k_, (dx, dy) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
        if dx: ar_ = (cx + dx * (A / 2 - 0.004) - 0.0015, cy - A / 2 + 0.002, cx + dx * (A / 2 - 0.004) + 0.0015, cy + A / 2 - 0.002)
        else: ar_ = (cx - A / 2 + 0.002, cy + dy * (A / 2 - 0.004) - 0.0015, cx + A / 2 - 0.002, cy + dy * (A / 2 - 0.004) + 0.0015)
        rain("spill%d" % k_, ar_, A + 0.004, 0.22, 220, 0.0016, gm, PL.T_SPILL, PL.T_SPILL1, z_floor=0.002, seed=40 + k_, out=(dx, dy), slide=0.0065, vs=0.06)
    for k_, (dx, dy) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
        cone_pile("spillpile%d" % k_, (cx + dx * (A / 2 + 0.006), cy + dy * (A / 2 + 0.006), 0.0), 0.024, 0.010, gm, PL.T_SPILL + 0.15, PL.T_SPILL + 5.0)   # 13-04 のあいだに大きくなる（試しの絵：13-07 までかけて大きくすると、13-04 ではまだ小さかった）
    track("spill_top", croot, A + 0.006)
    for i_ in range(5): ev(PL.T_SPILL + 0.05 + 0.9 * i_, "sand_heavy", 0.25, "")
    # ---- 色えんぴつ 4 本
    proot = empty((0.2, -1.95, 0.0)); proot.name = "pencils"; track("pencils", proot, 0.2)
    for i_, (pp, colh) in enumerate(zip(PL.PENC, PL.PENC_COL)):
        pr = empty(pp); pm = _m("g_pen%d" % i_, colh, rough=0.5)
        b_ = cyl(pm, (0, 0.0, 0.025), 0.025, 0.48, rot=(R(90), 0, 0), parent=pr, verts=6)
        tip = bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.025, radius2=0.004, depth=0.11, location=(0, 0.295, 0.025), rotation=(R(-90), 0, 0)); tp = bpy.context.object; tp.parent = pr
        tp.data.materials.append(_m("g_wood%d" % i_, "#E8C9A0", rough=0.6))
        lead = sphere(pm, (0, 0.35, 0.025), 0.006, parent=pr)
        kscale(pr, -100.0, 0.001, "CONSTANT"); kscale(pr, PL.T_PENC[i_], 0.001); kscale(pr, PL.T_PENC[i_] + 0.25, 1.0)
        vis(pr, PL.T_PENC[i_], PL.T_CH4); [vis(o, PL.T_PENC[i_], PL.T_CH4) for o in pr.children]   # 4章の頭で片づける
        ev(PL.T_PENC[i_], "pop", 0.25, "pencils")
    # ---- 方眼紙の画面 3 枚（原点を奥の左はしに置き、そこから広がる）
    for k_ in range(3):
        x0 = PL.sheet_x0(k_)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); sh = bpy.context.object; sh.name = "sheet%d" % k_
        for vv in sh.data.vertices: vv.co.x = (vv.co.x + 0.5) * PL.SHW; vv.co.y = (vv.co.y - 0.5) * PL.SHD
        sh.location = (x0, PL.SY1, 0.004)
        sm_, nv, rv, gv = sheet_mat("g_sheet%d" % k_, k_); sh.data.materials.append(sm_)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(x0 + PL.SHW / 2, PL.SY1 - PL.SHD / 2, 0.002)); bd = bpy.context.object; bd.name = "sheet_border%d" % k_
        bd.scale = (PL.SHW + 0.3, PL.SHD + 0.3, 1); bd.data.materials.append(_m("g_sheetb%d" % k_, "#2C3E66", rough=0.7)); bd.parent = sh; bd.matrix_parent_inverse = sh.matrix_world.inverted()
        if k_ == 0:
            ta, tb = PL.T_SHEET0, PL.T_SHEET1
            _keyval(rv, [(-100.0, 1.0), (PL.T_BLANK, 1.0), (PL.T_BLANK + 0.5, 0.0)]); _keyval(gv, [(-100.0, 0.0), (PL.T_GRID, 0.0), (PL.T_GRID + 0.6, 1.0)])
        else:
            ta = (PL.T_S2_0 if k_ == 1 else PL.T_S3_0) - 0.5; tb = ta + 0.45
            _keyval(rv, [(-100.0, 0.0)]); _keyval(gv, [(-100.0, 1.0)])
        tt = ta; pts = [(-100.0, 0.0)]
        t_end = {0: PL.T_FF1, 1: PL.T_S2_1, 2: PL.T_S3_1}[k_]
        tt = min(PL.T_HOPS[0] - 0.05, ta) if k_ == 0 else ta
        while tt <= t_end + 0.3:
            pts.append((tt, float(PL.painted(tt, k_)) + 0.5)); tt += 1.0 / 24 if k_ == 0 and tt < PL.T_FF0 else 0.125
        _keyval(nv, pts, "CONSTANT")
        kscale(sh, -100.0, (0.001, 0.001, 1.0), "CONSTANT"); kscale(sh, ta, (0.001, 0.001, 1.0)); kscale(sh, tb, (1.0, 1.0, 1.0))
        vis(sh, ta, PL.T_CH4); vis(bd, ta, PL.T_CH4)   # 4章の頭で片づける
        mid = empty((x0 + PL.SHW / 2, PL.SY1 - PL.SHD / 2, 0)); track("sheet%d" % k_, mid, 2.0)
        if k_ == 0:
            track("sh_top", empty((x0 + PL.SHW / 2, PL.SY1, 0)), 0.5); track("sh_left", empty((x0, PL.SY1 - PL.SHD / 2, 0)), 0.5)
            ev(ta, "shimmer", 0.25, "")
    c4 = PL.cell_c(1.5, 0); track("cells4", empty(c4), 0.02)
    ev(PL.T_FF0 + 0.1, "sand_soft", 0.15, ""); ev(PL.T_FF1 - 0.4, "pop", 0.25, ""); ev(PL.T_S2_0 + 0.1, "sand_soft", 0.15, ""); ev(PL.T_S3_0 + 0.1, "sand_soft", 0.15, "")
    ev(PL.T_HOPS[3] + 0.5, "potn", 0.3, "")
    # ---- まるロボ
    M.walk(PL.T_WALK3, s("11-02") + 2.6, PL.P_C1)   # 1.8 m を約 9 秒（0.4 倍は 0.9 m に約 4.6 秒）。11-02 の寄りでは、奥から歩いてくる
    M.at(s("11-02") + 3.9, face=FACE(PL.CONT[0] - PL.P_C1[0], PL.CONT[1] - PL.P_C1[1])); M.peer(s("11-03") + 0.2, dur=1.6)
    M.nod(e("11-03") - 0.5, n=1)
    M.at(s("11-04") + 0.3, look=10); M.hop(e("11-04") - 0.2)
    M.at(s("12-01") + 1.9, face=FACE(1.0, -1.0)); M.at(s("12-01") + 2.6, look=-6)
    M.walk(s("12-04") + 0.3, s("12-05") - 0.1, PL.P_C2)
    M.at(s("12-05") + 0.3, face=FACE(0.0, -1.0)); M.at(T_PENC_LOOK := PL.T_PENC[0], look=-14)
    M.at(s("12-06") + 0.3, face=FACE(1.0, 0.0), look=0)
    for i_, th in enumerate(PL.T_HOPS):
        M.hopto(th, PL.cell_c(i_, 0))
    M.at(s("12-07") + 2.5, face=FACE(-1.0, 0.0))
    M.walk(PL.T_FF0 + 0.8, s("12-10") - 0.2, PL.P_C3)
    M.at(s("12-10") + 0.2, face=FACE(PL.CONT[0] - PL.P_C3[0], PL.CONT[1] - PL.P_C3[1])); M.peer(s("12-10") + 0.4, dur=1.8)
    # v4：びっくり（2.1 秒）は 13-03 の寄りに映らず（まるロボは画面の外・音も鳴らない）、そのせいで走り出しが 2 秒遅れた → あふれたらすぐ走る
    M.run(PL.T_SPILL + 0.3, PL.T_SPILL + 2.45, PL.P_PRESS)   # v3 のコメントの見直し：かぶせるのが 13-04 の終わり 1 秒だけだった → 13-04 の頭で入ってきて、1 秒後にはかぶせる。歩くと、びっくりのあとで 2.15 秒遅れた（遅れの記録）→ 急いでふさぎに走る   # 見直し：離れたまま傾くだけで、ふさいで見えなかった → 入れ物のとなりへ寄ってからかぶせる（びっくりのあと。早いと 2.5 秒遅れた）
    M.at(PL.T_SPILL + 2.55, face=FACE(PL.CONT[0] - PL.P_PRESS[0], PL.CONT[1] - PL.P_PRESS[1]))
    M.at(PL.T_SPILL + 4.0, face=FACE(PL.CONT[0] - PL.P_PRESS[0], PL.CONT[1] - PL.P_PRESS[1])); M.at(PL.T_PRESS1 + 1.2, face=FACE(PL.CONT[0] - PL.P_PRESS[0], PL.CONT[1] - PL.P_PRESS[1]))   # 待ちを 3.2 秒より短く切る（長い待ちには、きょろきょろが自動で入る。かぶさっている最中に入れない）
    M.lean(PL.T_SPILL + 2.7, PL.T_SPILL + 3.4, 42, hold=PL.T_PRESS1 + 0.6 - (PL.T_SPILL + 3.4))   # 0.7 秒でかぶさり、13-04 の終わりまでかぶさったまま（前は 13-04 の終わりにやっと 42 度）
    M.wobble(PL.T_SPILL + 3.2, PL.T_PRESS1 + 0.6, deg=6, period=0.3)
    M.backstep(e("13-05") - 0.6, 0.22)                     # しょんぼりで前へ倒れると入れ物に入りこんだ（maru_gap 100 点）→ 先に一歩下がる
    M.gakkuri(s("13-06") + 0.3, e("13-06"))
    M.confused(wp("13-07", "どうした") + 0.2)



def tile_mat(name, tag, W_, H_, reveal=False):
    """4章：四角の画面・押して作る世界（tiles_<tag>.png）。値のノード：tgrid（四角の線）・cgrid（マスの細い線）・ring0〜4（その種類の四角の輪）・
    reveal なら now（場面の時刻。tiles_st_rev.png の時刻より後の四角だけ絵を出す）・frame（まだの所のわくの線）"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; L = nt.links.new
    b.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sp.inputs[0])
    def mth(op, a_, b_=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    def img(fn, noncolor):
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(TEX21, fn)); tx.interpolation = 'Closest'
        if noncolor: tx.image.colorspace_settings.name = "Non-Color"
        L(tc.outputs["UV"], tx.inputs[0]); return tx
    def val(nm, v0=0.0):
        n = nt.nodes.new("ShaderNodeValue"); n.name = nm; n.outputs[0].default_value = v0; return n
    u = sp.outputs["X"]; v = sp.outputs["Y"]
    tu = mth("MULTIPLY", u, float(W_)); tv = mth("MULTIPLY", mth("SUBTRACT", 1.0, v), float(H_))
    fu, fv = mth("FRACT", tu), mth("FRACT", tv)
    pic = img("tiles_%s.png" % tag, False)
    col = pic.outputs["Color"]; vals = {}
    def mix(c_, rgb, fac):
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L(c_, mx.inputs[6]); mx.inputs[7].default_value = (*rgb, 1); L(fac, mx.inputs["Factor"]); return mx.outputs[2]
    if reveal:
        rv = img("tiles_%s_rev.png" % tag, True)
        trev = mth("ADD", mth("MULTIPLY", rv.outputs["Color"], 0.0), 0.0)
        sepc = nt.nodes.new("ShaderNodeSeparateColor"); L(rv.outputs["Color"], sepc.inputs[0])
        trev = mth("ADD", mth("MULTIPLY", sepc.outputs[0], REV_T1 - REV_T0), REV_T0)
        vals["now"] = val("now")
        notyet = mth("GREATER_THAN", trev, vals["now"].outputs[0])
        col = mix(col, (0.55, 0.74, 0.45), notyet)                      # まだ押していない四角は、地面より少し明るい緑
        vals["frame"] = val("frame")
        fe = mth("MAXIMUM", mth("MAXIMUM", mth("LESS_THAN", fu, 0.03), mth("GREATER_THAN", fu, 0.97)), mth("MAXIMUM", mth("LESS_THAN", fv, 0.03), mth("GREATER_THAN", fv, 0.97)))
        col = mix(col, (0.86, 0.92, 0.82), mth("MULTIPLY", mth("MULTIPLY", fe, notyet), vals["frame"].outputs[0]))
    # マスの細い線（四角の中の 8 × 8）
    vals["cgrid"] = val("cgrid")
    cu, cv = mth("FRACT", mth("MULTIPLY", tu, 8.0)), mth("FRACT", mth("MULTIPLY", tv, 8.0))
    ce = mth("MAXIMUM", mth("LESS_THAN", cu, 0.06), mth("LESS_THAN", cv, 0.06))
    col = mix(col, (0.45, 0.48, 0.52), mth("MULTIPLY", ce, vals["cgrid"].outputs[0]))
    # 四角の線
    vals["tgrid"] = val("tgrid")
    te = mth("MAXIMUM", mth("MAXIMUM", mth("LESS_THAN", fu, 0.025), mth("GREATER_THAN", fu, 0.975)), mth("MAXIMUM", mth("LESS_THAN", fv, 0.025), mth("GREATER_THAN", fv, 0.975)))
    col = mix(col, (0.98, 0.98, 0.98), mth("MULTIPLY", te, vals["tgrid"].outputs[0]))
    # 同じ種類の四角の輪（ふちの 12 %）
    kd = img("tiles_%s_kind.png" % tag, True); sk = nt.nodes.new("ShaderNodeSeparateColor"); L(kd.outputs["Color"], sk.inputs[0])
    kid = mth("ROUND", mth("DIVIDE", mth("MULTIPLY", sk.outputs[0], 255.0), 40.0))
    re = mth("MAXIMUM", mth("MAXIMUM", mth("LESS_THAN", fu, 0.16), mth("GREATER_THAN", fu, 0.84)), mth("MAXIMUM", mth("LESS_THAN", fv, 0.12), mth("GREATER_THAN", fv, 0.84)))
    glow = None
    RINGC = {PL.K_SKY: (0.55, 0.92, 1.0), PL.K_CLOUD: (1.0, 0.72, 0.0), PL.K_BUSH: (0.6, 1.0, 0.5), PL.K_BLOCK: (1.0, 0.72, 0.0), PL.K_GROUND: (1.0, 0.62, 0.3)}
    for k_, rgb in RINGC.items():
        vals["ring%d" % k_] = val("ring%d" % k_)
        mk = mth("MULTIPLY", mth("MULTIPLY", mth("LESS_THAN", mth("ABSOLUTE", mth("SUBTRACT", kid, float(k_))), 0.5), re), vals["ring%d" % k_].outputs[0])
        if reveal: mk = mth("MULTIPLY", mk, mth("SUBTRACT", 1.0, notyet))
        col = mix(col, rgb, mk); glow = mk if glow is None else mth("MAXIMUM", glow, mk)
    L(col, b.inputs["Base Color"]); L(col, b.inputs["Emission Color"])
    L(mth("ADD", 0.25, mth("MULTIPLY", glow, 1.4)), b.inputs["Emission Strength"])   # 輪は少し光る（光は弱め：台本の注文）
    return m, vals


REV_T0, REV_T1 = 480.0, 510.0                    # make_tex21.py と同じ（絵が出る時刻の表の幅）


def tile_plane(name, x0, y1, W_, H_, m):
    """原点を奥の左はしに置いた、地面に寝かせた板（W_ × H_ の四角）"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); sh = bpy.context.object; sh.name = name
    for vv in sh.data.vertices: vv.co.x = (vv.co.x + 0.5) * W_ * PL.TILE; vv.co.y = (vv.co.y - 0.5) * H_ * PL.TILE
    sh.location = (x0, y1, 0.004); sh.data.materials.append(m)
    return sh


def stamp(name, kind, img=None, pics=False):
    """はんこ：30 cm 角・厚さ 9 cm の板（下の面に絵）と、木の持ち手（22 cm 角・4 cm。上に絵）。原点は下の面のまん中。
    img：絵の画像（6章の主人公）。pics=True のときは (root, 上の絵, 下の絵) を返す（絵を替えるため）"""
    root = empty((0, 0, 0)); root.name = name
    wood = _m("g_wood_st", "#D7B07A", rough=0.6); wood2 = _m("g_wood_st2", "#B9874F", rough=0.6)
    cube(wood, (0, 0, PL.ST_BODY / 2), (PL.TILE, PL.TILE, PL.ST_BODY), parent=root, bevel=0.006)
    cube(wood2, (0, 0, PL.ST_BODY + PL.ST_GRIP / 2), (PL.ST_GRIP_W, PL.ST_GRIP_W, PL.ST_GRIP), parent=root, bevel=0.006)
    fn = img or ("tile_%d.png" % kind)
    pm = img_tex_mat("g_" + os.path.splitext(fn)[0], fn, emit=0.2)
    for n_ in pm.node_tree.nodes:
        if n_.type == "TEX_IMAGE": n_.interpolation = 'Closest'
    pls = []
    for z_, s_ in ((PL.ST_TOP + 0.0008, PL.ST_GRIP_W * 0.96), (-0.0006, PL.TILE * 0.98)):
        bpy.ops.mesh.primitive_plane_add(size=s_, location=(0, 0, z_)); pl = bpy.context.object; pl.data.materials.append(pm); pl.parent = root
        if z_ < 0: pl.rotation_euler = (math.pi, 0, 0)
        pls.append(pl)
    return (root, pls[0], pls[1]) if pics else root


def maru_cap(M, t_on):
    """まるロボの赤い帽子（つばのある帽子。前にまるロボの印＝目の形）。体（torso）の子にして、傾く・跳ぶ・回るに全部ついていく。
    座標は体の中の大きさ（体の楕円の半径 0.51 × 0.46 × 0.49。前が +y、目は y 0.45〜0.58・高さ 0〜0.3、アンテナは左上 (−0.27, −0.04, 0.38)）。
    本物のゲームの主人公の帽子（赤い帽子に白い丸と文字 1 つ）には似せない：印は、まるロボの目（紺の輪に青緑）"""
    red = _m("g_cap", "#D8332B", rough=0.55); red2 = _m("g_cap2", "#B8261F", rough=0.55)
    root = empty((0, 0, 0)); root.name = "maru cap"; root.parent = M.torso; root.matrix_parent_inverse.identity(); root.location = (0, 0, 0)
    def child(o, loc, rot=(0, 0, 0)):
        o.parent = root; o.matrix_parent_inverse.identity(); o.location = loc; o.rotation_euler = rot; return o
    # 頭をおおう丸い所（半分の楕円）
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=(0, 0, 0)); cr = bpy.context.object; cr.name = "cap crown"
    import bmesh as _bm
    bm = _bm.new(); bm.from_mesh(cr.data); _bm.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context="VERTS"); bm.to_mesh(cr.data); bm.free()
    for v in cr.data.vertices: v.co.x *= 0.40; v.co.y *= 0.38; v.co.z *= 0.24
    cr.data.materials.append(red); bpy.ops.object.shade_smooth(); child(cr, (0, -0.02, 0.33))
    # つば（前へ。少し下へ傾ける。目のふち（上のはし 0.295）より上）
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.0, depth=1.0, location=(0, 0, 0)); br = bpy.context.object; br.name = "cap brim"
    br.scale = (0.30, 0.21, 0.024); br.data.materials.append(red2); child(br, (0, 0.42, 0.335), (math.radians(-12), 0, 0))
    # 上のボタン
    child(sphere(red2, (0, 0, 0), 0.045), (0, -0.02, 0.565))
    # まるロボの印（白い丸に、紺の輪と青緑の目）。前の上、面の向き（上へ 53 度）に貼る
    n_ = Vector((0, 0.6, 0.8)); c0 = Vector((0, 0.271, 0.484)) + n_ * 0.006
    for r_, col_, dz_ in ((0.13, "#F4F6F8", 0.0), (0.105, "#1E2A3A", 0.004), (0.078, "#3CC7C0", 0.008)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r_, depth=0.006, location=(0, 0, 0)); d_ = bpy.context.object; d_.name = "cap mark"
        d_.data.materials.append(_m("g_capmark_" + col_[1:], col_, rough=0.4, emit=0.15 if col_ == "#3CC7C0" else 0.0)); child(d_, tuple(c0 + n_ * dz_), (math.radians(-36.9), 0, 0))
    # 出てくる：ぽんと乗る
    kscale(root, -100.0, 0.001, "CONSTANT"); kscale(root, t_on, 0.001); kscale(root, t_on + 0.25, 1.0)
    vis(root, t_on); [vis(o_, t_on) for o_ in root.children]
    ev(t_on, "pop", 0.3, "maru_c")
    return root


def build_ch4(M, gm):
    """4章（S14〜S15）：四角の画面・はんこ・押して作る世界。まるロボの動き（絵コンテ表 4章）"""
    # ---- 四角の画面（入れ物の西）
    tm, tv_ = tile_mat("g_tscreen", "ts", PL.TS_W, PL.TS_H)
    ts = tile_plane("tscreen", PL.TSX0, PL.TSY1, PL.TS_W, PL.TS_H, tm)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(PL.TSX0 + PL.TS_W * PL.TILE / 2, PL.TSY1 - PL.TS_H * PL.TILE / 2, 0.002)); bd = bpy.context.object; bd.name = "tscreen_border"
    bd.scale = (PL.TS_W * PL.TILE + 0.12, PL.TS_H * PL.TILE + 0.12, 1); bd.data.materials.append(_m("g_tsb", "#2C3E66", rough=0.7)); bd.parent = ts; bd.matrix_parent_inverse = ts.matrix_world.inverted()
    kscale(ts, -100.0, (0.001, 0.001, 1.0), "CONSTANT"); kscale(ts, PL.T_TS0, (0.001, 0.001, 1.0)); kscale(ts, PL.T_TS1, (1.0, 1.0, 1.0))
    vis(ts, PL.T_TS0); vis(bd, PL.T_TS0); ev(PL.T_TS0, "shimmer", 0.25, "")
    _keyval(tv_["tgrid"], [(-100.0, 0.0), (PL.T_TGRID, 0.0), (PL.T_TGRID + 0.8, 0.85)])
    _keyval(tv_["cgrid"], [(-100.0, 0.0), (PL.T_CGRID, 0.0), (PL.T_CGRID + 0.6, 0.6), (e("14-03") + 0.3, 0.6), (e("14-03") + 0.8, 0.0)])
    _keyval(tv_["ring%d" % PL.K_CLOUD], [(-100.0, 0.0), (PL.T_RING_CLOUD, 0.0), (PL.T_RING_CLOUD + 0.3, 1.0), (e("14-04") + 0.2, 1.0), (e("14-04") + 0.6, 0.0)])
    _keyval(tv_["ring%d" % PL.K_SKY], [(-100.0, 0.0), (PL.T_RING_SKY, 0.0), (PL.T_RING_SKY + 0.3, 0.7), (e("14-05") + 0.2, 0.7), (e("14-05") + 0.6, 0.0)])
    ev(PL.T_TGRID, "shimmer", 0.2, ""); ev(PL.T_RING_CLOUD, "pi", 0.2, ""); ev(PL.T_RING_SKY, "shimmer", 0.2, "")
    zc = PL.ts_c(*PL.ZT); track("zt", empty(zc), 0.0)
    fr_ = empty(zc); fr_.name = "zt_frame"; om_ = _m("g_ztf", "#F08A24", rough=0.5, emit=0.6)
    for (dx_, dy_, sx_, sy_) in ((0, PL.TILE / 2, PL.TILE + 0.02, 0.012), (0, -PL.TILE / 2, PL.TILE + 0.02, 0.012), (PL.TILE / 2, 0, 0.012, PL.TILE + 0.02), (-PL.TILE / 2, 0, 0.012, PL.TILE + 0.02)):
        cube(om_, (dx_, dy_, 0.008), (sx_, sy_, 0.006), parent=fr_)
    vis(fr_, s("14-03") - 0.2, e("14-03") + 0.4); [vis(o_, s("14-03") - 0.2, e("14-03") + 0.4) for o_ in fr_.children]   # 14-03：「1つの四角」がどれか分かるように
    track("ts_mid", empty((PL.TSX0 + PL.TS_W * PL.TILE / 2, PL.TSY1 - PL.TS_H * PL.TILE / 2, 0)), 0.0)
    # ---- 押して作る世界（入れ物の東。はじめは何もない地面に、うすいわく）
    sm_, sv_ = tile_mat("g_strip", "st", PL.ST_W, PL.ST_H, reveal=True)
    st = tile_plane("strip", PL.STX0, PL.STY1, PL.ST_W, PL.ST_H, sm_)
    _keyval(sv_["now"], [(400.0, 400.0), (600.0, 600.0)])
    _keyval(sv_["frame"], [(-100.0, 0.0), (PL.T_FRAME, 0.0), (PL.T_FRAME + 0.6, 1.0)])
    for j_, (k_, t_) in enumerate(zip((PL.K_SKY, PL.K_GROUND, PL.K_BLOCK), PL.T_RING4)):   # 1 種類ずつ順に（次が光ったら前は消す。全部が重なると、順が分からなかった）
        t_off = PL.T_RING4[j_ + 1] if j_ < 2 else e("15-10") + 1.2
        _keyval(sv_["ring%d" % k_], [(-100.0, 0.0), (t_, 0.0), (t_ + 0.3, 0.8 if k_ == PL.K_SKY else 1.0), (t_off, 0.8 if k_ == PL.K_SKY else 1.0), (t_off + 0.3, 0.0)])
        ev(t_, "shimmer", 0.2, "")
    vis(st, PL.T_FRAME - 0.05); ev(PL.T_FRAME, "shimmer", 0.2, "")
    track("strip_mid", empty((PL.STX0 + PL.ST_W * PL.TILE / 2, PL.STY1 - PL.ST_H * PL.TILE / 2, 0)), 0.0)
    # ---- はんこ 4 つ（空・地面・石のブロック・雲）
    S_ = [stamp("stamp%d" % i, k) for i, k in enumerate(PL.ST_KIND)]
    def keypath(ob, ts_, fn):
        for t_ in ts_: key(ob, "location", t_, fn(t_), "LINEAR")
    def frange(a, b, dt=1 / 24.0):
        if abs(dt - 1 / FPS) < 1e-9:              # コマの時刻ちょうどに打つ（丸めると、乗っているまるロボ（運ばれる親はコマちょうど）と半コマずれ、
            k0 = math.ceil((a - CLOCK["T0"]) * FPS - 1e-9); k1 = math.floor((b - CLOCK["T0"]) * FPS + 1e-9)   # 速い所で 2〜5 cm 入りこんだ：maru_gap）
            return [CLOCK["T0"] + k / FPS for k in range(k0, k1 + 1)]
        n = max(1, int(round((b - a) / dt))); return [a + (b - a) * i / n for i in range(n + 1)]
    def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
    def lerp(p, q, u): return tuple(p[i] + (q[i] - p[i]) * u for i in range(3))
    def hover(i, t_):
        """15-03〜15-04：並んで浮かぶ（そろってはねる）"""
        x, y, z = PL.LINEUP[i]; z += 0.02 * math.sin(2 * math.pi * 0.5 * t_ + i)
        if PL.T_BOUNCE + 0.08 * i <= t_ <= PL.T_BOUNCE + 0.08 * i + 0.45: z += 0.10 * math.sin(math.pi * (t_ - PL.T_BOUNCE - 0.08 * i) / 0.45)
        return (x, y, z)
    home = {}
    for i, k in enumerate(PL.ST_KIND):
        if k == PL.K_GROUND: home[i] = PL.PAD
        else: c_ = PL.st_c(0, PL.ST_HOME[k]); home[i] = (c_[0], c_[1], 0.35)
    def front_x(t_):
        """早送りで押していく列（左から何番目の四角まで）"""
        if t_ <= PL.T_FF40: return 0.0
        return min(PL.ST_W - 1.0, (PL.ST_W - 1.0) * (t_ - PL.T_FF40) / (PL.T_FF41 - PL.T_FF40))
    for i, k in enumerate(PL.ST_KIND):
        ob = S_[i]
        if k == PL.K_CLOUD:                       # 15-01：雲の四角の絵が浮き上がって、はんこになる → 15-03 で飛んで並ぶ
            z0 = (zc[0], zc[1], 0.006); z1 = (zc[0], zc[1], 0.40)
            key(ob, "location", -100.0, z0, "CONSTANT"); key(ob, "location", PL.T_LIFT0, z0)
            kscale(ob, -100.0, (1.0, 1.0, 0.02), "CONSTANT"); kscale(ob, PL.T_LIFT0, (1.0, 1.0, 0.02)); kscale(ob, PL.T_LIFT0 + 0.6, (1.0, 1.0, 0.02)); kscale(ob, PL.T_LIFT1, (1.0, 1.0, 1.0))
            keypath(ob, frange(PL.T_LIFT0, PL.T_LIFT0 + 0.9), lambda t_: lerp(z0, z1, ease((t_ - PL.T_LIFT0) / 0.9)))
            keypath(ob, frange(PL.T_LIFT0 + 0.95, PL.T_STAMP_IN[3] - 0.9, 0.25), lambda t_: (z1[0], z1[1], z1[2] + 0.03 * math.sin(2 * math.pi * 0.4 * (t_ - PL.T_LIFT0))))
            ob.rotation_euler = (0, 0, 0); key(ob, "rotation_euler", PL.T_LIFT1, (0, 0, 0)); key(ob, "rotation_euler", PL.T_STAMP_IN[3] - 1.0, (0, 0, math.radians(360)))
            a_ = PL.T_STAMP_IN[3] - 0.9; p_ = (z1[0], z1[1], z1[2] + 0.03 * math.sin(2 * math.pi * 0.4 * (a_ - PL.T_LIFT0)))
            keypath(ob, frange(a_, PL.T_STAMP_IN[3]), lambda t_: lerp(p_, hover(i, PL.T_STAMP_IN[3]), ease((t_ - a_) / 0.9)))
            vis(ob, PL.T_LIFT0); [vis(o_, PL.T_LIFT0) for o_ in ob.children_recursive]
            ev(PL.T_LIFT0 + 0.6, "pop", 0.3, ""); ev(PL.T_STAMP_IN[3] - 0.1, "pop", 0.25, "")
        else:                                     # 15-03：言葉の時刻に、並ぶ所にぽんと出る
            key(ob, "location", -100.0, hover(i, PL.T_STAMP_IN[i]), "CONSTANT")
            kscale(ob, -100.0, 0.001, "CONSTANT"); kscale(ob, PL.T_STAMP_IN[i] - 0.05, 0.001); kscale(ob, PL.T_STAMP_IN[i] + 0.25, 1.0)
            vis(ob, PL.T_STAMP_IN[i] - 0.05); [vis(o_, PL.T_STAMP_IN[i] - 0.05) for o_ in ob.children_recursive]
            ev(PL.T_STAMP_IN[i], "pop", 0.25, "")
        t_in = PL.T_STAMP_IN[i]
        keypath(ob, frange(t_in, PL.T_TO_PAD0, 0.1), lambda t_, i=i: hover(i, t_))
        hp = hover(i, PL.T_TO_PAD0)
        keypath(ob, frange(PL.T_TO_PAD0, PL.T_TO_PAD1), lambda t_, i=i, hp=hp: lerp(hp, home[i], ease((t_ - PL.T_TO_PAD0) / (PL.T_TO_PAD1 - PL.T_TO_PAD0))))
        track("st%d" % i, ob, 0.0)
        if k == PL.K_GROUND:                      # まるロボを乗せて押す
            keypath(ob, frange(PL.T_TO_PAD1 + 0.05, PL.T_FF41 + 0.3), lambda t_: PL.ground_stamp(t_))
        else:                                     # 持ち場で浮かび、早送りで列にそって右へ（はねながら押す）
            def fly(t_, i=i):
                x0_, y0_, z0_ = home[i]
                c = front_x(t_); z = z0_ - 0.25 * abs(math.sin(math.pi * c)) if t_ > PL.T_FF40 else z0_ + 0.02 * math.sin(2 * math.pi * 0.5 * t_ + i)
                return (x0_ + c * PL.TILE, y0_, z)
            keypath(ob, frange(PL.T_TO_PAD1 + 0.05, PL.T_FF41 + 0.3), fly)
    for k_ in range(3): ev(PL.T_PON[k_], "stamp", 0.45, "st1")
    tt = PL.T_FF40 + 0.2
    while tt < PL.T_FF41: ev(tt, "stamp", 0.15, ""); tt += 0.33
    track("pad", empty(PL.PAD), 0.0)
    # ---- まるロボ
    M.walk(PL.T_WALK14, s("14-03"), PL.P_M14)            # 13-07 の首をかしげる（2.7 秒）のあとに歩き出す（s("14-02") + 0.8 では 2 秒遅れた）
    M.at(s("14-03") + 1.9, face=FACE(-1.0, 0.0)); M.at(s("14-03") + 2.6, look=-12)   # 向きを変えるのは寄りの間（映らない）
    M.at(PL.T_LIFT0 + 0.4, look=18); M.at(e("15-02"), look=0)
    M.walk(PL.T_WALK15, PL.T_TO_PAD1 - 0.1, PL.P_M15)
    M.at(PL.T_TO_PAD1 + 1.0, face=FACE(1.0, 0.0))       # 歩いて着いてから向きを変える（+0.1 では 0.9 秒遅れた）
    M.jump(PL.T_RIDE, (PL.PAD[0], PL.PAD[1], PL.ST_TOP))
    g0 = PL.ground_stamp(PL.T_RIDE + 0.05)
    M.carry(PL.T_RIDE + 0.05, PL.T_FF41 + 0.3, lambda t_: tuple(PL.ground_stamp(t_)[j] - g0[j] for j in range(3)))



def build_ch5(M):
    """5章（S17）：押す紙・インク台・雲のはんこで雲と草むら（絵コンテ表 5章）"""
    def tmat(nm, fn):
        m_ = img_tex_mat(nm, fn, emit=0.25)
        for n_ in m_.node_tree.nodes:
            if n_.type == "TEX_IMAGE": n_.interpolation = 'Closest'
        return m_
    t0 = s("17-01") - 1.0
    # ---- 押す紙（空 4 段・地面 1 段）と、押してできる雲・草むら
    bpy.ops.mesh.primitive_plane_add(size=1, location=(PL.P5X0 + PL.P5_W * PL.TILE / 2, PL.P5Y1 - PL.P5_H * PL.TILE / 2, 0.004)); pp = bpy.context.object; pp.name = "p5"
    pp.scale = (PL.P5_W * PL.TILE, PL.P5_H * PL.TILE, 1); pp.data.materials.append(tmat("g_p5", "tiles_p5.png")); vis(pp, t0)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(pp.location.x, pp.location.y, 0.002)); pb = bpy.context.object; pb.name = "p5_border"
    pb.scale = (PL.P5_W * PL.TILE + 0.08, PL.P5_H * PL.TILE + 0.08, 1); pb.data.materials.append(_m("g_p5b", "#2C3E66", rough=0.7)); vis(pb, t0)
    for nm_, fn_, cr_, tp_ in (("print_cloud", "tile5_cloud.png", PL.CLOUD5, PL.T_P1), ("print_bush", "tile5_bush.png", PL.BUSH5, PL.T_P2)):
        c_ = PL.p5_c(*cr_); bpy.ops.mesh.primitive_plane_add(size=PL.TILE, location=(c_[0], c_[1], 0.006)); pl = bpy.context.object; pl.name = nm_
        pl.data.materials.append(tmat("g_" + nm_, fn_)); vis(pl, tp_); track(nm_, pl, 0.0)
    # ---- インク台（4 つのくぼみ。17-09 でくるっと回って、草むらの組に替わる）
    ink = empty(PL.INKPAD); ink.name = "inkpad"
    body = cube(_m("g_inkpad", "#B9874F", rough=0.6), (0, 0, PL.INK_H / 2), (PL.INK_W, PL.INK_D, PL.INK_H), parent=ink, bevel=0.008); vis(body, PL.T_INK_IN)
    t_sw = (PL.T_SWAP + PL.T_SWAP1) / 2                    # 回っている途中（横を向いた所）で、くぼみの色を替える
    for set_, cols_ in ((0, PL.INK_CLOUD), (1, PL.INK_BUSH)):
        for i_, col_ in enumerate(cols_):
            w_ = cube(_m("g_ink%d_%d" % (set_, i_), col_, rough=0.25), ((i_ - 1.5) * 0.145, 0, PL.INK_H + 0.002), (0.12, 0.18, 0.006), parent=ink)
            if set_ == 0: vis(w_, PL.T_INK_IN, t_sw)
            else: vis(w_, t_sw)
    kscale(ink, -100.0, 0.001, "CONSTANT"); kscale(ink, PL.T_INK_IN, 0.001); kscale(ink, PL.T_INK_IN + 0.3, 1.0)
    key(ink, "rotation_euler", PL.T_SWAP, (0, 0, 0)); key(ink, "rotation_euler", PL.T_SWAP1, (0, 0, 2 * math.pi))
    track("inkpad", ink, 0.05); ev(PL.T_INK_IN, "pop", 0.3, "inkpad"); ev(PL.T_SWAP, "shimmer", 0.25, "inkpad")
    # ---- 雲のはんこ（4章の stamp3）：コマちょうどの時刻で動かす（乗るまるロボと半コマずらさない）
    st = bpy.data.objects["stamp%d" % PL.ST_KIND.index(PL.K_CLOUD)]
    k0 = math.ceil((PL.T_CD0 - 0.1 - CLOCK["T0"]) * FPS); k1 = math.floor((PL.T_OFF5 + 1.0 - CLOCK["T0"]) * FPS)
    for k_ in range(k0, k1 + 1):
        t_ = CLOCK["T0"] + k_ / FPS; key(st, "location", t_, PL.cloud5(t_), "LINEAR")
    for tp_ in (PL.T_P1, PL.T_P2): ev(tp_, "stamp", 0.45, "st3")
    # ---- 押して作った世界の雲の四角が光る（17-02）
    nv_ = bpy.data.materials["g_strip"].node_tree.nodes["ring%d" % PL.K_CLOUD]
    _keyval(nv_, [(-100.0, 0.0), (PL.T_RING17, 0.0), (PL.T_RING17 + 0.3, 1.0), (e("17-02") + 0.3, 1.0), (e("17-02") + 0.6, 0.0)])
    ev(PL.T_RING17, "pi", 0.2, "")
    track("strip_clouds", empty(PL.st_c(30, 1)), 0.0); track("cloud_home", empty(PL.C5_HOME), 0.0)
    # ---- まるロボ
    M.jump(PL.T_OFF4, PL.P_M17)
    M.walk(s("17-05"), s("17-06") + 0.6, PL.P_M17b)
    M.at(s("17-06") + 1.7, face=FACE(0.0, 1.0))   # 歩き終わってから（+1.0 では 0.7 秒遅れた）
    M.jump(PL.T_R5, (PL.C5_0[0], PL.C5_0[1], PL.ST_TOP))
    g5 = PL.cloud5(PL.T_R5 + 0.05)
    M.carry(PL.T_R5 + 0.05, PL.T_UP2 + 0.05, lambda t_: tuple(PL.cloud5(t_)[j] - g5[j] for j in range(3)))
    M.jump(PL.T_OFF5, PL.P_M17c)
    M.surprise(s("17-12") + 0.25)
    cx_, cy_, _ = PL.p5_c(*PL.CLOUD5); bx_, by_, _ = PL.p5_c(*PL.BUSH5)
    M.at(s("17-12") + 2.4, face=FACE(cx_ - PL.P_M17c[0], cy_ - PL.P_M17c[1]))   # びっくり（2.3 秒）のあとに、雲 → 草むらと見くらべる（1 回に約 1.4 秒。17-13 の上からの絵の前まで）
    M.at(s("17-13") + 0.25, face=FACE(bx_ - PL.P_M17c[0], by_ - PL.P_M17c[1]))
    M.at(s("17-14") + 0.5, face=FACE(0.0, -1.0))
    M.nod(wp("17-16", "2つ目") + 0.1, n=1)


def build_ch6(M):
    """6章（S18）：鏡・主人公のはんこ（右向き・左向き）・左右ひっくり返す（絵コンテ表 6章）"""
    def tmat(nm, fn):
        m_ = img_tex_mat(nm, fn, emit=0.25)
        for n_ in m_.node_tree.nodes:
            if n_.type == "TEX_IMAGE": n_.interpolation = 'Closest'
        return m_
    t0 = s("18-01") - 1.0
    # ---- 鏡：木のわくと、映る面（東西を向く。地面の下からせり上がる）
    mx, my, _ = PL.MIRROR; W_, H_ = PL.MIR_W, PL.MIR_H
    mir = empty((mx, my, -H_ - 0.3)); mir.name = "mirror"
    wood = _m("g_mirwood", "#9C6B3E", rough=0.55)
    fr = 0.07; z0 = 0.10                                       # わくの太さ・鏡の下のすき間（足）
    for (cy_, cz_, sy_, sz_) in ((0, z0 + H_ + fr / 2, W_ + 2 * fr, fr), (0, z0 - fr / 2, W_ + 2 * fr, fr),
                                 (-(W_ + fr) / 2, z0 + H_ / 2, fr, H_), ((W_ + fr) / 2, z0 + H_ / 2, fr, H_)):
        cube(wood, (0, cy_, cz_), (0.08, sy_, sz_), parent=mir, bevel=0.01)
    for sy_ in (-1, 1):
        cube(wood, (0, sy_ * (W_ / 2 + 0.02), z0 / 2), (0.34, 0.08, z0), parent=mir, bevel=0.01)   # 足
    glass = _m("g_mirror", "#F4F6F8", rough=0.0, metal=1.0)
    cube(glass, (0, 0, z0 + H_ / 2), (0.03, W_, H_), parent=mir)
    key(mir, "location", -100.0, (mx, my, -H_ - 0.3), "CONSTANT"); key(mir, "location", PL.T_MIR0, (mx, my, -H_ - 0.3))
    key(mir, "location", PL.T_MIR1, (mx, my, 0.0))
    vis(mir, PL.T_MIR0)
    for c_ in mir.children: vis(c_, PL.T_MIR0)
    track("mirror", empty((mx, my, z0 + H_ / 2)), 0.0); ev(PL.T_MIR0, "shimmer", 0.3, "mirror")
    # ---- 小さな押す紙と、押してできる絵
    bpy.ops.mesh.primitive_plane_add(size=1, location=(PL.P6X0 + PL.P6_W * PL.TILE / 2, PL.P6Y1 - PL.P6_H * PL.TILE / 2, 0.004)); pp = bpy.context.object; pp.name = "p6"
    pp.scale = (PL.P6_W * PL.TILE, PL.P6_H * PL.TILE, 1); pp.data.materials.append(tmat("g_p6", "tiles_p6.png")); vis(pp, t0)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(pp.location.x, pp.location.y, 0.002)); pb = bpy.context.object; pb.name = "p6_border"
    pb.scale = (PL.P6_W * PL.TILE + 0.08, PL.P6_H * PL.TILE + 0.08, 1); pb.data.materials.append(_m("g_p5b", "#2C3E66", rough=0.7)); vis(pb, t0)
    track("p6", empty((pp.location.x, pp.location.y, 0.0)), 0.0)
    for nm_, fn_, cr_, tp_ in (("print_r", "tile6_hero_r.png", PL.PR6_R, PL.T_PR1), ("print_l", "tile6_hero_l.png", PL.PR6_L, PL.T_PR2)):
        c_ = PL.p6_c(*cr_); bpy.ops.mesh.primitive_plane_add(size=PL.TILE, location=(c_[0], c_[1], 0.006)); pl = bpy.context.object; pl.name = nm_
        pl.data.materials.append(tmat("g_" + nm_, fn_)); vis(pl, tp_); track(nm_, pl, 0.0)
        ev(tp_, "stamp", 0.45, nm_)
    # ---- 主人公のはんこ：右向き（あとで左右が返る）・左向き（18-07 で消える）
    sr, top_r, bot_r = stamp("hs_r", 0, img="tile6_hero_r.png", pics=True)
    sl, _, _ = stamp("hs_l", 0, img="tile6_hero_l.png", pics=True)
    sr2, top_r2, bot_r2 = stamp("hs_r2", 0, img="tile6_hero_l.png", pics=True)   # 返ったあとの絵（左向き）。返る途中で入れかえる
    tm = (PL.T_FLIP0 + PL.T_FLIP1) / 2
    for ob_, tin_ in ((sr, PL.T_HS_IN[0]), (sl, PL.T_HS_IN[1])):
        kscale(ob_, -100.0, 0.001, "CONSTANT"); kscale(ob_, tin_, 0.001); kscale(ob_, tin_ + 0.3, 1.0)
        ev(tin_, "pop", 0.3, ob_.name)
    k0 = math.ceil((PL.T_HS_IN[0] - CLOCK["T0"]) * FPS); k1 = math.floor((PL.T_PR2 + 1.5 - CLOCK["T0"]) * FPS)
    for ob_ in (sr, sr2):
        for k_ in range(k0, k1 + 1):
            t_ = CLOCK["T0"] + k_ / FPS; key(ob_, "location", t_, PL.hero_r(t_), "LINEAR")
    # 返る：横の幅 1 → 0（ここで絵を入れかえる）→ 1。鏡にうつるように
    key(sr, "scale", PL.T_FLIP0, (1, 1, 1)); key(sr, "scale", tm, (0.02, 1, 1), "LINEAR")
    kscale(sr2, -100.0, 0.001, "CONSTANT"); key(sr2, "scale", tm, (0.02, 1, 1), "LINEAR"); key(sr2, "scale", PL.T_FLIP1, (1, 1, 1))
    vis(sr, None, tm); vis(sr2, tm)
    for c_ in sr.children: vis(c_, None, tm)
    for c_ in sr2.children: vis(c_, tm)
    ev(PL.T_FLIP0, "paper", 0.3, "hs_r")
    pl_ = PL.HS_HOME[1]
    key(sl, "location", -100.0, pl_, "CONSTANT")
    for k_ in range(k0, k1 + 1):
        t_ = CLOCK["T0"] + k_ / FPS; key(sl, "location", t_, (pl_[0], pl_[1], pl_[2] + 0.02 * math.sin(2 * math.pi * 0.5 * t_ + 1.0)), "LINEAR")
    kscale(sl, PL.T_LGONE, 1.0); kscale(sl, PL.T_LGONE + 0.3, 0.001); vis(sl, None, PL.T_LGONE + 0.32)
    for c_ in sl.children: vis(c_, PL.T_HS_IN[1], PL.T_LGONE + 0.32)
    ev(PL.T_LGONE, "suck", 0.25, "hs_l")
    track("hs_r", sr, 0.1); track("hs_l", sl, 0.1)
    track("hs_mid", empty(((PL.HS_HOME[0][0] + PL.HS_HOME[1][0]) / 2, PL.HS_HOME[0][1], PL.HS_HOME[0][2])), 0.0)
    # ---- まるロボ：鏡の西へ歩き、鏡に向かって立つ。右・左を向き、首をかしげる
    M.walk(s("18-01") - 1.0, s("18-02") + 1.2, PL.P_M18)   # 1 文の間では遅れた（1.4 秒）。うなずき（579.9 秒まで）のあとに歩きだし、18-02 の初めまで（+0.5 では 0.7 秒遅れた）
    R_ = FACE(0.7, -1.0); L_ = FACE(-0.7, -1.0)            # 右向き＝画面の右（鏡の中は左を向いて、顔が見える）・左向き＝画面の左（カメラの方）
    M.at(PL.T_MIR0 + 0.2, face=FACE(1.0, 0.0))            # せり上がる鏡の方を見る（東）
    M.at(s("18-05") + 0.2, face=R_)                       # 鏡にうつすと：まるロボは右、鏡の中は左を向く
    M.at(s("18-09"), face=L_)                             # （18-06〜18-09 は はんこを映す間。ここで左を向いておく）
    M.at(s("18-10") + 0.3, face=R_)                      # 向きを変えるのに 1 秒あまりかかる（言葉の 0.4 秒前では 0.8〜0.9 秒遅れた）：文の頭で右へ、「右を」で左へ回りはじめる
    M.at(wp("18-10", "右を") + 0.2, face=L_)
    M.confused(e("18-10") - 0.6)
    M.at(s("18-12") - 0.2, face=FACE(-0.6, -1.0))
    track("mir_img", empty((PL.MIR_IMG[0], PL.MIR_IMG[1], 0.58)), 0.0)   # 鏡の中のまるロボの頭の上（札を付ける所）
    M.nod(wp("18-12", "3つ目") + 0.1, n=1)


def container7(name, loc, gm, t_in, fill=False):
    """3章と同じ透明な入れ物（外の 1 辺 3.45 cm）。fill：中のつぶ（たまる高さを打てる cube）を返す"""
    A = PL.CONT_A; wt = 0.0015; inner = A - 2 * wt
    root = empty((loc[0], loc[1], 0.0)); root.name = name
    glass = _m("g_cont", "#BFDCE6", rough=0.05, trans=0.6, alpha=0.5)
    cube(glass, (0, 0, wt / 2), (A, A, wt), parent=root)
    for (dx, dy, sx, sy) in ((0, (A - wt) / 2, A, wt), (0, -(A - wt) / 2, A, wt), ((A - wt) / 2, 0, wt, A - 2 * wt), (-(A - wt) / 2, 0, wt, A - 2 * wt)):
        cube(glass, (dx, dy, A / 2), (sx, sy, A), parent=root)
    fl = None
    if fill:
        fl = cube(gm, (0, 0, wt + inner / 2), (inner * 0.995, inner * 0.995, inner), parent=root); fl.name = name + "_fill"
    kscale(root, -100.0, 0.001, "CONSTANT"); kscale(root, t_in, 0.001); kscale(root, t_in + 0.25, 1.0)
    vis(root, t_in); [vis(o, t_in) for o in root.children]
    return root, fl, inner, wt


def fill_to(fl, inner, wt, pts):
    """入れ物の中のつぶの高さ（割合）を時刻ごとに打つ：pts＝[(t, 割合)]"""
    for t_, fr_ in pts:
        h_ = max(0.0003, inner * fr_)
        kscale(fl, t_, (1.0, 1.0, h_ / inner), "LINEAR"); key(fl, "location", t_, (0, 0, wt + h_ / 2), "LINEAR")


def score_sheet(name, x0, y1, W_, D_, notes, t_in, sign_at=None, sign_t=None, parts=None):
    """楽譜の紙（白い紙に 5 本の線と、黒い玉と棒。字なし）。原点は奥の左はし。notes＝[(左からの割合, 段)]。
    sign_at：くり返しの印（太い線・細い線と点 2 つ）を置く割合。返す：(root, 玉の物の並び, 印の材質)"""
    root = empty((x0, y1, 0.0)); root.name = name
    paper = _m("g_paper", "#FBF8EF", rough=0.8); ink = _m("g_ink", "#2A2F3A", rough=0.6)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(W_ / 2, -D_ / 2, 0.003)); pp = bpy.context.object; pp.scale = (W_, D_, 1); pp.data.materials.append(paper); pp.parent = root
    lines = []
    for k in range(5):
        lines.append(cube(ink, (W_ / 2, -D_ + 0.12 + k * 0.09, 0.0045), (W_ * 0.94, 0.006, 0.001), parent=root))
    heads = []; nobj = []
    for i, (fx, lv) in enumerate(notes):
        nm = _m("g_note_%s_%d" % (name, i), "#2A2F3A", rough=0.5, emit=0.001)
        x_ = fx * W_; y_ = -D_ + 0.12 + lv * 0.045
        h = sphere(nm, (x_, y_, 0.006), 0.022, scale=(1.25, 0.95, 0.35), parent=root, seg=20)
        st_ = cube(nm, (x_ + 0.024, y_ + 0.075, 0.0055), (0.006, 0.15, 0.002), parent=root)
        heads.append((h, nm)); nobj.append((fx, (h, st_)))
    sm = None; sobj = []
    if sign_at is not None:
        sm = _m("g_sign_" + name, "#2A2F3A", rough=0.5, emit=0.001)
        xs = sign_at * W_
        sobj.append(cube(sm, (xs, -D_ / 2 - 0.06 + 0.12, 0.0055), (0.03, 0.40, 0.002), parent=root))
        sobj.append(cube(sm, (xs - 0.04, -D_ / 2 - 0.06 + 0.12, 0.0055), (0.01, 0.40, 0.002), parent=root))
        for dy in (-0.06, 0.06):
            sobj.append(sphere(sm, (xs - 0.075, -D_ / 2 + 0.06 + dy, 0.006), 0.015, scale=(1, 1, 0.4), parent=root, seg=16))
    for o in root.children:                                    # 親（root）に vis を打たない：hide_key は子にも打つので、玉・印の時刻を上書きした（試しの絵：紙より先に玉が見えた）
        if o in sobj: vis(o, sign_t if sign_t is not None else t_in)   # くり返しの印は、付ける時刻から（試しの絵：紙が広がった時から見えていた）
        elif not any(o in pr for _, pr in nobj): vis(o, t_in)
    if parts is not None: parts.update(paper=pp, lines=lines, notes=nobj)
    else:
        for _, pr in nobj: [vis(o, t_in) for o in pr]
    return root, heads, sm


def build_ch7(M, gm):
    """7章（S19〜S23）：録音の山・入れ物 250 個・楽譜・ゲーム機の形の箱と 5 つの楽器・くり返しの印・クイズの 2 つの場面（絵コンテ表 7章）"""
    # ---- S19：入れ物・録音の山・バケツ・入れ物 250 個
    c7, fl7, inner7, wt7 = container7("cont7", PL.C7, gm, PL.T_C7_IN, fill=True)
    track("cont7", c7, PL.CONT_A + 0.01); track("cont7_c", c7, PL.CONT_A / 2); ev(PL.T_C7_IN, "pop", 0.3, "cont7_c")
    # 19-08：いっぱい → 20 章の頭（カットの変わり目）で空。21-15 の 160 つぶ・22-07 の 40 つぶは、1 つずつのつぶで別に置く
    fill_to(fl7, inner7, wt7, [(-100.0, 0.0), (PL.T_FILL0, 0.0), (PL.T_FILL1, 1.0), (PL.T_EMPTY - 0.04, 1.0), (PL.T_EMPTY, 0.0)])
    cx7, cy7, _ = PL.C7
    rain("rain7", (cx7 - inner7 / 2, cy7 - inner7 / 2, cx7 + inner7 / 2, cy7 + inner7 / 2), PL.CONT_A + 0.06, 0.25, 40, 0.0012, gm, PL.T_FILL0, PL.T_FILL1, z_floor=0.004, seed=71)
    # 21-15：楽譜の曲で入ったつぶ（ほんの少し）：濃い色のつぶ 160 個が底に落ちる（うすい層では、寄りの絵でも空に見えた）。22-07 の頭（カットの変わり目）で消し、40 つぶに替える
    rnd2 = random.Random(160)
    for k in range(160):
        t_ = PL.T_LAYER0 + (PL.T_LAYER1 - PL.T_LAYER0) * k / 159
        x_ = cx7 + rnd2.uniform(-1, 1) * inner7 * 0.42; y_ = cy7 + rnd2.uniform(-1, 1) * inner7 * 0.42
        g_ = cube(_m("g_g40", "#3E4C66", rough=0.5), (x_, y_, PL.CONT_A + 0.02), (0.0022, 0.0022, 0.0022)); g_.name = "g160_%d" % k
        g_.rotation_euler = (rnd2.uniform(0, 3), rnd2.uniform(0, 3), rnd2.uniform(0, 3))
        key(g_, "location", -100.0, (x_, y_, PL.CONT_A + 0.02), "CONSTANT"); key(g_, "location", t_, (x_, y_, PL.CONT_A + 0.02), "LINEAR")
        key(g_, "location", t_ + 0.18, (x_, y_, wt7 + 0.0011 + 0.0018 * (k % 3)), "LINEAR"); vis(g_, t_, s("22-07"))
    ev(PL.T_FILL0, "sand_soft", 0.2, "cont7_c"); ev(PL.T_LAYER0, "sand_soft", 0.12, "cont7_c")
    # 22-07：40 つぶ（1 つずつ見える大きさ）が、底に落ちる
    rnd = random.Random(40)
    for k in range(40):
        t_ = PL.T_40_0 + (PL.T_40_1 - PL.T_40_0) * k / 39
        x_ = cx7 + rnd.uniform(-1, 1) * inner7 * 0.4; y_ = cy7 + rnd.uniform(-1, 1) * inner7 * 0.4
        g_ = cube(_m("g_g40", "#3E4C66", rough=0.5), (x_, y_, PL.CONT_A + 0.02), (0.0026, 0.0026, 0.0026)); g_.name = "g40_%d" % k   # 試しの絵：1.6 mm・山と同じ色では、底で見えなかった
        g_.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
        key(g_, "location", -100.0, (x_, y_, PL.CONT_A + 0.02), "CONSTANT"); key(g_, "location", t_, (x_, y_, PL.CONT_A + 0.02), "LINEAR")
        key(g_, "location", t_ + 0.18, (x_, y_, wt7 + 0.0013), "LINEAR"); vis(g_, t_, END_T + 5)
    ev(PL.T_40_0, "potn", 0.2, "cont7_c")
    # 録音の山：上からつぶがふって、山ができる
    rx, ry, _ = PL.REC
    rain("rain_rec", (rx - PL.REC_R * 0.8, ry - PL.REC_R * 0.8, rx + PL.REC_R * 0.8, ry + PL.REC_R * 0.8), 1.4, 1.6, 1400, 0.009, gm, PL.T_R7_0, PL.T_R7_1, z_floor=0.02, seed=73)
    pile = cone_pile("rec_pile", PL.REC, PL.REC_R, PL.REC_H, gm, PL.T_PILE0, PL.T_PILE1)
    track("rec", pile, PL.REC_H + 0.05); track("rec_c", pile, PL.REC_H / 2)
    for i_ in range(2): ev(PL.T_R7_0 + 0.1 + 2.4 * i_, "sand_heavy", 0.3, "rec_c")
    # 22-08：山から 40 つぶが浮いて、ぱっと消える（プッ）
    for k in range(40):
        a_ = 2 * math.pi * k / 40; r_ = 0.02 + 0.03 * ((k * 7) % 5) / 4
        p0 = (rx + r_ * math.cos(a_), ry + r_ * math.sin(a_), PL.REC_H - 0.01)
        g_ = cube(_m("g_g40", "#3E4C66", rough=0.5), p0, (0.008, 0.008, 0.008)); g_.name = "pu_%d" % k   # 濃い色・8 mm（山と同じ色の 4 mm では見えなかった）
        key(g_, "location", -100.0, p0, "CONSTANT"); key(g_, "location", PL.T_PU0, p0)
        key(g_, "location", PL.T_PU0 + 0.9, (p0[0], p0[1], p0[2] + 0.12 + 0.03 * (k % 3)))
        vis(g_, PL.T_PU0, PL.T_PU + 0.05)
    track("pu", empty((rx, ry, PL.REC_H + 0.14)), 0.0); ev(PL.T_PU, "pu", 0.6, "pu")
    # バケツ（灰色の金属。口の方が広い。取っ手）
    bk = empty(PL.BKT); bk.name = "bucket"
    bm_ = _m("g_bucket", "#9AA3AD", rough=0.35, metal=0.7)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=PL.BKT_R0, radius2=PL.BKT_R1, depth=PL.BKT_H, location=(0, 0, PL.BKT_H / 2)); bc = bpy.context.object
    bc.data.materials.append(bm_); bc.parent = bk; bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=PL.BKT_R1 * 0.95, depth=0.004, location=(0, 0, PL.BKT_H - 0.03)); bt = bpy.context.object
    bt.data.materials.append(gm); bt.parent = bk                                        # 口の下まで、つぶがいっぱい（山と同じ量）
    bpy.ops.mesh.primitive_torus_add(major_radius=PL.BKT_R1 + 0.004, minor_radius=0.006, location=(0, 0, PL.BKT_H)); bh = bpy.context.object   # 口のふち（取っ手は、試しの絵で頭の上の輪に見えたので付けない）
    bh.data.materials.append(bm_); bh.parent = bk
    kscale(bk, -100.0, 0.001, "CONSTANT"); kscale(bk, PL.T_BKT, 0.001); kscale(bk, PL.T_BKT + 0.3, 1.0)
    vis(bk, PL.T_BKT); [vis(o, PL.T_BKT) for o in bk.children]; track("bucket", bk, PL.BKT_H + 0.05); ev(PL.T_BKT, "pop", 0.3, "bucket")
    # 入れ物 250 個（手前の列から、ぽこぽこ）
    glass = _m("g_cont", "#BFDCE6", rough=0.05, trans=0.6, alpha=0.5)
    A = PL.CONT_A
    for k in range(250):
        p_, t_ = PL.c250(k)
        o = cube(glass, (p_[0], p_[1], A / 2), (A, A, A)); o.name = "c250_%d" % k
        kscale(o, -100.0, 0.001, "CONSTANT"); kscale(o, t_, 0.001); kscale(o, t_ + 0.2, 1.0); vis(o, t_, PL.T_EMPTY)
    track("c250", empty((PL.C250["x0"] + 12 * PL.C250["d"], PL.C250["y0"] + 4.5 * PL.C250["d"], 0.0)), 0.05)
    ev(PL.T_250[0], "pop_many", 0.3, "c250"); ev((PL.T_250[0] + PL.T_250[1]) / 2, "pop_many", 0.25, "c250")
    # ---- S20：大きな楽譜の紙（ひらりと落ちる）・光の玉・ゲーム機の形の箱
    scr, heads, _ = score_sheet("score", 0.0, 0.0, PL.SC7_W, PL.SC7_D, PL.SC7_NOTES, PL.T_SC0)
    x0s, y1s = PL.SC7[0] - PL.SC7_W / 2, PL.SC7[1] + PL.SC7_D / 2
    for k in range(0, 13):
        t_ = PL.T_SC0 + (PL.T_SC1 - PL.T_SC0) * k / 12; u = k / 12
        key(scr, "location", t_, (x0s + 0.15 * math.sin(u * 7.0) * (1 - u), y1s, 1.1 * (1 - u) ** 1.3), "LINEAR")
        key(scr, "rotation_euler", t_, (0.35 * math.sin(u * 9.0) * (1 - u), 0.25 * math.cos(u * 6.0) * (1 - u), 0.3 * (1 - u)), "LINEAR")
    track("score", empty((PL.SC7[0], PL.SC7[1], 0.0)), 0.05); ev(PL.T_SC1, "paper", 0.35, "score")
    for h_, nm_ in heads:                                     # 20-04：「高さ」「長さ」で玉が光る
        for tg in (PL.T_HI, PL.T_LEN):
            emit_set(nm_, tg, 0.001); emit_set(nm_, tg + 0.25, 3.0); emit_set(nm_, tg + 0.9, 0.001)
        nm_.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.75, 0.15, 1)
    ball = sphere(_m("g_flowball", "#FFD24A", emit=4.0), PL.sc_note(0), 0.03, seg=20); ball.name = "flowball"   # 20-05：光の玉が左から右へ玉をたどる
    n_ = len(PL.SC7_NOTES)
    for i in range(n_):
        t_ = PL.T_FLOW0 + (PL.T_FLOW1 - PL.T_FLOW0) * i / (n_ - 1); q = PL.sc_note(i)
        key(ball, "location", t_, (q[0], q[1], 0.045), "LINEAR")
        if i < n_ - 1: key(ball, "location", t_ + 0.5 * (PL.T_FLOW1 - PL.T_FLOW0) / (n_ - 1), ((q[0] + PL.sc_note(i + 1)[0]) / 2, (q[1] + PL.sc_note(i + 1)[1]) / 2, 0.09), "LINEAR")
    vis(ball, PL.T_FLOW0, PL.T_FLOW1 + 0.3)
    # 20-07：箱が紙を吸いこむ（紙が小さくなって、箱の上へ）
    k0 = PL.T_SK7_0
    for j, u in enumerate((0.0, 0.5, 1.0)):
        t_ = PL.T_SK7_0 + (PL.T_SK7_1 - PL.T_SK7_0) * u
        sc_ = (1.0 - 0.97 * u)
        key(scr, "scale", t_, (sc_, sc_, sc_))
        key(scr, "location", t_, (x0s + (PL.CB[0] - PL.SC7_W * sc_ / 2 - x0s) * u, y1s + (PL.CB[1] + PL.SC7_D * sc_ / 2 - y1s) * u, (PL.CB_H + 0.02) * u), "BEZIER")
    vis(scr, PL.T_SC0, PL.T_SK7_1 + 0.05); [vis(o, PL.T_SC0, PL.T_SK7_1 + 0.05) for o in scr.children]
    # ゲーム機の形の箱：灰色の台・上のふた（後ろのふちで開く）・前の 2 つの丸いボタン（字・会社の印なし）
    cbx = empty(PL.CB); cbx.name = "cbox"
    gray = _m("g_cbox", "#C9CDD3", rough=0.45); dark = _m("g_cbox2", "#5A6270", rough=0.5)
    cube(gray, (0, 0, PL.CB_H / 2), (PL.CB_W, PL.CB_D, PL.CB_H), parent=cbx, bevel=0.01)
    cube(dark, (0, 0, PL.CB_H + 0.0015), (PL.CB_W * 0.8, PL.CB_D * 0.7, 0.003), parent=cbx)            # ふたの下の暗い口
    for dx in (-0.09, -0.05):
        cyl(_m("g_cbtn", "#D8332B", rough=0.4), (dx, -PL.CB_D / 2 - 0.002, 0.045), 0.012, 0.006, rot=(R(90), 0, 0), parent=cbx, verts=20)
    hinge = empty((0, PL.CB_D * 0.35, PL.CB_H + 0.003)); hinge.parent = cbx; hinge.name = "cbox_hinge"
    cube(gray, (0, -PL.CB_D * 0.35, 0.006), (PL.CB_W * 0.84, PL.CB_D * 0.72, 0.012), parent=hinge, bevel=0.004)
    key(hinge, "rotation_euler", -100.0, (0, 0, 0), "CONSTANT"); key(hinge, "rotation_euler", PL.T_LID, (0, 0, 0)); key(hinge, "rotation_euler", PL.T_LID + 0.4, (R(105), 0, 0))
    kscale(cbx, -100.0, 0.001, "CONSTANT"); kscale(cbx, PL.T_CB_IN, 0.001); kscale(cbx, PL.T_CB_IN + 0.3, 1.0)
    key(cbx, "rotation_euler", PL.T_SHAKE21, (0, 0, 0)); [key(cbx, "rotation_euler", PL.T_SHAKE21 + 0.12 * (j + 1), (0, R(3) * (-1) ** j, 0)) for j in range(4)]; key(cbx, "rotation_euler", PL.T_SHAKE21 + 0.6, (0, 0, 0))
    def all_children(o): return [o] + [c for ch in o.children for c in all_children(ch)]
    [vis(o, PL.T_CB_IN) for o in all_children(cbx)]
    track("cbox", cbx, PL.CB_H + 0.05); track("cbox_c", cbx, PL.CB_H / 2)
    ev(PL.T_CB_IN, "pop", 0.3, "cbox_c"); ev(PL.T_SK7_0, "suck", 0.3, "cbox_c"); ev(PL.T_LID, "click", 0.3, "cbox_c"); ev(PL.T_LID + 0.4, "shimmer", 0.25, "cbox_c")
    # ---- S21：5 つの楽器（箱から出て、前に並ぶ）
    def flute(name, col, r, h):
        o = empty((0, 0, 0)); o.name = name; m = _m("g_" + name, col, rough=0.35, emit=0.001)
        cyl(m, (0, 0, h / 2), r, h, parent=o, verts=24)
        for j in range(4): sphere(_m("g_hole", "#2A2F3A", rough=0.6), (0, -r * 0.98, h * (0.35 + 0.13 * j)), r * 0.28, scale=(1, 0.5, 1), parent=o, seg=12)
        cyl(m, (0, 0, h + 0.012), r * 0.8, 0.024, parent=o, verts=24)
        return o, m
    def drum(name):
        o = empty((0, 0, 0)); o.name = name; m = _m("g_" + name, "#D8332B", rough=0.45, emit=0.001)
        cyl(m, (0, 0, 0.032), 0.07, 0.064, parent=o, verts=32); cyl(_m("g_drumtop", "#F4EFE6", rough=0.6), (0, 0, 0.066), 0.068, 0.004, parent=o, verts=32)
        return o, m
    def tape(name):
        o = empty((0, 0, 0)); o.name = name; m = _m("g_" + name, "#4A5260", rough=0.45, emit=0.001)
        cube(m, (0, 0, 0.035), (0.14, 0.06, 0.07), parent=o, bevel=0.006)
        for dx in (-0.032, 0.032):
            cyl(_m("g_reel", "#F4EFE6", rough=0.5), (dx, -0.031, 0.04), 0.017, 0.004, rot=(R(90), 0, 0), parent=o, verts=20)
        return o, m
    insts = [flute("fl1", "#F4F6F8", 0.016, 0.24), flute("fl2", "#2FC8BA", 0.016, 0.24), flute("fl3", "#9C6B3E", 0.030, 0.34), drum("drum7"), tape("tape7")]
    tracks_ = ["fl1", "fl2", "fl3", "drum7", "tape7"]
    for i, (o, m) in enumerate(insts):
        t_ = PL.T_INST[i]; dst = (PL.INST_X[i], PL.INST_Y, 0.0); src = (PL.CB[0], PL.CB[1], PL.CB_H * 0.5)
        key(o, "location", -100.0, src, "CONSTANT"); key(o, "location", t_, src, "LINEAR")
        key(o, "location", t_ + 0.3, ((src[0] + dst[0]) / 2, (src[1] + dst[1]) / 2, 0.35), "LINEAR"); key(o, "location", t_ + 0.6, dst, "BEZIER")
        kscale(o, -100.0, 0.001, "CONSTANT"); kscale(o, t_, 0.001); kscale(o, t_ + 0.3, 1.0)
        [vis(c, t_) for c in all_children(o)]
        track(tracks_[i], o, 0.45 if i < 3 else 0.2)
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:]   # 自分の色で光る（試しの絵：黄色の光で、どれも同じクリーム色に見えた）
        # 光る：自分の文から 21-11 まで（21-11 で全部）→ 21-12 で消える → 演奏で拍ごとに光る
        g_on = PL.T_GLOW[i]
        emit_set(m, g_on, 0.001); emit_set(m, g_on + 0.2, 0.7)
        if i >= 2: emit_set(m, PL.T_ALL, 0.7)
        emit_set(m, PL.T_GLOW_OFF, 0.7); emit_set(m, PL.T_GLOW_OFF + 0.3, 0.001)
        beat = 60.0 / PL.BAND_BPM
        nb = int(PL.BAND_LEN / beat)
        for b_ in range(nb):
            tb = PL.T_BAND0 + b_ * beat
            if (i in (0, 1)) or (i == 2 and b_ % 2 == 0) or (i == 3 and b_ % 2 == 1) or (i == 4 and b_ % 4 == 0):
                emit_set(m, tb, 1.5); emit_set(m, tb + beat * 0.6, 0.3)
        emit_set(m, PL.T_BAND1 + 0.2, 0.001)
    for i_, t_ in enumerate(PL.T_TONE[1:], 1): ev(t_, ("mel", "bass", "zaza", "tapedon")[i_], 0.6, tracks_[(0, 2, 3, 4)[i_]])
    # 笛 2 本の音（mel）と 5 人の演奏（band）は、映っているかにかかわらず鳴らす曲なので、札の音の表（overlays21.sfx_list）で鳴らす
    #   （下書きの点検：笛 1 本目がカメラの外で「映っていない」とされ、どちらも鳴らなかった）
    track("band_mid", empty(((PL.INST_X[0] + PL.INST_X[-1]) / 2, PL.INST_Y, 0.2)), 0.0)
    # 21-12：6 本目の笛（灰色。光らない・鳴らない）
    f6, _m6 = flute("fl6", "#8A9099", 0.016, 0.24)
    key(f6, "location", -100.0, PL.F6_0, "CONSTANT"); key(f6, "location", PL.T_F6_PUSH + 0.15, PL.F6_0, "LINEAR"); key(f6, "location", PL.T_F6_PUSH + 0.45, PL.F6_1, "BEZIER")
    kscale(f6, -100.0, 0.001, "CONSTANT"); kscale(f6, PL.T_F6, 0.001); kscale(f6, PL.T_F6 + 0.3, 1.0)
    [vis(c, PL.T_F6) for c in all_children(f6)]; track("fl6", f6, 0.4); ev(PL.T_F6, "pop", 0.3, "fl6"); ev(PL.T_F6_X, "x_mark", 0.35, "fl6")
    # 21-13：まるロボの小さな楽譜が、箱の口へすべり入る
    ssc, _, _ = score_sheet("score_s", 0.0, 0.0, 0.24, 0.16, [(0.2, 2), (0.45, 1), (0.7, 2)], PL.T_SMALL0 - 0.3)
    for o in all_children(ssc):
        if o is not ssc: o.scale = (o.scale[0], o.scale[1], o.scale[2])
    ssc.scale = (1, 0.42, 1)
    p0 = (PL.P_M21[0] - 0.34, PL.P_M21[1] - 0.04, 0.10); p1 = (PL.CB[0] - 0.12, PL.CB[1] + 0.03, PL.CB_H + 0.01)
    key(ssc, "location", -100.0, p0, "CONSTANT"); key(ssc, "location", PL.T_SMALL0, p0); key(ssc, "location", PL.T_SMALL1, p1)
    key(ssc, "scale", PL.T_SMALL1 - 0.2, (1, 0.42, 1)); key(ssc, "scale", PL.T_SMALL1 + 0.15, (0.02, 0.02, 0.02))
    [vis(o, PL.T_SMALL0 - 0.3, PL.T_SMALL1 + 0.2) for o in all_children(ssc)]; ev(PL.T_SMALL1 - 0.2, "slide", 0.3, "cbox_c")
    # ---- S22：長い楽譜の紙（広がる → 4 分の 1 の所にくり返しの印 → 右から巻かれて短くなる）
    LNOTES = [((j + 0.5) / 24, (2, 4, 3, 5, 6, 4)[j % 6]) for j in range(24)]
    parts = {}
    lsc, _, sgm = score_sheet("lscore", PL.LS[0], PL.LS[1], PL.LS_W, PL.LS_D, LNOTES, PL.T_LS0, sign_at=0.25, sign_t=PL.T_SIGN, parts=parts)
    UK = 0.255                                                # 巻いたあとに残る長さ（印のすぐ右まで）
    def u_at(t_):                                             # 紙の長さの割合：広がる（22-01）→ 巻かれる（22-06）
        if t_ <= PL.T_LS0: return 0.02
        if t_ <= PL.T_LS1: return 0.02 + 0.98 * (t_ - PL.T_LS0) / (PL.T_LS1 - PL.T_LS0)
        if t_ <= PL.T_ROLL0: return 1.0
        if t_ <= PL.T_ROLL1: return 1.0 - (1.0 - UK) * (t_ - PL.T_ROLL0) / (PL.T_ROLL1 - PL.T_ROLL0)
        return UK
    W_ = PL.LS_W; yc = PL.LS[1] - PL.LS_D / 2
    pp_ = parts["paper"]; ln_ = parts["lines"]
    roll = cyl(_m("g_paper", "#FBF8EF", rough=0.8), (0, 0, 0), 0.035, PL.LS_D * 0.98, rot=(R(90), 0, 0), verts=24); roll.name = "lroll"   # 巻いた紙（広がる・巻かれる所の右はし）
    for t_ in [-100.0] + [PL.T_LS0 + (PL.T_LS1 - PL.T_LS0) * k / 8 for k in range(9)] + [PL.T_ROLL0 + (PL.T_ROLL1 - PL.T_ROLL0) * k / 8 for k in range(9)]:
        u = u_at(t_); ip = "CONSTANT" if t_ < -50 else "LINEAR"
        key(pp_, "scale", t_, (W_ * u, PL.LS_D, 1), ip); key(pp_, "location", t_, (W_ * u / 2, -PL.LS_D / 2, 0.003), ip)
        for o in ln_:
            kscale(o, t_, (u, 1, 1), ip); key(o, "location", t_, (W_ * u / 2, o.location.y, o.location.z), ip)
        rr = 0.035 if (t_ < PL.T_LS1 - 1e-6 or t_ > PL.T_ROLL0 + 1e-6) else 0.02
        key(roll, "location", t_, (PL.LS[0] + W_ * u + 0.03, yc, 0.035), ip)
        key(roll, "rotation_euler", t_, (R(90), -u * W_ / 0.035, 0), ip)
    vis(roll, PL.T_LS0)
    for fx, pr in parts["notes"]:                             # 玉は、巻き手が通った所だけ見える
        t_on = PL.T_LS0 + (PL.T_LS1 - PL.T_LS0) * max(0.0, (fx + 0.02 - 0.02) / 0.98)
        t_off = PL.T_ROLL0 + (PL.T_ROLL1 - PL.T_ROLL0) * (1.0 - fx) / (1.0 - UK) if fx > UK else None
        for o in pr: vis(o, t_on, t_off)
    sgm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.75, 0.15, 1)
    emit_set(sgm, PL.T_SIGN, 0.001); emit_set(sgm, PL.T_SIGN + 0.2, 3.0); emit_set(sgm, PL.T_SIGN + 1.6, 0.4)
    track("lscore", empty((PL.LS[0] + PL.LS_W / 2, yc, 0.0)), 0.05); track("lsign", empty((PL.LS[0] + PL.LS_W * 0.25, yc, 0.0)), 0.05)
    ev(PL.T_LS0, "paper", 0.3, "lscore"); ev(PL.T_ROLL0, "roll", 0.35, "lscore")
    # ---- S23：立っているとびら・はしごのかかった台
    wood = _m("g_doorwood", "#9C6B3E", rough=0.55); wood2 = _m("g_doorwood2", "#C88A4E", rough=0.55)
    dx_, dy_ = PL.DOOR; W_, H_ = PL.DOOR_W, PL.DOOR_H
    for sy in (-1, 1): cube(wood, (dx_, dy_ + sy * (W_ / 2 + 0.03), (H_ + 0.06) / 2), (0.08, 0.06, H_ + 0.06))
    cube(wood, (dx_, dy_, H_ + 0.03), (0.08, W_ + 0.12, 0.06))
    for sy in (-1, 1): cube(wood, (dx_ + 0.12 * sy, dy_ + (W_ / 2 + 0.03) * 1, 0.02), (0.30, 0.06, 0.04))   # 足
    for sy in (-1, 1): cube(wood, (dx_, dy_ - (W_ / 2 + 0.03), 0.02), (0.30, 0.06, 0.04))
    hg = empty((dx_, dy_ - W_ / 2, 0.0)); hg.name = "door_hinge"
    cube(wood2, (0, W_ / 2, H_ / 2), (0.03, W_, H_ - 0.01), parent=hg, bevel=0.006)
    sphere(_m("g_knob", "#D9B24A", rough=0.3, metal=0.8), (-0.025, W_ * 0.85, H_ * 0.5), 0.018, parent=hg, seg=16)
    key(hg, "rotation_euler", -100.0, (0, 0, 0), "CONSTANT"); key(hg, "rotation_euler", PL.T_DOOR0, (0, 0, 0)); key(hg, "rotation_euler", PL.T_DOOR0 + 0.4, (0, 0, R(-100)))   # 東へ開く（西へ開くと、前に立つまるロボに当たる）
    key(hg, "rotation_euler", PL.T_DOOR1, (0, 0, R(-100))); key(hg, "rotation_euler", PL.T_DOOR1 + 0.4, (0, 0, 0))
    track("door", empty((dx_, dy_, 0.4)), 0.0); ev(PL.T_Q1, "same3", 0.8, "door")
    px_, py_ = PL.PF
    cube(_m("g_pf", "#B8B2A6", rough=0.7), (px_, py_, PL.PF_H / 2), (PL.PF_A, PL.PF_A, PL.PF_H), bevel=0.01)
    lx = px_ - PL.PF_A / 2 - 0.025
    for sy in (-1, 1): cube(wood, (lx, py_ + sy * 0.13, PL.PF_H / 2 + 0.03), (0.03, 0.03, PL.PF_H + 0.06))
    for j in range(4): cube(wood, (lx, py_, 0.08 + j * 0.12), (0.025, 0.26, 0.02))
    track("ladder", empty((lx, py_, 0.25)), 0.0); ev(PL.T_Q2, "same3", 0.8, "ladder")
    # ---- まるロボ（歩くのは 1 秒に約 0.3 m。長い所は走る：試しの記録で、歩くと 3〜8 秒遅れた）
    # 19-01：6章の終わりの引き（G18k）から 7章の引き（G19）へカットが替わる時に、鏡の東へ移す（映らない所で。鏡の所から歩くと 3〜6 秒遅れた）
    M.at(s("19-01") - 0.3, loc=PL.W19, face=FACE(1.0, -0.2), interp="CONSTANT")   # カット（G19）と同じ時刻
    M.run(s("19-01") - 0.1, PL.T_WALK19[1], PL.P_M19)
    M.nod(s("19-02") + 1.6, n=1)
    M.at(PL.T_R7_0 + 0.4, face=FACE(PL.REC[0] - PL.P_M19[0], PL.REC[1] - PL.P_M19[1]), look=12)
    M.at(PL.T_PILE1, look=0)
    M.walk(s("19-07") - 0.8, s("19-07") + 0.3, PL.P_PUSH)
    M.push(PL.T_PUSH[0], d=0.06); M.push(PL.T_PUSH[1], d=0.06); M.shake(e("19-07") - 0.5)
    M.run(s("20-01"), s("20-01") + 2.4, PL.P_M20)                    # 20-01 のカットになってから走る（入れ物の寄りのカメラの前は、そのカメラが映っている間は通らない。2 回に分けて回ると 3〜4 秒遅れた）
    M.at(s("20-01") + 4.2, face=FACE(0.2, -1.0), look=10)
    M.confused(s("20-02") + 0.6)
    M.at(PL.T_SC1, face=FACE(PL.SC7[0] - PL.P_M20[0], PL.SC7[1] - PL.P_M20[1]), look=0)
    M.run(s("21-01") + 0.2, e("21-01") - 1.4, PL.P_M21)
    M.at(e("21-01") + 1.0, face=FACE(PL.CB[0] - PL.P_M21[0], PL.CB[1] - PL.P_M21[1]))
    M.at(s("21-06"), face=FACE(PL.INST_X[1] - PL.P_M21[0], PL.INST_Y - PL.P_M21[1]))
    M.wobble(s("21-07") + 0.3, e("21-07"), deg=8, period=0.6)
    M.walk(s("21-11") + 0.2, s("21-11") + 2.4, PL.P_M21b)
    M.at(s("21-12") + 0.3, face=FACE(-1.0, 0.0))
    M.push(PL.T_F6_PUSH, d=0.1)
    M.gakkuri(PL.T_F6_X + 0.1, e("21-12") + 0.4)
    M.at(s("21-13") + 0.5, face=FACE(PL.CB[0] - PL.P_M21b[0], PL.CB[1] - PL.P_M21b[1]))
    M.wobble(PL.T_BAND0, PL.T_BAND1, deg=10, period=60.0 / PL.BAND_BPM * 2)
    M.at(s("22-01") + 0.1, face=FACE(0.0, -1.0))
    M.run(PL.T_WALK23[0], PL.T_WALK23[1], PL.P_M23a)
    M.at(PL.T_WALK23[1] + 1.1, face=FACE(1.0, 0.0))
    M.walk(PL.T_DOOR0 + 0.3, PL.T_Q1 + 0.3, PL.P_M23b)
    # 23-05：2 つ目の場面。カットが替わる時（とびらのカメラの終わり）に、台の上へ移す（映らない所で。跳び乗ると 3 秒遅れた）
    M.at(s("23-05"), loc=(PL.PF[0] - 0.05, PL.PF[1], PL.PF_H), face=FACE(-1.0, 0.0), interp="CONSTANT")   # カット（G23c）と同じ時刻
    M.path([(PL.P_M23c[0], py_, PL.PF_H * 0.62), (PL.P_M23c[0], py_, PL.PF_H * 0.3), PL.P_M23c], [PL.T_LAD0 + 0.27, PL.T_LAD0 + 0.54, PL.T_LAD1])
    M.confused(s("23-06") + 1.2)
    M.at(s("23-08") + 0.1, face=FACE(PL.DOOR[0] - PL.P_M23c[0], PL.DOOR[1] - PL.P_M23c[1] + 0.3))
    M.at(s("23-08") + 1.9, face=FACE(PL.PF[0] - PL.P_M23c[0], 0.3))
    M.at(s("23-09") + 0.2, face=FACE(-0.5, -1.0))
    M.nod(wp("23-09", "4つ目") + 0.4, n=1)


# ======================================================================== カット割り：(名前, 舞台, 切り替わる時刻, カメラ, 親)
#   カメラの近さ：0.40 倍のまるロボからは 0.9 m 以上（camdist.py で数える）。顔の見える側から。同じ絵を 8 秒以上続けない
TVC = Vector(PL.TV)
CUTS = [
    # ---- 冒頭 A：まるロボの部屋
    ("A01", b_room, 0.0, C((1.35, -1.25, 1.15), (-0.25, 0.85, 0.35), 28, (1.15, -1.0, 1.05), None, None, 7.0), "A"),
    ("A01b", b_room, s("01-02"), C((1.25, -0.35, 0.75), (0.05, 1.45, 0.55), 30, (1.18, -0.28, 0.73)), "A"),
    ("A01b2", b_room, s("01-03"), C((-1.35, -0.55, 0.85), (-0.35, 1.0, 0.35), 30, (-1.3, -0.5, 0.83)), "A"),
    ("A01b3", b_room, s("01-04"), C((0.62, 1.5, 0.5), (-0.45, 0.95, 0.1), 30), "A"),   # 試しの絵：まるロボが手前をふさいだ → 奥の右から、まるロボを左下に
    ("A01c", b_room, s("01-05"), C((0.55, 1.25, 0.45), (-0.45, 0.85, 0.1), 32), "A"),
    ("A01d", b_room, s("01-06"), C((0.62, 0.92, 0.42), (-0.42, 0.55, 0.12), 30), "A"),   # 試しの絵：60 mm ではまるロボの体が画面いっぱい
    ("A01e", b_room, s("01-07"), C((1.55, -1.35, 1.3), (-0.3, 0.75, 0.45), 26), "A"),
    ("A02", b_room, s("02-01") - 0.1, C((0.75, 0.05, 0.55), (-0.45, 0.85, 0.2), 24), "A"),
    ("A02b", b_room, s("02-02"), C((1.6, -1.35, 0.45), (-0.2, 0.7, 1.7), 22), "A"),
    ("A02c", b_room, s("02-03"), C((1.75, -1.45, 1.6), (-0.4, 0.6, 0.35), 24, (1.65, -1.35, 1.55)), "A"),
    ("A02d", b_room, s("02-05") - 0.1, C((-1.72, -0.52, 0.38), (PL.A_RUN[0], PL.A_RUN[1], 0.28), 35), "A"),
    ("A02e", b_room, s("02-06"), C((1.8, -1.5, 2.32), (-0.5, 0.7, 1.3), 22, (1.75, -1.45, 2.3)), "A"),
    ("A03", b_room, s("03-01"), CA(PL.T_SK7_0, PL.T_SK7_1, (1.5, -1.3, 2.3), (-0.2, 0.8, 1.5), 24, (1.75, -1.45, 1.75), (-0.4, 0.6, 0.6), 24), "A"),   # 下書き v1：つぶの面（1.98 m）より下から撮り、面が見えず空の部屋に見えた → 面の上から、面と一緒に下りる
    ("A03b", b_room, s("03-02"), C((1.4, -0.3, 0.75), (0.1, 1.35, 0.5), 28), "A"),
    ("A03c", b_room, s("03-03"), C((0.45, 0.98, 0.78), (0.45, 1.78, 0.78), 36, (0.45, 1.06, 0.78), None, None, 9.0), "A"),
    ("A03c2", b_room, s("03-05"), C((-1.1, 0.1, 0.7), (0.35, 1.75, 0.7), 32), "A"),
    ("A03d", b_room, s("03-06"), C((1.3, 0.0, 0.6), (0.05, 1.4, 0.45), 28), "A"),
    ("A03e", b_room, s("03-07"), C((1.05, 1.28, 0.58), (PL.A_TV[0], PL.A_TV[1], 0.28), 34), "A"),   # 試しの絵：台の天板の上すれすれで、手前が黒くふさがった
    ("A03f", b_room, s("03-08"), C((-1.45, 0.2, 0.55), (-0.3, 1.0, 0.22), 30), "A"),   # 下書き v1：まるロボの頭が画面の上で切れた → 引いて、ゲーム機とまるロボを入れる
    ("A03g", b_room, s("03-09"), C((0.45, 1.15, 0.96), (0.62, 1.78, 0.92), 50), "A"),
    ("A03h", b_room, s("03-10"), CA(PL.T_DIVE0 - 0.3, PL.T_ENTER, (-1.0, 0.0, 0.75), (0.40, 1.80, 0.72), 30, (PL.TV[0], 1.70, PL.TV[2]), (PL.TV[0], 1.95, PL.TV[2]), 30, clip=0.005), "A"),   # 下書き v1：画面まで 7 cm で、近い面（0.1 m）より近く、画面が切れてまっ黒になった → 近い面を 5 mm に
    # ---- 1章 G：ゲームの世界
    ("G04", b_game, PL.T_ENTER + 0.1, CA(PL.T_FALL0 - 0.2, PL.T_FALL1 + 0.4, (3.0, -7.0, 9.5), (0.0, 0.0, 6.5), 26, (1.7, -2.9, 1.0), (0.0, 0.0, 0.25), 30), "G"),
    ("G04b", b_game, s("04-02"), C((1.55, -2.5, 1.05), (0.1, 0.0, 0.2), 30, (1.45, -2.35, 1.0)), "G"),
    ("G04c", b_game, PL.T_GRAIN - 0.5, C((0.30, 0.07, 0.022), (0.262, 0.117, 0.0005), 50, (0.297, 0.073, 0.021), clip=0.002), "G"),   # 試しの絵：落ちる前の 2 秒は何も映らなかった → 落ちる直前から
    ("G04d", b_game, s("04-04"), C((0.268, 0.095, 0.045), (0.266, 0.122, 0.0), 45, clip=0.002), "G"),   # 試しの絵：引きでは 1 ミリのつぶと目もりが見えなかった → ゼロの目もりの真上近く
    ("G04e", b_game, s("04-05"), C((0.30, 0.07, 0.022), (0.262, 0.117, 0.0005), 50, clip=0.002), "G"),
    ("G04f", b_game, s("04-06"), C((1.5, -1.6, 0.6), (0.12, -0.05, 0.18), 30), "G"),
    ("G05", b_game, s("05-01"), C((0.29, 0.045, 0.06), (0.268, 0.12, 0.003), 45, (0.287, 0.05, 0.058), clip=0.002), "G"),
    ("G05a", b_game, s("05-02"), C((0.12, 0.17, 0.09), (0.27, 0.12, 0.004), 40, clip=0.003), "G"),   # 道具：奥にまるロボの体が大きく映った（割合 2.15）→ まるロボを背にして見る
    ("G05a2", b_game, s("05-03"), C((-1.2, -1.5, 0.6), (0.1, -0.05, 0.18), 30), "G"),
    ("G05b", b_game, s("05-04"), C((1.8, -2.4, 1.0), (0.4, 0.4, 0.45), 28), "G"),
    ("G05c", b_game, s("05-05"), C((-1.0, -1.9, 0.45), (1.0, 0.6, 3.2), 24), "G"),
    ("G05d", b_game, s("05-06") - 0.05, C((0.45, -2.7, 0.85), (0.65, 0.4, 0.5), 30), "G"),
    ("G05e", b_game, s("05-08"), C((0.6, -2.6, 0.9), (1.0, 0.4, 0.5), 30), "G"),
    ("G05f", b_game, s("05-09"), CA(s("05-09"), e("05-09") + 0.5, (3.0, -1.8, 1.0), (1.15, 0.62, 0.5), 30, (3.3, 0.2, 1.1), (1.15, 0.62, 0.5), 30), "G"),
    ("G06", b_game, s("06-01"), C((2.6, -5.6, 2.3), (4.8, 2.6, 1.0), 26, (2.5, -5.4, 2.25)), "G"),
    ("G06a", b_game, s("06-02"), C((1.0, -4.1, 1.6), (5.0, 3.0, 1.0), 26), "G"),
    ("G06b", b_game, s("06-03"), C((7.0, -1.5, 1.6), (5.0, 6.0, 1.0), 26), "G"),
    ("G06c", b_game, s("06-04"), C((7.0, -3.5, 1.2), (7.0, 5.5, 1.5), 26), "G"),   # 試しの絵：教室の中の低い所からは、机の線しか見えなかった
    ("G06d", b_game, s("06-05"), C((13.6, 3.6, 1.6), (7.0, 5.2, 1.3), 26), "G"),
    ("G06e", b_game, s("06-06"), C((0.6, -5.2, 6.2), (7.0, 4.0, 0.9), 26, (0.7, -5.0, 6.0)), "G"),
    ("G06f", b_game, s("06-08"), C((-1.3, -2.5, 0.7), (3.4, 3.0, 1.2), 28), "G"),
    # ---- 2章 G
    ("G07", b_game, s("07-01"), C((0.2, -2.7, 1.15), (-0.8, 0.3, 0.2), 30, (0.15, -2.55, 1.1)), "G"),
    ("G07a", b_game, s("07-02"), C((0.2, -1.9, 0.75), (-0.7, 0.25, 0.2), 30), "G"),
    ("G07b", b_game, s("07-03"), C((-0.3, -1.2, 0.6), (-0.9, 0.3, 0.1), 30), "G"),   # 下書き v1：まるロボの体が右はしに黒くはみ出た → 引いて、まるロボと写真の山を両方入れる
    ("G07c", b_game, s("07-04"), C((-1.62, -0.32, 0.34), (-1.12, 0.40, 0.1), 34), "G"),   # 下書き v1：右はしに、まるロボの体（目のふち）が黒くかかった → 左へ向ける
    ("G07d", b_game, s("07-06"), C((-0.72, 1.48, 0.76), (-0.8, 0.2, 0.1), 30), "G"),   # 下書き v1 の見直し：まるロボがペットボトルをかくした → 奥から、写真の山・ボトル・まるロボを横に並べて撮る
    ("G08", b_game, s("08-01"), C((0.7, -1.8, 1.25), (-1.3, 1.3, 0.3), 28), "G"),
    ("G08a", b_game, s("08-02"), C((-0.2, -0.95, 0.8), (-1.5, 1.4, 0.3), 28), "G"),
    ("G08b", b_game, s("08-03"), C((1.0, 0.1, 1.45), (-1.2, 1.7, 0.2), 28), "G"),
    ("G08c", b_game, s("08-04"), C((0.3, -0.6, 1.3), (-0.65, 1.5, 0.2), 30), "G"),   # 下書き v1 の見直し：まるロボと山が左はしで切れた → 引いて、動画の山・まるロボ・おふろを全部入れる
    ("G09", b_game, s("09-01"), C((1.6, -2.8, 1.5), (-0.6, 1.0, 0.2), 28), "G"),
    ("G09b", b_game, s("09-03"), C((1.45, 0.25, 0.70), (0.05, 0.85, 0.12), 30), "G"),   # 下書き v1：まるロボが手前で、小さな山（さら……）が見えなかった → 横から、山とまるロボを入れる
    ("G09c", b_game, s("09-05"), C((0.7, -1.4, 2.4), (0.05, 1.2, 0.0), 30), "G"),
    ("G09d", b_game, s("09-06"), C((-0.35, 2.95, 0.8), (0.42, 1.32, 0.22), 30), "G"),
    ("G09e", b_game, s("09-07"), C((0.36, 0.40, 0.10), (0.22, 1.02, 0.03), 40, clip=0.01), "G"),
    ("G09f", b_game, s("09-08"), C((0.12, 1.42, 0.05), (0.155, 1.02, 0.02), 45, clip=0.01), "G"),   # 道具：奥にまるロボの体が大きく映った → まるロボを横にして見る
    ("G09f2", b_game, s("09-10"), C((0.45, 0.80, 0.10), (0.16, 1.02, 0.025), 40, clip=0.01), "G"),
    ("G09g", b_game, s("09-12"), C((1.25, 0.15, 0.55), (0.25, 1.1, 0.12), 32), "G"),
    ("G09h", b_game, s("10-01"), C((-0.6, 0.2, 0.55), (0.2, 1.05, 0.1), 32), "G"),
    ("G10", b_game, s("10-02"), C((-1.3, -1.35, 1.35), (-1.3, -0.1, 0.0), 30), "G"),
    ("G10a", b_game, s("10-03"), C((-1.3, -1.55, 1.35), (-1.3, 0.0, 0.0), 30), "G"),   # 下書き v1 の見直し：近くて、手前の小さな山が写真の山と同じ大きさに見え、写真の山も切れた → 上から引いて両方を入れる
    ("G10b", b_game, s("10-04"), CA(PL.T_PULL0, PL.T_PULL1, (0.40, 0.60, 0.75), (0.155, 1.02, 0.02), 45, (3.6, -11.0, 5.0), (4.0, 3.0, 0.8), 26, clip=0.01, clip1=0.3), "G"),   # 下書き v1：引く道がまるロボの横を通り、体が大写しでちらついた → たまごの手前の上（0.75 m）から引き、まるロボから離れていく（まるロボはたまごの奥に小さく映る）
    ("G10b2", b_game, s("10-07"), C((2.2, -9.0, 3.6), (3.2, 3.0, 0.6), 26, (2.1, -8.6, 3.5)), "G"),
    ("G10c", b_game, s("10-08"), C((1.3, 0.3, 0.6), (0.25, 1.1, 0.15), 30), "G"),
    # ---- 3章：方眼紙の画面をぬる（絵コンテ表 3章）
    ("G11", b_game, s("11-01"), C((1.45, 0.35, 0.8), (-0.1, 0.7, 0.25), 30, None, (0.2, -0.45, 0.25), None, 6.5), "G"),   # 見直し：まるロボが最後にしか映らなかった → 歩くまるロボを追って向きを変える
    ("G11a", b_game, s("11-02"), C((-0.40, -0.80, 0.10), (0.02, -0.80, 0.015), 55, clip=0.01), "G"),   # 見直し：入れ物が小さくて何か分からなかった → 西から低く寄る（奥にまるロボがのぞきこむ）
    ("G11b", b_game, s("11-04"), C((-0.75, -0.95, 0.5), (0.3, -0.62, 0.28), 35), "G"),   # 見直し：背中から撮っていた → 顔の向く西から
    ("G12", b_game, s("12-01"), C((38.9, -100.0, 55.0), (38.9, -37.0, 0.0), 30), "G"),   # 見直し：横から見て絵の向きが分からなかった → 手前（南）から、絵が正しい向きに見える
    ("G12a", b_game, s("12-02"), C((18.6, -24.0, 9.0), (18.6, -13.0, 0.0), 35, (18.6, -16.5, 2.4), (18.6, -13.0, 0.0), 35, d=10.0), "G"),
    ("G12b", b_game, s("12-04"), C((38.9, -112.0, 72.0), (38.9, -37.0, 0.0), 30), "G"),
    ("G12c", b_game, s("12-05"), C((1.25, -2.7, 0.7), (0.25, -1.6, 0.12), 32), "G"),
    ("G12d", b_game, s("12-06"), C((1.05, -3.0, 1.35), (1.2, -1.4, 0.1), 32), "G"),
    ("G12e", b_game, s("12-08"), C((38.9, -112.0, 72.0), (38.9, -37.0, 0.0), 30), "G"),
    ("G12f", b_game, s("12-10"), C((0.02, -0.58, 0.085), (0.02, -0.80, 0.012), 60, clip=0.005), "G"),   # 見直し：入れ物が小さく、まるロボの目が黒くかかった → 北から寄る（まるロボは画面の外）
    ("G13", b_game, s("13-01"), C((78.0, -150.0, 105.0), (78.0, -37.0, 0.0), 30), "G"),
    ("G13a", b_game, s("13-02"), C((117.0, -215.0, 150.0), (117.0, -37.0, 0.0), 30), "G"),
    ("G13b", b_game, s("13-03"), C((0.02, -0.58, 0.085), (0.02, -0.80, 0.012), 60, clip=0.005), "G"),
    ("G13c", b_game, s("13-04"), C((-0.70, -1.30, 0.24), (0.03, -0.80, 0.045), 78), "G"),   # v3 のコメントの見直し：南西の引き（35 mm）では入れ物が小さく、こぼれるのが見えなかった → 西南の少し上（まるロボから 0.9 m 以上）から 70 mm で入れ物に寄り、上の山とふちからこぼれるつぶ、上からのぞきこむまるロボの顔を入れる（試し：西から低く 80 mm は足のあいだの小さな箱、南の横 55 mm は足のうしろにかくれた）
    ("G13d", b_game, s("13-05"), C((117.0, -215.0, 150.0), (117.0, -37.0, 0.0), 30), "G"),
    ("G13e", b_game, s("13-06"), C((-0.85, -0.3, 0.55), (0.17, -0.83, 0.25), 32), "G"),   # 見直し：背中から撮っていた → 顔の向く北西から
    ("G13f", b_game, s("13-07"), C((-0.75, -1.85, 0.55), (0.17, -0.83, 0.25), 32), "G"),
    # ---- 4章（S14〜S15。絵コンテ表 4章）。四角の画面は入れ物の西、押して作る世界は東
    ("G14", b_game, PL.T_CH4, C((-3.0, -16.0, 9.0), (-4.2, -4.6, 0.0), 30), "G"),            # 14-01：画面が広がり、まるロボが右のふちへ歩く（高い引き）
    ("G14a", b_game, s("14-02"), C((-5.4, -14.5, 8.0), (-5.4, -5.0, 0.0), 30), "G"),          # 14-02：四角の線
    ("G14b", b_game, s("14-03") - 1.0, CA(s("14-03") - 1.0, s("14-03") + 0.3, (-5.4, -14.5, 8.0), (-5.4, -5.0, 0.0), 30, (-2.25, -3.75, 0.85), (-2.25, -3.15, 0.0), 45, clip1=0.05), "G"),   # 14-03：雲の四角 1 つへ下りて寄る
    ("G14c", b_game, s("14-04"), C((-5.4, -12.5, 6.0), (-5.4, -5.2, 0.0), 30), "G"),          # 14-04：同じ絵（雲）が光る（四角が 30 px より大きく見える近さ）
    ("G14d", b_game, s("14-05"), C((-8.0, -12.0, 6.0), (-5.0, -5.4, 0.0), 30), "G"),          # 14-05：空の四角が光る（角度を変える）
    ("G15", b_game, s("15-01") - 1.2, C((-1.65, -4.5, 0.95), (-1.75, -3.15, 0.3), 30), "G"),   # 少し上から（浮かぶはんこの上の絵が見える）      # 15-01：雲の絵が浮き上がってはんこになる・見上げるまるロボ（右）
    ("G15a", b_game, s("15-02"), C((-2.25, -3.9, 1.05), (-2.25, -3.15, 0.42), 40), "G"),     # 上から見下ろして、持ち手の上の絵を見せる（横からでは木の箱にしか見えなかった）       # 15-02：浮かぶはんこの寄り（左上に 2D の花のはんこ）
    ("G15b", b_game, s("15-03"), C((2.0, -6.7, 1.55), (2.0, -5.0, 0.42), 30), "G"),           # 15-03：4 つのはんこが並ぶ
    ("G15c", b_game, s("15-04"), C((1.1, -6.6, 1.7), (2.0, -5.0, 0.42), 32), "G"),             # 15-04：そろってはねる
    ("G15d", b_game, s("15-05"), C((-1.0, -8.5, 2.6), (2.2, -3.6, 0.0), 28), "G"),            # 15-05：世界のわく・はんこが持ち場へ・まるロボが歩く
    ("G15e", b_game, s("15-06") - 1.0, C((1.1, -5.6, 0.55), (1.1, -4.05, 0.25), 30), "G"),    # 15-06〜15-07：跳び乗って、ぽん × 3
    ("G15f", b_game, s("15-08") - 0.8, CA(PL.T_FF40 - 0.3, PL.T_FF41, (2.5, -9.0, 3.2), (2.5, -3.0, 0.0), 32, (12.0, -9.0, 3.2), (11.5, -3.0, 0.0)), "G"),   # 15-08：早送り（横についていく）
    ("G15g", b_game, PL.T_RISE0, CA(PL.T_RISE0, PL.T_RISE1, (12.0, -9.0, 3.2), (11.5, -3.0, 0.0), 32, (6.9, -5.5, 11.5), (6.9, -3.0, 0.0), 30), "G"),   # 15-09〜15-10：上がって、押して作った世界を上から（四角が 30 px）
    ("G17", b_game, e("15-10") + 0.6, C((11.6, -7.2, 2.0), (12.7, -3.4, 0.2), 30), "G"),          # 17-01：まるロボが地面のはんこから下りる（右上に冒頭の小窓）
    ("G17a", b_game, s("17-02") - 0.05, C((10.05, -3.3, 1.5), (10.05, -2.0, 0.0), 35), "G"),        # 17-02：押して作った世界の雲が光る
    ("G17b", b_game, s("17-03"), C((12.75, -3.0, 1.2), (12.75, -1.95, 0.35), 35), "G"),            # 17-03：雲のはんこの寄り（左上に 2D：花のはんことインク）
    ("G17c", b_game, s("17-04"), C((12.2, -3.0, 1.1), (12.75, -1.95, 0.35), 35), "G"),
    ("G17d", b_game, s("17-05"), C((13.3, -3.0, 1.2), (12.75, -1.95, 0.35), 35), "G"),             # 17-05：形と色（2D）
    ("G17e", b_game, s("17-06") - 0.8, C((14.6, -5.85, 0.85), (14.6, -4.6, 0.05), 35), "G"),       # 17-06：インク台
    ("G17f", b_game, s("17-07"), C((13.4, -6.8, 1.9), (14.0, -3.7, 0.1), 28), "G"),                # 17-07：跳び乗る → インク → 空に押す
    ("G17g", b_game, s("17-08") - 0.3, C((13.6, -4.0, 1.5), (14.3, -2.85, 0.0), 35), "G"),         # 17-08：白い雲
    ("G17h", b_game, s("17-09"), C((14.6, -6.1, 1.1), (14.55, -4.4, 0.2), 32), "G"),               # 17-09：インク台が替わる（乗っているまるロボの頭が切れないように）
    ("G17i", b_game, s("17-10"), C((14.2, -6.8, 1.9), (14.6, -3.7, 0.1), 28), "G"),                # 17-10：緑をつけて地面に押す
    ("G17j", b_game, s("17-11") - 0.3, C((14.5, -4.4, 1.4), (15.15, -3.35, 0.0), 35), "G"),        # 17-11：草むら
    ("G17k", b_game, s("17-12") - 0.2, C((15.2, -5.2, 1.0), (15.3, -2.9, 0.15), 28), "G"),        # 17-12：びっくり → 見くらべる（南から。まるロボは南西を向いて下りる）
    ("G17l", b_game, s("17-13") + 1.8, C((14.65, -3.45, 3.0), (14.65, -3.15, 0.0), 40), "G"),     # 紙だけ（35 mm では右上のかどに、まるロボの顔が切れて入った）         # 17-13：上から（2D：形を重ねる）
    ("G17m", b_game, s("17-14"), C((14.8, -7.2, 2.4), (14.9, -3.5, 0.0), 30), "G"),                # 17-14〜17-15：引き
    ("G17n", b_game, s("17-16"), C((15.4, -6.0, 1.3), (15.3, -3.4, 0.15), 30), "G"),               # 17-16：くふう②
    ("G18", b_game, s("18-01") - 0.3, C((15.6, -7.0, 2.2), (17.2, -3.3, 0.3), 30), "G"),          # 18-01：5章の紙から東へ歩く（引き）
    ("G18a", b_game, s("18-02") - 0.05, C((16.6, -5.6, 1.3), (17.9, -3.2, 0.3), 32), "G"),        # 18-02：歩く先（2D：主人公が右・左へ歩く）
    ("G18b", b_game, s("18-03"), C((19.67, -5.5, 1.6), (19.67, -4.65, 0.4), 35), "G"),            # 18-03：右向き・左向きのはんこ（上から）
    ("G18c", b_game, s("18-04") - 0.1, C((16.4, -5.0, 0.9), (18.3, -3.0, 0.45), 30), "G"),        # 18-04：鏡がせり上がる（斜めから）
    ("G18d", b_game, s("18-05"), C((16.8, -4.6, 0.8), (18.4, -3.1, 0.4), 35), "G"),               # 18-05：まるロボと鏡の中のまるロボ
    ("G18e", b_game, s("18-06"), C((19.15, -5.7, 1.2), (19.7, -4.6, 0.35), 35), "G"),             # 18-06：はんこの寄り
    ("G18f", b_game, s("18-07"), C((19.65, -6.1, 2.3), (19.65, -4.85, 0.2), 35), "G"),            # 18-07：左向きが消え、右向きを押す（はんこと紙を両方入れる。前の向きでは、はんこが上のはしに小さく切れた）
    ("G18g", b_game, s("18-08"), C((19.25, -6.5, 1.3), (19.65, -5.05, 0.15), 35), "G"),             # 18-08：ぱたんと返って左向きを押す
    ("G18h", b_game, s("18-09"), C((19.6, -5.7, 1.4), (19.6, -5.2, 0.0), 40), "G"),             # 18-09：紙の寄り（2D：2 枚 → 1 枚）
    ("G18i", b_game, s("18-10"), C((16.4, -5.0, 0.9), (18.3, -3.0, 0.45), 30), "G"),              # 18-10：鏡の前で右・左
    ("G18j", b_game, s("18-11"), C((17.0, -6.2, 1.6), (18.0, -3.3, 0.4), 30), "G"),               # 18-11：2D が主（鳥の半分 → 全体）
    ("G18k", b_game, s("18-12"), C((15.8, -7.5, 2.6), (17.8, -3.4, 0.3), 28), "G"),               # 18-12：引き・くふう③
    ("G19", b_game, s("19-01") - 0.3, C((19.3, -7.0, 2.6), (19.6, -2.4, 0.3), 24), "G"),          # 19-01：鏡の北を回って東へ歩く（引き）
    ("G19a", b_game, s("19-02") - 0.05, C((20.3, -4.6, 1.3), (21.3, -2.9, 0.15), 32), "G"),       # 19-02：着く・入れ物が出る
    ("G19b", b_game, s("19-03") - 0.1, C((20.6, -4.6, 1.3), (21.9, -2.5, 0.25), 28), "G"),        # 19-03：つぶがふって山になる
    ("G19c", b_game, s("19-04"), C((21.2, -4.4, 1.0), (21.75, -2.6, 0.15), 30), "G"),              # 19-04：10 メガ
    ("G19d", b_game, s("19-05"), C((22.3, -4.2, 0.8), (22.4, -2.75, 0.15), 32), "G"),             # 19-05：山とバケツ
    ("G19e", b_game, s("19-06") - 0.1, C((22.15, -4.0, 1.9), (22.15, -2.1, 0.0), 28), "G"),         # 19-06：入れ物 250 個（高い引き）
    ("G19f", b_game, s("19-07") - 0.3, C((21.7, -4.3, 0.6), (21.85, -2.6, 0.15), 32), "G"),       # 19-07：押す（横から）
    ("G19g", b_game, s("19-08"), C((21.27, -3.45, 0.12), (21.3, -3.15, 0.02), 70), "G"),          # 19-08：入れ物の寄り
    ("G20", b_game, s("20-01") - 0.05, C((20.2, -4.6, 0.9), (21.0, -3.0, 0.35), 35), "G"),        # 20-01：まるロボ（2D：ピアノと録音）
    ("G20a", b_game, s("20-02"), C((21.9, -4.6, 0.9), (21.1, -3.2, 0.35), 35), "G"),              # 20-02：もう 1 つの方法？
    ("G20b", b_game, s("20-03") - 0.5, C((21.9, -5.7, 1.4), (21.6, -3.4, 0.25), 30), "G"),      # まるロボが全身入るように（35 mm では、顔が左上で切れた）         # 20-03：楽譜がひらりと落ちる
    ("G20c", b_game, s("20-04"), C((22.0, -4.6, 1.7), (22.0, -3.85, 0.0), 35), "G"),              # 20-04：高さ・長さ（上から）
    ("G20d", b_game, s("20-05"), C((21.4, -4.8, 1.2), (22.0, -3.85, 0.0), 32), "G"),              # 20-05：光の玉が流れる
    ("G20e", b_game, s("20-06"), C((21.3, -5.6, 1.5), (21.4, -3.8, 0.15), 28), "G"),             # 20-06：ゲーム機の形の箱
    ("G20f", b_game, s("20-07"), C((21.6, -5.7, 1.4), (21.5, -3.9, 0.12), 28), "G"),               # 20-07：紙を吸いこむ
    ("G21", b_game, s("21-01"), C((21.3, -5.2, 0.7), (21.3, -4.2, 0.1), 35), "G"),                # 21-01：箱の寄り
    ("G21a", b_game, s("21-02"), C((21.95, -5.8, 1.0), (21.95, -4.2, 0.15), 30), "G"),              # 21-02：合奏（2D）
    ("G21b", b_game, s("21-03"), C((21.4, -6.0, 1.1), (21.8, -4.3, 0.12), 30), "G"),               # 21-03
    ("G21c", b_game, s("21-04"), C((21.3, -4.95, 0.45), (21.3, -4.22, 0.08), 35), "G"),           # 21-04：箱がゆれる
    ("G21d", b_game, s("21-05") - 0.1, C((21.75, -6.0, 1.0), (21.75, -4.45, 0.12), 28), "G"),      # 21-05：ふたが開いて楽器が並ぶ
    ("G21e", b_game, s("21-06"), C((21.45, -5.75, 0.7), (21.45, -4.6, 0.15), 28), "G"),            # 21-06〜07：メロディ
    ("G21f", b_game, s("21-08"), C((21.2, -5.8, 0.6), (21.5, -4.6, 0.15), 28), "G"),              # 21-08：低い音
    ("G21g", b_game, s("21-09"), C((22.0, -5.4, 0.55), (21.6, -4.6, 0.15), 32), "G"),             # 21-09：ザッザッ
    ("G21h", b_game, s("21-10"), C((21.6, -5.5, 0.6), (21.6, -4.55, 0.12), 32), "G"),             # 21-10：短い録音
    ("G21i", b_game, s("21-11"), C((22.0, -6.3, 1.2), (22.0, -4.5, 0.15), 26), "G"),              # 21-11：5 つだけ
    ("G21j", b_game, s("21-12"), C((22.0, -6.0, 0.9), (22.35, -4.55, 0.15), 30), "G"),             # 21-12：6 本目
    ("G21k", b_game, s("21-13"), C((22.4, -6.0, 1.0), (22.2, -4.35, 0.12), 28), "G"),              # 21-13：楽譜を入れる
    ("G21l", b_game, s("21-14"), C((22.25, -6.2, 0.9), (22.25, -4.45, 0.15), 26), "G"),             # 21-14：演奏
    ("G21m", b_game, s("21-15"), C((21.27, -3.45, 0.12), (21.3, -3.15, 0.02), 70), "G"),          # 21-15：入れ物の寄り
    ("G22", b_game, s("22-01"), C((22.3, -7.6, 1.6), (22.3, -5.6, 0.0), 30), "G"),                # 22-01：長い楽譜が広がる
    ("G22a", b_game, s("22-02"), C((21.3, -6.9, 1.5), (21.8, -5.6, 0.0), 32), "G"),          # 上から（低い所からでは、奥のまるロボの顔が上のはしで切れた）               # 22-02（2D：くり返しの印）
    ("G22b", b_game, s("22-03"), C((23.1, -7.3, 1.7), (22.6, -5.95, 0.0), 32), "G"),    # 奥のまるロボを入れない（顔が上のはしで切れた）               # 22-03
    ("G22c", b_game, s("22-04"), C((22.3, -7.2, 1.3), (22.3, -5.6, 0.0), 30), "G"),               # 22-04（2D：同じメロディ）
    ("G22d", b_game, s("22-05"), C((21.55, -6.4, 0.8), (21.55, -5.65, 0.0), 35), "G"),            # 22-05：印が付く
    ("G22e", b_game, s("22-06"), C((22.3, -7.6, 1.6), (22.3, -5.6, 0.0), 30), "G"),               # 22-06：巻かれて短く
    ("G22f", b_game, s("22-07"), C((21.27, -3.45, 0.12), (21.3, -3.15, 0.02), 70), "G"),          # 22-07：40 つぶ
    ("G22g", b_game, s("22-08"), C((22.1, -3.4, 0.45), (22.1, -2.6, 0.18), 35), "G"),             # 22-08：プッ
    ("G23", b_game, s("23-01") - 0.3, C((22.9, -6.8, 1.8), (23.8, -3.6, 0.3), 28), "G"),         # 23-01〜02：クイズの場所
    ("G23a", b_game, s("23-03"), C((23.0, -4.8, 0.9), (24.2, -3.0, 0.35), 30), "G"),              # 23-03
    ("G23b", b_game, s("23-04"), C((23.2, -4.6, 0.9), (24.0, -3.0, 0.35), 30), "G"),            # 23-04：とびら
    ("G23c", b_game, s("23-05"), C((23.9, -5.0, 1.1), (24.7, -3.0, 0.35), 30), "G"),               # 23-05：はしご
    ("G23d", b_game, s("23-06"), C((23.0, -5.4, 1.4), (24.3, -3.0, 0.3), 28), "G"),               # 23-06：同じ音（2D）
    ("G23e", b_game, s("23-07"), C((25.6, -5.0, 1.3), (24.3, -3.0, 0.3), 30), "G"),               # 23-07
    ("G23f", b_game, s("23-08"), C((24.9, -4.4, 0.7), (24.3, -3.0, 0.3), 32), "G"),               # 南東から（南西からは、とびらがまるロボを隠した）              # 23-08：見くらべる
    ("G23g", b_game, s("23-09"), C((22.9, -6.0, 1.8), (24.2, -3.0, 0.3), 26), "G"),               # 23-09：くふう④
]
CUTS = [c for c in CUTS if c[3] is not None]
END_T = e("23-09") + 2.0                     # この版（冒頭〜7章）の終わり
CUTS.sort(key=lambda c: c[2])
CLIPS = {}
_MAIN = [c for c in CUTS]
for i, (nm, fn, tc, cm, par) in enumerate(_MAIN):
    t0 = max(0.0, tc - 0.1)
    t1 = (_MAIN[i + 1][2] + 0.75) if i + 1 < len(_MAIN) else END_T
    CLIPS[nm] = (fn, t0, t1, cm, par)
NO_SOUND = []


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
            if os.environ.get("MARU_PLANLOG"): print("MARU_LOG", json.dumps([x for m_ in MARU_ALL for x in m_.log if x[0] >= float(os.environ["MARU_PLANLOG"])]))
            sys.exit(0)
        bake_maru(t0, t1)
        if fn is b_room: after_room(M_)
        if cm is not None: cm(t0)
        if os.environ.get("DBG_T"):
            DBG_T = os.environ["DBG_T"]; exec(open(os.environ["DBG_PY"]).read()); sys.exit(0)
        FRS = tuple(int(x) for x in _opt("--frames", 2, ())) or None
        render_clip(CLIPNAME, t0, t1, OUTDIR, SAMPLES, RES, 1 if FRS else STEP, fr=FRS, stills=STILLS or None)
