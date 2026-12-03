# 12本目（渋滞）：3D の場面を声の時刻に合わせて動かして描く（17本目の scenes.py と同じ作り方）
# blender -b --factory-startup --python scenes.py -- <クリップ> <出力フォルダ> [--samples 4] [--res 480 270] [--step 3] [--stills 秒,秒] [--track]
#   PC の本番：... -- <クリップ> <出力> --samples 24 --res 1920 1080 --frames 0 99 --gpu --video --fast
#   舞台：A＝夕方の大通りとおじさんの車（b_drive）／G＝地球（b_globe）／B＝昼の大通りと歩道橋・感知器（b_bridge）／
#         T＝町の引き（b_town）／N＝車のナビの寄り（b_nav）／C＝町はずれの道（b_field）
#   舞台の組み立て（b_*）は、その舞台の動きを全部作り、カメラだけをクリップごとに選ぶ。絵コンテ表：../絵コンテ_v1.md
#   決まり：3D の中に字を書かない／まるロボは喋らない・本物の体を marumotion の予定で動かす（maru12.py）／動きは言い終えてから
#   運転しながらスマホを見る絵にしない（スマホが映るカットで、おじさんの顔は前を向く）
#   この版は冒頭〜2章（S01〜S10）。§2.6：章ごとに動く下書きで OK をもらう
import os, sys, math, json
KIT_HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv[sys.argv.index("--") + 1:]
import bpy
import mathutils
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.wm.read_factory_settings(use_empty=True)
TEX = os.environ.get("TEX12") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex12")
exec(open(os.path.join(KIT_HERE, "kit12.py"), encoding="utf-8").read())
_K7 = KIT_HERE
exec(open(os.path.join(KIT_HERE, "..", "..", "ep06_haizen", "anim", "core.py"), encoding="utf-8").read().replace(
    'VO = os.path.join(KIT_HERE, "..", "voice")', 'VO = os.path.join(_K7, "..", "voice")'))
sys.path.insert(0, _K7)
_hide_key0 = hide_key
FLOAT_KEYS = [True]   # 12本目 v7 のコメント（ユーザー「全部直す」）：全部の章で、キーをコマに丸めない
_key0 = key


def key(ob, path, t, value, interp="BEZIER"):
    """12本目 v7 のコメント「まるロボ貫通してる」：キーをコマに丸めると、速く走る車（10 m/秒）と、車に乗るまるロボのキーが別々に丸まり、
    カットごとに車の中のまるロボの位置が前後へ 0.3 m ずれた（座席の背・前の台に入る・替わり目で跳ぶ）→ FLOAT_KEYS のときは、丸めない時刻（コマの間）で打つ"""
    if not FLOAT_KEYS[0]: return _key0(ob, path, t, value, interp)
    fr = (t - CLOCK["T0"]) * FPS
    if isinstance(path, tuple):
        p_, idx = path; getattr(ob, p_)[idx] = value; ob.keyframe_insert(p_, index=idx, frame=fr)
    else:
        setattr(ob, path, value); ob.keyframe_insert(path, frame=fr)
    _interp(ob, fr, interp)




def hide_key(ob, t, hidden):
    """12本目 v1 の点検：消す時刻のキーだけを打つと、その前もずっと消えたまま（人の印・光の粒が一度も映らなかった。SKILL §5 の決まりを、守らなくても大丈夫な形に）。
    まだキーのない物の最初のキーが「消す」なら、先に「-100 秒で見える」を打つ"""
    ad = ob.animation_data
    has = ad and ad.action and any(fc.data_path == "hide_render" for fc in ad.action.fcurves)
    if hidden and not has and t > -100.0: _hide_key0(ob, -100.0, False)
    _hide_key0(ob, t, hidden)


from timing import wp       # 言葉の時刻は、声の本当の間から（SKILL §3。2D の札と同じ。表がなければ字数の見積もり）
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
exec(open(os.path.join(_K7, "maru12.py"), encoding="utf-8").read())
MS = 0.40                     # まるロボの大きさ（全部の舞台で同じ）


def cam(loc, target, lens=35, t0=None, t1=None, loc1=None, target1=None, lens1=None, parent=None):
    c, tg = cam_rig(loc, target, lens)
    c.data.dof.use_dof = False; c.data.dof.aperture_fstop = 64.0
    if parent is not None:
        c.parent = parent; tg.parent = parent
    if t0 is not None:
        cam_move(c, tg, t0, t1, loc, loc1 or loc, target, target1 or target, lens, lens1 or lens)
    c.data.clip_start = 0.05; c.data.clip_end = 3000.0
    return c, tg


def C(loc, tgt, lens=35, loc1=None, tgt1=None, lens1=None, d=8.0):
    """決まったカメラ（d 秒かけて loc → loc1 へゆっくり動く）"""
    def mk(t0):
        return cam(loc, tgt, lens, t0, t0 + d, loc1 or loc, tgt1 or tgt, lens1 or lens)
    return mk


def CC(loc, tgt, lens=35, loc1=None, tgt1=None, lens1=None, d=8.0):
    """車の中・車についていくカメラ（座標は車の中の座標。前＝+x・左＝+y）"""
    def mk(t0):
        return cam(loc, tgt, lens, t0, t0 + d, loc1 or loc, tgt1 or tgt, lens1 or lens, parent=STAGE["car"])
    return mk


def pop_in(ob, t, s1=1.0, d=0.3):
    key(ob, "scale", -100.0, (0.001, 0.001, 0.001), "CONSTANT"); key(ob, "scale", t, (0.001, 0.001, 0.001)); key(ob, "scale", t + d, (s1, s1, s1))


def pop_out(ob, t, s0=1.0, d=0.25):
    key(ob, "scale", t, (s0, s0, s0)); key(ob, "scale", t + d, (0.001, 0.001, 0.001), "CONSTANT")


def beam_flash(p0, p1, t, d=0.35, col=TEAL_C, r=0.02, name="beam"):
    """目の光（p0 → p1 の細い光の棒）を t から d 秒だけ出す"""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]; L_ = math.sqrt(dx * dx + dy * dy + dz * dz)
    b_ = cyl(glow_mat(name, col, 6.0), ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2), r, L_, verts=8)
    b_.rotation_euler = (0, math.atan2(math.sqrt(dx * dx + dy * dy), dz), math.atan2(dy, dx))
    hide_key(b_, -100.0, True); hide_key(b_, t, False); hide_key(b_, t + d, True)
    return b_


STAGE = {}


# ======================================================================== A：夕方の大通りとおじさんの車（冒頭 S01〜S04の2）
V_CAR = 8.0                   # 走る速さ（m/秒。約 30 km/時）
LANE_Y = LANE * 1.5           # +x へ走る車の左の車線（日本は左側）
RT = 3.2                      # 曲がる半径（v1 の確認役：6 m では角の歩道を横切った。道の角から 1.1 m 離れるのは 3.3 m 以下）
XS = -LANE_Y - RT             # 曲がり始める x
Y_STOP = 15.0                 # 列のうしろで止まる y
D_TURN = 1.1; D_STOP = 1.8


def car_state(t):
    """おじさんの車の (x, y, 向き度)。向き 0＝+x、90＝+y"""
    T0 = STAGE["t_turn"]
    if t <= T0:     # 曲がる前の 1.5 秒で、曲がる速さ（弧の長さ ÷ D_TURN）までなめらかに落とす
        v1 = (math.pi / 2 * RT) / D_TURN; tau = T0 - t; tb = 1.5
        d_ = v1 * tau + (V_CAR - v1) / (2 * tb) * tau * tau if tau <= tb else v1 * tb + (V_CAR - v1) * tb / 2 + V_CAR * (tau - tb)
        return (XS - d_, LANE_Y, 0.0)
    if t <= T0 + D_TURN:
        u = (t - T0) / D_TURN; a = -90.0 + 90.0 * u
        cx, cy = XS, LANE_Y + RT
        return (cx + RT * math.cos(R(a)), cy + RT * math.sin(R(a)), a + 90.0)
    u = min(1.0, (t - T0 - D_TURN) / D_STOP); u = 1 - (1 - u) ** 2
    return (-LANE_Y, LANE_Y + RT + (Y_STOP - LANE_Y - RT) * u, 90.0)


def car_point(t, lp):
    """車の中の点 lp（前＝+x・左＝+y）の、時刻 t の世界の座標"""
    x, y, h = car_state(t); c_, s_ = math.cos(R(h)), math.sin(R(h))
    return (x + lp[0] * c_ - lp[1] * s_, y + lp[0] * s_ + lp[1] * c_, lp[2] if len(lp) > 2 else 0.0)


def b_drive(par):
    """冒頭：夕方の大通りを走る → 角を左へ曲がる → 列のうしろで止まる"""
    sky_evening()
    STAGE["t_turn"] = wp("03-01", "角を") - 0.2
    road_strip((-340.0, 80.0), 420.0, "x", gaps=[(+1, -ROAD_W / 2, ROAD_W / 2)])   # 曲がる先の道の入り口は、歩道を切る
    road_strip((ROAD_W / 2, 200.0), 200.0, "y")
    # v1 の点検：交差点の角に、歩道のない所が黒い穴に見えた。道の下に、歩道の色の地面を敷く
    cube(_m("ground_a", "#ADA69A", rough=0.9), (-130.0, 60.0, -0.06), (500.0, 400.0, 0.1))
    for sg in (-1, 1):   # 角で 2 つの歩道が重なる所が黒くなった（地面を敷いても残った）。少し高い板でふたをする
        cube(_m("corner_a", "#B4ADA1", rough=0.85), (sg * (ROAD_W / 2 + SIDEWALK / 2 + 0.15), ROAD_W / 2 + SIDEWALK / 2 + 0.15, 0.0735), (SIDEWALK + 0.3, SIDEWALK + 0.3, 0.147))
    city_side(-340.0, -ROAD_W / 2 - SIDEWALK - 4.0, ROAD_W / 2 + SIDEWALK + 0.3, +1, seed=1)
    city_side(-340.0, 80.0, ROAD_W / 2 + SIDEWALK + 0.3, -1, seed=2)
    city_side(ROAD_W / 2 + SIDEWALK + 4.0, 80.0, ROAD_W / 2 + SIDEWALK + 0.3, +1, seed=3)
    city_side(ROAD_W / 2 + SIDEWALK + 4.0, 200.0, ROAD_W / 2 + SIDEWALK + 0.3, -1, seed=4, axis="y")
    city_side(ROAD_W / 2 + SIDEWALK + 4.0, 200.0, ROAD_W / 2 + SIDEWALK + 0.3, +1, seed=5, axis="y")
    T_END = e("04-12") + 3.0; T_BEG = max(0.0, s("01-01") - 3.0)
    # ほかの車：同じ向きの右の車線・向かいの 2 車線（流れる）
    traffic([(LANE * 0.5, +1)], T_BEG, STAGE["t_turn"] + 4, -360.0, 80.0, V_CAR * 1.05, 4.0, seed=11)
    traffic([(-LANE * 0.5, -1), (-LANE * 1.5, -1)], T_BEG, T_END, -360.0, 80.0, 9.5, 3.2, seed=12)
    # 曲がった先の列（赤いブレーキの光）と、向かいの流れ
    for k in range(14):
        car_fast((-LANE_Y, Y_STOP + 5.6 + k * 5.6, 0.0), 90.0, CAR_COLS[k % len(CAR_COLS)], brake=True, name="q")
        car_fast((-LANE * 0.5, Y_STOP + 2.5 + k * 5.9, 0.0), 90.0, CAR_COLS[(k + 4) % len(CAR_COLS)], brake=True, name="q")
    traffic([(LANE * 0.5, -1), (LANE * 1.5, -1)], T_BEG, T_END, 10.0, 200.0, 7.0, 4.5, seed=13, axis="y")
    # おじさんの車
    cr = car((0, 0, 0), 0.0, "#7CC6E8", interior=True, name="ojicar"); STAGE["car"] = cr; track("owncar", cr, 2.2)
    t = T_BEG
    while t <= T_END:
        x, y, h = car_state(t)
        key(cr, "location", t, (x, y, 0.0), "LINEAR"); key(cr, "rotation_euler", t, (0, 0, R(h)), "LINEAR"); t += 1.0 / 6
    track("car", cr, 1.0)
    # 冒頭〜2章 v1 の点検：後ろの座席から見ると、車の中が暗く、2 人が黒い影だった。屋根の内側に弱い明かり（車について動く）
    bpy.ops.object.light_add(type='AREA', location=(0.1, 0.1, 1.45)); il = bpy.context.object; il.data.energy = 18.0; il.data.size = 0.9
    bpy.ops.object.light_add(type='AREA', location=(-0.95, 0.0, 1.35), rotation=(0, R(-80), 0)); il2 = bpy.context.object; il2.data.energy = 45.0; il2.data.size = 1.0
    il2.data.color = (1.0, 0.92, 0.82); il2.parent = cr      # 後ろの座席から前へ当てる（2 人の背中が黒い影にならないように）
    il.data.color = (1.0, 0.93, 0.85); il.parent = cr
    # v1 の確認役：01-04 の「夢中」で、スマホの背中が黒い棒にしか見えなかった → 画面の明かりが、のぞきこむまるロボの顔に当たる（画面から後ろ＝−x へ）
    bpy.ops.object.light_add(type='AREA', location=(PHONE_L[0] - 0.03, 0.0, PHONE_L[2] + 0.02), rotation=(0, R(90), 0)); sl = bpy.context.object
    sl.data.energy = 6.0; sl.data.size = 0.16; sl.data.color = (0.80, 0.95, 1.0); sl.parent = cr
    p_, head = ojisan(cr)
    t = T_BEG; k_ = 0
    while t < T_END:      # 鼻歌：頭を小さくゆらす（前を向いたまま）
        key(head, "rotation_euler", t, (R(-3 if k_ % 2 else 3), 0, R(2 if k_ % 2 else -2))); t += 0.6; k_ += 1
    t_turn_end = STAGE["t_turn"] + D_TURN
    ph, scr = phone_on_holder(cr, [(0.0, os.path.join(TEX, "ph_map_a.png")), (wp("02-02", "渋滞") - 0.1, os.path.join(TEX, "ph_map_alert.png")),
                                   (t_turn_end, os.path.join(TEX, "ph_map_q.png")), (wp("04-05", "広げて"), os.path.join(TEX, "ph_map_z1.png")),
                                   (wp("04-06", "遠くの"), os.path.join(TEX, "ph_map_z2.png")), (s("04-08") - 0.3, os.path.join(TEX, "ph_map_eta.png"))])
    track("phone", ph, 0.0)
    # v1 の確認役：輪がスマホの真ん中に付き、赤い線・遠くの細い道に当たっていなかった → 画面の絵の上の点に付ける（割合は make_tex12.py の絵と同じ）
    track("ph_red", screen_pt(scr, 0.42, 0.34, "ph_red"), 0.0); track("ph_far", screen_pt(scr, 0.80, 0.24, "ph_far"), 0.0)
    track("ph_eta", screen_pt(scr, 0.81, 0.18, "ph_eta"), 0.0)
    ev(wp("02-02", "渋滞") - 0.1, "pop_ui", 0.35, "phone")
    # 走る音・曲がる・止まる
    ev(STAGE["t_turn"] + 0.1, "turn", 0.3, "car"); ev(t_turn_end + D_STOP - 0.6, "brake", 0.35, "car")
    # まるロボ：助手席のクッションの上（前を向く）。車に運ばれる（場所だけ。曲がり終わってから、その場で向きを直す）
    lp = (PASS[0] + 0.02, PASS[1], BOOST)
    p0 = car_point(T_BEG, lp)
    M = MaruR(p0, face=MFACE(0.0), s=MS); track("maru", M.body, 0.28); track("maru_top", M.body, 0.34)
    M.sim0 = T_BEG - 1.0   # v7：カットごとに計算の始まりがちがうと、車の中の位置がずれた
    M.carry(T_BEG, T_END, lambda t, p0=p0: tuple(a - b for a, b in zip(car_point(t, lp), p0)))
    # 01-04：画面に顔を近づける → 窓と見比べる
    # v1 の確認役：「夢中」が絵に出ていない → スマホへ向いて顔を近づけ、窓とスマホを見比べてまたスマホへ
    M.at(s("01-04") + 0.1, face=MFACE(-27.0)); M.peer(s("01-04") + 1.2, 2.6)   # （v1 の確認役 2 回目）終わりの 1.5 秒だけ目を向けていた → 向き終わったらすぐ顔を近づけ、文の終わりまで
    ev(wp("01-04", "夢中"), "beep_happy", 0.3, "maru_c")
    # 窓との見比べは入れない（向くのに約 1.7 秒かかり、3.8 秒遅れた。MARU_LATE）
    M.at(s("02-03") + 0.2, face=MFACE(40.0))               # 左の窓の外を見る
    M.at(e("02-03") + 0.1, face=MFACE(0.0))
    M.tiltq(wp("02-04", "首を") - 0.2, deg=24.0, hold=1.3)   # （v1 の確認役 2 回目）10° では頭が傾いて見えなかった → 24° で止める（「？」と同じ時刻）
    # 曲がり終わって、その場で前（+y）へ向き直る。屋根の上から見ている間
    M.at(t_turn_end + 0.3, face=MFACE(90.0))
    M.at(s("03-03") - 0.6, face=MFACE(134.0))             # 前の斜めの窓（カメラ）へ顔を向けてから（v1 の確認役：しょんぼりが分からなかった）
    M.sigh(s("03-03") + 0.6)                                # しょんぼり：ため息・目線を下げ・前へ少し傾く
    M.droop(s("03-03") + 0.9, e("03-03") + 0.8)              # （v1 の確認役 2 回目）目が小さくなるだけで「ぼうぜん」に見えた → 前へ 16°・目線を下へ・アンテナが垂れる
    M.at(s("04-03") + 0.1, face=MFACE(90.0 + 45.0))         # 窓の外をきょろきょろ
    M.at(s("04-03") + 1.4, face=MFACE(90.0 - 10.0))
    M.tiltq(wp("04-03", "測って") - 0.2, deg=24.0, hold=1.6)   # （v1 の確認役 3 回目）「？」が 0.8 秒で消えた → 「測って」から 2 秒
    M.at(s("04-11") + 0.2, face=MFACE(90.0 + 85.0)); M.at(s("04-11") + 1.5, face=MFACE(90.0 + 35.0)); M.at(s("04-11") + 2.8, face=MFACE(90.0 + 85.0)); M.at(e("04-11") + 0.9, face=MFACE(90.0 + 85.0))   # 見回しても顔が窓（カメラ）から見える向きだけで（後ろ向きで頭しか見えなかった。v1 点検）
    ev(s("04-05") + 0.3, "zoom", 0.25, "")   # （v1 の確認役 3 回目）表の「シュー」（地図を広げる）が鳴っていなかった
    ev(s("04-11") + 0.3, "beep_think", 0.3, "maru_c")   # 表の「きょろきょろ」の電子音
    # 04-09：列の先が霧の中へ（このときだけ白い板を重ねる）
    fogm = mat("fog", "#F4EEE8", rough=1.0, alpha=0.45)    # v1 の点検：0.22・60 m からでは、霧に消えていくのが見えなかった（確認役 2 回目：0.30 でも夕方のもやと変わらない → 0.45）
    for k in range(14):
        pl = plane(fogm, (-2.0, 34.0 + k * 6.0, 4.0), (40, 14), rot=(R(90), 0, 0))
        hide_key(pl, -100.0, True); hide_key(pl, s("04-09") - 0.2, False); hide_key(pl, s("04-10") + 0.02, True)   # （v1 の確認役 3 回目）次の場面へ替わる前に霧が晴れた → 前の場面は替わる間止めた絵なので、次のカットの頭で消す（4 回目：+0.9 では次のカット 04-10 に霧が映って晴れた）


def MFACE(head_deg):
    """まるロボの face（前の体の決まり）を、世界の向き（0＝+x・90＝+y）から出す"""
    return head_deg + 90.0 + MFACE_OFF


MFACE_OFF = float(os.environ.get("MFACE_OFF", "0"))


# ======================================================================== A2：3章の夕方の渋滞（列がのろのろ進む）と、D：空の地図・光る点（S11〜S16）
SKY_H = 18.0                  # 空の地図の高さ（道の真上）
Y_OWN3 = 40.0                 # 3章のおじさんの車の、列の中の場所（前に 12 台・後ろに 4 台）
V_Q = 0.4                     # 列の平均の速さ（m/秒）。止まっては少し進む
PT_LAT = 0.6                  # 点を道のまん中へ寄せる割合（地図の線は道のまん中に 1 本）
SKY_NEUTRAL = "#9FB4CC"


def q_off(t):
    """列の進んだ距離（3章のはじめから）。速さは V_Q*(1-0.8cos) で、止まりかけては進む"""
    u = max(0.0, t - (s("11-01") - 3.0)); P_ = 9.0
    return V_Q * (u - 0.8 * P_ / (2 * math.pi) * math.sin(2 * math.pi * u / P_))


def own3(t):
    return (-LANE_Y, Y_OWN3 + q_off(t), SKY_H)


def own_pt3(t):
    """おじさんの車の点（空の地図の上）の世界の場所"""
    return (-LANE_Y, Y_OWN3 + q_off(t), SKY_H)   # v3 の確認役：線の上（車から横へずらした所）では、どれがまるロボの車か分からなかった → 自分の点だけ、車の真上


def sky_point(car_obj, t_rise, lat, col="#FFFFFF", r=0.9, d=2.5, t_hide=None, name="pt", z=None, beam=None):
    """車の点：車の中のスマホの所から、真上の空の地図の高さへ上がり、そのあとは車について動く（車の子）。lat＝車の左（+y）へのずれ"""
    p_ = sphere(glow_mat(name, col, 5.0), (0.4, 0.0, 1.2), r, seg=12, parent=car_obj)
    hide_key(p_, -100.0, True); hide_key(p_, t_rise, False)
    if t_hide is not None: hide_key(p_, t_hide, True)
    key(p_, "location", t_rise, (0.4, 0.0, 1.2)); key(p_, "location", t_rise + d, (0.0, lat, SKY_H if z is None else z))
    # v3 の点検：カメラのすぐ横の車から上がる点が、雲のような大きな玉に映った → 小さく出て、上がりながら大きくなる
    key(p_, "scale", t_rise, (0.01, 0.01, 0.01)); key(p_, "scale", t_rise + 0.25, (0.15, 0.15, 0.15)); key(p_, "scale", t_rise + d, (1.0, 1.0, 1.0))
    if beam:   # v3 の確認役 3 回目：16-01「赤い線を測っていたのは、車のスマホ」で、車と点が結び付かなかった → その間だけ、車の屋根から点まで細い白い光の線
        zt = SKY_H if z is None else z; dz_ = zt - 1.5; L_ = math.hypot(lat, dz_)
        b_ = cyl(glow_mat("pt_beam", "#FFFFFF", 1.2), (0.0, lat / 2, 1.5 + dz_ / 2), 0.05, L_, rot=(-math.atan2(lat, dz_), 0, 0), parent=car_obj, verts=6)
        hide_key(b_, -100.0, True); hide_key(b_, beam[0], False); hide_key(b_, beam[1], True)
    return p_


def sky_line(p0, p1, w, states, name="sl", z=SKY_H, th=0.35):
    """空の地図の 1 本の線。states＝[(時刻, 色)]（最初の時刻から見える）。色の替わる所で、見える物を替える"""
    cx, cy = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    sx = abs(p1[0] - p0[0]) + (w if p0[0] == p1[0] else 0.0); sy = abs(p1[1] - p0[1]) + (w if p0[1] == p1[1] else 0.0)
    obs = []
    for i_, (t_, col) in enumerate(states):
        o_ = cube(glow_mat("%s_%s" % (name, col), col, 0.7 if col == SKY_NEUTRAL else 2.2), (cx, cy, z), (sx, sy, th))   # 試しの絵：白い太い帯に見えた → 色をおさえる
        t_end = states[i_ + 1][0] if i_ + 1 < len(states) else 1e9
        hide_key(o_, -100.0, True); hide_key(o_, t_, False)
        if t_end < 1e8: hide_key(o_, t_end, True)
        obs.append(o_)
    return obs


def drive_set():
    """冒頭と同じ、夕方の大通りと曲がった先の道（動かない物だけ）"""
    sky_evening()
    road_strip((-340.0, 80.0), 420.0, "x", gaps=[(+1, -ROAD_W / 2, ROAD_W / 2)])
    road_strip((ROAD_W / 2, 200.0), 200.0, "y")
    cube(_m("ground_a", "#ADA69A", rough=0.9), (-130.0, 60.0, -0.06), (500.0, 400.0, 0.1))
    for sg in (-1, 1):
        cube(_m("corner_a", "#B4ADA1", rough=0.85), (sg * (ROAD_W / 2 + SIDEWALK / 2 + 0.15), ROAD_W / 2 + SIDEWALK / 2 + 0.15, 0.0735), (SIDEWALK + 0.3, SIDEWALK + 0.3, 0.147))
    city_side(-340.0, -ROAD_W / 2 - SIDEWALK - 4.0, ROAD_W / 2 + SIDEWALK + 0.3, +1, seed=1)
    city_side(-340.0, 80.0, ROAD_W / 2 + SIDEWALK + 0.3, -1, seed=2)
    city_side(ROAD_W / 2 + SIDEWALK + 4.0, 80.0, ROAD_W / 2 + SIDEWALK + 0.3, +1, seed=3)
    city_side(ROAD_W / 2 + SIDEWALK + 4.0, 200.0, ROAD_W / 2 + SIDEWALK + 0.3, -1, seed=4, axis="y")
    city_side(ROAD_W / 2 + SIDEWALK + 4.0, 200.0, ROAD_W / 2 + SIDEWALK + 0.3, +1, seed=5, axis="y")


def b_jam(par):
    """3章：冒頭と同じ所の渋滞（列はのろのろ進む）。車のスマホから点が上がり、空の地図に集まる。道の色が変わる"""
    drive_set()
    T_BEG = s("11-01") - 3.0; T_END = e("21-05") + 3.0   # 4章（17-01〜18-05）も同じ舞台
    t_up = wp("12-01", "みると") - 0.9          # まわりの車の点が上がりはじめる。v3 の確認役：「！」が点の見える前に出た → 窓から顔を出した所で、近くの車から上がりはじめる
    t_map = wp("12-03", "空へ") - 0.3             # 空の地図が出る
    rnd = random.Random(77)
    PTS = []
    # ---------------------------------------------------------------- 大通り：右の車線は 10 m/秒。左の車線は角の手前 50 m で 4 m/秒（冒頭の地図の黄色）
    def pt_rise(ta):
        return max(ta + 0.3, t_up + rnd.uniform(0.0, 5.0))
    for (c_, ta, tb, ly, dr) in traffic([(LANE * 0.5, +1)], T_BEG, T_END, -360.0, 100.0, 10.0, 3.6, seed=31):
        PTS.append(sky_point(c_, pt_rise(ta), -PT_LAT * ly, t_hide=tb))
    for (c_, ta, tb, ly, dr) in traffic([(-LANE * 0.5, -1), (-LANE * 1.5, -1)], T_BEG, T_END, -360.0, 100.0, 10.0, 3.4, seed=32):
        PTS.append(sky_point(c_, pt_rise(ta), PT_LAT * ly, t_hide=tb))
    t = T_BEG - 46.0
    while t < T_END:
        c_ = car_fast((0, 0, 0), 0.0, rnd.choice(CAR_COLS), name="slow")
        t1_ = t + 310.0 / 10.0; t2_ = t1_ + 43.0 / 4.0; t3_ = t2_ + 107.0 / 10.0
        key(c_, "location", t, (-360.0, LANE_Y, 0), "LINEAR"); key(c_, "location", t1_, (-50.0, LANE_Y, 0), "LINEAR")
        key(c_, "location", t2_, (-7.0, LANE_Y, 0), "LINEAR"); key(c_, "location", t3_, (100.0, LANE_Y, 0), "LINEAR")
        hide_key(c_, -100.0, True); hide_key(c_, t, False); hide_key(c_, t3_, True)
        PTS.append(sky_point(c_, pt_rise(t), -PT_LAT * LANE_Y, t_hide=t3_))
        t += 3.2 * rnd.uniform(0.8, 1.3)
    # ---------------------------------------------------------------- 曲がった先の道：両方向とも列（のろのろ）
    Q = []
    for k in range(-4, 13):
        if k != 0: Q.append((-LANE_Y, Y_OWN3 + 5.6 * k, +1, CAR_COLS[(k + 9) % len(CAR_COLS)]))
        Q.append((-LANE * 0.5, Y_OWN3 + 2.5 + 5.9 * k, +1, CAR_COLS[(k + 13) % len(CAR_COLS)]))
    for k in range(18):
        Q.append((LANE * 0.5, 78.0 + 5.8 * k, -1, CAR_COLS[(k + 2) % len(CAR_COLS)]))
        Q.append((LANE_Y, 80.5 + 6.1 * k, -1, CAR_COLS[(k + 6) % len(CAR_COLS)]))
    for (lx, y0, dr, col) in Q:
        c_ = car_fast((lx, y0, 0.0), 90.0 if dr > 0 else -90.0, col, brake=(dr > 0), name="q3")
        t = T_BEG
        while t <= T_END:
            key(c_, "location", t, (lx, y0 + dr * q_off(t) * (1.0 if dr > 0 else 0.8), 0.0), "LINEAR"); t += 0.5
        # 「前の車からも、後ろの車からも」：おじさんの車に近い順に、0.4 秒ごと
        near = abs(y0 - Y_OWN3) + (0 if dr > 0 else 30.0)
        # v3 の確認役 2 回目：近い順では、横から撮る 12-02 の間には近くの車の点が上がり終わっていた → すぐ前・すぐ後ろの 2 台だけ 12-01 で（「！」のきっかけ）、ほかは 12-02 の間にばらばらの順で
        t_r = (t_up + 0.15 + rnd.uniform(0, 0.8)) if near < 6.0 else (t_up + 2.6 + rnd.uniform(0, 3.5))
        PTS.append(sky_point(c_, t_r, PT_LAT * lx * (1 if dr > 0 else -1), beam=(s("16-01") - 0.2, e("16-01") + 0.6)))
    ev(t_up + 0.2, "pop_s", 0.15, "owncar"); ev(t_up + 0.7, "pop_s", 0.15, "owncar"); ev(t_up + 1.3, "pop_s", 0.15, "owncar"); ev(t_up + 2.0, "pop_s", 0.15, "owncar")
    # ---------------------------------------------------------------- おじさんの車（列の中ほど）
    cr = car((0, 0, 0), 0.0, "#7CC6E8", interior=True, name="ojicar"); STAGE["car"] = cr; track("owncar", cr, 1.0); track("car", cr, 1.0)
    t = T_BEG
    while t <= T_END:
        key(cr, "location", t, (-LANE_Y, Y_OWN3 + q_off(t), 0.0), "LINEAR"); key(cr, "rotation_euler", t, (0, 0, R(90.0)), "LINEAR"); t += 1.0 / 6
    bpy.ops.object.light_add(type='AREA', location=(0.1, 0.1, 1.45)); il = bpy.context.object; il.data.energy = 18.0; il.data.size = 0.9
    bpy.ops.object.light_add(type='AREA', location=(-0.95, 0.0, 1.35), rotation=(0, R(-80), 0)); il2 = bpy.context.object; il2.data.energy = 45.0; il2.data.size = 1.0
    il2.data.color = (1.0, 0.92, 0.82); il2.parent = cr; il.data.color = (1.0, 0.93, 0.85); il.parent = cr
    bpy.ops.object.light_add(type='AREA', location=(PHONE_L[0] - 0.03, 0.0, PHONE_L[2] + 0.02), rotation=(0, R(90), 0)); sl = bpy.context.object
    sl.data.energy = 6.0; sl.data.size = 0.16; sl.data.color = (0.80, 0.95, 1.0); sl.parent = cr
    p_, head = ojisan(cr)
    t = T_BEG; k_ = 0
    while t < T_END:
        key(head, "rotation_euler", t, (R(-3 if k_ % 2 else 3), 0, R(2 if k_ % 2 else -2))); t += 0.6; k_ += 1
    ph, scr = phone_on_holder(cr, [(0.0, os.path.join(TEX, "ph_map_q.png")), (s("19-02") - 0.3, os.path.join(TEX, "ph_map_eta.png"))]); track("phone", ph, 0.0)   # 5章 19-02：着く時刻の画面（冒頭 04-08 と同じ絵）
    track("ph_eta", screen_pt(scr, 0.81, 0.18, "ph_eta3"), 0.0)
    track("ph_tri", screen_pt(scr, 0.42, 0.444, "ph_tri"), 0.0)
    # おじさんの車の点（青緑）：「ぽうっと」で画面から出て、屋根の下まで → 外のカメラに替わる所で屋根の上へ → 空の地図へ
    ta_ = wp("11-04", "スマホ") - 0.1; tb_ = wp("11-04", "上がって") + 0.3     # 「スマホから」で画面から出て、ゆっくり屋根の下まで（「ぽうっと」と「上がって」は 0.5 秒しか離れていない）
    op = sphere(glow_mat("pt_own", TEAL_C, 6.0), (PHONE_L[0] - 0.05, 0.0, 1.05), 0.05, seg=16, parent=cr)   # 空では 22 倍（半径 1.1 m）
    hide_key(op, -100.0, True); hide_key(op, ta_, False)
    key(op, "location", ta_, (PHONE_L[0] - 0.05, 0.0, 1.05)); key(op, "location", tb_ - 0.15, (PHONE_L[0] - 0.12, 0.0, 1.33))
    key(op, "location", tb_ + 0.25, (0.6, 0.0, 2.3)); key(op, "location", tb_ + 3.8, (0.0, 0.0, SKY_H))   # 車の左（+y）は世界の −x。道のまん中（+x）へ寄せる
    key(op, "scale", -100.0, (0.001, 0.001, 0.001), "CONSTANT"); key(op, "scale", ta_, (0.001, 0.001, 0.001)); key(op, "scale", ta_ + 0.5, (0.45, 0.45, 0.45))   # v3 の点検：「小さな光の点」なのに、車の中で大きな玉（半径 5 cm を 0.8 m 先から）に見えた → 車の中は 0.45 倍
    key(op, "scale", tb_ + 0.3, (0.45, 0.45, 0.45)); key(op, "scale", tb_ + 0.9, (4.0, 4.0, 4.0)); key(op, "scale", tb_ + 2.6, (8.0, 8.0, 8.0)); key(op, "scale", tb_ + 3.8, (22.0, 22.0, 22.0))   # v3 の点検：見上げるカメラ（A31e）で、空に月のような大きな玉 → 見上げる間は小さく、引きのカメラ（A31f）に替わる所で大きく   # 外のカメラでは、屋根の上に出たらすぐ見える大きさに   # 試しの絵：車の中で大きくなり、画面いっぱいの玉になった → 外に出てから大きく      # 空では、ほかの点より少し大きく（半径 1.1 m）
    track("ownpt", op, 0.0)
    # v3 の確認役 2 回目：空の上の青緑の点と、下のおじさんの車が結び付かなかった → 15-01〜15-04 の間、車の屋根から点まで細い青緑の光の線
    bm_ = cyl(glow_mat("own_beam", TEAL_C, 1.6), (0.0, 0.0, (1.5 + SKY_H) / 2), 0.06, SKY_H - 1.5, parent=cr, verts=8)
    hide_key(bm_, -100.0, True); hide_key(bm_, wp("15-01", "まるロボの車") - 0.1, False); hide_key(bm_, e("15-04") + 0.4, True)
    hide_key(bm_, s("17-01") - 0.3, False); hide_key(bm_, e("17-03") + 0.4, True)      # 4章 17-01〜17-03：自分の点と車（表）
    # ---------------------------------------------------------------- 4章 18-01：新しい青緑の点が上がり、「外れて」で持ち主の印（だいだい色の人の形）が外れる
    t41 = wp("18-01", "点が") - 0.3; t41d = wp("18-01", "外れて") - 0.1; R41 = 4.2
    p41a, p41b = (0.6, 0.0, 1.6), (0.0, 0.0, SKY_H)
    lerp41 = lambda u: tuple(a + (b - a) * u for a, b in zip(p41a, p41b))
    op2 = sphere(glow_mat("pt_own", TEAL_C, 6.0), p41a, 0.05, seg=16, parent=cr)
    key(op2, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(op2, "scale", t41 - 0.01, (0.001,) * 3, "CONSTANT")
    key(op2, "scale", t41, (2.0,) * 3); key(op2, "scale", t41 + 0.4, (9.0,) * 3); key(op2, "scale", t41 + R41, (22.0,) * 3)
    key(op2, "location", t41, p41a, "LINEAR"); key(op2, "location", t41 + R41, p41b, "LINEAR")
    # v4 の確認役 3 回目：「ただの点になります」と言うのに、白くなるのは文のあとだった → 印が外れたら、すぐ白い点に入れかわる
    t41w = t41d + 0.35
    hide_key(op2, -100.0, False); hide_key(op2, t41w, True)          # 青緑の点は、印が外れたら消え、同じ所の白い点に入れかわる（大きさの印はいじらない）
    op2w = sphere(glow_mat("pt", "#FFFFFF", 5.0), p41a, 0.05, seg=16, parent=cr)
    key(op2w, "location", t41, p41a, "LINEAR"); key(op2w, "location", t41 + R41, p41b, "LINEAR")
    key(op2w, "scale", t41, (2.0,) * 3); key(op2w, "scale", t41 + 0.4, (9.0,) * 3); key(op2w, "scale", t41 + R41, (22.0,) * 3)
    hide_key(op2w, -100.0, True); hide_key(op2w, t41w, False); hide_key(op2w, t41 + R41 + 0.02, True)   # 空に着いたら、白い自分の点（opw）と入れかわる
    # 新しい点が着いたあとは、自分の点は白いまま（opw）。青緑の op は 5章まで消しておく
    # v4 の確認役：18-02「誰の物か分からない形」と、青緑のままの自分の点が合わなかった → 18-02 から、自分の点も白い「ただの点」に（18-04「切る」で消える）
    key(op, "scale", s("19-01") - 0.3, (0.001,) * 3, "CONSTANT"); key(op, "scale", s("19-01") - 0.29, (22.0,) * 3, "CONSTANT")   # 5章からは、また青緑（5章の表で決める）
    opw = sphere(glow_mat("pt", "#FFFFFF", 5.0), (0.0, 0.0, SKY_H), 0.05, seg=16, parent=cr)
    t44 = wp("18-04", "オフに", end=True) + 0.03
    key(opw, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(opw, "scale", t41 + R41 + 0.01, (0.001,) * 3, "CONSTANT"); key(opw, "scale", t41 + R41 + 0.02, (22.0,) * 3)
    key(opw, "scale", t44, (22.0,) * 3); key(opw, "scale", t44 + 1.2, (0.001,) * 3)   # v4 の確認役：切ったあとも点が残り、上がり続けるように見えた → 「切る」で消える
    mk_ = empty(p41a); mk_.parent = cr
    mm_ = glow_mat("owner_mark", "#F28C38", 1.3)
    # v4 の確認役：玉 2 つでは雪だるまに見え、人の形と分からなかった → 人の印の形（丸い頭と、低い肩の半円）
    sphere(mm_, (0.0, 0.0, 1.35), 0.58, seg=16, parent=mk_); sphere(mm_, (0.0, 0.0, 0.0), 1.0, seg=20, scale=(1.0, 1.0, 0.55), parent=mk_)
    off_ = (0.0, 0.0, 1.5)   # 肩の下半分を点の中に沈め、人の印（頭と肩）に見せる（v4 の確認役：雪だるまに見えた）
    key(mk_, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(mk_, "scale", t41 - 0.01, (0.001,) * 3, "CONSTANT"); key(mk_, "scale", t41 + 0.4, (1.0,) * 3)
    for u_ in (0.0, (t41d - t41) / R41):
        q_ = lerp41(u_); key(mk_, "location", t41 + u_ * R41, (q_[0] + off_[0], q_[1] + off_[1], q_[2] + off_[2] * min(1.0, 0.3 + u_ * 3)), "LINEAR")
    key(mk_, "scale", t41d, (1.0,) * 3)
    # v4 の確認役：外れても点のそばで縮んで消え、「外れて離れる」に見えなかった → 横（画面の右）へゆっくり流れてから小さくなる
    qd_ = lerp41((t41d - t41) / R41); key(mk_, "location", t41d + 1.5, (qd_[0] + 3.5, qd_[1] - 5.5, qd_[2] + 6.0), "LINEAR")   # v4 の確認役 4 回目：点より遅く上がると、点から見て下へ落ちるように見えた → 点と同じくらいの速さで上がりながら、横（画面の右）へ（速すぎると画面の上へすぐ出た）   # v4 の確認役 3 回目：下へ落ちると小さな人が落ちるように見えた → ななめ上へふわっと離れる
    key(mk_, "scale", t41d + 0.8, (0.85,) * 3); key(mk_, "scale", t41d + 1.5, (0.001,) * 3)
    track("pt41", op2, 0.0); track("mark41", mk_, 0.3)
    ev(t41 + 0.1, "float", 0.25, "owncar"); ev(t41d, "pop_s", 0.22, "mark41")
    ev(ta_ + 0.1, "float", 0.3, "phone"); ev(tb_ + 0.3, "float", 0.25, "owncar")
    # ---------------------------------------------------------------- まるロボ：助手席。12-01 で左の窓へ寄り、見上げる
    lp = (PASS[0] + 0.02, PASS[1], BOOST)
    def cpt(t, extra=0.0):
        x, y, _ = own3(t); return (x - lp[1] - extra, y + lp[0] + extra * 0.75, lp[2])      # 車は +y 向き：車の前＝+y・左＝−x
    t_win = s("12-01") + 0.2
    # v3 の点検：窓の内側（0.13 m）では屋根で空が見えず、外のカメラからは正面を向いて立つだけだった（「窓から顔を出して見上げる」が伝わらない）
    #   → 窓のふち（高さ 0.86＝クッションと同じ）へ 0.34 m 出て、体の半分を車の外へ。まん中の柱（x=0.02）に当たらず、驚いて後ろへ跳んでも柱に隠れないよう、前へ（0.26 m）
    def win_ext(t):
        u = min(1.0, max(0.0, (t - t_win) / 1.0)); return 0.46 * (u * u * (3 - 2 * u))   # v3 の確認役：0.34 では屋根の下のままで「顔を出して」に見えなかった → 体のまん中を車の横のはし（0.86）まで
    p0 = cpt(T_BEG)
    M = MaruR(p0, face=MFACE(90.0), s=MS); track("maru", M.body, 0.28); track("maru_top", M.body, 0.34)
    M.sim0 = T_BEG - 1.0   # v7：カットごとに計算の始まりがちがうと、車の中の位置がずれた
    M.carry(T_BEG, T_END, lambda t, p0=p0: tuple(a - b for a, b in zip(cpt(t, win_ext(t)), p0)))
    M.at(s("11-02") + 0.3, face=MFACE(90.0 - 20.0))                  # スマホの方を見る
    M.at(t_win, face=MFACE(180.0)); M.at(t_win + 0.9, look=28)       # 左の窓の外へ向き、見上げる
    M.surprise(wp("12-01", "みると") + 0.1)
    M.lookup(t_win + 1.0, e("12-03") + 0.3, deg=-6.0, gaze=32.0)   # v3 の点検：見上げたのが分からなかった → 目を大きく上へ（体を大きくそらすと車の中へ下がり、柱と座席に隠れた）
    M.at(e("12-05") + 0.5, look=20)
    M.antlean(e("15-02") - 0.4, wp("15-03", "ぴょんぴょん") + 2.6, 80.0)   # v7 のコメント（全部直す）：車の中のぴょんぴょんで、アンテナが屋根に当たった → 跳ねる間はアンテナを後ろへ倒す（跳ねの高さは残す）
    M.surprise(e("15-02") - 0.2)                                     # 驚く動きは 1.9 秒かかる。「ぴょんぴょん」に間に合うように、15-02 の言い終わりから
    M.hops(wp("15-03", "ぴょんぴょん") - 0.1, n=3, height=0.45)   # v3 の点検：0.05 では跳んだのが分かりにくかった。v3 の確認役：0.07 でも見えない → 屋根のはしの外へ出たので 0.12
    M.at(e("15-04") - 0.5, look=28)
    M.lookup(wp("17-03", "じっと") - 0.3, e("17-03") + 0.3, deg=-6.0, gaze=32.0)   # 4章 17-03：自分の点をじっと見上げる
    M.tiltq(wp("19-01", "なぞ") - 0.3, deg=24.0, hold=1.2); M.tiltq(wp("19-04", "どうして") - 0.2, deg=24.0, hold=1.4)   # 5章：もう 1 つのなぞ・どうして？
    M.shake(s("21-02") + 0.1)                                                                                          # 21-02：ところが（首を横にふる）
    M.relief(s("18-05") - 0.15, sink=0.06)   # v4 の確認役 3 回目：沈む所が字幕のあとだった → 文の頭から   # 18-05：ほっとする（v4 の確認役：うなずきは見えず、まばたきが驚いた顔に見えた／2 回目：うしろへゆるめて目を上げるのは「見上げる」と同じに見えた → 息を吸って吐き、体が沈んでアンテナが垂れる）   # v7 のコメント（全部直す）：車の中で 28 cm 沈むと車の体に入る → 6 cm（アンテナが垂れるのは残す）
    M.glow(s("18-05") + 0.4, 1.5, d=0.6); M.glow(e("18-05") + 0.6, 0.9, d=0.6)
    # ---------------------------------------------------------------- 空の地図（板・線・町の網）
    plate = plane(mat("skyplate", "#22355A", rough=1.0, alpha=0.7, emit=0.5), (-45.0, 70.0, SKY_H - 0.05), (310.0, 290.0))
    # v3 の確認役：下から見上げると、板が夕方の空の色とまざって茶色の天井に見え、「地図」に見えなかった → 板を少し自分で光らせ（紺）、ふちに水色の光る線
    for (cx_, cy_, sx_, sy_) in ((-45.0, -75.0, 311.5, 1.5), (-45.0, 215.0, 311.5, 1.5), (-200.0, 70.0, 1.5, 291.5), (110.0, 70.0, 1.5, 291.5)):
        b_ = cube(glow_mat("plate_rim", "#9FDCFF", 2.0), (cx_, cy_, SKY_H), (sx_, sy_, 0.4)); hide_key(b_, -100.0, True); hide_key(b_, t_map, False)   # 試しの絵：0.42 では夕方の空の色がすけて茶色に見えた
    hide_key(plate, -100.0, True); hide_key(plate, t_map, False)
    t_g = wp("14-02", "緑") - 0.1; t_y = wp("14-02", "黄色") - 0.1; t_r = wp("14-03", "赤") - 0.1
    N0 = (t_map, SKY_NEUTRAL); FL = (wp("14-01", "変わって") - 0.2, "#FFFFFF")    # 14-01「変わっていきます」：線が白く光り、色が変わる前ぶれ
    lines = []
    lines += sky_line((-200.0, 0.0), (-50.0, 0.0), 6.0, [N0, FL, (t_g, GREEN_C)], "av_l")
    lines += sky_line((-50.0, 0.0), (-7.0, 0.0), 6.0, [N0, FL, (t_y, YELLOW_C)], "av_y")
    lines += sky_line((-7.0, 0.0), (110.0, 0.0), 6.0, [N0, FL, (t_g, GREEN_C)], "av_r")
    lines += sky_line((0.0, 3.0), (0.0, 200.0), 6.0, [N0, FL, (t_r, RED_C)], "jam")
    # ---------------------------------------------------------------- 5章：先週・2週前・3週前のうすい道の層（板の少し上）・予測の点線
    #   21-01「これまでの流れだけで？」の間は、今の道の色（最後の色の 4 本）を消す
    for o_ in lines[2::3]:
        hide_key(o_, s("21-01") - 0.1, True); hide_key(o_, wp("21-04", "両方") - 0.2, False)
    t_l = [wp("20-01", "うすい") - 0.2, wp("20-03", "その前") - 0.1, wp("20-03", "そのまた") - 0.1]
    t_mg = wp("20-05", "合わせ") - 0.9; t_up2 = s("21-01") - 0.1; t_mg2 = wp("21-04", "両方") - 0.2
    # v5 の確認役 1 回目：層が「重なる」に見えず（大通りの層が手前で大きな色の面になり、3 枚目はカメラより上で空に浮いた）、下りる所も見えなかった
    #   → 層は「この先の道」だけ（赤）＋うすい地図の板 1 枚ずつ。5 m ずつ上。この先の道を横から見下ろすカメラで、重なる・下りるを見せる。白い光はやめる
    gm_red = mat("ghost_red", RED_C, rough=1.0, emit=1.2, alpha=0.45)
    gm_sheet = mat("ghost_sheet", "#9FDCFF", rough=1.0, emit=0.6, alpha=0.13)
    gm_rim = glow_mat("ghost_rim", "#9FDCFF", 1.4)
    gr_hi = glow_mat("ghost_red_hi", RED_C, 3.5)
    GY0, GY1, GW = 20.0, 200.0, 40.0
    for k_, t0_ in enumerate(t_l):
        dz_ = 5.0 * (k_ + 1); g_ = empty((0.0, 0.0, 0.0)); g_.name = "ghost%d" % (k_ + 1)
        cy_ = (GY0 + GY1) / 2; ly_ = GY1 - GY0
        o_ = cube(gm_red, (0.0, cy_, SKY_H + dz_), (6.0, ly_, 0.3)); o_.parent = g_
        sh_ = cube(gm_sheet, (0.0, cy_, SKY_H + dz_ - 0.2), (GW, ly_, 0.1)); sh_.parent = g_
        for sx_ in (-GW / 2, GW / 2):
            r_ = cube(gm_rim, (sx_, cy_, SKY_H + dz_ - 0.2), (0.35, ly_, 0.35)); r_.parent = g_
        for sy_ in (GY0, GY1):
            r_ = cube(gm_rim, (0.0, sy_, SKY_H + dz_ - 0.2), (GW, 0.35, 0.35)); r_.parent = g_
        h_ = cube(gr_hi, (0.0, cy_, SKY_H + dz_ + 0.05), (6.0, ly_, 0.32)); h_.parent = g_   # 20-04「毎週のように赤く」：そろって明るく光る
        hide_key(h_, -100.0, True); hide_key(h_, wp("20-04", "毎週") - 0.2, False); hide_key(h_, e("20-04") + 0.3, True)
        # 出るとき：上から 2 m 下りながら、ふわっと（ぱっと出ない）
        key(g_, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(g_, "scale", t0_, (0.001,) * 3, "CONSTANT"); key(g_, "scale", t0_ + 0.02, (1.0,) * 3, "CONSTANT")
        key(g_, "location", t0_, (0.0, 0.0, 4.0)); key(g_, "location", t0_ + 1.0, (0.0, 0.0, 0.0))   # v5 の確認役 2 回目：1 枚目が下りずにその場で出て見えた → 4 m を 1 秒
        # 20-05「合わせます」：層が下りて今の地図に重なる → 21-01 でまた上へ（これまでだけ）→ 21-04 でもう一度重なる（ゆっくり 1.6 秒）
        key(g_, "location", t_mg, (0.0, 0.0, 0.0)); key(g_, "location", t_mg + 1.6, (0.0, 0.0, -dz_ + 0.15 + 0.1 * k_))
        key(g_, "location", t_up2, (0.0, 0.0, -dz_ + 0.15 + 0.1 * k_)); key(g_, "location", t_up2 + 1.0, (0.0, 0.0, 0.0))
        key(g_, "location", t_mg2, (0.0, 0.0, 0.0)); key(g_, "location", t_mg2 + 1.2, (0.0, 0.0, -dz_ + 0.15 + 0.1 * k_))
        track("ghost%d" % (k_ + 1), empty((0.0, 75.0, SKY_H + dz_)), 0.0)
        ev(t0_ + 0.05, "float" if k_ == 0 else "pop", 0.25, "")
    for t_f in (t_mg + 1.6, t_mg2 + 1.2):
        ev(t_f - 0.3, "swish", 0.25, "")
    ev(wp("20-04", "毎週") - 0.2, "ping", 0.25, "")
    # 予測の点線：自分の点の先から、この先の道に沿って、黄緑の短い棒が 1 本ずつのび、先に矢じり（v5 の確認役：点と同じ高さで、点にまぎれた → 点より上・ゆっくり・矢じり）
    dm_ = glow_mat("predict", "#C8FF2A", 8.0)
    # v5 の確認役 2 回目：点線が道のまん中 4.5 m 上で、近いカメラでは自分の点から離れた黄色のかたまりに見えた
    #   → 自分の点の車線の真上 2.2 m に下げ、根元に点から立つ短い柱。21-04 は層が重なり終わってから 0.25 秒に 1 本
    PX_, PZ_ = -LANE_Y, SKY_H + 2.2
    for (t_p, t_h, dt_) in ((wp("20-06", "この先") - 0.2, s("21-01") - 0.1, 0.15), (t_mg2 + 1.25, T_END, 0.25)):
        oy_ = Y_OWN3 + q_off(t_p); y0_ = oy_ + 4.0; nd_ = int((195.0 - y0_) / 6.0)
        st_ = cube(dm_, (PX_, oy_ + 1.2, SKY_H + 1.1), (0.5, 0.5, 2.2))
        hide_key(st_, -100.0, True); hide_key(st_, t_p, False); hide_key(st_, t_h, True)
        for j_ in range(nd_):
            d_ = cube(dm_, (PX_, y0_ + 6.0 * j_, PZ_), (2.6, 4.0, 0.6)); tj_ = t_p + dt_ * j_
            hide_key(d_, -100.0, True); hide_key(d_, tj_, False); hide_key(d_, t_h, True)
        tip_ = cube(dm_, (PX_, y0_, PZ_), (6.0, 6.0, 0.6), rot=(0.0, 0.0, math.radians(45.0)))
        hide_key(tip_, -100.0, True); hide_key(tip_, t_p, False); hide_key(tip_, t_h, True)
        key(tip_, "location", t_p, (PX_, y0_ + 3.0, PZ_), "LINEAR"); key(tip_, "location", t_p + dt_ * (nd_ - 1), (PX_, y0_ + 6.0 * (nd_ - 1) + 5.5, PZ_), "LINEAR")
        ev(t_p, "swish", 0.22, "")
    track("pred_end", empty((0.0, 175.0, SKY_H)), 0.0); track("g_top", empty((-20.0, 150.0, SKY_H + 15.0)), 0.0); track("g_mid", empty((0.0, 130.0, SKY_H + 10.0)), 0.0); track("jam_ahead", empty((0.0, 130.0, SKY_H + 3.0)), 0.0)
    rr = random.Random(5)
    t16 = s("16-01") + 0.5
    for gx in (-180.0, -120.0, -60.0, 60.0):
        c1 = rr.choice([GREEN_C, GREEN_C, YELLOW_C, RED_C]); c2 = rr.choice([GREEN_C, YELLOW_C, GREEN_C])
        sky_line((gx, -60.0), (gx, 200.0), 3.0, [N0, (t16 + rr.uniform(0, 1.5), c1), (s("16-02") + rr.uniform(0, 2.0), c2)], "gx%d" % gx, th=0.25)
    for gy in (-60.0, 60.0, 120.0, 180.0):
        c1 = rr.choice([GREEN_C, GREEN_C, YELLOW_C, RED_C]); c2 = rr.choice([GREEN_C, YELLOW_C, GREEN_C])
        sky_line((-200.0, gy), (110.0, gy), 3.0, [N0, (t16 + rr.uniform(0, 1.5), c1), (s("16-02") + rr.uniform(0, 2.0), c2)], "gy%d" % gy, th=0.25)
    # v3 の確認役 2 回目：引いたとき、地図が何もない地面の上に浮き、町は左へはみ出た細い帯だった → 地図の下の 60 m の区画に、低い建物を置く（16-01 から）
    rb = random.Random(11); bmats = [mat("blk%d" % i, c_, rough=0.9) for i, c_ in enumerate(("#C9B79C", "#B8A58A", "#D6C7AE", "#A99A84"))]
    for gx0 in (-200.0, -180.0, -120.0, -60.0, 0.0, 60.0):
        for gy0 in (-75.0, -60.0, 0.0, 60.0, 120.0, 180.0):
            for k_ in range(4):
                bx_ = gx0 + rb.uniform(10.0, 50.0); by_ = gy0 + rb.uniform(10.0, 50.0)
                if not (-200.0 < bx_ < 110.0 and -75.0 < by_ < 215.0): continue
                if abs(by_) < 45.0 or (abs(bx_) < 28.0 and by_ > 0.0): continue      # 大通りと曲がった先の道のまわり（もとの町がある所）はよける
                w_, d_, h_ = rb.uniform(10.0, 20.0), rb.uniform(10.0, 20.0), rb.uniform(4.0, 11.0)
                o_ = cube(rb.choice(bmats), (bx_, by_, h_ / 2), (w_, d_, h_)); hide_key(o_, -100.0, True); hide_key(o_, s("16-01") - 0.2, False)
    # 町の網の点（下の車は小さく遠いので、点だけ道に沿って動かす）
    pm = glow_mat("pt", "#FFFFFF", 5.0)
    for k, gx in enumerate((-180.0, -120.0, -60.0, 60.0)):
        for j in range(4):
            v_ = rr.choice([8.0, 8.0, 3.0, 0.8]); y_a = -60.0 + rr.uniform(0, 260.0); dr = rr.choice([-1, 1])
            o_ = sphere(pm, (gx, y_a, SKY_H), 0.9, seg=10); hide_key(o_, -100.0, True); hide_key(o_, t_map + rr.uniform(0, 3), False)
            key(o_, "location", t_map, (gx, y_a, SKY_H), "LINEAR"); key(o_, "location", T_END, (gx, max(-60.0, min(200.0, y_a + dr * v_ * (T_END - t_map))), SKY_H), "LINEAR")
    for k, gy in enumerate((-60.0, 60.0, 120.0, 180.0)):
        for j in range(4):
            v_ = rr.choice([8.0, 8.0, 3.0, 0.8]); x_a = -200.0 + rr.uniform(0, 310.0); dr = rr.choice([-1, 1])
            o_ = sphere(pm, (x_a, gy, SKY_H), 0.9, seg=10); hide_key(o_, -100.0, True); hide_key(o_, t_map + rr.uniform(0, 3), False)
            key(o_, "location", t_map, (x_a, gy, SKY_H), "LINEAR"); key(o_, "location", T_END, (max(-200.0, min(110.0, x_a + dr * v_ * (T_END - t_map))), gy, SKY_H), "LINEAR")
    ev(t_map + 0.1, "shimmer", 0.25, "")
    ev(t_g, "pop", 0.25, ""); ev(t_y, "pop", 0.25, ""); ev(t_r, "pop", 0.3, "")
    # ---------------------------------------------------------------- 13 章：100 m の区切り・のろのろの点を囲む枠
    wm = glow_mat("bar", "#FFFFFF", 4.0)
    t4 = wp("13-04", "100") - 0.2; t5 = wp("13-05", "1分") - 0.6
    for (bx, by, rot_, t0_, t1_, nm) in ((-150.0, 0.0, 0, t4, e("13-04") + 0.4, "br_a1"), (-50.0, 0.0, 0, t4, e("13-04") + 0.4, "br_a2"),
                                         (0.0, 70.0, 1, t5, e("13-05") + 0.4, "br_b1"), (0.0, 170.0, 1, t5, e("13-05") + 0.4, "br_b2")):
        b_ = cube(wm, (bx, by, SKY_H + 0.4), (1.4, 14.0, 1.4) if rot_ == 0 else (14.0, 1.4, 1.4))
        hide_key(b_, -100.0, True); hide_key(b_, t0_, False); hide_key(b_, t1_, True)
        # v3 の点検：寝かせた棒だけでは町の網の線と同じに見え、区切りが分からなかった → 板の上に立つ光る柱を足し、カメラも引いて両はしを入れる
        pp_ = cube(wm, (bx, by, SKY_H + 4.0), (1.4, 1.4, 8.0)); hide_key(pp_, -100.0, True); hide_key(pp_, t0_, False); hide_key(pp_, t1_, True)
    track("br_a", empty((-100.0, 0.0, SKY_H)), 0.0); track("br_b", empty((0.0, 120.0, SKY_H)), 0.0)
    track("av_mid", empty((-100.0, 0.0, SKY_H)), 0.0); track("jam_mid", empty((0.0, 95.0, SKY_H)), 0.0)
    track("now_av", empty((30.0, 0.0, SKY_H)), 0.0); track("now_pt", empty((0.0, 150.0, SKY_H)), 0.0)   # v5 の点検：19-03・20-05 の札の印（av_mid は D50・D53 の画面の外だった）
    ev(t4, "pop", 0.25, ""); ev(t5, "pop", 0.25, "")
    fm = glow_mat("frame", "#BFE6FF", 4.0); fm2 = glow_mat("frame2", "#BFE6FF", 9.0)   # v3 の確認役 2 回目：クリーム色の枠と光が「黄色＝少しゆっくり」とまざった → うすい水色
    t6 = wp("13-06", "同じ") - 0.1; t7 = s("13-07") + 0.2
    t18 = wp("18-03", "たくさん") - 0.1
    for m_, t0_, t1_ in ((fm, t6, t7), (fm2, t7, s("14-01") + 0.15), (fm2, t18, s("18-04") + 0.15)):   # 4章 18-03「まとめて見る」も同じ枠   # v3 の点検：カットが替わる前（e+0.5）に消え、一瞬だけ枠のない絵が映った。溶け終わるまで残すと、次のカットの途中で急に消えた → 溶けている間（まん中）に消す
        for (cx_, cy_, sx_, sy_) in ((0.0, 12.0, 16.0, 0.6), (0.0, 178.0, 16.0, 0.6), (-8.0, 95.0, 0.6, 166.6), (8.0, 95.0, 0.6, 166.6)):
            f_ = cube(m_, (cx_, cy_, SKY_H + 0.5), (sx_, sy_, 0.6)); hide_key(f_, -100.0, True); hide_key(f_, t0_, False); hide_key(f_, t1_, True)
    # v3 の点検：枠の光を強めただけでは「枠の中が光る」が見えなかった → 枠の中を、うすい黄色で光らせる
    fill_ = plane(glow_mat("frame_fill", "#BFE6FF", 0.45), (0.0, 95.0, SKY_H + 0.3), (16.0, 166.0)); hide_key(fill_, -100.0, True); hide_key(fill_, t7, False); hide_key(fill_, s("14-01") + 0.15, True)
    fill2_ = plane(mat("frame_fill2", "#BFE6FF", rough=1.0, emit=0.5, alpha=0.32), (0.0, 95.0, SKY_H + 0.3), (16.0, 166.0)); hide_key(fill2_, -100.0, True); hide_key(fill2_, t18 + 0.3, False); hide_key(fill2_, s("18-04") + 0.15, True)   # v4 の確認役：白くぬりつぶして赤と点の並びが見えなかった → すける光
    ev(t18, "swish", 0.25, "")
    ev(t6, "swish", 0.25, ""); ev(t7, "ping", 0.25, "")
    STAGE["own_pt"] = own_pt3


# ======================================================================== G：地球（04-07）
def b_globe(par):
    world("#0E1430", 0.4)
    bpy.ops.object.light_add(type='SUN', rotation=(R(50), 0, R(30))); bpy.context.object.data.energy = 3.0
    g = globe((0, 0, 0), 3.0)
    t0 = s("04-07") - 0.2; t1 = e("04-07") + 0.5
    key(g, "rotation_euler", t0 - 1.0, (0, 0, 0), "LINEAR"); key(g, "rotation_euler", t1 + 2.0, (0, 0, R(40)), "LINEAR")
    # 光る道の線：地球にぐるぐる巻きつく（うず巻きの線。だんだんのびる）
    cu = bpy.data.curves.new("wrap", "CURVE"); cu.dimensions = '3D'; sp = cu.splines.new('POLY')
    N = 900; sp.points.add(N - 1)
    for i in range(N):
        u = i / (N - 1); th = u * 2 * math.pi * 9; ph = -1.25 + 2.5 * u
        rr = 3.06
        sp.points[i].co = (rr * math.cos(ph) * math.cos(th), rr * math.cos(ph) * math.sin(th), rr * math.sin(ph), 1)
    cu.bevel_depth = 0.022; cu.bevel_resolution = 2
    ob = bpy.data.objects.new("wrap", cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(glow_mat("wrapg", "#FFE08A", 5.0)); ob.parent = g
    cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=f(wp("04-07", "地球") - 0.3))
    cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=f(e("04-07") - 0.2))
    ev(wp("04-07", "地球") - 0.3, "wrap", 0.35, "")


# ======================================================================== B：昼の大通りと歩道橋・感知器（1章・2章）
BR_H = 5.0
SPOT = (0.82, LANE_Y, BR_H)          # まるロボが立つ所（歩道橋の上、+x 側の手すりの前。真下は感知器のある車線）。0.95 ではのぞきこむと手すりの棒に入った（hitcheck）
EYE = (SPOT[0] + 0.14, SPOT[1], BR_H + 0.30)


def b_bridge(par):
    sky_day()
    road_strip((-260.0, 260.0), 520.0, "x")
    for sg, sd in ((+1, 21), (-1, 22)):
        city_side(-260.0, 260.0, ROAD_W / 2 + SIDEWALK + 0.3, sg, seed=sd)
    overpass(0.0, BR_H)
    box, eye = gantry(SENSOR_X, LANE_Y); track("sensor", box, 0.0)
    T_BEG = max(0.0, s("05-01") - 3.0); T_END = e("10-01") + 3.0
    tw0, tw1 = s("08-01") - 0.5, e("08-04") + 0.6     # 横から見る図の間は、見える所の車をなくす（見せる車だけ通す）
    cars_ = traffic([(LANE * 0.5, +1)], T_BEG, T_END, -260.0, 260.0, 11.0, 2.4, seed=31)
    cars_ += traffic([(LANE_Y, +1)], T_BEG, T_END, -260.0, 260.0, 11.0, 2.6, seed=32)
    cars_ += traffic([(-LANE * 0.5, -1), (-LANE_Y, -1)], T_BEG, T_END, -260.0, 260.0, 11.0, 2.3, seed=34)
    # 7章 28-02：感知器をもう一度見せる間だけの車の流れ（前の章の車の並び・乱数は変えない）
    traffic([(LANE * 0.5, +1), (LANE_Y, +1)], s("28-02") - 12.0, e("28-02") + 2.0, -260.0, 260.0, 11.0, 2.5, seed=81)
    traffic([(-LANE * 0.5, -1), (-LANE_Y, -1)], s("28-02") - 12.0, e("28-02") + 2.0, -260.0, 260.0, 11.0, 2.4, seed=82)
    # v1 の確認役：流れる車は、止める時刻のあとも最後まで走るので、車線をあける間にも通っていた（図の前を横切った）。
    #   あける間に、見える所（x0〜x1）を通る車は、まるごと出さない
    def clear(w0, w1, xa, xb, lanes=None):
        for (c_, ta, tb, ly, dr) in cars_:
            if lanes is not None and ly not in lanes: continue
            a_, b_ = (-260.0, 260.0) if dr > 0 else (260.0, -260.0)
            u0 = ta + (xa - a_) / (b_ - a_) * (tb - ta); u1 = ta + (xb - a_) / (b_ - a_) * (tb - ta)
            if min(u0, u1) < w1 and max(u0, u1) > w0: hide_key(c_, ta, True)
    clear(tw0, tw1, SENSOR_X - 45.0, SENSOR_X + 45.0)
    clear(s("05-03") - 0.5, e("05-03") + 0.3, -10.0, 45.0, lanes=[LANE_Y])     # 05-03：目の光を当てる車線は、見せる車だけ
    clear(s("05-05") - 0.5, e("05-05") + 0.6, -10.0, 45.0, lanes=[LANE_Y, -LANE_Y])
    # まるロボ：階段の上から、手すりの前へ歩く（05-01）
    # まるロボ：歩道橋の上を歩いてきて、手すりの前で止まる（05-01）。この大きさは約 0.4 m/秒なので、近くから（B05 の試し：8 m では 1.7 秒遅れた）
    M = MaruR((0.8, LANE_Y + 1.15, BR_H), face=MFACE(-80.0), s=MS); track("maru", M.body, 0.28); track("maru_top", M.body, 0.34)
    M.walk(s("05-01") - 0.3, e("05-01") + 0.2, SPOT)
    M.at(s("05-02") + 1.2, face=MFACE(0.0))                # 着いてから向き直る（向くのに約 2 秒。言い終わる前に向き終わる）
    M.peer(s("05-02") + 1.6, 1.6)
    # 05-03：目の光で 1 台ずつ（ピッ、ピッ）。v1 の確認役：光と音が「1台ずつ」の所で、声の「ピッ」より 1.5 秒早かった・車に当たらず印もなかった
    #   → 声の「ピッ」の頭ごとに、下を通る車へ光を当て、その車の屋根に印が付いて一緒に走っていく
    M.at(wp("05-03", "目の光") - 0.2, look=-22)
    for k in range(2):
        tb = wp("05-03", "ピッ", occ=k)
        xt = SPOT[0] + 5.0 + 1.5 * k
        dc = car_fast((0, 0, 0), 0.0, ["#E8E8E8", "#3F6FB5"][k], name="cnt")
        key(dc, "location", tb - 4.0, (xt - 11.0 * 4.0, LANE_Y, 0), "LINEAR"); key(dc, "location", tb + 4.0, (xt + 11.0 * 4.0, LANE_Y, 0), "LINEAR")
        hide_key(dc, -100.0, True); hide_key(dc, tb - 4.0, False); hide_key(dc, tb + 4.0, True)
        beam_flash(EYE, (xt, LANE_Y, 1.5), tb, 0.35)
        mk = sphere(glow_mat("mark", TEAL_C, 5.0), (0, 0, 1.62), 0.2, seg=12, parent=dc); pop_in(mk, tb, 1.0, 0.15)
        ev(tb, "pi", 0.35, "maru_c")
    M.at(e("05-03") + 0.3, look=0)
    for k_ in range(3): ev(s("05-04") + 0.4 + 1.1 * k_, "swish", 0.2, "")   # （v1 の確認役 3 回目）表の「車の音」が鳴っていなかった → 車が下を通りすぎる「すっ」を 3 回
    # 05-05：右の車線も、左の車線も……ピピピピッ（首を振って 4 本）
    # （v1 の確認役 2 回目）首を右・左へ振らず、光は 0.5 秒・カメラの手前へのびて、どの車線のどの車に当たったか見えなかった
    #   → 「右の」で右（−y の車線）、「左の」で左（+y の車線）を見る。「ピピピピッ」の 4 つの音ごとに、右・左・右・左の車線の車へ光を当て、文の終わりまで残す
    M.lookyaw(wp("05-05", "右の") - 0.1, -50.0, d=0.7, pitch=-15.0)   # （v1 の確認役 3 回目）後ろからでは右を見たのが分からなかった → 50°
    M.lookyaw(wp("05-05", "左の") - 0.1, 50.0, d=0.7, pitch=-15.0)
    t_p = wp("05-05", "ピピ"); t_p1 = e("05-05")
    for k in range(4):
        tb = t_p + (t_p1 - 0.25 - t_p) / 4.0 * k
        ly = -LANE_Y if k % 2 == 0 else LANE_Y; dr_ = -1 if ly < 0 else 1
        xt = SPOT[0] + 5.0 + 1.6 * k
        dc = car_fast((0, 0, 0), 0.0 if dr_ > 0 else 180.0, ["#E8E8E8", "#C8312B", "#3F6FB5", "#F2C14E"][k], name="cnt2")
        key(dc, "location", tb - 4.0, (xt - dr_ * 11.0 * 4.0, ly, 0), "LINEAR"); key(dc, "location", tb + 4.0, (xt + dr_ * 11.0 * 4.0, ly, 0), "LINEAR")
        hide_key(dc, -100.0, True); hide_key(dc, tb - 4.0, False); hide_key(dc, tb + 4.0, True)
        beam_flash(EYE, (xt, ly, 1.5), tb, 0.35)   # （v1 の確認役 3 回目）文の終わりまで残すと、車が走り去ったあと光が何もない道に当たっていた → 0.35 秒（印は車の屋根に残る）
        mk = sphere(glow_mat("mark", TEAL_C, 5.0), (0, 0, 1.62), 0.2, seg=12, parent=dc); pop_in(mk, tb, 1.0, 0.15)
        ev(tb, "pi", 0.3, "maru_c")
    # 05-06：くるくる → ぽてん
    M.dizzy(s("05-06") + 0.05, s("05-06") + 1.35, period=0.5); ev(s("05-06") + 0.2, "dizzy", 0.35, "maru_c")   # （v1 の確認役 2 回目）横へゆれるだけで、目が回って見えなかった → 目の黒い所と頭が円を描いて回る
    M.act(s("05-06") + 1.4, "slump", lift=-0.17, pitch=-30.0)   # （v1 の確認役 3 回目）4.8 cm 沈むだけで、座りこんで見えなかった（06-01 も立って見えた）
    M.act(s("06-04") + 0.2, "get_up")
    M.wobble(s("06-04") + 1.4, e("06-04") + 0.2, deg=12, period=0.6)   # （v1 の確認役 2 回目）表の「ふらふら立ち上がる」がなかった
    # v1 の点検：後ろからで、見上げたのが分からなかった → 「ふらふら」で小さくゆれ、「上を」で大きく見上げる（肩ごしに、見る先の感知器と 1 枚に）
    M.wobble(s("07-01") + 0.05, wp("07-01", "上を") - 0.4, deg=8, period=0.5)
    M.at(wp("07-01", "上を") - 0.1, look=22); M.lean(wp("07-01", "上を") - 0.1, e("07-01") + 0.6, deg=-24.0)   # （v1 の確認役 3 回目）後ろからは見上げたのが見えなかった → 体ごと後ろへそらす（アンテナが倒れる）
    M.tiltq(wp("07-04", "何を") - 0.2, deg=24.0, hold=1.3)                     # v1 の確認役：首をかしげる音が「？」より 1.4 秒早かった → 「？」と同じ時刻
    M.at(e("07-04") + 0.2, look=0)
    # 08-05：感知器のまねで目の光を下へ
    M.at(s("08-05") + 0.2, look=-14)
    beam_flash(EYE, (SPOT[0] + 7.0, LANE_Y, 0.05), wp("08-05", "休まず") - 0.3, 1.2)   # （v1 の確認役 2 回目）4 m 先では歩道橋の床を突き抜けた → 手すりの上を通って道へ
    ev(wp("08-05", "休まず") - 0.3, "pi", 0.3, "maru_c")   # v1 の点検：真下へ向けると歩道橋の床に隠れて見えなかった
    M.at(e("08-05") + 0.1, look=0)
    M.at(s("10-01") + 0.2, look=12)
    # 感知器の音の波（08-01〜08-04）：水色の輪が真下へ → はね返って上へ
    wm = glow_mat("wave", WAVE_C, 6.0)
    def pulse(t, z_hit):
        bpy.ops.mesh.primitive_torus_add(location=(SENSOR_X, LANE_Y, 6.15), major_radius=0.8, minor_radius=0.12)   # v1 の点検・確認役：横から見ると細く小さくて見えなかった
        r_ = bpy.context.object; r_.data.materials.append(wm)
        dd = (6.15 - z_hit) / 9.0
        hide_key(r_, -100.0, True); hide_key(r_, t, False); hide_key(r_, t + 2 * dd + 0.05, True)
        key(r_, "location", t, (SENSOR_X, LANE_Y, 6.15), "LINEAR"); key(r_, "location", t + dd, (SENSOR_X, LANE_Y, z_hit + 0.02), "LINEAR")
        key(r_, "location", t + 2 * dd, (SENSOR_X, LANE_Y, 6.15), "LINEAR")
        key(r_, "scale", t, (0.6, 0.6, 0.6), "LINEAR"); key(r_, "scale", t + dd, (1.6, 1.6, 1.0), "LINEAR"); key(r_, "scale", t + 2 * dd, (0.8, 0.8, 0.8), "LINEAR")
    tc = wp("08-03", "車が") + 0.3           # 見せる車が感知器の真下に来る時刻
    STAGE["tc"] = tc
    # v1 の確認役：波が、車が真下にいる時も地面ではね返り、ピコンが 1.1 秒ごとに 21 回鳴った
    #   → 車の時刻は、波がちょうど屋根に着くように出す。ほかの波は、車がいない時に地面へ着くものだけ。音は文の頭と、車ではね返った時だけ
    T_CARS = [tc, wp("08-04", "通った") + 0.2, wp("08-04", "こみ具合") + 0.2]
    V_W = 9.0; d_road = 6.15 / V_W; d_roof = (6.15 - 1.45) / V_W
    for tt in T_CARS:
        pulse(tt - d_roof, 1.45); ev(tt, "ping2", 0.3, "sensor")
    t = s("08-01") + 0.4
    while t < e("08-04") + 0.5:
        # （v1 の確認役 4 回目）08-03 の車が止まりに来る間、道に落ちた輪が車の前を突き抜けた → 止まる車の来る 2.5 秒前から走り去るまで、道へは落とさない
        if all(abs(t + d_road - tt) > 0.8 and abs(t - (tt - d_roof)) > 0.7 for tt in T_CARS) and not (tc - 2.8 < t + d_road < e("08-03") + 1.6): pulse(t, 0.0)
        t += 1.3
    ev(s("08-01") + 0.4, "ping", 0.18, "sensor"); ev(s("08-02") + 0.1, "ping", 0.18, "sensor")
    # 08-03「短くなりました」：道までの線（水色・長い）と、車までの線（黄色・短い）を左右に並べて光らせる（絵コンテ表）
    tl_ = wp("08-03", "短く") - 0.3
    # （v1 の確認役 3 回目）細い白と薄い黄色で、車もいない時に出て、長さの差が分からなかった → 止まった車の屋根までの線（黄色）と、となりの道までの線（水色）を太く、車がいるうちに
    beam_flash((SENSOR_X, LANE_Y - 1.5, 6.15), (SENSOR_X, LANE_Y - 1.5, 0.02), tl_, e("08-03") + 0.6 - tl_, "#18B4E8", 0.11, "cmp_road")   # 4 回目：水色が白に見えた → こい水色
    beam_flash((SENSOR_X + 0.3, LANE_Y, 6.15), (SENSOR_X + 0.3, LANE_Y, 1.45), tl_ + 0.25, e("08-03") + 0.35 - tl_, "#FFC21A", 0.11, "cmp_car")
    ev(tl_, "pop_s", 0.2, "sensor")
    # 見せる車（08-03 で感知器の下を通る。08-04 でさらに 2 台）
    for k, tt in enumerate((tc, wp("08-04", "通った") + 0.2, wp("08-04", "こみ具合") + 0.2)):
        dc = car_fast((0, 0, 0), 0.0, ["#C8312B", "#3F6FB5", "#E8E8E8"][k], name="demo")
        if k == 0:                          # （v1 の確認役 3 回目）車が波の下を通りすぎて、はね返りが車か分からなかった → 感知器の真下で止まり、比べる線が消えてから走り出す
            t_go = e("08-03") + 0.4
            key(dc, "location", tt - 3.6, (SENSOR_X - 22.0, LANE_Y, 0), "LINEAR"); key(dc, "location", tt - 1.2, (SENSOR_X - 4.2, LANE_Y, 0))
            key(dc, "location", tt, (SENSOR_X, LANE_Y, 0)); key(dc, "location", t_go, (SENSOR_X, LANE_Y, 0)); key(dc, "location", t_go + 3.0, (SENSOR_X + 18.0, LANE_Y, 0), "LINEAR")
            hide_key(dc, -100.0, True); hide_key(dc, tt - 3.6, False); hide_key(dc, t_go + 3.0, True)
            continue
        key(dc, "location", tt - 4.0, (SENSOR_X - 4.0 * 7.0, LANE_Y, 0), "LINEAR"); key(dc, "location", tt + 4.0, (SENSOR_X + 4.0 * 7.0, LANE_Y, 0), "LINEAR")
        hide_key(dc, -100.0, True); hide_key(dc, tt - 4.0, False); hide_key(dc, tt + 4.0, True)                 # （v1 の確認役 2 回目）08-03 で、説明のない白い丸が「台数」の札より 5 秒早く出た → 数えるのは 08-04 の 2 台から
        g_ = sphere(glow_mat("count", "#18B4E8", 2.2), (SENSOR_X, LANE_Y - 1.0 - 0.75 * k, 5.55), 0.32, seg=12)   # 4 回目：白く小さく街灯の電球に見え、「台数」の札がかかった → こい水色で大きく、感知器の下に   # たまっていく光の粒（v1 の点検：小さくて見えなかった。感知器の横に 1 列）
        pop_in(g_, tt + 0.1, 1.0, 0.2); hide_key(g_, -100.0, False); hide_key(g_, e("08-05") + 1.0, True)   # v1 の点検：隠す印が 1 つだけだと、ずっと隠れていた
    # 09-01：感知器から光の線が空へ
    lb = beam_flash((SENSOR_X, LANE_Y, 6.7), (SENSOR_X, LANE_Y, 60.0), wp("09-01", "どこへ") - 0.2, 2.5, WAVE_C, 0.05, "up")
    ev(wp("09-01", "どこへ") - 0.2, "swish", 0.3, "sensor")


# ======================================================================== T：町の引き（06-02・06-03・09-02・09-03・10-04・10-05）
def b_town(par):
    sky_day()
    roads, half = town_grid(9, 60.0)
    blk = 60.0
    # 06-03：道の角に人の印（小さな柱と丸い頭）がぽんぽん並ぶ
    pm = _m("pin", "#FF8A3D", rough=0.5)
    t = s("06-03") + 0.2; k = 0
    for i in range(10):
        for j in range(10):
            if (i + j) % 2: continue
            x, y = -half + i * blk, -half + j * blk
            ob = cyl(pm, (x, y, 8.0), 3.6, 16.0, verts=10); hd = sphere(pm, (0, 0, 11.5), 4.6, seg=12, parent=ob)   # v1 の点検：小さくて見えなかった
            tt = t + 0.12 * k * (1.0 - min(0.8, k / 60.0)); pop_in(ob, tt, 1.0, 0.2); hide_key(ob, -100.0, False); hide_key(ob, e("06-04") + 0.5, True)   # v1 の点検：人の印がずっと隠れていた（隠す印が 1 つだけ）
            if k % 4 == 0: ev(tt, "pop_s", 0.15, "")
            k += 1
    # 09-02・09-03：感知器（大きな道の角）→ 警察・道路の会社 → まとめる所 → 電波の塔 → 走る車
    POL = (-1.5 * blk, 1.0 * blk); CO = (1.5 * blk, 1.2 * blk); HUB = (0.0, 2.6 * blk); TOWER = (2.4 * blk, 2.8 * blk)
    _pol = cube(_m("police", "#3D6FB6", rough=0.5), (POL[0], POL[1], 9.0), (24, 18, 18)); track("police", _pol, 9.0)
    _co = cube(_m("roadco", "#E58A3A", rough=0.5), (CO[0], CO[1], 8.0), (24, 18, 16)); track("roadco", _co, 8.0)
    # （v1 の確認役 3 回目）06-02 から青と橙の建物があり、何か分からなかった → 「警察」「道路」の言葉で出す
    # pop_in は大きさ（scale）を 1 にするので、大きさを scale で持つ箱が 1 m になって消えた（確認役 4 回目）→ 見える・見えないだけで出す
    hide_key(_pol, -100.0, True); hide_key(_pol, wp("09-02", "警察") - 0.3, False)
    hide_key(_co, -100.0, True); hide_key(_co, wp("09-02", "道路") - 0.3, False)
    track("hub", cube(_m("hub", "#F4F4F0", rough=0.4), (HUB[0], HUB[1], 12.0), (34, 24, 24)), 12.0)
    track("tower", cyl(_m("tower", "#D9534F", rough=0.5), (TOWER[0], TOWER[1], 30.0), 1.5, 60.0, verts=12), 30.0)
    track("bridge", bpy.data.objects["bridge"], 1.0); track("tunnel", bpy.data.objects["tunnel"], 3.0)
    for k_ in range(4): cyl(_m("tower_w", "#F2F2F2"), (TOWER[0], TOWER[1], 8.0 + k_ * 14.0), 1.55, 5.0, verts=12)
    SENS = [(-half + 3 * blk, -half + 3 * blk), (-half + 6 * blk, -half + 3 * blk), (-half + 3 * blk, -half + 6 * blk), (-half + 6 * blk, -half + 6 * blk), (0.0, -half + 3 * blk)]
    sm = glow_mat("sens_t", WAVE_C, 6.0)
    for k_, (x, y) in enumerate(SENS):
        sp = sphere(sm, (x, y, 6.0), 9.0, seg=16); pop_in(sp, s("09-02") - 0.3 if k_ == 0 else s("10-04") + 0.3 + 0.25 * k_, 1.0, 0.2)   # v1 の点検：3.5 では引きの絵で見えなかった
        dk = cyl(glow_mat("sens_d", WAVE_C, 2.5), (x, y, 0.4), 22.0, 0.3, verts=32); pop_in(dk, s("10-04") + 0.3 + 0.25 * k_, 1.0, 0.25)
        if k_ > 0: ev(s("10-04") + 0.3 + 0.25 * k_, "ping", 0.25, "")
    def flow(pts, t0, t1, col=WAVE_C, nm="flow"):
        cu = bpy.data.curves.new(nm, "CURVE"); cu.dimensions = '3D'; sp_ = cu.splines.new('POLY'); sp_.points.add(len(pts) - 1)
        for i_, p_ in enumerate(pts): sp_.points[i_].co = (p_[0], p_[1], p_[2], 1)
        cu.bevel_depth = 1.0; ob_ = bpy.data.objects.new(nm, cu); bpy.context.collection.objects.link(ob_); ob_.data.materials.append(glow_mat(nm + "m", col, 5.0))
        cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=f(t0)); cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=f(t1))
        ev(t0, "swish", 0.25, "")
        hide_key(ob_, -100.0, False); hide_key(ob_, s("10-04") - 0.5, True)    # v1 の点検：10-04 で、09 の線が残って感知器の光と混ざっていた
        return ob_
    s0 = SENS[0]
    flow([(s0[0], s0[1], 6), ((s0[0] + POL[0]) / 2, (s0[1] + POL[1]) / 2, 40), (POL[0], POL[1], 20)], wp("09-02", "警察") - 0.2, wp("09-02", "警察") + 0.8, nm="f1")
    flow([(s0[0], s0[1], 6), ((s0[0] + CO[0]) / 2, (s0[1] + CO[1]) / 2, 40), (CO[0], CO[1], 18)], wp("09-02", "道路") - 0.2, wp("09-02", "道路") + 0.8, nm="f2")
    flow([(POL[0], POL[1], 20), ((POL[0] + HUB[0]) / 2, (POL[1] + HUB[1]) / 2, 45), (HUB[0], HUB[1], 26)], wp("09-03", "まとめる") - 0.2, wp("09-03", "まとめる") + 0.8, nm="f3")
    flow([(CO[0], CO[1], 18), ((CO[0] + HUB[0]) / 2, (CO[1] + HUB[1]) / 2, 45), (HUB[0], HUB[1], 26)], wp("09-03", "まとめる") - 0.1, wp("09-03", "まとめる") + 0.9, nm="f4")
    flow([(HUB[0], HUB[1], 26), ((HUB[0] + TOWER[0]) / 2, (HUB[1] + TOWER[1]) / 2, 55), (TOWER[0], TOWER[1], 60)], wp("09-03", "電波") - 0.4, wp("09-03", "電波") + 0.4, nm="f5")
    # 電波：塔から広がる輪
    for k_ in range(3):
        bpy.ops.mesh.primitive_torus_add(location=(TOWER[0], TOWER[1], 58.0), major_radius=4.0, minor_radius=0.5)
        rg = bpy.context.object; rg.data.materials.append(glow_mat("radio", "#FFE08A", 4.0)); t_ = wp("09-03", "電波") + 0.4 + 0.5 * k_
        hide_key(rg, -100.0, True); hide_key(rg, t_, False); hide_key(rg, t_ + 1.5, True)
        key(rg, "scale", t_, (1, 1, 1), "LINEAR"); key(rg, "scale", t_ + 1.5, (12, 12, 1), "LINEAR")
    ev(wp("09-03", "電波") + 0.4, "radio", 0.25, "")
    # v1 の確認役：「電波で車のナビに届きます」で、車が映っていなかった → 塔の近くの道を走る車（模型に合わせて大きく）。輪が届く時刻に、車が光る
    ry = -half + round((TOWER[1] - 30.0 + half) / blk) * blk
    vc = car_fast((0, 0, 0), 0.0, "#7CC6E8", name="vcar"); vc.scale = (8.0, 8.0, 8.0)
    t0_ = s("09-03"); t1_ = e("09-03") + 1.0
    key(vc, "location", t0_, (TOWER[0] - 70.0, ry - 8.0, 0.0), "LINEAR"); key(vc, "location", t1_, (TOWER[0] + 10.0, ry - 8.0, 0.0), "LINEAR")
    hide_key(vc, -100.0, True); hide_key(vc, s("09-02"), False); hide_key(vc, s("10-04") - 0.5, True)
    track("vcar", vc, 6.0)
    ta_ = wp("09-03", "電波") + 1.2
    bpy.ops.mesh.primitive_torus_add(location=(0, 0, 9.0), major_radius=3.0, minor_radius=0.35); hl_ = bpy.context.object
    hl_.data.materials.append(glow_mat("radio_got", "#FFE08A", 5.0)); hl_.parent = vc; hl_.scale = (0.3, 0.3, 0.3)
    hide_key(hl_, -100.0, True); hide_key(hl_, ta_, False); hide_key(hl_, ta_ + 1.6, True)
    key(hl_, "scale", ta_, (0.15, 0.15, 0.15), "LINEAR"); key(hl_, "scale", ta_ + 0.8, (0.6, 0.6, 0.6), "LINEAR")
    ev(ta_, "pi", 0.2, "vcar")
    # ---------------------------------------------------------------- 7章 28-02〜28-06：走る車から上がる点（持ち主の印つき）→ まとめる所へ。感知器からも。名前の印が外れる。道が全部光る
    track("edge_road", empty((half, -1.5 * blk, 2.0)), 0.0)      # 「機械のない道」：川のそばの町はずれの道（東のはし）
    t_r8 = wp("28-03", "走る車") - 0.2; t_d8 = wp("28-03", "データ") - 0.1; t_s8 = wp("28-03", "感知器") - 0.1
    t_n8 = wp("28-04", "誰の物") - 0.5; t_end8 = e("28-06") + 2.0
    V8 = 14.0
    LN8 = [("x", -1.5 * blk, +1), ("x", 1.5 * blk, -1), ("y", -1.5 * blk, +1), ("y", 1.5 * blk, -1), ("y", half, +1), ("x", -half, +1), ("y", -half, -1), ("x", 2.5 * blk, +1)]
    def car8(i, t):
        ax, u, dr = LN8[i]; d_ = -170.0 + 40.0 * (i % 3) + V8 * (t - (s("28-02") - 1.0)) + (110.0 if i == 5 else 0.0)   # v7 の確認役：手前のはしの道の車が画面の外で、そこからの線が字幕を突き抜ける縦線に見えた → 画面の中へ
        p_ = dr * (d_ - 60.0)
        return ((p_, u - dr * 3.5, 0.0), 0.0 if dr > 0 else 180.0) if ax == "x" else ((u + dr * 3.5, p_, 0.0), 90.0 if dr > 0 else -90.0)
    hubp = (HUB[0], HUB[1], 26.0); mm8 = glow_mat("owner_mark", "#F28C38", 1.3); pw8 = glow_mat("pt8", "#FFFFFF", 5.0)
    def flow8(pts, t0, t1, col, nm, t_off, st=5.0):
        cu = bpy.data.curves.new(nm, "CURVE"); cu.dimensions = '3D'; sp_ = cu.splines.new('POLY'); sp_.points.add(len(pts) - 1)
        for i_, p_ in enumerate(pts): sp_.points[i_].co = (p_[0], p_[1], p_[2], 1)
        cu.bevel_depth = 1.0; ob_ = bpy.data.objects.new(nm, cu); bpy.context.collection.objects.link(ob_); ob_.data.materials.append(glow_mat(nm + "m", col, st))
        cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=f(t0)); cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=f(t1))
        hide_key(ob_, -100.0, True); hide_key(ob_, t0, False); hide_key(ob_, t_off, True)
        return ob_
    for i in range(len(LN8)):
        c8 = car_fast((0, 0, 0), 0.0, CAR_COLS[(i * 3 + 2) % len(CAR_COLS)], name="car8"); c8.scale = (8.0, 8.0, 8.0)
        t = s("28-02") - 1.0
        while t <= t_end8:
            p_, h_ = car8(i, t); key(c8, "location", t, p_, "LINEAR"); key(c8, "rotation_euler", t, (0, 0, R(h_)), "LINEAR"); t += 0.5
        hide_key(c8, -100.0, True); hide_key(c8, s("28-02") - 1.0, False); hide_key(c8, t_end8, True)
        tr_ = t_r8 + 0.12 * i; c0_ = car8(i, tr_)[0]; c1_ = car8(i, tr_ + 1.4)[0]; top_ = (c1_[0], c1_[1], 48.0 + 4.0 * (i % 2))
        pt_ = sphere(pw8, (c0_[0], c0_[1], 9.0), 1.0, seg=14)
        key(pt_, "location", tr_, (c0_[0], c0_[1], 9.0)); key(pt_, "location", tr_ + 1.4, top_)
        key(pt_, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(pt_, "scale", tr_, (0.5,) * 3); key(pt_, "scale", tr_ + 0.5, (4.5,) * 3)
        ta8 = t_n8 + 0.15 * i; key(pt_, "location", ta8, top_, "LINEAR"); key(pt_, "location", ta8 + 1.6, hubp, "LINEAR")
        key(pt_, "scale", ta8 + 1.3, (4.5,) * 3); key(pt_, "scale", ta8 + 1.6, (0.001,) * 3, "CONSTANT")
        if i == 0: track("pt8", pt_, 0.0)
        if os.environ.get("DEBUG8"): print("TOP8", i, tuple(round(v, 1) for v in top_), tuple(round(v, 1) for v in c0_))
        mk_ = empty(c0_); sphere(mm8, (0.0, 0.0, 1.35), 0.58, seg=14, parent=mk_); sphere(mm8, (0.0, 0.0, 0.0), 1.0, seg=16, scale=(1.0, 1.0, 0.55), parent=mk_)
        off8 = (0.0, 0.0, 7.0)
        key(mk_, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(mk_, "scale", ta8 - 0.6, (0.001,) * 3); key(mk_, "scale", ta8 - 0.1, (4.5,) * 3)   # v7 の確認役 2 回目：28-03 の引きで点の上のだいだいの印が炎に見えた → 印は 28-04（名前の札を外す所）の寄りで出す
        key(mk_, "location", tr_, (c0_[0], c0_[1], 9.0 + off8[2])); key(mk_, "location", tr_ + 1.4, (top_[0], top_[1], top_[2] + off8[2]))
        key(mk_, "location", ta8, (top_[0], top_[1], top_[2] + off8[2]), "LINEAR")
        u_ = 0.45; mid_ = tuple(a_ + (b_ - a_) * u_ for a_, b_ in zip(top_, hubp))
        key(mk_, "location", ta8 + 1.6 * u_, (mid_[0], mid_[1], mid_[2] + off8[2]), "LINEAR")   # 点といっしょに途中まで来て、そこで外れる
        key(mk_, "location", ta8 + 1.6 * u_ + 1.4, (mid_[0] + 30.0, mid_[1] - 25.0, mid_[2] + 40.0), "LINEAR")   # 4章と同じ：横へゆっくり流れて
        key(mk_, "scale", ta8 + 1.6 * u_, (4.5,) * 3); key(mk_, "scale", ta8 + 1.6 * u_ + 0.8, (3.8,) * 3); key(mk_, "scale", ta8 + 1.6 * u_ + 1.4, (0.001,) * 3, "CONSTANT")
        if i == 0: track("mark8", mk_, 0.0)
        flow8([top_, ((top_[0] + hubp[0]) / 2, (top_[1] + hubp[1]) / 2, 60.0), hubp], t_d8 + 0.08 * i, t_d8 + 0.9 + 0.08 * i, "#FFFFFF", "f8w%d" % i, s("28-04") + 0.2)   # 試しの絵：28-04 の寄りで線が画面を横切ってごちゃごちゃ → 線は 28-03 の間だけ
    for k_, (x, y) in enumerate(SENS):
        flow8([(x, y, 8.0), ((x + hubp[0]) / 2, (y + hubp[1]) / 2, 45.0), hubp], t_s8 + 0.1 * k_, t_s8 + 1.0 + 0.1 * k_, "#1E90FF", "f8s%d" % k_, s("28-04") + 0.2, st=1.6)   # v7 の確認役 2 回目：水色が白く見え、車からの白い線と分からなかった → こい青
        if k_ == 1: track("sens8", empty((x, y, 8.0)), 0.0)   # 右の感知器（左の感知器では「走る車のデータ」の札と重なった）
    ev(t_r8, "float", 0.25, ""); ev(t_d8, "swish", 0.25, ""); ev(t_s8, "swish", 0.25, ""); ev(t_n8 + 0.8, "pop_s", 0.22, "")
    track("hub8", empty((HUB[0], HUB[1], 26.0)), 0.0)
    hl8 = cube(glow_mat("hub8_hl", "#5FE0FF", 5.0), (HUB[0], HUB[1], 25.0), (58.0, 46.0, 2.0))   # v7 の確認役：線が空の 1 点に集まって見え、まとめる所（白い建物）が分からなかった → 屋上を光らせる
    hide_key(hl8, -100.0, True); hide_key(hl8, t_d8 - 0.2, False); hide_key(hl8, s("28-05"), True)
    # 28-06：道が、まん中から町はずれ・橋・トンネルの道まで、つぎつぎに緑・黄に光る
    t_6 = wp("28-06", "ほぼ") - 0.1; gm8 = glow_mat("road8g", GREEN_C, 2.4); ym8 = glow_mat("road8y", YELLOW_C, 2.4)
    rr8 = random.Random(28)
    for k_, (ax, u, ww) in enumerate(sorted(roads, key=lambda r_: abs(r_[1]))):
        o_ = cube(ym8 if rr8.random() < 0.25 else gm8, (u, 0, 0.12) if ax == "y" else (0, u, 0.12), (ww + 1.0, 9 * blk, 0.1) if ax == "y" else (9 * blk, ww + 1.0, 0.1))
        hide_key(o_, -100.0, True); hide_key(o_, t_6 + 0.22 * k_, False)
    for (c_, sz_) in (((half + 30.0, -1.5 * blk, 1.7), (36.0, 7.0, 0.3)), ((-half + 6 * blk, half + 6.0, 0.3), (8.0, 14.0, 0.3))):   # 橋とトンネルの道
        o_ = cube(gm8, c_, sz_); hide_key(o_, -100.0, True); hide_key(o_, t_6 + 0.22 * len(roads), False)
    for k_ in range(5): ev(t_6 + 0.9 * k_, "pop_s", 0.15, "")
    STAGE["half"] = half


# ======================================================================== N：車のナビの寄り（09-04・10-06）
def b_nav(par):
    # （v1 の確認役 3 回目）外が灰色の壁に見え、車の中と分からなかった → 前の窓の外に昼の道と前の車
    sky_day()
    road_strip((-200.0, 200.0), 400.0, "x", center=(0.0, -LANE * 0.5))   # 自分の車（y=0）が左の車線に来るように
    for sg, sd in ((+1, 41), (-1, 42)): city_side(-200.0, 200.0, ROAD_W / 2 + SIDEWALK + 0.3, sg, seed=sd)
    for x_, y_, c_ in ((14.0, 0.0, "#C8312B"), (26.0, LANE, "#3F6FB5"), (40.0, 0.0, "#E8E8E8")): car_fast((x_, y_, 0.0), 0.0, c_, name="ahead")
    area((0.4, 0.6, 1.6), (0.95, 0, 1.0), 120, 2.0)
    cr = car((0, 0, 0), 0.0, "#B9C3CF", interior=True, name="navcar", roof_dz=0.0); STAGE["car"] = cr   # v7 のコメントの直し：まるロボが乗らないナビの車は、屋根もガラスも v7 のまま（屋根を上げるとガラスが白い幕になった）
    ph, _ = phone_on_holder(cr, [(0.0, os.path.join(TEX, "nav_green.png")), (wp("09-04", "渋滞") - 0.2, os.path.join(TEX, "nav_red.png")),
                                 (s("10-01"), os.path.join(TEX, "nav_grey.png"))], glow=0.9); track("phone", ph, 0.0)   # v1 の確認役：「ぽん」で何も出なかった → 赤い線が言葉の時刻に出る
    ev(wp("09-04", "渋滞") - 0.2, "pop_ui", 0.3, "")


# ======================================================================== C：町はずれの道（10-02〜10-08）
def b_field(par):
    field_road()
    M = MaruR((-5.0, 4.6, 0.0), face=MFACE(0.0), s=MS); track("maru", M.body, 0.28); track("maru_top", M.body, 0.34)
    M.walk(s("10-02") + 0.3, e("10-02") + 0.6, (-1.0, 4.6, 0.0))
    M.at(s("10-03") + 0.2, look=25); M.lean(s("10-03") + 0.2, e("10-03"), deg=-14.0)   # （v1 の確認役 3 回目）後ろからで見上げたのが見えなかった → 横から・体ごとそらす
    M.at(e("10-03") + 0.3, look=0)
    M.at(s("10-07") + 0.3, face=MFACE(-60.0))
    # （v1 の確認役 2 回目）10-07 で小窓と道を見比べる動きがなかった → 「冒頭の」で小窓（画面の左上＝まるロボの右上）を見上げ、「細い道」で道を見下ろす
    M.lookyaw(wp("10-07", "冒頭") - 0.1, -25.0, d=1.2, pitch=32.0)   # （v1 の確認役 3 回目）上でなく横を向いた・道と逆の右下を見た → 小窓（左上）へ上向きに、道（左下）へ下向きに
    M.lookyaw(wp("10-07", "細い道") - 0.1, -30.0, d=1.0, pitch=-30.0)
    M.tiltq(wp("10-08", "なぜ") - 0.2, deg=24.0, hold=1.2)
    # 7章 28-07：左上の小窓（ナビの地図）を見上げ、「色が付きました」で 2 回跳ねる
    M.at(s("28-07") - 1.0, loc=(-1.0, 4.6, 0.0), interp="CONSTANT"); M.at(s("28-07") - 0.9, face=MFACE(-60.0))   # 3章の終わりで画面の外へ移したので、2章の場所へ戻す（試しの絵で映っていなかった）
    M.lookyaw(s("28-07") + 0.3, -30.0, d=wp("28-07", "色が") + 1.6 - (s("28-07") + 0.3), pitch=55.0)   # v7 の確認役 2 回目：横を向くだけで見上げに見えない → 上へ   # lookyaw は d 秒で戻る。1.4 秒では「色が」の前に正面へ戻っていた → 跳ね終わるまで小窓（左上）を見る   # v7 の確認役：目がカメラを向いたままで、左上の小窓を見上げなかった
    M.hops(wp("28-07", "色が") + 0.15, n=2, height=0.34)   # 0.28 では画面の高さの 9.2%（決まりは 10% 以上）。うれしい音は hops が鳴らす（前に注釈の中にあった ev は消した：2 回鳴らさない）
    # 16-03・16-04（3章）：町はずれの道を 1 台の車が走り、点が上がる。空の細い線（灰色）が、点が乗ると緑に
    # v3 の点検：遠くに残ったまるロボが、何か分からない白い点に見えた → 16-03 の前に、カメラの後ろへ移す
    t3 = s("16-03") - 0.6; FZ = 10.0
    M.at(t3 - 0.5, loc=(-1.0, 4.6, 0.0), interp="CONSTANT"); M.at(t3 - 0.45, loc=(-1.0, -80.0, 0.0), interp="CONSTANT")
    fc = car_fast((0, 0, 0), 0.0, "#D9A441", name="fcar"); track("fcar", fc, 1.0)
    # v3 の点検：車が画面に入る前に点が上がっていた（x=-34・6 m/s） → 画面の左の中から、カメラの動きに合わせて 3 m/s
    key(fc, "location", t3, (-8.0, -1.75, 0.0), "LINEAR"); key(fc, "location", e("16-04") + 2.0, (-8.0 + 3.0 * (e("16-04") + 2.0 - t3), -1.75, 0.0), "LINEAR")
    hide_key(fc, -100.0, True); hide_key(fc, t3, False)
    tr_ = wp("16-03", "細い道") - 0.2
    fp = sky_point(fc, tr_, 1.0, d=2.2, z=FZ); track("fpt", fp, 0.0)
    # v3 の点検：空の板（幅 16 m・高さ 12 m）がカメラに近すぎて、画面の上に大きな灰色の帯 → 幅 6 m・高さ 10 m・線も細く
    fpl = plane(mat("skyplate", "#22355A", rough=1.0, alpha=0.7), (0.0, 0.0, FZ - 0.05), (220.0, 6.0))
    hide_key(fpl, -100.0, True); hide_key(fpl, t3, False)
    sky_line((-110.0, 0.0), (110.0, 0.0), 2.0, [(t3, GREY_C), (tr_ + 2.3, GREEN_C)], "fline", z=FZ, th=0.3)
    ev(tr_ + 0.1, "float", 0.25, "fcar"); ev(tr_ + 2.3, "pop", 0.25, "")


# ======================================================================== A3：6章の抜け道（3〜5章の渋滞と同じ所。左へ細いわき道）・D 空の地図（網）
#   3〜5章の b_jam は描き直さない（1〜5章は PC で本番を描いている。乱数の並びが変わると、点の上がる時刻や車の色が変わる）→ 6章だけの舞台
RT6 = 4.0                    # わき道へ曲がる半径
D_T6 = 2.0                   # 曲がるのにかかる秒
V6 = 6.0                     # わき道を走る速さ（m/秒）
SIDE_W = 2 * LANE            # わき道のはば（片側 1 車線）
GAP6 = 5.8                   # わき道の列の車の間


def _t6():
    """6章の時刻（曲がり始め・曲がり終わり・前がゆっくりになる・止まる）"""
    t_go = wp("22-03", "そちらへ") - 0.4
    return dict(go=t_go, ge=t_go + D_T6, fast=t_go + D_T6 + 2.0, b=wp("23-03", "まるロボ") - 1.5, stop=wp("23-03", "赤") + 0.4)


def side_geo():
    T = _t6(); y_go = Y_OWN3 + q_off(T["go"])
    return dict(T=T, y_go=y_go, y_s=y_go + RT6 + SIDE_W / 4, x0=-LANE_Y - RT6)


def _d_own6(t):
    """曲がり終わってから進んだ道のり（m）。3.1 m/秒 → 2 秒で 6 m/秒 → T["b"] から止まる時刻まで、まっすぐ遅くなって 0"""
    T = _t6(); v1 = (math.pi / 2 * RT6) / D_T6
    if t <= T["ge"]: return 0.0
    a = min(t, T["fast"]) - T["ge"]; d = v1 * a + (V6 - v1) * a * a / (2 * (T["fast"] - T["ge"]))
    if t <= T["fast"]: return d
    d += V6 * (min(t, T["b"]) - T["fast"])
    if t <= T["b"]: return d
    L_ = T["stop"] - T["b"]; u = min(t, T["stop"]) - T["b"]
    return d + V6 * (u - u * u / (2 * L_))


def side_state(t):
    """おじさんの車の (x, y, 向き度)：列の中 → 左へ曲がる → わき道を −x へ"""
    G = side_geo(); T = G["T"]
    if t <= T["go"]:
        return (-LANE_Y, Y_OWN3 + q_off(t), 90.0)
    if t <= T["ge"]:
        u = (t - T["go"]) / D_T6; u = u * u * (3 - 2 * u); a = 90.0 * u
        return (G["x0"] + RT6 * math.cos(R(a)), G["y_go"] + RT6 * math.sin(R(a)), 90.0 + a)
    return (G["x0"] - _d_own6(t), G["y_go"] + RT6, 180.0)


def side_point(t, lp):
    x, y, h = side_state(t); c_, s_ = math.cos(R(h)), math.sin(R(h))
    return (x + lp[0] * c_ - lp[1] * s_, y + lp[0] * s_ + lp[1] * c_, lp[2] if len(lp) > 2 else 0.0)


def x_stop6():
    G = side_geo(); return G["x0"] - _d_own6(G["T"]["stop"] + 1.0)


def seg_lines(p0, p1, n, states_fn, name, w=3.0, z=SKY_H, th=0.3):
    """空の地図の線を n 本の短い線に分け、それぞれの色の替わり方を states_fn(i, u) で決める（u＝p0 からの割合 0〜1）"""
    out = []
    for i in range(n):
        a_, b_ = i / n, (i + 1) / n
        q0 = (p0[0] + (p1[0] - p0[0]) * a_, p0[1] + (p1[1] - p0[1]) * a_); q1 = (p0[0] + (p1[0] - p0[0]) * b_, p0[1] + (p1[1] - p0[1]) * b_)
        out += sky_line(q0, q1, w, states_fn(i, (a_ + b_) / 2), "%s%d" % (name, i), z=z, th=th)
    return out


def flow_dots(path, t0, d, n=5, col=RED_C, r=1.3, name="fd"):
    """赤い光の粒が道に沿って流れる（あふれる）：path＝[(x, y), …]、t0 から d 秒で先まで。n 個を 0.25 秒ずつずらす"""
    m_ = glow_mat(name, col, 6.0)
    L = [0.0]
    for a, b in zip(path, path[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    def at(u):
        s_ = u * L[-1]
        for i in range(len(path) - 1):
            if s_ <= L[i + 1] or i == len(path) - 2:
                k_ = (s_ - L[i]) / max(1e-6, L[i + 1] - L[i]); a, b = path[i], path[i + 1]
                return (a[0] + (b[0] - a[0]) * k_, a[1] + (b[1] - a[1]) * k_, SKY_H + 1.2)
    for j in range(n):
        o_ = sphere(m_, at(0.0), r, seg=12); ts = t0 + 0.25 * j
        hide_key(o_, -100.0, True); hide_key(o_, ts, False); hide_key(o_, ts + d + 0.2, True)
        for k in range(7):
            key(o_, "location", ts + d * k / 6, at(k / 6), "LINEAR")


def b_side(par):
    """6章：抜け道を見つけ、左のわき道へ曲がる → 大きな道の赤がわき道へあふれ、抜け道も赤 → 網・3 つを合わせる"""
    G = side_geo(); T = G["T"]; Y_S = G["y_s"]; XS6 = x_stop6()
    T_BEG = s("22-01") - 3.0; T_END = e("26-01") + 2.0   # 7章：26-01 も網の絵（暗くする板を外して、網が全部光る）
    sky_evening()
    road_strip((-340.0, 80.0), 420.0, "x", gaps=[(+1, -ROAD_W / 2, ROAD_W / 2)])
    road_strip((ROAD_W / 2, 200.0), 200.0, "y", gaps=[(-1, Y_S - SIDE_W / 2, Y_S + SIDE_W / 2)])   # 曲がった先の道：左（−x）の歩道を、わき道の入り口で切る
    road_strip((-260.0, -ROAD_W / 2), 260.0 - ROAD_W / 2, "x", w=SIDE_W, center=(0.0, Y_S), lanes=False, name="side")
    cube(_m("lane_yellow", "#E9C040", rough=0.6), ((-260.0 - ROAD_W / 2) / 2, Y_S, 0.002), (260.0 - ROAD_W / 2, 0.15, 0.01))
    cube(_m("ground_a", "#ADA69A", rough=0.9), (-130.0, 60.0, -0.06), (500.0, 400.0, 0.1))
    cube(_m("ground_a", "#ADA69A", rough=0.9), (-200.0, Y_S, -0.059), (160.0, 60.0, 0.1))
    for sg in (-1, 1):
        cube(_m("corner_a", "#B4ADA1", rough=0.85), (sg * (ROAD_W / 2 + SIDEWALK / 2 + 0.15), ROAD_W / 2 + SIDEWALK / 2 + 0.15, 0.0735), (SIDEWALK + 0.3, SIDEWALK + 0.3, 0.147))
        cube(_m("corner_a", "#B4ADA1", rough=0.85), (-(ROAD_W / 2 + SIDEWALK / 2 + 0.15), Y_S + sg * (SIDE_W / 2 + SIDEWALK / 2 + 0.15), 0.0735), (SIDEWALK + 0.3, SIDEWALK + 0.3, 0.147))
    yo = ROAD_W / 2 + SIDEWALK + 0.3; gw = SIDE_W / 2 + SIDEWALK + 1.0
    city_side(-340.0, -ROAD_W / 2 - SIDEWALK - 4.0, yo, +1, seed=1)
    city_side(-340.0, 80.0, yo, -1, seed=2)
    city_side(ROAD_W / 2 + SIDEWALK + 4.0, 80.0, yo, +1, seed=3)
    city_side(ROAD_W / 2 + SIDEWALK + 4.0, 200.0, yo, -1, seed=4, axis="y", gaps=[(Y_S - gw, Y_S + gw)])
    city_side(ROAD_W / 2 + SIDEWALK + 4.0, 200.0, yo, +1, seed=5, axis="y")
    so = SIDE_W / 2 + SIDEWALK + 0.3
    city_side(-260.0, -ROAD_W / 2 - SIDEWALK - 2.0, so, +1, seed=61, off=Y_S, clip=True)
    city_side(-260.0, -ROAD_W / 2 - SIDEWALK - 2.0, so, -1, seed=62, off=Y_S, clip=True)
    rnd = random.Random(606)
    # ---------------------------------------------------------------- 曲がった先の道の列（3〜5章と同じ並び。おじさんの車のすぐ前の 1 台はいない）
    Q = []
    for k in range(-8, 13):
        if k not in (0, 1) and not (-4 <= k <= -1): Q.append((-LANE_Y, Y_OWN3 + 5.6 * k, +1, CAR_COLS[(k + 9) % len(CAR_COLS)]))
        Q.append((-LANE * 0.5, Y_OWN3 + 2.5 + 5.9 * k, +1, CAR_COLS[(k + 13) % len(CAR_COLS)]))
    for k in range(18):
        Q.append((LANE * 0.5, 78.0 + 5.8 * k, -1, CAR_COLS[(k + 2) % len(CAR_COLS)]))
        Q.append((LANE_Y, 80.5 + 6.1 * k, -1, CAR_COLS[(k + 6) % len(CAR_COLS)]))
    for (lx, y0, dr, col) in Q:
        c_ = car_fast((lx, y0, 0.0), 90.0 if dr > 0 else -90.0, col, brake=(dr > 0), name="q6")
        t = T_BEG
        while t <= T_END:
            key(c_, "location", t, (lx, y0 + dr * q_off(t) * (1.0 if dr > 0 else 0.8), 0.0), "LINEAR"); t += 0.5
        if CLIPNAME == "D70" and y0 + dr * q_off(s("26-01")) * (1.0 if dr > 0 else 0.8) > 205.0: continue   # v7 の確認役 2 回目：26-01 では、進んだ列の先の車の点が板の奥のふちから上へ突き出し、何の光か分からなかった → 板の外へ出た車の点は出さない
        sky_point(c_, T_BEG - 10.0, PT_LAT * lx * (1 if dr > 0 else -1))
    # ---------------------------------------------------------------- おじさんの車
    cr = car((0, 0, 0), 0.0, "#7CC6E8", interior=True, name="ojicar"); STAGE["car"] = cr; track("owncar", cr, 1.0); track("car", cr, 1.0)
    t = T_BEG
    while t <= T_END:
        x, y, h = side_state(t); key(cr, "location", t, (x, y, 0.0), "LINEAR"); key(cr, "rotation_euler", t, (0, 0, R(h)), "LINEAR"); t += 1.0 / 8
    bpy.ops.object.light_add(type='AREA', location=(0.1, 0.1, 1.45)); il = bpy.context.object; il.data.energy = 18.0; il.data.size = 0.9
    bpy.ops.object.light_add(type='AREA', location=(-0.95, 0.0, 1.35), rotation=(0, R(-80), 0)); il2 = bpy.context.object; il2.data.energy = 45.0; il2.data.size = 1.0
    il2.data.color = (1.0, 0.92, 0.82); il2.parent = cr; il.data.color = (1.0, 0.93, 0.85); il.parent = cr
    bpy.ops.object.light_add(type='AREA', location=(PHONE_L[0] - 0.03, 0.0, PHONE_L[2] + 0.02), rotation=(0, R(90), 0)); sl = bpy.context.object
    sl.data.energy = 6.0; sl.data.size = 0.16; sl.data.color = (0.80, 0.95, 1.0); sl.parent = cr
    p_, head = ojisan(cr)
    t = T_BEG; k_ = 0
    while t < T_END:
        key(head, "rotation_euler", t, (R(-3 if k_ % 2 else 3), 0, R(2 if k_ % 2 else -2))); t += 0.6; k_ += 1
    ph, scr = phone_on_holder(cr, [(0.0, os.path.join(TEX, "ph_map_q.png")), (s("22-02") - 0.3, os.path.join(TEX, "ph_side.png"))]); track("phone", ph, 0.0)
    track("ph_side", screen_pt(scr, 0.33, 0.259, "ph_side"), 0.0)
    op = sphere(glow_mat("pt_own", TEAL_C, 6.0), (0.0, 0.0, SKY_H), 0.05, seg=16, parent=cr); op.scale = (45.0, 45.0, 45.0); track("ownpt", op, 0.0)   # 自分の点検：引いた空の地図で、ほかの白い点にまぎれた → 少し大きく。v6 の確認役：まだ白い点と同じに見えた → 45。track がコメントの中に入っていて、23-01 の輪が出なかった
    ev(T["go"] + 0.1, "turn", 0.3, "car"); ev(T["stop"] - 0.8, "brake", 0.3, "car")
    # ---------------------------------------------------------------- わき道の前の車（先に走っていて、23-02 からゆっくり → 止まる）と、後ろから入ってくる車
    def ahead_x(j, t):
        ta_, ts_ = T["b"] - 6.0, T["stop"] + 0.3 * j
        rem = (V6 * (ta_ - t) + V6 * (ts_ - ta_) / 2) if t <= ta_ else (V6 * (ts_ - t) ** 2 / (2 * (ts_ - ta_)) if t < ts_ else 0.0)
        return XS6 - GAP6 * j - rem
    for j in range(1, 13):
        c_ = car_fast((0, 0, 0), 180.0, CAR_COLS[(j * 5) % len(CAR_COLS)], brake=True, name="sd")
        t = T_BEG; shown = False
        while t <= T_END:
            x_ = ahead_x(j, t); key(c_, "location", t, (x_, Y_S - SIDE_W / 4, 0.0), "LINEAR"); t += 0.25
        hide_key(c_, -100.0, True); t_in = T_BEG
        while ahead_x(j, t_in) < -255.0 and t_in < T_END: t_in += 0.25
        hide_key(c_, t_in, False)
        sky_point(c_, T_BEG - 10.0, -PT_LAT * SIDE_W / 4)
    for m in range(1, 5):   # 後ろの車：列の中 → おじさんの車と同じ道を τ 秒おくれて（止まるのは 5.8 m ずつ後ろ）
        tau = 2.6 * m; col = CAR_COLS[(m * 3 + 1) % len(CAR_COLS)]
        c_ = car_fast((0, 0, 0), 90.0, col, brake=True, name="bk")
        t = T_BEG
        while t <= T_END:
            tt = t - tau
            if tt <= T["go"]:
                yq = Y_OWN3 + q_off(t) - 5.6 * m
                t_f = T["go"] + tau - 2.2      # 列から前へ詰めはじめる
                if t >= t_f:
                    u = min(1.0, (t - t_f) / 2.2); u = u * u * (3 - 2 * u); yq = yq + (G["y_go"] - yq) * u
                x_, y_, h_ = -LANE_Y, yq, 90.0
            else:
                d_ = min(_d_own6(tt), _d_own6(T["stop"] + 1.0) - GAP6 * m) if tt > T["ge"] else 0.0
                if tt <= T["ge"]: x_, y_, h_ = side_state(tt)
                else: x_, y_, h_ = G["x0"] - max(0.0, d_), G["y_go"] + RT6, 180.0
            key(c_, "location", t, (x_, y_, 0.0), "LINEAR"); key(c_, "rotation_euler", t, (0, 0, R(h_)), "LINEAR"); t += 0.125
        sky_point(c_, T_BEG - 10.0, 0.0)
    # ---------------------------------------------------------------- まるロボ：助手席（窓から戻っている）。22-01 スマホを見つける → 22-03 得意げ → 曲がる → 23-04 窓のふちでがっくり
    lp = (PASS[0] + 0.02, PASS[1], BOOST)
    t_win = T["stop"] + 0.3
    def win6(t):
        u = min(1.0, max(0.0, (t - t_win) / 1.0)); return 0.46 * (u * u * (3 - 2 * u))
    def cpt6(t):
        ex = win6(t); return side_point(t, (lp[0] + ex * 0.75, lp[1] + ex, lp[2]))
    p0 = cpt6(T_BEG)
    M = MaruR(p0, face=MFACE(90.0 - 20.0), s=MS); track("maru", M.body, 0.28); track("maru_top", M.body, 0.34)
    M.sim0 = T_BEG - 1.0   # v7：カットごとに計算の始まりがちがうと、車の中の位置がずれた
    M.carry(T_BEG, T_END, lambda t, p0=p0: tuple(a - b for a, b in zip(cpt6(t), p0)))
    M.peer(s("22-01") + 0.3, 1.2)          # 自分の点検：1.6 秒だと「見つけ」の驚きが 0.21 秒遅れた
    M.surprise(wp("22-01", "見つけ") - 0.2); ev(wp("22-01", "見つけ"), "beep_question", 0.35, "maru")
    M.at(wp("22-03", "得意げ") - 0.3, face=MFACE(40.0))          # 運転席の方へ（前の窓のカメラから目が見える向き）
    M.antlean(wp("22-03", "得意げ") - 0.5, wp("22-03", "得意げ") + 2.0, 75.0)   # v7 のコメント（全部直す）：車の中の跳ねで、アンテナが屋根に当たった → 跳ねる間はアンテナを後ろへ倒す
    M.hops(wp("22-03", "得意げ"), n=2, height=0.28)   # 0.18 では跳ねが画面の高さの 7%（決まりは 10% 以上・SKILL ⑰）→ 0.28。跳ね終わりが遅れるので、前を向くのは曲がり始めたあと。v6 の確認役：0.08（大きさを掛けると 3 cm）では跳ねが見えなかった（SKILL ⑰）
    M.glow(wp("22-03", "得意げ"), 1.6, d=0.3); M.glow(wp("22-03", "得意げ") + 1.6, 0.9, d=0.5)   # v8 の点検：v6 から説明書きの中に入っていて、目が光っていなかった（表の 22-03「目が明るく光る」）
    ev(wp("22-03", "得意げ") + 0.1, "beep_happy", 0.3, "maru")
    M.at(T["go"] + 0.15, face=MFACE(90.0)); M.at(T["ge"] + 0.2, face=MFACE(180.0))    # 曲がる間は前（車の向き）を向く（v6：跳ねを大きくして 0.13 秒遅れた → 曲がる 0.25 秒前に）
    M.at(t_win, face=MFACE(270.0))                                                   # 止まったら左の窓の外へ
    # v6 の確認役：E65 で、夕日の逆光でまるロボが茶色く見え、白い球に見えなかった → 窓の外に弱い白い光（E65 の始めから。前のカットには当てない）
    ld_ = bpy.data.lights.new("fill6", "POINT"); ld_.color = (0.92, 0.96, 1.0); ld_.shadow_soft_size = 0.6
    lo_ = bpy.data.objects.new("fill6", ld_); bpy.context.scene.collection.objects.link(lo_); lo_.parent = cr; lo_.location = (1.0, 1.9, 1.35)
    t_f6 = wp("23-04", "まるロボ") - 0.4
    key(ld_, "energy", -100.0, 0.0, "CONSTANT"); key(ld_, "energy", t_f6, 60.0, "CONSTANT")
    M.gakkuri(wp("23-04", "がっくり") - 0.4, e("23-04") + 1.6)   # v6 の確認役：sigh・droop では、がっくりが見えなかった（画面の 2%）→ 大きく沈んで前へ倒れる
    # ---------------------------------------------------------------- 空の地図（3〜5章と同じ板・ふち・線）
    plate = plane(mat("skyplate", "#22355A", rough=1.0, alpha=0.7, emit=0.5), (-45.0, 70.0, SKY_H - 0.05), (310.0, 290.0))
    for (cx_, cy_, sx_, sy_) in ((-45.0, -75.0, 311.5, 1.5), (-45.0, 215.0, 311.5, 1.5), (-200.0, 70.0, 1.5, 291.5), (110.0, 70.0, 1.5, 291.5)):
        cube(glow_mat("plate_rim", "#9FDCFF", 2.0), (cx_, cy_, SKY_H), (sx_, sy_, 0.4))
    t0 = T_BEG - 1.0
    t_sp = wp("23-02", "つながった") - 0.3                     # 23-02 じわじわ広がる
    t_y3, t_r3 = wp("23-03", "黄色") - 0.15, wp("23-03", "赤") - 0.15
    t43 = s("24-03") + 0.4; t44 = s("24-04") + 0.4
    # 大通り（横 y=0）：右・左はすいている。24-03 で x −120〜−60 がつまり、交わる細い道へあふれる。24-04 で x=60 の細い道のつまりが大通りへ
    sky_line((-200.0, 0.0), (-120.0, 0.0), 6.0, [(t0, GREEN_C)], "av6a")
    sky_line((-120.0, 0.0), (-60.0, 0.0), 6.0, [(t0, GREEN_C), (t43, RED_C)], "av6b")
    sky_line((-60.0, 0.0), (-7.0, 0.0), 6.0, [(t0, YELLOW_C)], "av6c")
    sky_line((-7.0, 0.0), (35.0, 0.0), 6.0, [(t0, GREEN_C)], "av6d")
    seg_lines((35.0, 0.0), (110.0, 0.0), 8, lambda i, u: [(t0, GREEN_C), (t44 + 1.6 + 0.25 * abs(60.0 - (35.0 + 75.0 * u)) / 9.4, RED_C)] if abs(35.0 + 75.0 * u - 60.0) < 30 else [(t0, GREEN_C)], "av6e", w=6.0)
    sky_line((0.0, 3.0), (0.0, 200.0), 6.0, [(t0, RED_C)], "jam6")                       # 曲がった先の道（赤）
    # わき道（細い）：交差点から外へ 10 m ずつ、黄 → 赤（23-02）
    sides = [((-3.0, 60.0), (-60.0, 60.0)), ((3.0, 60.0), (60.0, 60.0)), ((-3.0, 120.0), (-60.0, 120.0)), ((3.0, 120.0), (60.0, 120.0)), ((3.0, Y_S), (60.0, Y_S))]
    for k, (a_, b_) in enumerate(sides):
        seg_lines(a_, b_, 6, lambda i, u, k=k: [(t0, GREEN_C), (t_sp + 0.15 * k + 0.55 * i, YELLOW_C), (t_sp + 0.15 * k + 0.55 * i + 1.1, RED_C)], "sd6_%d" % k)
    for k, (a_, b_) in enumerate(((( -60.0, 60.0), (-200.0, 60.0)), ((60.0, 60.0), (110.0, 60.0)), ((-60.0, 120.0), (-200.0, 120.0)), ((60.0, 120.0), (110.0, 120.0)), ((60.0, Y_S), (110.0, Y_S)))):
        sky_line(a_, b_, 3.0, [(t0, GREEN_C)], "sdo6_%d" % k)
    # おじさんの抜け道（y=Y_S、−x）：自分の点より後ろ（交差点の側）は 23-02 で、前は 23-03「黄色」「赤」で、点の前から先へ
    xo3 = side_state(t_y3)[0]
    def by_state(i, u):
        x_ = -3.0 + (-197.0) * u
        if x_ > xo3: return [(t0, GREEN_C), (t_sp + 0.55 * i, YELLOW_C), (t_sp + 0.55 * i + 1.1, RED_C)]
        dd = (xo3 - x_) / 197.0
        return [(t0, GREEN_C), (t_y3 + 0.5 * dd, YELLOW_C), (t_r3 + 0.5 * dd, RED_C)]
    seg_lines((-3.0, Y_S), (-200.0, Y_S), 20, by_state, "by6", w=4.0)
    sky_line((-180.0, -60.0), (-180.0, 200.0), 3.0, [(t0, GREEN_C)], "gx6_180", th=0.25)
    sky_line((-200.0, -60.0), (110.0, -60.0), 3.0, [(t0, GREEN_C)], "gy6m", th=0.25)
    # 24-03：大通り（−120〜−60）のつまりが、交わる細い道（x=−120・−60）へあふれる。24-04：細い道（x=60）のつまりが大通りへ
    for gx in (-120.0, -60.0):
        seg_lines((gx, 2.0), (gx, 58.0), 5, lambda i, u: [(t0, GREEN_C), (t43 + 1.4 + 0.45 * i, RED_C)], "ov6u%d" % gx, th=0.25)
        seg_lines((gx, -2.0), (gx, -58.0), 5, lambda i, u: [(t0, GREEN_C), (t43 + 1.4 + 0.45 * i, RED_C)], "ov6d%d" % gx, th=0.25)
        sky_line((gx, 62.0), (gx, 200.0), 3.0, [(t0, GREEN_C)], "ov6r%d" % gx, th=0.25); sky_line((gx, -62.0), (gx, -60.0), 3.0, [(t0, GREEN_C)], "ov6s%d" % gx, th=0.25)
        flow_dots([(gx, 0.0), (gx, 50.0)], t43 + 1.0, 2.2, name="fd6"); flow_dots([(gx, 0.0), (gx, -50.0)], t43 + 1.0, 2.2, name="fd6")
    sky_line((60.0, 3.0), (60.0, 58.0), 3.0, [(t0, GREEN_C), (t44, RED_C)], "ov6x", th=0.25)
    sky_line((60.0, 62.0), (60.0, 200.0), 3.0, [(t0, GREEN_C)], "ov6y", th=0.25); sky_line((60.0, -3.0), (60.0, -60.0), 3.0, [(t0, GREEN_C)], "ov6z", th=0.25)
    flow_dots([(60.0, 55.0), (60.0, 0.0), (35.0, 0.0)], t44 + 0.8, 2.4, name="fd6"); flow_dots([(60.0, 55.0), (60.0, 0.0), (100.0, 0.0)], t44 + 0.8, 2.4, name="fd6")
    ev(t_sp, "low_wind", 0.2, ""); ev(t_y3, "pop", 0.25, ""); ev(t_r3, "pop", 0.3, ""); ev(t43 + 1.0, "swish", 0.25, ""); ev(t44 + 0.8, "swish", 0.25, "")
    # ---------------------------------------------------------------- 網：交差点の白い光の点（24-02 で近い順に）・24-05 いっせいに明るく・24-06 抜け道と交わる道
    nm_ = glow_mat("node", "#FFFFFF", 6.0)
    XS_ = (-180.0, -120.0, -60.0, 0.0, 60.0); YS_ = (-60.0, 0.0, 60.0, 120.0)
    nodes = [(x_, y_) for x_ in XS_ for y_ in YS_] + [(0.0, Y_S), (-60.0, Y_S), (-120.0, Y_S), (-180.0, Y_S)]
    t_n = wp("24-02", "交差点") - 0.1; t_5 = wp("24-05", "つながった") - 0.2
    cxn, cyn = -45.0, 70.0
    for (x_, y_) in nodes:
        o_ = sphere(nm_, (x_, y_, SKY_H + 0.8), 2.4, seg=12); dl = math.hypot(x_ - cxn, y_ - cyn) / 160.0 * 1.6
        key(o_, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(o_, "scale", t_n + dl, (0.001,) * 3); key(o_, "scale", t_n + dl + 0.3, (1.0,) * 3)
        key(o_, "scale", t_5, (1.0,) * 3); key(o_, "scale", t_5 + 0.35, (1.6,) * 3); key(o_, "scale", t_5 + 0.9, (1.15,) * 3)
    for k in range(4): ev(t_n + 0.4 * k, "pop_s", 0.15, "")
    ev(t_5, "ping", 0.25, ""); ev(s("26-01") + 0.1, "ping", 0.25, "")
    # 24-05：網の線がいっせいに白く光る（細い光の線を重ねる）
    wl = glow_mat("netglow", "#E8F6FF", 3.0)
    for x_ in XS_:
        o_ = cube(wl, (x_, 70.0, SKY_H + 0.45), (0.9, 270.0, 0.2)); hide_key(o_, -100.0, True); hide_key(o_, t_5, False); hide_key(o_, s("24-06") + 0.2, True); hide_key(o_, s("26-01") - 0.05, False)
    for y_ in YS_ + (Y_S,):
        o_ = cube(wl, (-45.0, y_, SKY_H + 0.45), (310.0, 0.9, 0.2)); hide_key(o_, -100.0, True); hide_key(o_, t_5, False); hide_key(o_, s("24-06") + 0.2, True); hide_key(o_, s("26-01") - 0.05, False)
    # 24-06：抜け道（青緑）→「となりの道」（大通りの先の y=120）→「交わる道」（x=−60・−120）が順に光る
    hl = glow_mat("hl6", TEAL_C, 8.0); hlw = glow_mat("hl6w", "#F4FBFF", 6.0); t_6a, t_6b = wp("24-06", "となり") - 0.1, wp("24-06", "交わる") - 0.1
    # v6 の確認役：網の線が全部同じ明るさで、どの道を言っているか分からなかった → 地図を暗くして、言う道だけを太く光らせる（抜け道は青緑、ほかは白）
    def dimmer(t_a, t_b, nm):
        o_ = plane(mat(nm, "#0B1426", rough=1.0, alpha=0.72, emit=0.0), (-45.0, 70.0, SKY_H + 0.55), (312.0, 292.0)); hide_key(o_, -100.0, True); hide_key(o_, t_a, False); hide_key(o_, t_b, True)
    dimmer(s("24-06") + 0.1, s("24-07"), "dim6a")   # v6 の確認役 2 回目：e+0.4 で消え、次のカット（D67）までの 0.5 秒、暗くしていない地図がはさまった → 次のカットの始まりまで（D67 はすぱっと切りかえる）
    for (c_, sz_, ta_, m_) in (((-100.0, Y_S), (200.0, 3.4), s("24-06") + 0.1, hl), ((-100.0, 120.0), (200.0, 3.0), t_6a, hlw), ((-60.0, 140.0), (3.0, 160.0), t_6b, hlw), ((-120.0, 140.0), (3.0, 160.0), t_6b + 0.2, hlw)):
        o_ = cube(m_, (c_[0], c_[1], SKY_H + 0.9), (sz_[0], sz_[1], 0.3)); hide_key(o_, -100.0, True); hide_key(o_, ta_, False); hide_key(o_, s("24-07"), True)
    ev(t_6a, "pop", 0.25, ""); ev(t_6b, "pop", 0.25, "")
    # 25-02：これからの色の線：自分の点の前から先へ、色の線がのびて描かれていく（赤 → 黄 → 緑）
    # v6 の確認役：もとの赤い道のすぐ横の細い線で、前からの赤い道と見分けられなかった → 「この3つ」から地図を暗くし、抜け道の真上に太い線を、ペンの先の光とともに描く
    t_d = wp("25-02", "これから") - 0.1; xo = XS6
    dimmer(wp("25-02", "この3つ") - 0.1, s("26-01") - 0.05, "dim6b")
    pen = sphere(glow_mat("pen6", "#FFFFFF", 8.0), (xo - 2.0, Y_S, SKY_H + 1.6), 1.6, seg=16); hide_key(pen, -100.0, True); hide_key(pen, t_d, False)
    key(pen, "location", t_d, (xo - 2.0, Y_S, SKY_H + 1.6), "LINEAR")
    for i in range(14):
        x_ = xo - 4.0 - 9.0 * i; col = RED_C if i < 5 else (YELLOW_C if i < 9 else GREEN_C)
        o_ = cube(glow_mat("draw6_%s" % col, col, 7.0), (x_, Y_S, SKY_H + 1.2), (8.6, 3.6, 0.5)); hide_key(o_, -100.0, True); hide_key(o_, t_d + 0.16 * i, False)
    key(pen, "location", t_d + 0.16 * 13 + 0.1, (xo - 4.0 - 9.0 * 13 - 4.5, Y_S, SKY_H + 1.6), "LINEAR"); hide_key(pen, t_d + 0.16 * 13 + 0.6, True)
    ev(t_d, "swish", 0.25, "")
    # 町の網の点（動く白い点）と、地図の下の町
    pm = glow_mat("pt", "#FFFFFF", 5.0); rr = random.Random(66)
    for gx in (-180.0, -120.0, -60.0, 60.0):
        for j in range(4):
            v_ = rr.choice([8.0, 3.0, 0.8]); y_a = -60.0 + rr.uniform(0, 260.0); dr = rr.choice([-1, 1])
            o_ = sphere(pm, (gx, y_a, SKY_H), 0.9, seg=10)
            key(o_, "location", T_BEG, (gx, y_a, SKY_H), "LINEAR"); key(o_, "location", T_END, (gx, max(-60.0, min(200.0, y_a + dr * v_ * (T_END - T_BEG))), SKY_H), "LINEAR")
    for gy in (-60.0, 0.0, 60.0, 120.0):
        for j in range(4):
            v_ = rr.choice([8.0, 3.0, 0.8]); x_a = -200.0 + rr.uniform(0, 310.0); dr = rr.choice([-1, 1])
            o_ = sphere(pm, (x_a, gy, SKY_H), 0.9, seg=10)
            key(o_, "location", T_BEG, (x_a, gy, SKY_H), "LINEAR"); key(o_, "location", T_END, (max(-200.0, min(110.0, x_a + dr * v_ * (T_END - T_BEG))), gy, SKY_H), "LINEAR")
    rb = random.Random(11); bmats = [mat("blk%d" % i, c_, rough=0.9) for i, c_ in enumerate(("#C9B79C", "#B8A58A", "#D6C7AE", "#A99A84"))]
    for gx0 in (-200.0, -180.0, -120.0, -60.0, 0.0, 60.0):
        for gy0 in (-75.0, -60.0, 0.0, 60.0, 120.0, 180.0):
            for k_ in range(4):
                bx_ = gx0 + rb.uniform(10.0, 50.0); by_ = gy0 + rb.uniform(10.0, 50.0)
                if not (-200.0 < bx_ < 110.0 and -75.0 < by_ < 215.0): continue
                if abs(by_) < 45.0 or (abs(bx_) < 28.0 and by_ > 0.0) or abs(by_ - Y_S) < 22.0: continue
                w_, d_, h_ = rb.uniform(10.0, 20.0), rb.uniform(10.0, 20.0), rb.uniform(4.0, 11.0)
                cube(rb.choice(bmats), (bx_, by_, h_ / 2), (w_, d_, h_))
    # 札の印（overlays.py）
    track("side_in", empty((-30.0, Y_S, SKY_H)), 0.0); track("side_ahead", empty((XS6 - 30.0, Y_S, SKY_H)), 0.0)
    track("jam_side", empty((-60.0, 30.0, SKY_H)), 0.0); track("av_r", empty((95.0, 0.0, SKY_H)), 0.0)   # v6 の確認役 2 回目：「となりの道へ」が板のまん中に浮いた・24-04 でどれが細い道か大きな道か分からなかった → あふれる先の道に札の印
    track("net_mid", empty((-45.0, 90.0, SKY_H)), 0.0); track("av_jam", empty((-90.0, 0.0, SKY_H)), 0.0); track("gx60", empty((60.0, 30.0, SKY_H)), 0.0)
    track("hl_side", empty((-100.0, Y_S, SKY_H)), 0.0); track("hl_next", empty((-100.0, 120.0, SKY_H)), 0.0); track("hl_cross", empty((-60.0, 140.0, SKY_H)), 0.0)
    track("side_q", empty((XS6, Y_S, 1.5)), 0.0)
    STAGE["own_pt"] = lambda t: (side_state(t)[0], side_state(t)[1], SKY_H)


# ======================================================================== P：公園（25-03・25-04）。夕方の 2 車線の道 → 左の公園の入り口へ入って止まる
P_TURN_X = 20.0; P_STOP_Y = 22.0


def park_state(t):
    """おじさんの車（公園）：+x へ 8 m/秒 → x=P_TURN_X で左へ曲がる → 公園の中で止まる"""
    T0 = wp("25-03", "着いた") + 0.1 - 0.84 - 2.66; RT_ = 3.2; DT_ = 0.84; TB_ = 0.8   # v6 の確認役：「しばらく」の間にもう止まっていた。確認役 2 回目：止まり終わりが「着いた」の 1.5 秒あと。自分の点検：ゆっくり止める（2.2 秒の一様な減速）では、最後の 1 秒がほとんど動かず「しばらく」で止まって見えた → 曲がった速さ（6 m/秒）のまま進み、最後の 0.8 秒でブレーキ、「着いた」の 0.1 秒あとに止まる
    if t <= T0:
        v1 = (math.pi / 2 * RT_) / DT_; tau = T0 - t; tb = 1.5
        d_ = v1 * tau + (V_CAR - v1) / (2 * tb) * tau * tau if tau <= tb else v1 * tb + (V_CAR - v1) * tb / 2 + V_CAR * (tau - tb)
        return (P_TURN_X - RT_ - d_, LANE_Y, 0.0)
    if t <= T0 + DT_:
        u = (t - T0) / DT_; a = -90.0 + 90.0 * u
        return (P_TURN_X - RT_ + RT_ * math.cos(R(a)), LANE_Y + RT_ + RT_ * math.sin(R(a)), a + 90.0)
    y0_ = LANE_Y + RT_; D_ = P_STOP_Y - y0_; v_ = (math.pi / 2 * RT_) / DT_; tc_ = max(0.0, (D_ - v_ * TB_ / 2) / v_)
    tt = t - T0 - DT_
    d_ = v_ * tt if tt <= tc_ else (v_ * tc_ + v_ * min(tt - tc_, TB_) - v_ / (2 * TB_) * min(tt - tc_, TB_) ** 2)
    return (P_TURN_X, y0_ + min(D_, d_), 90.0)


def b_park(par):
    """25-03・25-04：公園に着く"""
    sky_evening()
    T_BEG = s("25-03") - 3.0; T_END = e("26-02") + 1.5   # 7章：26-02 も公園の車の中
    road_strip((-200.0, 120.0), 320.0, "x", gaps=[(+1, P_TURN_X - 3.6, P_TURN_X + 3.6)])
    cube(_m("ground_a", "#ADA69A", rough=0.9), (-40.0, 20.0, -0.06), (400.0, 200.0, 0.1))
    yo = ROAD_W / 2 + SIDEWALK + 0.3
    city_side(-200.0, 120.0, yo, -1, seed=71)
    city_side(-200.0, P_TURN_X - 22.0, yo, +1, seed=72); city_side(P_TURN_X + 22.0, 120.0, yo, +1, seed=73)
    # 公園：芝生・入り口の道と小さな駐車場・低い生け垣・木・街灯
    grass = noise_mat("park_grass", "#6FA35A", "#5E9150", 3.0, 0.95); hedge = noise_mat("hedge", "#3F7A3E", "#356B34", 4.0, 0.9)
    asph = noise_mat("park_asph", "#55585C", "#4A4D51", 9.0, 0.85)
    cube(grass, (P_TURN_X, yo + 24.0, 0.0), (44.0, 48.0, 0.08))
    cube(asph, (P_TURN_X, yo + 3.0, 0.045), (7.2, 6.4, 0.05)); cube(asph, (P_TURN_X, P_STOP_Y + 0.5, 0.045), (16.0, 12.0, 0.05))
    for k in range(4):
        cube(_m("lane_white", "#E8E8E4", rough=0.6), (P_TURN_X - 6.0 + 4.0 * k, P_STOP_Y + 0.5, 0.075), (0.12, 5.0, 0.01))
    for sg in (-1, 1):
        cube(hedge, (P_TURN_X + sg * 13.0, yo + 0.6, 0.45), (18.0, 1.0, 0.9))
        cube(_m("post", "#D8D2C6", rough=0.7), (P_TURN_X + sg * 3.9, yo + 0.6, 0.6), (0.5, 0.5, 1.2))
    rt = random.Random(9); trunk = _m("trunk", "#5A4632", rough=0.9); leaf = noise_mat("leaf", "#4E8A47", "#3E7339", 3.0, 0.9)
    for k in range(16):
        x_ = P_TURN_X + rt.uniform(-20.0, 20.0); y_ = yo + rt.uniform(10.0, 46.0)
        if abs(x_ - P_TURN_X) < 10.0 and y_ < P_STOP_Y + 9.0: continue
        h_ = rt.uniform(3.0, 4.5); cyl(trunk, (x_, y_, h_ / 2), 0.16, h_, verts=10); sphere(leaf, (x_, y_, h_ + 1.0), rt.uniform(1.6, 2.4), scale=(1, 1, 0.85), seg=14)
    traffic([(-LANE * 0.5, -1), (-LANE * 1.5, -1)], T_BEG, T_END, -200.0, 120.0, 9.0, 3.4, seed=74)
    traffic([(LANE * 0.5, +1)], T_BEG, T_END, -200.0, 120.0, 9.5, 4.2, seed=75)
    cr = car((0, 0, 0), 0.0, "#7CC6E8", interior=True, name="ojicar"); STAGE["car"] = cr; track("owncar", cr, 1.6); track("car", cr, 1.0)
    t = T_BEG
    while t <= T_END:
        x, y, h = park_state(t); key(cr, "location", t, (x, y, 0.0), "LINEAR"); key(cr, "rotation_euler", t, (0, 0, R(h)), "LINEAR"); t += 1.0 / 8
    bpy.ops.object.light_add(type='AREA', location=(0.1, 0.1, 1.45)); il = bpy.context.object; il.data.energy = 18.0; il.data.size = 0.9
    bpy.ops.object.light_add(type='AREA', location=(-0.95, 0.0, 1.35), rotation=(0, R(-80), 0)); il2 = bpy.context.object; il2.data.energy = 45.0; il2.data.size = 1.0
    il2.data.color = (1.0, 0.92, 0.82); il2.parent = cr; il.data.color = (1.0, 0.93, 0.85); il.parent = cr
    p_, head = ojisan(cr)
    ph, scr = phone_on_holder(cr, [(0.0, os.path.join(TEX, "ph_map_eta.png"))]); track("phone", ph, 0.0)
    T0 = wp("25-03", "公園") - 1.6
    ev(T0 + 0.1, "turn", 0.25, "car"); ev(T0 + 1.1 + 1.4, "brake", 0.25, "car")
    lp = (PASS[0] + 0.02, PASS[1], BOOST)
    def park_point(t, lp_):
        x, y, h = park_state(t); c_, s_ = math.cos(R(h)), math.sin(R(h))
        return (x + lp_[0] * c_ - lp_[1] * s_, y + lp_[0] * s_ + lp_[1] * c_, lp_[2])
    t_win = s("25-04") - 1.2
    def win_p(t):
        u = min(1.0, max(0.0, (t - t_win) / 1.0)); return 0.46 * (u * u * (3 - 2 * u))
    def cptp(t):
        ex = win_p(t); return park_point(t, (lp[0] + ex * 0.75, lp[1] + ex, lp[2]))
    p0 = cptp(T_BEG)
    M = MaruR(p0, face=MFACE(0.0), s=MS); track("maru", M.body, 0.28); track("maru_top", M.body, 0.34)
    M.sim0 = T_BEG - 1.0
    M.carry(T_BEG, T_END, lambda t, p0=p0: tuple(a - b for a, b in zip(cptp(t), p0)))
    M.at(T0 + 1.4, face=MFACE(90.0)); M.at(t_win, face=MFACE(180.0))
    # v6 の確認役 2 回目：夕方の光で、まるロボの白い体が茶色く見えた → 23-04 と同じ、窓の外の弱い白い光（25-04 のカットから）
    lp_ = bpy.data.lights.new("fill7", "POINT"); lp_.color = (0.92, 0.96, 1.0); lp_.shadow_soft_size = 0.6
    lq_ = bpy.data.objects.new("fill7", lp_); bpy.context.scene.collection.objects.link(lq_); lq_.parent = cr; lq_.location = (1.0, 1.9, 1.35)
    key(lp_, "energy", -100.0, 0.0, "CONSTANT"); key(lp_, "energy", s("25-04") - 0.1, 60.0, "CONSTANT")
    M.nodbig(wp("25-04", "うんうん") - 0.1, n=2)
    ev(wp("25-04", "うんうん"), "beep_happy", 0.3, "maru")   # v8 の点検：v6 から説明書きの中に入っていて、鳴っていなかった（表の 25-04「うれしい電子音」）
    M.tiltq(wp("26-02", "苦手") - 0.2, deg=24.0, hold=1.4)   # 7章 26-02：「苦手」で首をはっきりかしげる   # v6 の確認役：ライブラリの nod は画面の 0.7% しか動かず、うなずきが見えなかった


# ======================================================================== E：7章の夜の山道（26-03〜27-05）。おじさんの車だけが走る・空の地図に点 1 つ・工事と知らせ
NY = LANE * 0.5               # おじさんの車の車線（+x へ走る。左側）


def _night_v():
    """おじさんの車の速さの表 [(時刻, m/秒)]（その間はまっすぐ変える）"""
    t_y = wp("26-06", "ゆっくり"); t_k = wp("27-02", "工事")
    t_st = s("27-04") - 0.6; t_go = e("27-05") + 0.6
    return [(s("26-03") - 3.0, 12.0), (t_y - 0.3, 12.0), (t_y + 1.2, 4.0), (e("26-06"), 4.0), (s("26-07") + 1.2, 10.0),
            (t_k + 0.4, 10.0), (t_k + 1.8, 3.0), (t_st - 1.0, 3.0), (t_st, 0.0), (t_go, 0.0), (t_go + 2.0, 5.0), (e("27-05") + 4.0, 7.0)]


_NX = {}


def night_x(t):
    """おじさんの車の x（速さの表を足し合わせる）"""
    if not _NX:
        V = _night_v(); dt = 1.0 / 32; tt = V[0][0]; x = -260.0; L = []
        while tt <= V[-1][0] + 10.0:
            v = V[-1][1]
            for (a, va), (b, vb) in zip(V, V[1:]):
                if a <= tt <= b: v = va + (vb - va) * (tt - a) / max(1e-6, b - a); break
            L.append((tt, x)); x += v * dt; tt += dt
        _NX["L"] = L
    L = _NX["L"]
    if t <= L[0][0]: return L[0][1] + 12.0 * (t - L[0][0])
    u = (t - L[0][0]) * 32; i = min(len(L) - 2, int(u)); w_ = min(1.0, max(0.0, u - i))
    return L[i][1] + (L[i + 1][1] - L[i][1]) * w_   # v7 のコメント：1/32 秒の階段のままだと、車とまるロボの位置が別々の時刻で段になり、車の中でまるロボが前後へずれた → 間をつなぐ


def night_geo():
    """工事の所（コーンの先頭の x）と、よける時刻"""
    t_st = s("27-04") - 0.6
    xc = night_x(t_st) + 14.0
    return dict(xc=xc, t_k=wp("27-02", "工事"), t_go=e("27-05") + 0.6)   # v7 の点検：27-05 の途中で走り出し、車について動くカメラ（E79b）が矢印板を通り抜けた → 言い終わってから走り出す


def night_y(t):
    """車線：止まったあと、右の車線へよけて、コーンを過ぎたら戻る"""
    G = night_geo(); x = night_x(t)
    t1 = G["t_go"] + 0.4
    if t <= t1: return NY
    u = min(1.0, (t - t1) / 2.0); u = u * u * (3 - 2 * u)
    y = NY + (-NY - NY) * u
    if x > G["xc"] + 14.0:
        # 戻る（コーンの先 14 m から 20 m かけて）
        w = min(1.0, (x - G["xc"] - 14.0) / 20.0); w = w * w * (3 - 2 * w); y = y + (NY - y) * w
    return y


def night_state(t):
    y0 = night_y(t); y1 = night_y(t + 0.25); x0 = night_x(t); x1 = night_x(t + 0.25)
    h = math.degrees(math.atan2(y1 - y0, max(0.05, x1 - x0))) if x1 - x0 > 0.02 else 0.0
    return (x0, y0, h)


def night_point(t, lp):
    x, y, h = night_state(t); c_, s_ = math.cos(R(h)), math.sin(R(h))
    return (x + lp[0] * c_ - lp[1] * s_, y + lp[0] * s_ + lp[1] * c_, lp[2] if len(lp) > 2 else 0.0)


def b_night(par):
    T_BEG = s("26-03") - 3.0; T_END = e("27-05") + 3.0
    G = night_geo(); XC = G["xc"]
    world("#1A2A4A", 0.45)   # 試しの絵：暗すぎて山も道も見えなかった → 空と月を明るく
    bpy.ops.object.light_add(type='SUN', rotation=(R(55), 0, R(150))); mo = bpy.context.object
    mo.data.energy = 1.1; mo.data.color = srgb("#9FB6E8")[:3]; mo.data.angle = R(2)
    # 道（2 車線・まん中の黄色の線・両はしの白い線）・路肩・ガードレール
    asph = noise_mat("n_asph", "#3A3D42", "#33363A", 9.0, 0.85)
    cube(asph, (100.0, 0.0, -0.03), (900.0, 2 * LANE + 1.0, 0.06))
    cube(_m("lane_yellow", "#E9C040", rough=0.6), (100.0, 0.0, 0.002), (900.0, 0.15, 0.01))
    for sg in (-1, 1): cube(_m("lane_white", "#E8E8E4", rough=0.6), (100.0, sg * (LANE + 0.25), 0.002), (900.0, 0.12, 0.01))
    gm = _m("grail", "#C9CDD2", rough=0.4, metal=0.3); gp = _m("gpost", "#8E949A", rough=0.5)
    for sg in (-1, 1):
        cube(gm, (100.0, sg * (LANE + 1.3), 0.62), (900.0, 0.05, 0.3))
        u = -340.0
        while u < 540.0: cyl(gp, (u, sg * (LANE + 1.35), 0.32), 0.05, 0.64, verts=8); u += 4.0
        cube(noise_mat("n_bank%d" % sg, "#2C3B2E", "#25332A", 1.0, 0.95), (100.0, sg * 14.0, -0.15), (900.0, 20.0, 0.3))
    # 山（暗い円すい）と木
    rm = random.Random(707); mm_ = noise_mat("n_mount", "#2E4A44", "#27403B", 0.02, 0.95)
    for k in range(26):
        sg = 1 if k % 2 == 0 else -1; x_ = -360.0 + 38.0 * k + rm.uniform(-10.0, 10.0)
        r_ = rm.uniform(45.0, 80.0); h_ = rm.uniform(40.0, 75.0)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r_, depth=h_, location=(x_, sg * (r_ + rm.uniform(40.0, 65.0)), h_ / 2 - 3.0))   # 試しの絵：山が空の地図の板（18 m）を突き抜けて黒いかたまりに見えた → 道から遠く（板は ±50 m）
        c_ = bpy.context.object; c_.data.materials.append(mm_)
    trunk = _m("n_trunk", "#2E241A", rough=0.9); leaf = noise_mat("n_leaf", "#1F3A28", "#1A3122", 3.0, 0.9)
    for k in range(150):
        sg = 1 if k % 2 == 0 else -1; x_ = -340.0 + 5.8 * k + rm.uniform(-2.0, 2.0); y_ = sg * rm.uniform(6.5, 22.0)
        h_ = rm.uniform(3.0, 6.0)
        if y_ < 0 and XC - 45.0 < x_ < XC + 25.0: continue      # E78（道の右の上から）で、工事の所の車が木に隠れないように
        if y_ > 0 and CLIPNAME in ("E72", "E73"): continue      # v7：道の真横（左）からのカットで、手前の木が車と光の線を隠した
        cyl(trunk, (x_, y_, h_ * 0.3), 0.18, h_ * 0.6, verts=8)
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=rm.uniform(1.4, 2.2), depth=h_, location=(x_, y_, h_ * 0.75)); bpy.context.object.data.materials.append(leaf)
    # v7 の確認役：板より下から写すと、空の地図の線が空へのびる光の帯・探照灯に見えた → 下から写すカットでは空の地図を出さない（点と知らせの印だけ）。上から写すカットでは、板の下に透ける矢印板の光を出さない
    LOWCUT = CLIPNAME in ("E70", "E71", "E72m", "E74b", "E75", "E76", "E76b", "E78", "E79b")   # E72・E73 は道の真横の低い所から（線が横の帯に見え、空の地図と分かる）
    _before_map = set(bpy.data.objects)
    # 空の地図（3〜6章と同じ紺の板と水色のふち）：山道 1 本と交わる細い道 3 本。手がかりがないので全部灰色
    plate = plane(mat("skyplate", "#22355A", rough=1.0, alpha=0.7, emit=0.5), (100.0, 0.0, SKY_H - 0.05), (820.0, 100.0))
    em_ = glow_mat("skyedge", "#7FD3FF", 2.0)
    for sg in (-1, 1):
        cube(em_, (100.0, sg * 50.0, SKY_H), (820.0, 0.8, 0.3)); cube(em_, (100.0 + sg * 410.0, 0.0, SKY_H), (0.8, 100.0, 0.3))
    sky_line((-310.0, 0.0), (XC - 24.0, 0.0), 3.0, [(0.0, SKY_NEUTRAL)], "nmain_a")
    sky_line((XC + 24.0, 0.0), (510.0, 0.0), 3.0, [(0.0, SKY_NEUTRAL)], "nmain_b")
    t_y3 = e("27-03") - 0.9; t_r3 = e("27-03") - 0.2
    sky_line((XC - 24.0, 0.0), (XC + 24.0, 0.0), 3.0, [(0.0, SKY_NEUTRAL), (t_y3, YELLOW_C), (t_r3, RED_C)], "nwork")
    ev(t_y3, "pop", 0.2, ""); ev(t_r3, "pop", 0.25, "")
    for (x_, y0_, y1_) in ((-150.0, 0.0, 49.0), (60.0, -49.0, 0.0), (260.0, 0.0, 49.0), (420.0, -49.0, 0.0)):
        sky_line((x_, y0_), (x_, y1_), 2.2, [(0.0, SKY_NEUTRAL)], "nside%d" % int(x_))
    if LOWCUT:
        for o_ in list(set(bpy.data.objects) - _before_map): bpy.data.objects.remove(o_, do_unlink=True)
    track("nsky_work", empty((XC, 0.0, SKY_H)), 0.0); track("nsky_noentry", empty((XC + 70.0, 0.0, SKY_H)), 0.0)
    track("nsky_mid", empty((night_x(s("26-07")) + 60.0, 0.0, SKY_H)), 0.0)
    # 工事：コーン 5 本と、点滅する矢印板（字なし）。「工事」でぽんと出る
    t_k = G["t_k"]; cm_ = _m("cone_o", "#F07A22", rough=0.5); cw_ = _m("cone_w", "#F4F4F0", rough=0.5)
    for k in range(5):
        x_ = XC - 2.0 + 3.0 * k; y_ = NY + 0.4 - 0.35 * k * 0
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.24, radius2=0.03, depth=0.75, location=(x_, NY - 0.2 + 0.25 * k, 0.375)); co = bpy.context.object; co.data.materials.append(cm_)
        cyl(cw_, (0, 0, 0.05), 0.15, 0.1, parent=co, verts=12)
        pop_in(co, t_k + 0.06 * k, 1.0, 0.2)
    bd = cube(_m("aboard", "#141518", rough=0.95), (XC + 14.0, NY, 1.25), (0.12, 2.6, 1.5)); hide_key(bd, -100.0, True); hide_key(bd, t_k + 0.3, False)   # v7 の確認役：六角形の光のかたまりに見えた。pop_in が箱の大きさ（scale）を 1 にして、細い矢じりが 2 m の箱になっていた（SKILL ⑫）→ 見える・見えないで出す
    cyl(_m("aboard", "#2A2C30"), (XC + 14.0, NY, 0.3), 0.06, 0.6, verts=8)
    arw = []
    for k in range(0 if CLIPNAME in ("E73", "E74", "E77", "E78b", "E79") else 3):   # 右へよける矢じり 3 つ（＞ の形。黄色に光る。0.5 秒おきに点く・消える）。v7 の確認役：四角を 45° 回した矢じりは六角形の光に見え、工事と分からなかった → 細い棒 2 本の ＞
        for sg_ in (1, -1):
            a_ = cube(mat("arrow_y2", "#FFC21A", rough=0.5, emit=0.35), (XC + 13.92, NY + 0.75 - 0.75 * k - 0.15, 1.25 + sg_ * 0.18), (0.02, 0.5, 0.11), parent=None); a_.rotation_euler = (R(sg_ * 45.0), 0, 0)
            hide_key(a_, -100.0, True); hide_key(a_, t_k + 0.3, False); arw.append(a_)
            tt = t_k + 0.6
            while tt < T_END:
                hide_key(a_, tt, True); hide_key(a_, tt + 0.25, False); tt += 0.5
    track("work", bd, 0.5)
    lw_ = bpy.data.lights.new("work_l", "POINT"); lw_.color = srgb("#FFD27A")[:3]; lw_.shadow_soft_size = 0.5
    lwo = bpy.data.objects.new("work_l", lw_); bpy.context.scene.collection.objects.link(lwo); lwo.location = (XC + 16.0, NY - 3.0, 2.2)
    key(lw_, "energy", -100.0, 0.0, "CONSTANT"); key(lw_, "energy", t_k + 0.3, 0.0, "CONSTANT"); key(lw_, "energy", s("27-05") + 1.5, 0.0, "CONSTANT")   # 試しの絵：350 では、止まった車の窓のまるロボが赤っぽく見えた。よけて横を通るとき（27-05 の終わり）も赤くなった → 消す
    ev(t_k, "pop", 0.3, ""); ev(t_k + 0.35, "ping", 0.2, "")
    # 夜の音（虫の声）：夜の山道の文の頭ごとに小さく
    pass   # 夜の虫の声は overlays の sfx_list で流す（v7 の確認役：文の頭だけでは切れた所が無音。カットの記録に入れると、直すたびに描き直しになる）
    for id_ in ("26-03", "26-04", "27-01"): ev(s(id_) + 0.1, "drive", 0.18, "")                              # 車の走る音（表）
    for k_ in range(4): ev(wp("27-03", "少し") - 0.3 + 0.5 * k_, "tick", 0.15, "")
    # 向かいの車（27-04）：工事の所を先に通ってきた白い車。人は映さない（窓は暗いガラス）。屋根から黄色の知らせの印が空へ
    t_n = wp("27-04", "知らせ") - 1.2; vv = 10.0   # v7 の確認役：札がひし形から跳んだ → 上から見るカット（E78b）を「知らせ」の前に替え、印は早めに上がり始める
    oc_x = (lambda t_: XC + 5.0 - vv * (t_ - t_n))          # 「知らせ」の少し前に工事の所を通り、止まって待つおじさんの車のとなりを過ぎる
    oc = car_fast((0, 0, 0), 180.0, "#EDEDED", name="oncoming")
    t = T_BEG
    while t <= T_END:
        key(oc, "location", t, (oc_x(t), -NY, 0.0), "LINEAR"); t += 0.5
    for sg in (-1, 1): sphere(glow_mat("oc_hl", "#FFF6DA", 8.0), (2.2, sg * 0.6, 0.72), 0.12, parent=oc, seg=10)
    track("oncoming", oc, 1.6)
    nm_ = glow_mat("notice", "#FFC21A", 6.0)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.4, depth=2.0, location=(0, 0, 0)); nt = bpy.context.object; nt.data.materials.append(nm_)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=1.4, depth=2.0, location=(0, 0, -2.0), rotation=(R(180), 0, 0)); nb = bpy.context.object; nb.data.materials.append(nm_); nb.parent = nt
    hide_key(nt, -100.0, True); hide_key(nt, t_n, False); hide_key(nt, e("27-05") + 0.5, True)
    p_up0 = (lambda t_: (oc_x(t_), -NY, 2.0))
    key(nt, "location", t_n, p_up0(t_n)); key(nt, "location", t_n + 1.4, (XC + 4.0, 0.0, SKY_H - 2.0)); key(nt, "location", t_n + 2.7, (XC + 4.0, 0.0, SKY_H + 4.0))   # v7 の確認役 2 回目：上からのカットで急に線の上に出た → 板の下まで上がり、上からのカットに替わってから板を抜けて上へ
    key(nt, "scale", t_n, (0.15, 0.15, 0.15)); key(nt, "scale", t_n + 0.4, (0.6, 0.6, 0.6)); key(nt, "scale", t_n + 2.7, (2.4, 2.4, 2.4))   # v7 の点検：空の地図の上から見ると小さくて分からなかった → 2 倍
    key(nt, "scale", wp("27-05", "ここで") - 0.2, (2.4, 2.4, 2.4)); key(nt, "scale", wp("27-05", "ここで") + 0.1, (0.001, 0.001, 0.001), "CONSTANT")
    track("notice", nt, 0.0); ev(t_n, "swish", 0.25, "")
    # おじさんの車（前の明かり：道を照らす 2 つのスポット）
    cr = car((0, 0, 0), 0.0, "#7CC6E8", interior=True, name="ojicar"); STAGE["car"] = cr; track("owncar", cr, 1.6); track("car", cr, 1.0)
    t = T_BEG
    while t <= T_END:
        x, y, h = night_state(t); key(cr, "location", t, (x, y, 0.0), "LINEAR"); key(cr, "rotation_euler", t, (0, 0, R(h)), "LINEAR"); t += 1.0 / 8
    for sg in (-1, 1):
        bpy.ops.object.light_add(type='SPOT', location=(2.25, sg * 0.6, 0.75), rotation=(0, R(-84), 0)); sp_ = bpy.context.object
        sp_.data.energy = 9000.0; sp_.data.spot_size = R(48); sp_.data.spot_blend = 0.5; sp_.data.color = srgb("#FFF1D0")[:3]; sp_.parent = cr
    for sg in (-1, 1): sphere(glow_mat("own_hl", "#FFF6DA", 10.0), (CAR_L / 2 - 0.02, sg * 0.6, 0.72), 0.1, scale=(0.4, 1.2, 0.8), parent=cr, seg=12)
    bpy.ops.object.light_add(type='AREA', location=(0.1, 0.1, 1.45)); il = bpy.context.object; il.data.energy = 14.0; il.data.size = 0.9
    il.data.color = (1.0, 0.93, 0.85); il.parent = cr
    lf = bpy.data.lights.new("fill_n", "POINT"); lf.color = (0.9, 0.95, 1.0); lf.energy = 40.0; lf.shadow_soft_size = 0.6
    lo = bpy.data.objects.new("fill_n", lf); bpy.context.scene.collection.objects.link(lo); lo.parent = cr; lo.location = (1.0, 1.9, 1.35)
    p_, head = ojisan(cr)
    ph, scr = phone_on_holder(cr, [(0.0, os.path.join(TEX, "ph_map_q.png"))]); track("phone", ph, 0.0)
    op = sphere(glow_mat("pt_own", TEAL_C, 6.0), (0.0, 0.0, SKY_H), 0.05, seg=16, parent=cr); op.scale = (45.0, 45.0, 45.0); track("ownpt", op, 0.0)
    b_ = cyl(glow_mat("pt_beam", "#FFFFFF", 1.2), (0.0, 0.0, 1.5 + (SKY_H - 1.5) / 2), 0.05, SKY_H - 1.5, parent=cr, verts=6)
    if LOWCUT: op.hide_render = True; b_.hide_render = True   # v7 の確認役：26-03 の空のはしの青白い丸が何か分からなかった → 下からのカットでは、点を言う 26-05 だけ
    hide_key(b_, -100.0, True); hide_key(b_, wp("26-05", "点") - 0.2, False); hide_key(b_, e("26-06") + 0.4, True)   # v7：26-06「この1台が」でも、車と点を結ぶ（26-05 の終わりで消すと、どの車の点か分からなかった）
    ev(wp("26-05", "点") - 0.1, "ping", 0.25, "")
    ev(t_k + 0.5, "brake", 0.3, "car")
    # まるロボ：助手席 → 26-04 から窓のふち（外を見る）。26-05 見上げる・26-07 しょんぼり・27-02「！」・27-05 ほっとする
    lp = (PASS[0] + 0.02 + float(os.environ.get("NIGHT_X0", "0.10")), PASS[1], BOOST)
    t_win = s("26-04") - 0.8
    def win_n(t):
        u = min(1.0, max(0.0, (t - t_win) / 1.0)); return u * u * (3 - 2 * u)
    WY_ = float(os.environ.get("NIGHT_WY", "0.10"))   # v7 のコメント「まるロボの顔貫通してる」：窓のふち（0.30）では窓の柱が顔を通った → 窓へは 0.10
    # v7 のコメント「まるロボ貫通してる」：車の中のまるロボが、カットごとに前後へ 0.3 m ずれて、座席の背・前の台・窓の柱に入った。
    #   原因は、速く走る車とまるロボのキーがコマに丸まること・車の位置の表が 1/32 秒の階段だったこと（どちらも直した）。
    #   体のまん中を、窓の柱（x 0.02）・座席の背（x −0.09 より前）・前の台（x 0.71 より後ろ）から離れた x 0.27 に置く（hitcheck を車を相手に全部のカットで 0）
    def dx_(t): return 0.10
    def cptn(t):
        ex = win_n(t); return night_point(t, (PASS[0] + 0.02 + dx_(t), lp[1] + ex * WY_, lp[2]))
    p0 = cptn(T_BEG)
    M = MaruR(p0, face=MFACE(0.0), s=MS); track("maru", M.body, 0.28); track("maru_top", M.body, 0.34)
    M.sim0 = T_BEG - 1.0   # v7 のコメント：カットごとに計算の始まりがちがうと、足踏みの位置がずれて替わり目で跳んだ
    M.carry(T_BEG, T_END, lambda t, p0=p0: tuple(a - b for a, b in zip(cptn(t), p0)))
    M.at(t_win, face=MFACE(90.0))
    M.lookup(wp("26-05", "空") - 0.3, e("26-05") + 0.2)
    M.antlean(T_BEG, T_END, 40.0)   # v7 のコメント：車の中でアンテナが屋根を突き抜けた → 夜の山道の間ずっと後ろへ倒す
    M.gakkuri(wp("26-07", "少なく") - 0.3, e("26-07") + 0.6, lift=-0.02, pitch=34.0);   # v7 のコメント「まるロボ貫通してる」：沈むと体がドアに入った → 沈まずに前へ倒れる ev(wp("26-07", "少なく") - 0.1, "sigh", 0.35, "maru")   # v7 の確認役：空の地図の引きが 1.3 秒しかなかった → 寄りとしょんぼりを「少なく」に。表の「ピュ〜」を鳴らす
    M.at(s("27-01") + 0.3, face=MFACE(30.0))
    M.surprise_s(wp("27-02", "どう") - 0.05)   # v7 のコメント：車の中で跳ぶと屋根・座席に入る → 跳ばない驚き   # v7 の確認役：驚く音の前に「？」の音も鳴った → 外す   # 広い絵（E76）の間に驚くと見えない → 寄り（E76b）に替わってから
    M.at(s("27-05") - 0.4, face=MFACE(80.0))
    M.lookup(s("27-05") - 0.2, wp("27-05", "そんな") - 0.3)
    M.relief(wp("27-05", "出る") - 0.2, sink=0.02);   # v7 のコメント：沈むとドアに入る ev(wp("27-05", "出る"), "beep_happy", 0.25, "maru")
    STAGE["night"] = True


# ======================================================================== カット
# ======================================================================== K：8章（29-01〜30-04）。その日の夜の町（碁盤の目）と空の地図。まるロボは角の建物の屋上
K_XS = (-120.0, -60.0, 0.0, 60.0, 120.0)      # 縦の道（y 方向にのびる）の x
K_YS = (-60.0, 0.0, 60.0, 120.0)              # 横の道（x 方向にのびる）の y
K_RW = 10.0                                   # 道のはば
K_X0, K_X1, K_Y0, K_Y1 = -150.0, 150.0, -90.0, 150.0
K_ROOF = 12.0                                 # まるロボの建物の屋上の高さ（建物は全部 12 m まで。空の地図 18 m・カメラ 15〜16.5 m の間をあける：SKILL ㉓）
K_MARU = (-9.0, 9.0, K_ROOF)                  # まるロボの立つ所（大通り y=0 と縦の道 x=0 の角の建物の、角から 2 m）
K_Z = 30.0                                    # この舞台の空の地図の高さ（試しの絵：18 m では屋上のすぐ上で線が太い白い帯に、40 m では大通りから点が画面の上へ抜けた → 屋上から 18 m 上）


def k_jam(x, y):
    """こんでいる所：まん中の縦の道（x=0）の北半分"""
    return abs(x) < 1.0 and y > 8.0


def b_end(par):
    T_BEG = s("29-01") - 2.0; T_END = e("30-04") + 5.0
    world("#22355E", 0.8)                                                          # 試しの絵：7章の夜の明るさでは、町もまるロボも暗い紺のかたまりだった → 空を明るく
    bpy.ops.object.light_add(type='SUN', rotation=(R(55), 0, R(150))); mo = bpy.context.object
    mo.data.energy = 2.2; mo.data.color = srgb("#9FB6E8")[:3]; mo.data.angle = R(2)
    # ---------------------------------------------------------------- 地面・道
    cube(_m("k_ground", "#2B2F36", rough=0.95), ((K_X0 + K_X1) / 2, (K_Y0 + K_Y1) / 2, -0.08), (K_X1 - K_X0 + 260.0, K_Y1 - K_Y0 + 260.0, 0.1))
    asph = noise_mat("k_asph", "#3A3D42", "#33363A", 9.0, 0.85); lane = _m("k_lane", "#BFC3C8", rough=0.6)
    for x_ in K_XS:
        cube(asph, (x_, (K_Y0 + K_Y1) / 2, -0.02), (K_RW, K_Y1 - K_Y0 + 60.0, 0.06)); cube(lane, (x_, (K_Y0 + K_Y1) / 2, 0.012), (0.15, K_Y1 - K_Y0 + 60.0, 0.01))
    for y_ in K_YS:
        cube(asph, ((K_X0 + K_X1) / 2, y_, -0.019), (K_X1 - K_X0 + 60.0, K_RW, 0.06)); cube(lane, ((K_X0 + K_X1) / 2, y_, 0.013), (K_X1 - K_X0 + 60.0, 0.15, 0.01))
    # ---------------------------------------------------------------- 建物：暗い紺の箱と、階ごとの窓の帯（暖かい色にうすく光る）
    rb = random.Random(808); bm = [mat("k_blk%d" % i, c_, rough=0.9) for i, c_ in enumerate(("#4A5670", "#52607A", "#44506A", "#5A6680"))]
    wm = glow_mat("k_win", "#FFD9A0", 2.2); wm2 = glow_mat("k_win2", "#CFE4FF", 1.5)
    xe = (K_X0 - 30.0,) + K_XS + (K_X1 + 30.0,); ye = (K_Y0 - 30.0,) + K_YS + (K_Y1 + 30.0,)
    def bld(cx, cy, w_, d_, h_, seed_):
        cube(bm[seed_ % 4], (cx, cy, h_ / 2), (w_, d_, h_))
        r_ = random.Random(seed_); z_ = 2.2
        while z_ < h_ - 1.2:
            if r_.random() < 0.65: cube(wm if r_.random() < 0.75 else wm2, (cx, cy, z_), (w_ + 0.06, d_ + 0.06, 0.55))
            z_ += 3.0
    for a_, b_ in zip(xe, xe[1:]):
        for c_, d__ in zip(ye, ye[1:]):
            bx0, bx1, by0, by1 = a_ + K_RW / 2 + 2.0, b_ - K_RW / 2 - 2.0, c_ + K_RW / 2 + 2.0, d__ - K_RW / 2 - 2.0
            if bx1 - bx0 < 8 or by1 - by0 < 8: continue
            mine = (bx0 < K_MARU[0] < bx1 and by0 < K_MARU[1] < by1)
            for kx in range(2):
                for ky in range(2):
                    x0_, x1_ = bx0 + (bx1 - bx0) * kx / 2 + 1.0, bx0 + (bx1 - bx0) * (kx + 1) / 2 - 1.0
                    y0_, y1_ = by0 + (by1 - by0) * ky / 2 + 1.0, by0 + (by1 - by0) * (ky + 1) / 2 - 1.0
                    if mine and kx == 1 and ky == 0: continue                      # まるロボの建物は別に作る
                    h_ = rb.uniform(5.0, 11.5) if not mine else rb.uniform(5.0, 9.0)   # まるロボのまわりは低く（見上げる空の地図を隠さない）
                    bld((x0_ + x1_) / 2, (y0_ + y1_) / 2, x1_ - x0_, y1_ - y0_, h_, rb.randint(0, 9999))
    # まるロボの建物（角。屋上に低い手すり）
    mx0, mx1, my0, my1 = -28.0, -7.0, 7.0, 28.0
    bld((mx0 + mx1) / 2, (my0 + my1) / 2, mx1 - mx0, my1 - my0, K_ROOF, 4242)
    rail = _m("k_rail", "#8E9AAA", rough=0.4, metal=0.4)
    for (cx_, cy_, sx_, sy_) in (((mx0 + mx1) / 2, my0 + 0.1, mx1 - mx0, 0.15), ((mx0 + mx1) / 2, my1 - 0.1, mx1 - mx0, 0.15), (mx0 + 0.1, (my0 + my1) / 2, 0.15, my1 - my0), (mx1 - 0.1, (my0 + my1) / 2, 0.15, my1 - my0)):
        cube(rail, (cx_, cy_, K_ROOF + 0.45), (sx_, sy_, 0.08))
    for u_ in range(int(mx0) + 1, int(mx1), 2):
        for y_ in (my0 + 0.1, my1 - 0.1): cube(rail, (u_, y_, K_ROOF + 0.22), (0.06, 0.06, 0.45))
    for v_ in range(int(my0) + 1, int(my1), 2):
        for x_ in (mx0 + 0.1, mx1 - 0.1): cube(rail, (x_, v_, K_ROOF + 0.22), (0.06, 0.06, 0.45))
    bpy.ops.object.light_add(type='POINT', location=(K_MARU[0] - 3.0, K_MARU[1] + 3.0, K_ROOF + 2.4)); fl = bpy.context.object
    fl.data.energy = 900.0; fl.data.color = (0.85, 0.92, 1.0); fl.data.shadow_soft_size = 1.5   # 屋上のまるロボに弱い白い光（夜でも白い球に見える）
    # ---------------------------------------------------------------- 車：全部の道を流れる（こんでいる所はのろのろ）
    PTS = []
    def flow(axis, pos, a, b, v, gap, seed):
        return traffic([(pos - 1.6, +1), (pos + 1.6, -1)], T_BEG - 30.0, T_END, a, b, v, gap, seed=seed, axis=axis)
    cars = []
    for k_, y_ in enumerate(K_YS): cars += flow("x", y_, K_X0 - 20.0, K_X1 + 20.0, 7.0, 5.5, 820 + k_)
    for k_, x_ in enumerate(K_XS):
        if x_ == 0.0:
            cars += flow("y", x_, K_Y0 - 20.0, 8.0, 7.0, 5.5, 840)                    # 南半分はすいている
        else:
            cars += flow("y", x_, K_Y0 - 20.0, K_Y1 + 20.0, 6.0, 6.0, 850 + k_)
    # こんでいる列（x=0 の北半分）：ぎっしり並び、1 m/秒でのろのろ
    jam = []
    for k in range(22):
        for (lx, dr) in ((-1.6, +1), (1.6, -1)):
            y0_ = 12.0 + 6.2 * k + (3.1 if dr < 0 else 0.0)
            c_ = car_fast((lx, y0_, 0.0), 90.0 if dr > 0 else -90.0, CAR_COLS[(k * 3 + (dr > 0)) % len(CAR_COLS)], brake=True, name="kjam")
            key(c_, "location", T_BEG, (lx, y0_, 0.0), "LINEAR"); key(c_, "location", T_END, (lx, y0_ + dr * 1.0 * (T_END - T_BEG), 0.0), "LINEAR")
            jam.append(c_)
    # ---------------------------------------------------------------- 空の地図（3〜7章と同じ板・ふち）
    cx_p, cy_p = (K_X0 + K_X1) / 2, (K_Y0 + K_Y1) / 2; W_p, H_p = K_X1 - K_X0, K_Y1 - K_Y0
    plane(mat("skyplate", "#22355A", rough=1.0, alpha=0.7, emit=0.5), (cx_p, cy_p, K_Z - 0.05), (W_p, H_p))
    for (cx_, cy_, sx_, sy_) in ((cx_p, K_Y0, W_p + 1.5, 1.5), (cx_p, K_Y1, W_p + 1.5, 1.5), (K_X0, cy_p, 1.5, H_p + 1.5), (K_X1, cy_p, 1.5, H_p + 1.5)):
        cube(glow_mat("plate_rim", "#9FDCFF", 2.0), (cx_, cy_, K_Z), (sx_, sy_, 0.6))
    t1_ = wp("30-01", "1台") + 0.1                                                  # 1 台の点が上がる
    t_m = wp("30-02", "みんな") - 0.1; t_v = wp("30-02", "見えて") - 0.2             # みんなの点が上がり始める → 線の色が変わり終わる
    t_r = wp("30-03", "赤い線") - 0.15
    FIRST = (-40.0, -1.6)                                                           # 1 台目の車（大通り・まるロボの建物の前）
    def col_of(x, y):
        if k_jam(x, y): return RED_C
        if abs(y - 60.0) < 1.0 and -60.0 < x < 0.0: return YELLOW_C                 # こんでいる道から少しあふれる所
        if abs(x - 60.0) < 1.0 and 60.0 < y < 120.0: return YELLOW_C
        return GREEN_C
    def states(x, y):
        d_ = math.hypot(x - K_MARU[0], y - K_MARU[1]) / 200.0
        st = [(T_BEG - 1.0, SKY_NEUTRAL)]
        if math.hypot(x - FIRST[0], y - 0.0) < 12.0 and abs(y) < 1.0: st.append((t1_ + 2.6, GREEN_C))   # 30-01：1 台の点の所だけ（ほんの少し）
        st.append((t_m + 2.0 + (t_v - t_m - 2.0) * min(1.0, d_), col_of(x, y)))
        return st
    for y_ in K_YS:                                                                 # 横の線：交差点の間ごとに 4 つに分けて色を替える
        for a_, b_ in zip((K_X0,) + K_XS, K_XS + (K_X1,)):
            for j in range(4):
                u0, u1 = a_ + (b_ - a_) * j / 4, a_ + (b_ - a_) * (j + 1) / 4
                sky_line((u0, y_), (u1, y_), 3.0, states((u0 + u1) / 2, y_), "kh%d_%d" % (int(y_), int(u0)), z=K_Z)
    for x_ in K_XS:
        for a_, b_ in zip((K_Y0,) + K_YS, K_YS + (K_Y1,)):
            for j in range(4):
                u0, u1 = a_ + (b_ - a_) * j / 4, a_ + (b_ - a_) * (j + 1) / 4
                sky_line((x_, u0), (x_, u1), 3.0, states(x_, (u0 + u1) / 2), "kv%d_%d" % (int(x_), int(u0)), z=K_Z)
    # 30-03：こんでいる道の赤い線が太く明るくなる
    hl = cube(glow_mat("k_red_hl", RED_C, 9.0), (0.0, (10.0 + K_Y1) / 2, K_Z + 0.6), (5.0, K_Y1 - 10.0, 0.4)); hide_key(hl, -100.0, True); hide_key(hl, t_r, False)
    ev(t_r, "pop", 0.25, "")
    # ---------------------------------------------------------------- 点：30-01 は 1 台だけ → 30-02「みんな」から町じゅうの車
    fc = car_fast((FIRST[0], FIRST[1], 0.0), 0.0, "#F2F0EA", name="kfirst")
    key(fc, "location", T_BEG, (FIRST[0] - 4.0 * (t1_ - T_BEG), FIRST[1], 0.0), "LINEAR"); key(fc, "location", T_END, (FIRST[0] + 4.0 * (T_END - t1_), FIRST[1], 0.0), "LINEAR")
    fp = sky_point(fc, t1_, -FIRST[1] * PT_LAT, d=3.2, z=K_Z); track("k_pt1", fp, 0.0); track("k_car1", fc, 1.0)
    ev(t1_ + 0.1, "float", 0.25, "")
    rr = random.Random(830); n_up = 0
    for (c_, ta, tb, ly, dr) in cars:
        if tb < t_m or ta > T_END: continue
        tr_ = max(ta + 0.3, t_m + rr.uniform(0.0, 3.0))
        if tr_ > tb - 2.5: continue
        sky_point(c_, tr_, -ly * PT_LAT * (1 if dr > 0 else -1) * (0 if abs(ly) > 3 else 1), t_hide=tb, z=K_Z, d=3.0); n_up += 1
    for c_ in jam:
        sky_point(c_, t_m + rr.uniform(0.2, 3.0), 0.0, z=K_Z, d=3.0); n_up += 1
    ev(t_m + 0.1, "low_wind", 0.2, ""); ev(t_v, "ping", 0.25, "")
    print("8章：上がる点", n_up + 1)
    # ---------------------------------------------------------------- まるロボ（屋上）
    M = MaruR(K_MARU, face=MFACE(135.0), s=MS); track("maru", M.body, 0.28); track("maru_top", M.body, 0.34)
    M.glow(T_BEG, 1.0)
    for w_id, w_ in (("29-02", "スマホ"), ("29-03", "誰の物か"), ("29-04", "予測")):
        M.nodbig(wp(w_id, w_) + 0.5, n=2)
    ev(wp("29-02", "スマホ") + 0.5, "beep_happy", 0.2, "maru")
    M.at(s("30-04") - 0.6, face=MFACE(0.0))                                         # こんでいる道（東の x=0）の赤い線の方へ向き直る
    M.lookup(wp("30-04", "空の地図") - 0.4, T_END, deg=-18.0, gaze=26.0)
    M.glow(wp("30-04", "いつまでも") - 0.2, 0.6, d=1.2)                             # 目を細める（光を少し下げる）
    # 札の印（overlays.py）
    track("k_red", empty((0.0, 80.0, K_Z)), 0.0)


CUTS = [
    # 冒頭（A）
    ("A01", b_drive, s("01-01") - 0.5, C((-160.0, 2.0, 16.0), (-110.0, 4.0, 1.0), 30, (-145.0, 2.5, 12.0), (-95.0, 4.0, 1.0), d=5.0), "A"),
    ("A01b", b_drive, wp("01-01", "まるロボは"), CC((0.2, 3.2, 1.2), (0.1, 0.3, 1.0), 32), "A"),
    ("A01c", b_drive, s("01-02"), CC((2.7, 0.05, 1.28), (0.0, 0.0, 1.08), 26, (2.5, 0.0, 1.26), (0.0, 0.0, 1.08)), "A"),
    ("A01d", b_drive, s("01-03"), CC((0.35, 0.05, 1.18), (0.95, 0.0, 1.02), 30, (0.55, 0.03, 1.10), (0.95, 0.0, 1.02), d=3.0), "A"),
    ("A01e", b_drive, s("01-04"), CC((1.6, -0.25, 1.3), (0.5, 0.28, 1.0), 30), "A"),   # （v1 の確認役 2 回目）スマホが映らなかった → 少し上から、手前にスマホの背中   # v1 の確認役：まるロボがカメラを向いて立つだけで、スマホが映らず「夢中」が分からない → 前の窓の外の低い所から、手前にスマホの背中（カメラの穴つき）、奥にスマホへ顔を寄せるまるロボ
    ("A02", b_drive, s("02-01"), CC((0.55, 0.0, 1.12), (0.95, 0.0, 1.02), 52), "A"),   # v1 の確認役：画面が横幅の 4 割で小さかった
    ("A02b", b_drive, s("02-03"), CC((7.0, 3.2, 2.8), (-1.5, -2.5, 0.7), 26), "A"),
    ("A02c", b_drive, s("02-04"), CC((1.75, 0.55, 1.2), (0.15, 0.40, 0.95), 28), "A"),
    ("A03", b_drive, s("03-01") - 0.2, C((-30.0, -16.0, 30.0), (-6.0, 8.0, 0.0), 26), "A"),
    ("A03b", b_drive, s("03-02"), C((-6.0, -4.0, 9.0), (-4.0, 40.0, 1.0), 28), "A"),
    ("A03c", b_drive, s("03-03"), CC((1.5, 1.7, 1.25), (0.17, 0.4, 1.05), 30), "A"),   # v1 の確認役：しょんぼりが分からなかった → 前の斜めの窓の外から顔（後ろからは座席の背で隠れた）
    ("A03d", b_drive, s("03-04"), C((-3.0, 2.0, 14.0), (-4.0, 45.0, 1.0), 28), "A"),
    ("A04", b_drive, s("04-01"), C((8.0, 6.0, 26.0), (-4.0, 40.0, 0.0), 26, (8.0, 10.0, 26.0), (-4.0, 44.0, 0.0)), "A"),
    ("A04b", b_drive, s("04-02"), C((10.0, 26.0, 4.4), (-8.0, 22.0, 1.0), 24, (10.0, 44.0, 4.4), (-8.0, 40.0, 1.0)), "A"),   # v1 の確認役：手前の車がカメラのすぐ前を横切った → 歩道の奥・少し上から
    ("A04c", b_drive, s("04-03"), CC((1.35, 1.55, 1.15), (0.17, 0.4, 1.02), 30), "A"),
    ("A04d", b_drive, s("04-04"), CC((0.55, 0.0, 1.12), (0.95, 0.0, 1.02), 48), "A"),
    ("G04", b_globe, s("04-07") - 0.2, C((0.0, -15.0, 1.0), (0.0, 0.0, -0.85), 30, (2.2, -14.0, 0.8), (0.0, 0.0, -0.85), d=9.0), "G"),   # v1 の確認役：地球の上と下が切れ、巻きつく線が字幕の帯にかかった → 引いて、地球を上へ
    ("A04e", b_drive, s("04-08"), CC((0.55, 0.0, 1.12), (0.95, 0.0, 1.02), 48), "A"),
    ("A04f", b_drive, s("04-09"), C((-9.0, 5.0, 3.4), (-4.6, 60.0, 0.8), 30), "A"),   # v1 の確認役：真後ろの低い所からで、自分の車線の列が自分の車に隠れ「前がすいている」に見えた
    ("A04g", b_drive, s("04-10"), C((10.0, -6.0, 18.0), (-4.0, 40.0, 0.0), 24), "A"),
    ("A04h", b_drive, s("04-11"), CC((0.7, 2.3, 1.2), (0.17, 0.4, 1.0), 30, (0.95, 2.2, 1.18), (0.17, 0.4, 1.0), d=5.0), "A"),   # （v1 の確認役 3 回目）スマホの台の腕が目に刺さった棒に見えた → 少し上から（腕が目より下に）
    ("A04i", b_drive, s("04-12"), C((-14.0, -10.0, 6.0), (-4.0, 40.0, 3.0), 24, (-14.0, -10.0, 22.0), (-4.0, 50.0, 2.0)), "A"),
    # 1章（B 歩道橋 → T 町の引き）
    ("B05", b_bridge, s("05-01") - 0.5, C((0.55, 2.4, 5.75), (0.8, 5.9, 5.25), 30, (0.6, 2.7, 5.7), (0.8, 5.6, 5.25)), "B"),   # v1 の確認役：奥へ歩く背中だった → 前から、歩いてくる顔
    ("B05b", b_bridge, s("05-02"), C((-1.0, 7.6, 6.4), (5.5, 3.6, 2.3), 30), "B"),   # v1 の点検：まるロボが右の端で切れていた → 向きを左へ（画面の横 0.86 → 0.6）
    ("B05c0", b_bridge, s("05-03"), C((2.6, 5.1, 5.2), (SPOT[0], SPOT[1], BR_H + 0.25), 34), "B"),   # 「目の光で」：まるロボの顔の寄り（v1 の確認役：引きだけでは目が小さかった）
    ("B05c", b_bridge, wp("05-03", "1台") - 0.2, C((SPOT[0] - 1.1, LANE_Y + 0.25, BR_H + 1.45), (7.0, LANE_Y - 0.5, 0.6), 28), "B"),   # （v1 の確認役 2 回目）光の出どころのまるロボが見えなかった → 肩ごしに、まるロボの頭から下の車へ光がのびるのを
    ("B05d", b_bridge, s("05-04"), C((-6.0, 10.0, 4.0), (10.0, 1.0, 1.0), 24), "B"),
    ("B05e", b_bridge, s("05-05"), C((SPOT[0] - 1.9, LANE_Y + 0.4, BR_H + 1.7), (7.5, 0.2, 0.4), 26), "B"),   # （v1 の確認役 2 回目）肩ごしの上から、右・左を見るまるロボと、両方の車線の車に当たる光を 1 枚に
    ("B05f", b_bridge, s("05-06"), C((2.1, 4.95, 5.4), (SPOT[0], SPOT[1], BR_H + 0.2), 32), "B"),   # （v1 の確認役 3 回目）小さくガラスでかすみ、くるくるもぽてんも見えなかった → 寄る（ガラスもうすく）   # （v1 の確認役 2 回目）横からでは目が回るのが見えなかった → 前から、ぽてんまで体が全部入る引き
    ("B06", b_bridge, s("06-01"), C((2.9, 3.2, 6.5), (0.8, LANE_Y, 4.9), 26), "B"),   # （v1 の確認役 4 回目）まるロボが画面の幅の 5% で、座っているか分からなかった → 寄る
    ("T06", b_town, s("06-02"), C((0.0, -10.0, 520.0), (0.0, 0.0, 0.0), 30, (0.0, -10.0, 620.0), (0.0, 0.0, 0.0), d=9.0), "T"),
    ("B06b", b_bridge, s("06-04"), C((2.3, 6.6, 5.7), (SPOT[0], SPOT[1], BR_H + 0.2), 32), "B"),
    # 2章（B → T → N → C）
    ("B07", b_bridge, s("07-01"), C((1.75, LANE_Y - 1.2, BR_H + 0.3), (0.82, LANE_Y, BR_H + 0.34), 30), "B"),   # （v1 の確認役 3 回目）後ろ・肩ごしからは、感知器が遠く頭と同じ高さで、見上げたのが分からなかった（試しの絵 5 回）→ 横から、体ごと後ろへそらして目が上を向くのを。感知器は次の 07-02 で見せる   # v1 の確認役：上の機械が映らない（v1 の点検：斜め後ろの広い絵では、機械が小さく見上げたのも分からない → 肩ごしに、まるロボの頭と先の感知器を 1 枚に）
    ("B07b", b_bridge, s("07-02"), C((SENSOR_X - 16.0, LANE_Y - 1.0, 1.8), (SENSOR_X, LANE_Y + 1.5, 4.6), 26, (SENSOR_X - 10.0, LANE_Y - 1.0, 2.4), (SENSOR_X, LANE_Y + 1.0, 5.6), d=4.5), "B"),   # （v1 の確認役 2 回目）横からでは腕が奥へのびて、歩道の街灯に見えた → 道の先から、腕が道を横切って車の真上にあるのを   # v1 の確認役：道の上に張り出しているのが分からない → 下の道と車から寄る
    ("B07c", b_bridge, s("07-04"), C((2.1, 5.9, 5.45), (SPOT[0], SPOT[1], BR_H + 0.25), 32), "B"),   # （v1 の確認役 3 回目）画面の 1/12 で、首をかしげたのが見えなかった → 寄る
    ("B08", b_bridge, s("08-01") - 0.2, C((SENSOR_X + 10.0, LANE_Y - 3.6, 4.2), (SENSOR_X, LANE_Y + 0.4, 3.4), 24), "B"),   # （v1 の確認役 3 回目）腕がカメラの方を向き、波が柱をすべり下りる輪に見えた → 道の先から、腕が道を横切り、真下の車線へ波が落ちるのを   # v1 の確認役：4 つのカットがほぼ同じ絵で 22 秒 → カットごとに寄り方を替える
    ("B08b0", b_bridge, s("08-05"), C((2.6, 5.1, 5.2), (SPOT[0], SPOT[1], BR_H + 0.15), 30), "B"),   # （v1 の確認役 4 回目のあとの点検）横の引きでは「まるロボが目で」の所でまるロボが小さく何か分からない → 前半は顔の寄り
    ("B08b", b_bridge, wp("08-05", "この機械") - 0.3, C((2.6, LANE_Y - 5.4, BR_H + 1.0), (2.4, LANE_Y, BR_H - 1.5), 18), "B"),   # （v1 の確認役 3 回目）前からでは光が床ごしに下へ当たって見えた → 横から、光が手すりをこえて道へ届くのを
    ("B09", b_bridge, s("09-01"), C((SENSOR_X + 7.0, LANE_Y - 8.0, 4.0), (SENSOR_X, LANE_Y, 9.0), 26), "B"),   # （v1 の確認役 3 回目）左下の建物の角が大きな灰色の三角に見えた → 08 と同じ道の先の側から
    ("T09", b_town, s("09-02"), C((-100.0, -260.0, 230.0), (0.0, 40.0, 0.0), 26, (40.0, -260.0, 230.0), (40.0, 60.0, 0.0), d=10.0), "T"),
    ("N09", b_nav, s("09-04"), CC((-0.6, 0.0, 1.35), (1.2, 0.0, 1.05), 30, (0.62, 0.0, 1.1), (0.95, 0.0, 1.02), d=2.2), "N"),   # v1 の確認役：車の中か分からなかった → 前の座席の間の引き（ハンドル・前の窓）から画面へ寄る
    ("B10", b_bridge, s("10-01"), C((3.3, 6.6, 5.4), (SPOT[0], SPOT[1], BR_H + 0.3), 30), "B"),
    ("C10", b_field, s("10-02"), C((0.6, 1.4, 0.8), (-2.0, 4.6, 0.3), 32), "C"),
    ("C10b", b_field, s("10-03"), C((-0.6, 2.5, 0.15), (-0.9, 6.5, 1.5), 18), "C"),   # v1 の確認役：空と電柱だけで、まるロボがいない → 下の手前に見上げるまるロボ
    ("T10", b_town, s("10-04"), C((0.0, -420.0, 420.0), (0.0, 0.0, 0.0), 26, (120.0, -420.0, 420.0), (140.0, 60.0, 0.0), d=10.0), "T"),
    ("N10", b_nav, s("10-06"), CC((0.66, 0.0, 1.08), (0.95, 0.0, 1.02), 42), "N"),
    ("C10c", b_field, s("10-07"), C((0.5, 2.9, 0.6), (-1.6, 4.5, 0.32), 30), "C"),   # （v1 の確認役 2 回目）まるロボが小さく、小窓と道を見比べるのが見えなかった → 寄る
    # 3章（A2 渋滞 → D 空の地図 → C 町はずれ）
    ("A31", b_jam, s("11-01"), C((-8.0, 10.0, 10.0), (-4.0, 62.0, 1.0), 28), "J"),
    ("A31b", b_jam, s("11-02"), CC((1.5, 1.7, 1.25), (0.17, 0.4, 1.05), 30), "J"),
    ("A31c", b_jam, s("11-03"), CC((0.0, 0.0, 1.25), (0.95, 0.0, 1.02), 30, (0.5, 0.0, 1.15), (0.95, 0.0, 1.02), d=4.0), "J"),
    ("A31d", b_jam, s("11-04"), CC((0.05, 0.1, 1.22), (0.92, 0.0, 1.22), 34), "J"),
    ("A31e", b_jam, wp("11-04", "上がって") + 0.3, C((-5.25, Y_OWN3 + q_off(wp("11-04", "上がって")) - 22.0, 3.2), (-5.25, Y_OWN3 + q_off(wp("11-04", "上がって")) + 4.0, 3.0), 22, None, (-5.25, Y_OWN3 + q_off(wp("11-04", "上がって")) + 4.0, 11.0), 22, d=3.0), "J"),   # 点を追って見上げる。v3 の点検：9 m うしろから真上近くまで見上げると、すぐ上の街灯の玉だけが、何か分からない白い物に映った → 22 m うしろから、ゆるく見上げる
    ("A31f", b_jam, wp("11-05", "いまどこ") - 0.4, C((-3.5, Y_OWN3 + q_off(s("11-05")) - 34.0, 6.0), (-4.0, Y_OWN3 + q_off(s("11-05")), 9.0), 20), "J"),   # 試しの絵：歩道から（x=−8.6）では木に隠れた → 列の上から
    ("A32", b_jam, s("12-01"), CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.55), 26), "J"),   # v3 の確認役：前の斜め下では車の中に見えた／2 回目：前の上からでは見上げたのが見えなかった → 車の左の外の低い所から見上げる（窓のふちのまるロボの全身と、上の空）
    ("A32b", b_jam, s("12-02"), C((7.0, Y_OWN3 + q_off(s("12-02")), 3.0), (-LANE_Y, Y_OWN3 + q_off(s("12-02")), 5.0), 12), "J"),   # v3 の確認役 2 回目：前へのびる道だけで「後ろの車からも」が見えなかった → 向かいの車線の上から横向き（前の車・後ろの車・まん中におじさんの車）
    ("A32c", b_jam, s("12-03"), C((-LANE_Y - 2.3, Y_OWN3 + q_off(s("12-03")) - 1.2, 1.0), (-LANE_Y + 1.0, Y_OWN3 + q_off(s("12-03")) + 10.0, 9.0), 16,
                                   (-12.0, Y_OWN3 + q_off(s("12-03")) - 45.0, 50.0), (-10.0, Y_OWN3 + q_off(s("12-03")) + 25.0, 18.0), 24, d=4.6), "J"),   # v3 の確認役：下から見上げるだけでは、空の地図が茶色の天井に見えた → 窓のまるロボと点の列から、点を追って地図の上まで上がり、地図を見下ろす（始まりの絵がサムネの絵）
    ("A32d", b_jam, s("12-04"), CC((0.5, 0.0, 1.15), (0.95, 0.0, 1.02), 44), "J"),
    ("D12", b_jam, s("12-05"), C((-70.0, -50.0, 48.0), (-15.0, 50.0, 18.0), 26), "J"),
    ("D13", b_jam, s("13-01"), C((-50.0, -80.0, 80.0), (-15.0, 40.0, 18.0), 26, (-40.0, -60.0, 50.0), (-15.0, 40.0, 18.0), 26, d=3.6), "J"),
    ("D13b", b_jam, s("13-02"), C((-110.0, -38.0, 38.0), (-100.0, 0.0, 18.0), 28), "J"),
    ("D13c", b_jam, s("13-03"), C((-36.0, 60.0, 38.0), (0.0, 70.0, 18.0), 28), "J"),
    ("D13d", b_jam, s("13-04"), C((-100.0, -95.0, 62.0), (-100.0, 0.0, 18.0), 26), "J"),
    ("D13e", b_jam, s("13-05"), C((-30.0, 5.0, 100.0), (0.0, 108.0, 18.0), 26), "J"),   # v3 の確認役 3 回目：13-05〜13-07 は横向き、14-01 は縦向きで、囲んだ道と赤くなる道が同じと分からなかった → 14-01 と同じ向き（曲がった先の道が縦）
    ("D13f", b_jam, s("13-06"), C((-30.0, -15.0, 115.0), (0.0, 95.0, 18.0), 24), "J"),
    ("D14", b_jam, s("14-01"), C((-20.0, -140.0, 170.0), (-20.0, 50.0, 18.0), 26), "J"),
    ("D15", b_jam, s("15-01"), C((own_pt3(s("15-01"))[0] - 14.0, own_pt3(s("15-01"))[1] - 22.0, SKY_H + 14.0), own_pt3(s("15-01")), 30), "J"),
    ("D15b", b_jam, s("15-02"), C((4.0, Y_OWN3 + q_off(s("15-02")) - 18.0, 5.0), (-LANE_Y, Y_OWN3 + q_off(s("15-02")), 5.7), 18), "J"),   # v3 の確認役 2 回目：真上からでは車が灰色の四角で点に隠れた → 横の少し下から（水色の車・まるロボ・光の線・真上の点を 1 枚に）
    ("A35", b_jam, e("15-02") - 0.3, CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 26), "J"),   # v3 の点検：2 行の字幕に体が隠れた → 少し下へ向けて、まるロボを画面の上へ。v3 の確認役 2 回目：寄りでは足が映らず、跳ねるのが頭のゆれに見えた → 12-01 と同じ、低い所から全身と空
    ("D15c", b_jam, s("15-04"), C((4.0, Y_OWN3 + q_off(s("15-04")) - 18.0, 5.0), (-LANE_Y, Y_OWN3 + q_off(s("15-04")), 5.7), 18), "J"),   # v3 の確認役 2 回目：真上からでは車が灰色の四角で点に隠れた → 横の少し下から（水色の車・まるロボ・光の線・真上の点を 1 枚に）
    ("D15d", b_jam, s("15-05"), C((-40.0, -90.0, 110.0), (-20.0, 60.0, 18.0), 24), "J"),
    ("D16a", b_jam, s("16-01"), C((3.0, Y_OWN3 + q_off(s("16-01")) - 6.0, 4.0), (-LANE_Y, Y_OWN3 + q_off(s("16-01")) + 14.0, 10.0), 18), "J"),   # v3 の確認役 2・3 回目：遠くの地図・遠くの列だけでは「車のスマホ」が見えなかった → 列の車のすぐそばから、車と点を結ぶ白い光の線と、上の赤い線
    ("D16", b_jam, s("16-02"), C((-60.0, -200.0, 260.0), (-40.0, 70.0, 18.0), 24, (-60.0, -330.0, 420.0), (-40.0, 70.0, 0.0), 24, d=6.0), "J"),
    ("C16", b_field, s("16-03"), C((-12.0, -24.0, 3.0), (2.0, 0.0, 6.0), 26, (-4.0, -24.0, 3.0), (14.0, 0.0, 6.0), 26, d=9.0), "C"),
    # 4章（S17〜S18）
    ("A40", b_jam, s("17-01"), C((4.0, Y_OWN3 + q_off(s("17-01")) - 18.0, 5.0), (-LANE_Y, Y_OWN3 + q_off(s("17-01")), 5.7), 18), "J"),   # 試しの絵：車の左は建物の中・右の低い所からは車が字幕の帯に入った → 15-02 と同じ（車・光の線・空の点が字幕の上に入る）
    ("D40", b_jam, s("17-02"), C((own_pt3(s("17-02"))[0] - 14.0, own_pt3(s("17-02"))[1] - 22.0, SKY_H + 14.0), own_pt3(s("17-02")), 30), "J"),
    ("A40b", b_jam, s("17-03"), CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 26), "J"),   # v4 の点検：まるロボが字幕の帯に入った → 少し下へ向ける（15-03 と同じ）
    ("A41", b_jam, s("18-01"), C((4.0, Y_OWN3 + q_off(s("18-01")) - 18.0, 5.0), (-LANE_Y, Y_OWN3 + q_off(s("18-01")), 5.7), 18, (1.0, Y_OWN3 + q_off(s("18-01")) - 10.0, 9.0), (-LANE_Y, Y_OWN3 + q_off(s("18-01")), 13.5), 30, d=wp("18-01", "外れて") - s("18-01") + 0.3), "J"),   # v4 の点検：引きのままでは持ち主の印が小さく、外れるのが見えなかった → 点を追って上へ寄る（外れる所で印が画面の高さの 2 割ほど）
    ("D41", b_jam, s("18-02"), C((own_pt3(s("18-02"))[0] - 14.0, own_pt3(s("18-02"))[1] - 22.0, SKY_H + 14.0), own_pt3(s("18-02")), 30), "J"),   # v4 の確認役 2 回目：引いた地図では「名前のない点」の札が何も指さなかった → 自分の白い点に寄り、ほかの白い点と同じに見せる
    ("D42", b_jam, s("18-03"), C((-30.0, -15.0, 115.0), (0.0, 95.0, 18.0), 24), "J"),
    ("D43", b_jam, s("18-04"), C((own_pt3(s("18-04"))[0] - 14.0, own_pt3(s("18-04"))[1] - 22.0, SKY_H + 14.0), (own_pt3(s("18-04"))[0] - 5.1, own_pt3(s("18-04"))[1] + 3.2, SKY_H), 30), "J"),   # v4 の確認役 2 回目：点が左上の小窓の角に隠れた → 点を画面の右寄りへ
    ("A42", b_jam, s("18-05"), CC((1.3, 2.6, 0.75), (0.55, 0.86, 1.2), 36), "J"),   # v4 の確認役：ほっとする動きが小さく見えた → 寄る
    # 5章（S19〜S21）
    ("A50", b_jam, s("19-01"), CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 26), "J"),
    ("A50b", b_jam, s("19-02"), CC((0.5, 0.0, 1.15), (0.95, 0.0, 1.02), 44), "J"),
    ("D50", b_jam, s("19-03"), C((55.0, -70.0, 40.0), (55.0, 10.0, 18.0), 26), "J"),   # v5 の確認役：「今：すいている」の札が右のはしで、どの道か分からなかった → すいている大通り（緑）をまん中に
    ("A51", b_jam, s("19-04"), CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 26), "J"),
    ("D51", b_jam, s("20-01"), C((-40.0, 40.0, 52.0), (0.0, 125.0, 22.0), 24), "J"),   # v5 の確認役：層が重なって見えなかった → この先の道の後ろの斜め上から（板のふちがずれて重なって見える。真横からは並んだ道に見えた）
    ("D51b", b_jam, s("20-03"), C((-50.0, 30.0, 46.0), (0.0, 120.0, 24.0), 24), "J"),   # 同じ絵を 8 秒以上続けない
    ("D52", b_jam, s("20-04"), C((-28.0, 62.0, 44.0), (0.0, 132.0, 22.0), 26), "J"),
    ("D53", b_jam, s("20-05"), C((-40.0, 40.0, 52.0), (0.0, 125.0, 22.0), 24), "J"),   # v5 の確認役：層が下りるのが見えなかった → 斜め上から（重なった板が下りる）
    ("D54", b_jam, s("20-06"), C((own_pt3(s("20-06"))[0] - 10.0, own_pt3(s("20-06"))[1] - 30.0, SKY_H + 18.0), (-2.0, own_pt3(s("20-06"))[1] + 15.0, SKY_H), 24), "J"),   # v5 の確認役 2 回目：自分の点が字幕のすぐ上 → 点を画面の下 3 割・点線の先を上 3 割へ（計算で決め projpts で確かめた）
    ("D55", b_jam, s("21-01"), C((-40.0, 40.0, 52.0), (0.0, 125.0, 22.0), 24), "J"),
    ("A52", b_jam, s("21-02"), CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 26), "J"),
    ("D56", b_jam, s("21-03"), C((-40.0, 40.0, 52.0), (0.0, 125.0, 22.0), 24), "J"),
    ("D57", b_jam, s("21-04"), C((-15.25, 110.3, 46.0), (-2.0, 165.3, 18.0), 22), "J"),   # v5 の確認役：層が道より広い赤い面に見えた → 自分の点の後ろの斜め上から（層が下りる・点線が先へのびる）
    ("A53", b_jam, s("21-05"), CC((0.5, 0.0, 1.15), (0.95, 0.0, 1.02), 44), "J"),
    # 6章（A3 抜け道・D 空の地図の網・P 公園）。舞台は b_side・b_park（3〜5章の b_jam は変えない）
    ("E60", b_side, s("22-01"), CC((1.6, -0.25, 1.3), (0.5, 0.28, 1.0), 30), "S"),   # 自分の点検：後ろの座席からは、まるロボの背中しか見えなかった → 前の窓の外の低い所から（01-04 と同じ）
    ("E61", b_side, s("22-02"), CC((0.62, -0.22, 1.16), (0.95, 0.02, 1.02), 38), "S"),   # 自分の点検：まん中からでは、のぞきこむまるロボの体でカメラがふさがった → 運転席の側から
    ("E62", b_side, s("22-03"), CC((2.7, 0.05, 1.28), (0.0, 0.05, 1.08), 38), "S"),   # v6 の点検：26 mm ではまるロボが小さく、得意げの跳ねが見えなかった → 寄せる
    ("E63", b_side, wp("22-03", "おじさん") - 0.2, C((-34.0, side_geo()["y_s"] + 1.0, 16.5), (-6.0, side_geo()["y_go"] - 1.0, 0.0), 24), "S"),   # 自分の点検：手前の建物で、わき道が見えなかった → わき道の先の上から。v6 の点検：高さ 30 m だと空の地図の板（18 m）の上から写り、板の線と光の点が手前に大きく出た → 建物（15.5 m）より高く板より低い 16.5 m で、わき道に沿って
    ("D60", b_side, s("23-01"), C((25.0, side_geo()["y_s"] - 55.0, SKY_H + 40.0), (-35.0, side_geo()["y_s"] + 5.0, SKY_H), 26), "S"),
    ("D60b", b_side, s("23-02"), C((40.0, side_geo()["y_s"] - 80.0, SKY_H + 55.0), (-30.0, side_geo()["y_s"] - 20.0, SKY_H), 26), "S"),
    ("D61", b_side, s("23-03"), C((side_state(s("23-03"))[0] + 30.0, side_geo()["y_s"] - 16.0, SKY_H + 18.0), (side_state(s("23-03"))[0] - 25.0, side_geo()["y_s"], SKY_H), 24), "S"),
    ("E64", b_side, s("23-04"), C((x_stop6() + 16.0, side_geo()["y_s"] - 3.0, 16.5), (x_stop6() - 4.0, side_geo()["y_s"], 0.0), 20), "S"),   # 自分の点検：カメラが建物の中だった → 歩道の上。v6 の点検：24 m だと空の地図の板の上から写った → 16.5 m で、わき道に沿って前と後ろの列
    ("E65", b_side, wp("23-04", "まるロボ") - 0.2, CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 40), "S"),   # v6 の点検：26 mm ではがっくりが小さかった → 寄せる
    ("D62", b_side, s("24-01"), C((-45.0, -210.0, 250.0), (-45.0, 75.0, SKY_H), 24), "S"),
    ("D62b", b_side, s("24-02"), C((-45.0, -170.0, 210.0), (-45.0, 75.0, SKY_H), 24), "S"),
    ("D63", b_side, s("24-03"), C((-90.0, -95.0, 75.0), (-90.0, 10.0, SKY_H), 24), "S"),
    ("D64", b_side, s("24-04"), C((95.0, -75.0, 70.0), (55.0, 30.0, SKY_H), 24), "S"),
    ("D65", b_side, s("24-05"), C((-45.0, -210.0, 250.0), (-45.0, 75.0, SKY_H), 24), "S"),
    ("D66", b_side, s("24-06"), C((-20.0, side_geo()["y_s"] - 95.0, 85.0), (-90.0, side_geo()["y_s"] - 10.0, SKY_H), 24), "S"),
    ("D67", b_side, s("24-07"), C((-45.0, -190.0, 230.0), (-45.0, 75.0, SKY_H), 24), "S"),
    ("D67b", b_side, s("24-08"), C((-60.0, -170.0, 200.0), (-50.0, 80.0, SKY_H), 24), "S"),
    ("D68", b_side, s("25-01"), C((x_stop6() + 40.0, side_geo()["y_s"] - 55.0, SKY_H + 45.0), (x_stop6() - 30.0, side_geo()["y_s"] + 10.0, SKY_H), 24), "S"),
    ("D68b", b_side, s("25-02"), C((x_stop6() + 30.0, side_geo()["y_s"] - 40.0, SKY_H + 30.0), (x_stop6() - 40.0, side_geo()["y_s"] + 5.0, SKY_H), 24), "S"),
    ("P60", b_park, s("25-03"), C((P_TURN_X + 12.0, -8.5, 8.0), (P_TURN_X - 6.0, 8.0, 0.5), 26), "P"),   # 自分の点検：カメラが建物の中（真っ黒）→ 向かいの歩道の上
    ("P60b", b_park, wp("25-03", "画面の時刻") - 0.3, C((P_TURN_X + 9.0, P_STOP_Y - 9.0, 4.5), (P_TURN_X, P_STOP_Y, 0.9), 28), "P"),
    ("P61", b_park, s("25-04"), CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 40), "P"),   # v6 の点検：26 mm ではうなずきが小さかった → 寄せる
    ("C10d", b_field, s("10-08"), C((-0.2, 3.7, 0.4), (-1.0, 4.6, 0.24), 32), "C"),   # （v1 の確認役 3 回目）画面の 1/6 で小さかった → 寄る
    # 7章（S26〜S28）。26-01 は 6章の網（b_side）、26-02 は公園（b_park）、26-03〜27-05 は夜の山道（b_night）、28 章は 2章の舞台（N・B・T・C）
    ("D70", b_side, s("26-01"), C((-45.0, -190.0, 230.0), (-45.0, 75.0, SKY_H), 24, (-45.0, -240.0, 280.0), (-45.0, 75.0, SKY_H), d=5.0), "S"),
    ("P62", b_park, s("26-02"), CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 40), "P"),
    ("E70", b_night, s("26-03"), C((-130.0, -4.0, 13.0), (-200.0, 1.0, 1.0), 28), "N7"),   # 試しの絵：30 m では空の地図の板の上から写った（SKILL ㉓）→ 板より低く
    ("E71", b_night, s("26-04"), CC((0.6, 4.2, 1.3), (-1.5, 0.8, 1.05), 30), "N7"),
    ("E72m", b_night, e("26-04") - 0.1, CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 40), "N7"),   # v7 の確認役：26-05 で見上げるまるロボが映っていなかった。窓の外からの E71 ではまるロボが小さく、見上げが見えない → 寄りで見上げる。26-05 の頭からでは 1 秒の短いカットになったので、26-04 の言い終わりの前から（1.9 秒）
    ("E72", b_night, wp("26-05", "点は") - 0.3,   # v7 の確認役：26-05 で見上げるまるロボが映っていなかった → 「空の地図にも」までは 26-04 の窓のまるロボ（E71）のまま見上げる（寄りのカットを足すと 1 秒の短いカットになった）
    CC((0.0, 22.0, 2.5), (0.0, 0.0, 8.5), 20), "N7"),   # v7 の確認役 2 回目：空の地図を出さないと、点が街灯・月に見えた → 道の真横（左。26-04 と同じ側）の低い所から、車・光の線・空の地図の線と点を 1 枚に（線は横の帯に見える）
    ("E73", b_night, s("26-06"), C((-52.0, 26.0, 3.0), (-52.0, 0.0, 8.5), 20), "N7"),   # v7 の確認役 2 回目：板の上からでは車が見えず「この1台」と結びつかない。26-04 と左右が逆 → 26-05 と同じ道の真横（左）の低い所から止めて、車と点がいっしょに遅くなる   # v7 の点検：車についていくカメラでは、点が画面の同じ所にいて「ゆっくり」になるのが見えなかった → 止めたカメラで、点が画面を横切り、遅くなるのを
    ("E74", b_night, s("26-07"), CC((-120.0, -200.0, 160.0), (60.0, 0.0, SKY_H), 24), "N7"),
    ("E74b", b_night, wp("26-07", "少なく") - 0.3, CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 40), "N7"),
    ("E75", b_night, s("27-01"), CC((-7.5, 1.0, 3.2), (12.0, -0.2, 0.5), 26), "N7"),
    ("E76", b_night, wp("27-02", "工事") - 0.3, CC((-7.0, 0.3, 3.0), (40.0, 0.6, 0.9), 75), "N7"),   # v7 の確認役 2 回目：38 mm では工事が画面の 3% でコーンと分からない → 望遠で、前の明かりの先のコーンと矢印板を大きく（車の屋根は画面の下）   # v7 の確認役：前から振り返る向きでは、左右・前後が入れ替わり、工事が車のどこか分からなかった → 表のとおり車の後ろの上から、前の明かりの先のコーン   # 試しの絵：矢印板がカメラに近く、大きな光のかたまりだった → 引く
    ("E76b", b_night, wp("27-02", "どう") - 0.3, CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 40), "N7"),
    ("E77", b_night, s("27-03"), C((night_geo()["xc"] - 60.0, -70.0, 50.0), (night_geo()["xc"], 0.0, SKY_H), 26), "N7"),
    ("E78", b_night, s("27-04"), CC((-16.0, 1.0, 8.0), (18.0, -0.8, 2.5), 30), "N7"),   # v7 の確認役 2 回目（試しの絵：左に寄せても、自分の車が右の車線にいるように見えた → 後ろの高い所から、2 本の車線が分かるように）：右を向いたカメラでは、向かいの車が自分の車の正面から来るように見え、こわかった → 左に寄って前を向き、向かいの車が右の車線をすれ違うのが分かるように   # 下書きの見比べ：道の横からでは空の地図の板が真横近くで、赤い線の帯が画面を横切った → 止まった車の後ろの上から、向かいの車がコーンの横を通り、知らせの印が空へ上がるのを   # 試しの絵：道の上の低い所からでは、何が映っているか分からなかった → 道の右の上から、2 台の車と、上がる知らせの印と空の地図を 1 枚に
    ("E78b", b_night, wp("27-04", "知らせ") - 0.2, C((night_geo()["xc"] - 50.0, -60.0, 48.0), (night_geo()["xc"] + 30.0, 0.0, SKY_H), 26), "N7"),   # v7 の点検：下からでは、知らせの印が画面の上へ抜けて札ごと消え、空の地図に届くのが見えなかった → 空の地図の斜め上から、板を抜けて工事の所に届くのを
    ("E79", b_night, s("27-05"), C((night_geo()["xc"] - 50.0, -60.0, 48.0), (night_geo()["xc"] + 30.0, 0.0, SKY_H), 26), "N7"),
    ("E79b", b_night, wp("27-05", "出る") - 0.5, CC((1.3, 2.6, 0.75), (0.5, 0.86, 1.15), 40), "N7"),
    ("N80", b_nav, s("28-01"), CC((-0.6, 0.0, 1.35), (1.2, 0.0, 1.05), 30, (0.62, 0.0, 1.1), (0.95, 0.0, 1.02), d=2.2), "N"),
    ("B81", b_bridge, s("28-02"), C((SENSOR_X - 16.0, LANE_Y - 1.0, 1.8), (SENSOR_X, LANE_Y + 1.5, 4.6), 26, (SENSOR_X - 10.0, LANE_Y - 1.0, 2.4), (SENSOR_X, LANE_Y + 1.0, 5.6), d=3.0), "B"),
    ("T81", b_town, wp("28-02", "苦手") - 0.2, C((560.0, -300.0, 330.0), (258.0, 18.0, 0.0), 22), "T"),
    ("T82", b_town, s("28-03"), C((0.0, -480.0, 430.0), (0.0, -20.0, 0.0), 26), "T"),   # v7 の確認役：手前のはしの道の車の点が画面の下の外で、そこからの線が字幕を突き抜けた → 少し下を向けて、点が画面に入るように（計算：画面の下のはしから 3.4° 内）
    ("T83", b_town, s("28-04"), C((110.0, -20.0, 150.0), (0.0, 150.0, 35.0), 30), "T"),   # v7 の確認役 2 回目：カメラの近くを点が横切り、だいだいの印が字幕にくっついた → 少し引く   # 試しの絵：寄りすぎて線がごちゃごちゃ → 線を 28-03 だけにしたので、まとめる所に寄る（点が入り、印が外れるのが見えるように。引きでは小さかった）   # 試しの絵：寄りすぎて、線が画面を横切ってごちゃごちゃだった → 引く
    ("T84", b_town, s("28-05"), C((-80.0, -560.0, 480.0), (0.0, 40.0, 0.0), 26, (60.0, -560.0, 480.0), (40.0, 40.0, 0.0), d=6.0), "T"),
    ("T85", b_town, s("28-06"), C((0.0, -620.0, 540.0), (0.0, 30.0, 0.0), 26), "T"),
    ("C87", b_field, s("28-07"), C((0.5, 2.9, 0.6), (-1.6, 4.5, 0.32), 30), "C"),
    # 8章（K：夜の町の屋上と空の地図）
    ("K81", b_end, s("29-01"), C((-11.3, 11.1, 12.8), (-8.55, 9.45, 12.44), 40, (-11.0, 10.8, 12.78), (-8.55, 9.45, 12.44), 40, d=6.0), "K"),   # 屋上の上から、角に立つまるロボ（画面の右 1/3。左はカード）。試しの絵：6 m では小さかった → 3 m   # 下書きの点検：足が字幕の帯にかかった → 向ける所を 18 cm 下げ、まるロボを画面の上へ
    ("K82", b_end, s("29-02"), C((-10.7, 11.7, 12.6), (-8.4, 8.95, 12.45), 66), "K"),   # 下書きの点検：足が字幕の帯にかかった → 向ける所を 18 cm 下げ、まるロボを画面の上へ。2 回目：うなずきが画面の 4% → 寄る（決まり 6% 以上）
    ("K83", b_end, s("29-03"), C((-11.8, 10.5, 12.95), (-8.85, 9.5, 12.42), 58), "K"),   # 下書きの点検：足が字幕の帯にかかった → 向ける所を 18 cm 下げ、まるロボを画面の上へ
    ("K84", b_end, s("29-04"), C((-11.4, 11.1, 12.78), (-8.8, 9.65, 12.44), 54, (-11.8, 11.5, 12.8), (-8.8, 9.65, 12.44), 54, d=8.0), "K"),   # 下書きの点検：足が字幕の帯にかかった → 向ける所を 18 cm 下げ、まるロボを画面の上へ
    ("K85", b_end, s("30-01"), C((-60.0, 3.0, 5.5), (-37.0, -1.2, 3.0), 24, (-60.0, 3.0, 5.5), (-33.0, -1.2, 15.0), 24, d=4.4), "K"),   # 大通りの上の低い所から、はじめは 1 台の車 → 上がる点を追って空の地図へ向く（下書きの点検 2 回：車が画面の外だった・3 回目：向きを変えるのが速すぎた → 4.4 秒でゆっくり）
    ("K86", b_end, s("30-02"), C((-175.0, -115.0, 24.0), (0.0, 30.0, 14.0), 22, (-180.0, -95.0, 24.0), (0.0, 30.0, 14.0), 22, d=7.0), "K"),
    ("K87", b_end, s("30-03"), C((-45.0, -15.0, 22.0), (0.0, 80.0, 28.0), 26), "K"),
    ("K88", b_end, s("30-04"), C((-12.4, 9.4, 12.55), (-7.0, 9.0, 13.2), 28, (-19.5, 10.4, 13.3), (-4.0, 9.0, 15.5), 26, d=8.0), "K"),   # 試しの絵：はじめから遠くてまるロボが小さかった・下が切れた → 背中のすぐ後ろの低い所から引く
    # 8 秒をこえる同じ絵を、文の切れ目で替える（下書きの最初の点検。決まり：同じ絵を 8 秒以上続けない）
    ("A02a", b_drive, s("02-02"), CC((0.62, -0.22, 1.16), (0.95, 0.02, 1.02), 38), "A"),
    ("A04d2", b_drive, s("04-05"), CC((0.6, 0.25, 1.15), (0.95, 0.0, 1.02), 36, (0.66, 0.18, 1.13), (0.95, 0.0, 1.02), d=4.0), "A"),
    ("A04d3", b_drive, s("04-06"), CC((0.55, -0.2, 1.12), (0.95, 0.03, 1.0), 40), "A"),
    ("T06b", b_town, s("06-03"), C((-200.0, -330.0, 160.0), (0.0, 0.0, 0.0), 26), "T"),
    ("B07b2", b_bridge, s("07-03"), C((SENSOR_X - 2.0, LANE_Y - 2.2, 5.0), (SENSOR_X, LANE_Y, 6.4), 34), "B"),
    ("B08a", b_bridge, s("08-02"), C((SENSOR_X + 8.0, LANE_Y - 3.2, 4.6), (SENSOR_X, LANE_Y + 0.3, 3.7), 24), "B"),
    ("B08c", b_bridge, s("08-03"), C((SENSOR_X + 10.5, LANE_Y - 3.8, 4.6), (SENSOR_X, LANE_Y + 0.2, 3.3), 24), "B"),   # 感知器が画面の上の外にあり、はね返る「ピコン」と線の「ぽん」が鳴らなかった → 感知器から車の屋根・道まで 1 枚に
    ("B08d", b_bridge, s("08-04"), C((SENSOR_X + 11.0, LANE_Y - 4.0, 4.4), (SENSOR_X - 1.0, LANE_Y, 3.4), 24), "B"),   # （v1 の確認役 2 回目）車が映らず粒がひとりでに増えた → 下の車と粒を 1 枚に
    ("T09b", b_town, s("09-03"), C((180.0, -120.0, 200.0), (20.0, 120.0, 10.0), 26), "T"),
    ("T10b", b_town, s("10-05"), C((560.0, -300.0, 330.0), (258.0, 18.0, 0.0), 22), "T"),   # v1 点検：橋の輪が字幕の帯に重なった → 少し引いて下へ向ける（橋 y=466・トンネル y=173）
]
END_T = e("30-04") + 3.5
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
        fn(par)
        if os.environ.get("MARU_PLANONLY"):
            for m_ in MARU_ALL:
                p_ = m_.plan(END_T)
                for tq in [float(x) for x in os.environ.get("MARU_PROBE", "").split(",") if x]:
                    k_ = p_.kin(tq); print("PROBE %.2f roll=%.1f pitch=%.1f twist=%.1f iris=%s" % (tq, k_["roll"], k_["pitch"], k_["twist"], k_["iris"]))
            print("MARU_LATE", json.dumps(MARU_LATE, ensure_ascii=False)); sys.exit(0)
        bake_maru(t0, t1)
        for tq in [float(x) for x in os.environ.get("MARU_PROBE_BAKE", "").split(",") if x]:   # 点検用：焼いたあとの胴の向き（世界）
            bpy.context.scene.frame_set(f(tq))
            for o_ in bpy.data.objects:
                if o_.name.endswith("• torso") or o_.name.startswith(("Antenna light", "Maru body", "Lens maru")): print("BAKE %.2f %s %s %s" % (tq, o_.name, tuple(round(math.degrees(v), 1) for v in o_.matrix_world.to_euler()), tuple(round(v, 3) for v in o_.matrix_world.translation)))
        if cm is not None: cm(t0)
        for tq in [float(x) for x in os.environ.get("CAM_PROBE", "").split(",") if x]:   # 点検用：その時刻のカメラと、おじさんの車・点の場所
            bpy.context.scene.frame_set(f(tq)); cmo = bpy.context.scene.camera
            print("CAMPROBE %.2f cam=%s" % (tq, tuple(round(v, 2) for v in cmo.matrix_world.translation)), " ".join("%s=%s" % (k_, tuple(round(v, 2) for v in TRACK[k_][0].matrix_world.translation)) for k_ in ("owncar", "ownpt") if k_ in TRACK))
        FRS = tuple(int(x) for x in _opt("--frames", 2, ())) or None
        render_clip(CLIPNAME, t0, t1, OUTDIR, SAMPLES, RES, 1 if FRS else STEP, fr=FRS, stills=STILLS or None)
