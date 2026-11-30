# 17本目（カード）：3D の場面を声の時刻に合わせて動かして描く（9本目の scenes.py と同じ作り方）
# blender -b --factory-startup --python scenes.py -- <クリップ> <出力フォルダ> [--samples 4] [--res 480 270] [--step 3] [--stills 秒,秒] [--track]
#   PC の本番：... -- <クリップ> <出力> --samples 24 --res 1920 1080 --frames 0 99 --gpu --video --fast
#   舞台：A＝まるロボの家（b_house。S01 だけ夜 b_night）／C＝ネットのお店（b_shop）／I＝想像の場面（b_imag14・b_pip*。組み立てで青っぽくする）
#   舞台の組み立て（b_*）は、その舞台の動きを全部作り、カメラだけをクリップごとに選ぶ。絵コンテ表：../絵コンテ_v1.md
#   決まり：3D の中に字を書かない／まるロボは喋らない・本物の体を marumotion の予定で動かす（maru17.py）／動きは言い終えてから
#   この版は冒頭〜4章（S01〜S22。3章は 2026-11-24、4章は 2026-11-26 に足した）。舞台 D＝塔の中（b_ledger）§2.6：章ごとに動く下書きで OK をもらう
import os, sys, math, json
KIT_HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv[sys.argv.index("--") + 1:]
import bpy
import mathutils
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.wm.read_factory_settings(use_empty=True)
TEX = os.environ.get("TEX17") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex17")
exec(open(os.path.join(KIT_HERE, "kit17.py"), encoding="utf-8").read())
MAT = M if "M" in dir() else None
_K7 = KIT_HERE
exec(open(os.path.join(KIT_HERE, "..", "..", "ep06_haizen", "anim", "core.py"), encoding="utf-8").read().replace(
    'VO = os.path.join(KIT_HERE, "..", "voice")', 'VO = os.path.join(_K7, "..", "voice")'))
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


def F(off, lens=40, dz=0.35, t0=None, t1=None, off1=None):
    """まるロボを追うカメラ（足もとの root を追う）。off＝まるロボからのずれ（世界の向き）"""
    c = cam_follow(_M_[0].root, off, dz, lens); c.data.dof.aperture_fstop = 64.0
    if t0 is not None: key(c, "location", t0, off); key(c, "location", t1, off1)
    return c


def C(loc, tgt, lens=35, loc1=None, tgt1=None, lens1=None, d=8.0):
    """決まったカメラ（d 秒かけて loc → loc1 へゆっくり動く）"""
    def mk(t0):
        return cam(loc, tgt, lens, t0, t0 + d, loc1 or loc, tgt1 or tgt, lens1 or lens)
    return mk


def hold_key(ob, path, t, v):
    key(ob, path, t, v, "CONSTANT")


def pop_in(ob, t, s1=1.0, d=0.3):
    """t にぽんと出る（それまでは小さくして見えない）"""
    key(ob, "scale", -100.0, (0.001, 0.001, 0.001), "CONSTANT"); key(ob, "scale", t, (0.001, 0.001, 0.001)); key(ob, "scale", t + d, (s1, s1, s1))


def pop_out(ob, t, s0=1.0, d=0.25):
    key(ob, "scale", t, (s0, s0, s0)); key(ob, "scale", t + d, (0.001, 0.001, 0.001), "CONSTANT")


# ======================================================================== A：まるロボの家（冒頭〜2章の前半 S01〜S12）
#   家の中のまるロボは 0.40 倍（小さなロボ）。歩く速さは約 0.4 m/秒なので、置き場所を近くにまとめる（SKILL §5）
PH = (1.42, 0.98, 0.0)          # 床に置いたスマホ（画面が上）。金庫の近く（走って 1 秒ほど）
HOUSE_S = 0.40
SAFE = (0.8, 1.85, 0.0)          # 金庫（前＝−y。とびらの面は y=1.64）
SAFE_FRONT = (0.8, 0.95, 0.0)    # 金庫の前に立つ所。v1 のコメント「ドア開ける時にまるロボの体を貫通」：1.12 では開け閉めのとびらの先（蝶つがいから 0.45 m）が体を通った → とびらの届かない 0.95 に
DIAL_SPOT = (0.83, 1.31, 0.0)    # ダイヤル（とびらの右上）に頭を押し当てて回す所。とびらが閉まってから近づく
HOME = (1.16, 0.55, 0.0)
PH_SPOT = (1.16, 0.98, 0.0)      # スマホをのぞく所
RACK = (0.12, 1.32, 0.0)         # 帽子かけ
UNDER_RACK = (0.53, 1.12, 0.0)   # v1 の点検：0.34 では帽子かけの台のふちに乗りかけ、跳ぶと頭がかぎに当たっていた（hitcheck。体の半径は約 0.23 m）
TRASH = (1.95, 1.45, 0.0)
TRASH_FRONT = (1.95, 1.08, 0.0)
DOOR_SPOT = (2.48, 0.90, 0.0)    # 窓（y 〜0.65）と、右どなりのとびら（y 1.12〜1.78）のあいだ。両方をのぞける所（v1 の点検で足した）
WIN_SPOT = (2.50, 0.45, 0.0)     # 窓の下（窓は右のかべ x=3、y −1.05〜0.65。ベッドは y −0.35 より手前なので、窓の北の端に寄せる）
ENV = (0.50, 0.80, 0.0)          # S01 の封筒（まるロボの左手前）
CARD_FLOOR = (0.8, 1.40, 0.0)    # 09-01 で金庫から出て、床に落ちるカード（まるロボと金庫の間）
TILE_C = (0.92, 1.48, 0.70)       # v1 の点検：0.8 では帽子かけの枝が「3」の前に重なった → 右へ 0.12。 タイルの列のまん中（前＝−y。金庫の前の宙）。まるロボのアンテナの先も約 0.70 m なので、列を正面から映すカメラは 1.0 m の高さから（v1 の点検：アンテナの玉が数字を隠した）
TILE_C2 = (0.92, 1.48, 0.90)      # 紫のカードの列（11-06）
TWR_B = (7.0, -0.45, 0.0)        # 窓の外の遠くの塔（青い旗）。空の板（x=9）より手前に置く（試しの絵：板のうしろで見えなかった）
TWR_P = (7.4, 0.6, 0.0)         # 紫の旗の塔（11-06）
TOWN_X = 3.0


def town_view17(x1=TOWN_X, night=False):
    """窓の外：遠くの町の建物と、カードの会社の塔（青い旗。2章で指す）"""
    random.seed(7)
    for k in range(7):
        y = -3.2 + k * 1.05; h = random.uniform(2.6, 3.8)
        if abs(y - (-0.35)) < 0.9: continue
        o = cube(mat("townb%d" % k, random.choice(["#B9C3CF", "#C7CED8", "#AEB9C6"]), rough=0.8), (x1 + 6.4, y, h / 2 - 0.3), (0.4, 0.9, h)); o.visible_shadow = False
    tb = tower(TWR_B, flag=BLUE_C, s=0.6, night=night)   # v1 の点検：0.75 では窓わくから屋根と旗がはみ出し、白い柱に見えた      # 木より大きく（試しの絵：木にかくれて屋根の先しか見えなかった）
    for o in [tb["root"]] + list(tb["root"].children_recursive):
        if hasattr(o, "visible_shadow"): o.visible_shadow = False
    return tb


def _house_common(night=False):
    room(window=True); door17()
    tb = town_view17(night=night)
    sf = safe(SAFE, 0.0); track("safe", sf["root"], 0.3); track("safe_door", sf["door"], 0.0); track("safe_in", sf["shelf"], 0.03)
    hat_rack(RACK); tr = trash_can(TRASH); track("trash", tr["root"], 0.25)
    if night:
        # 夜（試しの絵の点検：昼の明るさのままだった）：日の光を消し、部屋の照明をほぼ消して、机の電気スタンドだけ明るく。
        #   窓の外の空も暗くし、月の青い光を少し。まるロボと金庫のあたりは、スタンドの光で見える
        for l_, e_ in LIGHTS:
            l_.data.energy = e_ * (1.6 if (l_.type == 'POINT' and e_ < 40) else 0.04)
        for o_ in bpy.data.objects:
            if o_.type == 'LIGHT' and o_.data.type == 'SUN': o_.data.energy = 0.0
        for n_, s_ in GLOWS_W: n_.inputs["Strength"].default_value = s_ * 0.05
        bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.02
        bpy.ops.object.light_add(type='SUN', location=(0, 0, 5)); mo = bpy.context.object; mo.rotation_euler = (R(60), 0, R(70)); mo.data.energy = 0.35; mo.data.color = (0.62, 0.72, 1.0)
        bpy.ops.object.light_add(type='POINT', location=(0.9, 0.9, 0.9)); fl = bpy.context.object; fl.data.energy = 6.0; fl.data.color = (1.0, 0.85, 0.65); fl.data.shadow_soft_size = 0.4
    return sf, tr, tb


# v10 のコメント「カードが頭貫通してる」：本物の体の頭のてっぺんは胴の中心から 0.49（Ivory ceramic body の大きさ z）。0.47 では
#   カードのまん中を頭が 0.9 cm 突き抜けた（カードは角の 8 点しかないので、点で数える道具では見つからなかった → anim/card_head.py で板の下の面を格子で数える）
CARD_ON_HEAD_Z = 0.495


def b_night(cl):
    """S01：夜。封筒からカードが出て、まるロボが頭に載せて金庫へ運び、しまってダイヤルを回す"""
    sf, tr, tb = _house_common(night=True)
    envelope(ENV, 20.0)
    M = MaruR((0.80, 0.66, 0.0), face=180.0, s=HOUSE_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)     # 金庫に向いて立つ（歩くのはまっすぐ前へ 0.46 m。向きを変えない）
    t_card = w("01-01", "1枚") - 0.1
    # カード：封筒の上に出る → まるロボの頭に載る（胴の子。胴の中の寸法は大きさ 1 のときの寸法）→ 01-03 で金庫の棚へ
    cfree = card_obj((ENV[0], ENV[1], 0.02), (0, 0, R(20))); track("card", cfree, 0.0)
    key(cfree, "location", -100.0, (ENV[0], ENV[1], 0.0), "CONSTANT"); key(cfree, "location", t_card, (ENV[0], ENV[1], 0.0))
    key(cfree, "location", t_card + 0.6, (ENV[0] - 0.05, ENV[1], 0.18)); ev(t_card, "swish", 0.25, "card")
    key(cfree, "location", t_card + 1.2, (0.80, 0.66, 0.50))              # v1 の点検：封筒の上で消えて頭に出ていた → 頭の上まで飛んでから、頭の上のカードに替える
    hide_key(cfree, -100.0, True); hide_key(cfree, t_card, False); hide_key(cfree, t_card + 1.2, True)
    for o in cfree.children: hide_key(o, -100.0, True); hide_key(o, t_card, False); hide_key(o, t_card + 1.2, True)
    hc = empty((0, 0, 0)); hc.parent = M.torso; hc.location = (0, 0.0, CARD_ON_HEAD_Z)
    chead = card_obj((0, 0, 0), (0, 0, R(90)), w=0.17 / HOUSE_S, parent=hc)
    t_in = e("01-03") - 0.5                 # 棚へ入れる時刻（金庫の前に着いて、向き終わってから）
    for o in [chead] + list(chead.children): hide_key(o, -100.0, True); hide_key(o, t_card + 1.2, False); hide_key(o, t_in, True)
    cshelf = card_obj((0, 0, 0), (0, 0, 0), parent=sf["shelf"]); track("card_safe", cshelf, 0.0)
    for o in [cshelf] + list(cshelf.children): hide_key(o, -100.0, True); hide_key(o, t_in, False)
    # v1 のコメント「カードが頭貫通してる」：カードが頭の前（棚から 0.30 m 手前）にいきなり出て、頭と重なっていた → 頭の上から棚まで飛ぶ
    hide_key(cshelf, t_in, True); hide_key(cshelf, t_in + 0.7, False)
    for o in cshelf.children: hide_key(o, t_in, True); hide_key(o, t_in + 0.7, False)
    bpy.context.view_layer.update(); sp_ = sf["shelf"].matrix_world.translation.copy()
    cfly = card_obj((0, 0, 0), (0, 0, R(90))); hp_ = (SAFE_FRONT[0], SAFE_FRONT[1], 0.486)     # v11：頭のカード（CARD_ON_HEAD_Z）の高さから飛ぶ（入れ替えで 1.4 cm 跳ねていた）
    key(cfly, "location", -100.0, hp_, "CONSTANT"); key(cfly, "location", t_in, hp_)
    key(cfly, "location", t_in + 0.35, (sp_.x, (hp_[1] + sp_.y) / 2, max(hp_[2], sp_.z) + 0.08)); key(cfly, "location", t_in + 0.66, tuple(sp_))     # v11：棚のカードに替わる（t_in + 0.7）前に着ききる（1.2 cm 下がっていた）
    key(cfly, "rotation_euler", t_in, (0, 0, R(90))); key(cfly, "rotation_euler", t_in + 0.66, (0, 0, 0))
    for o in [cfly] + list(cfly.children): hide_key(o, -100.0, True); hide_key(o, t_in, False); hide_key(o, t_in + 0.7, True)
    ev(t_in + 0.5, "slide", 0.3, "safe")
    # まるロボ：封筒の前 → カードが頭に（01-01）→ うれしくて跳ねる（01-02）→ 金庫へ歩く（01-03）→ とびらを閉めてダイヤル（01-04）→ 得意顔
    M.at(t_card + 0.2, face=210.0, look=-15)                             # 左の封筒を見る
    M.at(t_card + 1.6, face=180.0, look=10)
    M.hops(w("01-02", "はじめて") + 0.1, n=2); ev(w("01-02", "はじめて") + 0.1, "beep_happy", 0.35, "maru_c")
    M.walk(e("01-02") + 0.3, s("01-03") + 2.4, SAFE_FRONT)
    M.push(t_in - 0.2, 0.15)
    safe_open(sf, -100.0, 0.01); key(sf["door"], "rotation_euler", -50.0, (0, 0, R(-105)), "CONSTANT")
    t_cl = w("01-04", "閉めて") - 0.45                                  # v1 のコメント（とびらが体を通る）：閉まりきってからダイヤルへ歩き出すよう、「閉めて」の言葉で閉める
    safe_close(sf, t_cl, 0.5); ev(t_cl + 0.5, "click", 0.4, "safe")
    # v1 のコメント「くるくるは頭でやってる感じにして」：とびらが閉まってからダイヤルへ近づき、頭を押し当てて、体を左右にゆらして回す
    t_dl = w("01-04", "ダイヤル") + 0.2                                    # 着く時刻（歩く命令は着く時刻から逆算して歩き出す。閉まりきる t_cl+0.5 より前に歩き出さない）
    # 歩くと 39 cm に 2 秒かかり、とびらが閉まる前に歩き出した → 閉まりきってから、前へ 2 回ぴょんと跳んで近づく（向きは変えない）
    M.hopto(t_dl, DIAL_SPOT)
    M.wobble(t_dl + 0.05, t_dl + 1.1, deg=16, period=0.45)
    safe_dial(sf, t_dl + 0.05, 1.05, 1.3); ev(t_dl + 0.1, "dial", 0.35, "safe")
    # ふり向く（半回転で 4 秒）のはやめ、金庫の横のカメラから、ダイヤルに頭を押し当てる顔とうなずく所を見せる（v1 のコメント「くるくるは頭で」）
    M.blink(w("01-04", "ひと安心"))
    M.nod(w("01-04", "ひと安心") + 0.1, n=1)


def b_house(cl):
    """S02〜S12：朝の家。知らせ → 金庫 → 探偵の帽子 → 3 か所を調べる → ころん → カードを出す → 数字のタイル"""
    sf, tr, tb = _house_common()
    ph, scr = phone_seq(PH, 90.0, [(0.0, os.path.join(TEX, "ph_home.png")), (w("02-01", "ブルッ") - 0.2, os.path.join(TEX, "ph_notice.png"))], glow=1.6)
    track("phone", ph, 0.0)
    t_n = w("02-01", "ブルッ") - 0.25
    ev(t_n, "buzz", 0.45, "phone")
    for k in range(7): key(ph, "rotation_euler", t_n + k * 0.06, (0, 0, R(90 + (3 if k % 2 else -3))))
    key(ph, "rotation_euler", t_n + 0.45, (0, 0, R(90)))
    cshelf = card_obj((0, 0, 0), (0, 0, 0), parent=sf["shelf"]); track("card_safe", cshelf, 0.0)
    M = MaruR(HOME, face=180.0, s=HOUSE_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    t_hat = w("04-01", "帽子") + 0.2
    hat_on_maru(M, t_hat, RACK, 0.86)
    # 02：知らせ → スマホへ → え？ → 金庫へ走る → 開ける → 中にある → 首をかしげる
    M.act(t_n + 0.25, "wake")
    M.walk(t_n + 1.4, s("02-02") + 1.9, PH_SPOT)
    M.at(s("02-02") + 2.0, face=90.0, look=-25)
    M.surprise(s("02-04") + 0.15)
    M.at(e("02-04") - 0.3, look=0)
    # v1 の点検：「あわてて」なのにいつもの速さで、開くのは次の文の頭だった → 早めに急いで向かい、「開ける」の言葉で開く
    M.walk(e("02-04") - 0.9, s("02-05") + 0.6, SAFE_FRONT)
    M.at(s("02-05") + 0.65, face=180.0)
    t_op = e("02-05") - 0.05                                               # 着いて向き直る所（向きは 2 秒遅れる）で、「開けると……」の間に開く。カットの中で開き終わる
    safe_open(sf, t_op, 0.7); ev(t_op, "click", 0.4, "safe"); ev(t_op + 0.2, "creak_s", 0.3, "safe")
    M.peer(s("02-06") + 0.8, 1.4)
    M.at(s("02-07") + 0.1, face=90.0)                                       # 右へ 90 度向いて、首をかしげる（斜め前のカメラに顔を見せる。半回転は 3 秒以上かかり声に遅れる）
    M.confused(s("02-07") + 2.0)
    safe_close(sf, e("02-08") + 0.2, 0.5); ev(e("02-08") + 0.7, "click", 0.3, "safe")
    M.at(s("03-03") + 0.2, look=-10)
    M.at(s("03-05") + 0.2, face=-90.0)                                     # 帽子かけを見る
    # 04：帽子かけの下へ → 跳ぶ → 帽子が頭に → 得意顔 → 見回す
    M.walk(s("04-01") - 0.8, w("04-01", "帽子") - 0.5, UNDER_RACK)
    M.hop(w("04-01", "帽子") - 0.35, h=0.10, d=0.45); ev(t_hat, "puff", 0.4, "maru_c")
    M.at(s("04-02") + 0.1, face=-30.0)
    M.blink(w("04-02", "探偵") + 0.2)
    ev(w("04-02", "虫めがね") + 0.1, "shimmer", 0.3, "maru_c")            # v1 の点検（確認役）：表の「きらっ」がなかった
    M.look_around(s("04-03") + 0.2)
    # 04-04：3 か所に丸い光（窓・ゴミ箱・スマホ）
    for k_, (pp, nm) in enumerate((((2.92, -0.2, 1.45), "spot1"), ((TRASH[0], TRASH[1], 0.32), "spot2"), ((PH[0], PH[1], 0.06), "spot3"))):
        sp = sphere(glow_mat("spotglow", "#FFD24A", 3.0), pp, 0.02, seg=24); track(nm, sp, 0.0)      # 小さく（試しの絵：大きな白い光の玉に見えた。番号の札は 2D で出す）
        t_ = w("04-04", "1つずつ") + 0.1 + 0.55 * k_
        pop_in(sp, t_, 1.0, 0.3); ev(t_, "pi", 0.3, nm); pop_out(sp, e("04-04") + 0.3, 1.0, 0.3)   # v1 の点検：札が消えたあとも 08-04 まで残り、何の光か分からなかった → 番号の札と一緒に消す
    # 05：窓へ歩いて、のぞく（窓のまわり・すき間）→ 首を振る
    # v1 の点検（ユーザーの選択「部屋にとびらを足す」）：窓をのぞく →「とびらのすき間」で、窓の右どなりのとびらへ横に 2 回跳んで、下のすき間をのぞく
    M.walk(s("04-04") + 0.3, s("05-01") + 3.0, DOOR_SPOT)
    M.at(s("05-01") + 3.1, face=90.0)                                     # 窓ととびらのあいだで、かべに向く（向き直りは遅いので、首をかしげてのぞく）
    M.tilt(w("05-02", "窓") - 0.3, -14.0); M.peer(w("05-02", "窓") - 0.1, 0.9)       # 窓（右手）のほうへかしげてのぞく
    M.tilt(w("05-02", "とびら") - 0.3, 14.0); M.at(w("05-02", "とびら") - 0.2, look=-18)   # とびら（左手）のほうへかしげて、下を見る
    M.peer(w("05-02", "すき間") - 0.1, 1.0)
    M.tilt(e("05-02") - 0.1, 0.0); M.at(e("05-02"), look=0)
    M.at(e("05-02") + 0.1, face=20.0)                                       # 手前へ向き直って、首を横に振る
    M.shake(w("05-03", "ありません") + 0.5)   # 音は首振りが自分で鳴らす（v1 の点検：重ねて 2 回鳴っていた）
    # 06：ゴミ箱の前へ → 押して倒す → 紙くずが広がる → 封筒をのぞく → 首を振る
    M.walk(e("05-03") + 0.1, s("06-01") + 2.4, TRASH_FRONT)
    M.at(s("06-01") + 2.5, face=180.0)
    t_push = w("06-02", "ひっくり返して") + 0.3
    M.push(t_push - 0.25, 0.25)
    # v1 の点検：底のまん中を軸に倒していて、倒れると半分が床にめりこみ「青いかたまり」に見えた → 底のふち（+y 側）を軸に倒す（半径 0.10）
    rt = tr["root"]; T_ = tuple(rt.location)
    for tt, th in ((t_push, 0.0), (t_push + 0.18, -45.0), (t_push + 0.35, -88.0)):
        c_, s_ = math.cos(R(th)), math.sin(R(th))
        key(rt, "rotation_euler", tt, (R(th), 0, 0)); key(rt, "location", tt, (T_[0], T_[1] + 0.1 - 0.1 * c_, -0.1 * s_))
    ev(t_push + 0.3, "rustle", 0.5, "trash")
    random.seed(17)
    for k_, p_ in enumerate(tr["papers"]):                                 # 紙くずは、ゴミ箱から外して、場面の座標で口から広げる
        p_.parent = None
        dx, dy = random.uniform(-0.3, 0.3), random.uniform(0.35, 0.6)
        key(p_, "location", -100.0, (T_[0], T_[1], 0.18), "CONSTANT"); key(p_, "location", t_push + 0.25, (T_[0], T_[1] + 0.25, 0.1)); key(p_, "location", t_push + 0.7 + 0.05 * k_, (T_[0] + dx, T_[1] + dy, 0.03))
    env2 = envelope((TRASH[0] + 0.12, TRASH[1] + 0.42, 0.0), -30.0)
    for o in [env2] + list(env2.children): hide_key(o, -100.0, True); hide_key(o, t_push + 0.5, False)
    M.peer(w("06-02", "封筒") + 0.2, 1.3)
    M.at(s("06-03") + 0.1, face=90.0)                                       # 右へ 90 度向いて、首を横に振る（斜め前のカメラ）
    M.shake(w("06-03", "どこにも") + 1.6)   # 音は首振りが自分で鳴らす（v1 の点検：重ねて 2 回鳴っていた）
    # 07：スマホのほうを向いて、首を横に振る（使っていない）
    M.at(s("07-01") + 1.2, face=-75.0)                                    # スマホ（左の手前）のほうを向く
    # v1 の点検：07-02 を作り直して短くなり、07-03 までの間が 2.0 秒あいた → 「振りました」に合わせて振り始め、その間に振り終える
    M.shake(e("07-02") - 0.6)   # 音は首振りが自分で鳴らす（v1 の点検：重ねて 2 回鳴っていた）
    # 08-01：3 つの小窓の間に、金庫の前へ戻る（v1 の点検：09-01 の中で歩くと、起き上がる・取り出すが言葉に間に合わなかった）
    M.walk(e("07-03") + 0.2, s("08-02") - 0.4, SAFE_FRONT)
    M.at(s("08-02") - 0.3, face=180.0)
    # 08：ころん（後ろへひっくり返る。足が斜め上）→ 目の光が下がる → 「？」
    #   v1 の点検：tumble_back は背中から座りこむだけで「反っているだけ」に見えた。5本目のユーザーの決まり「コロンはひっくり返る感じに」
    t_t = w("08-02", "ころん") - 0.1
    M.flip(t_t, 0.75); ev(t_t + 0.5, "boing", 0.35, "maru_c"); ev(t_t + 0.75, "land", 0.3, "maru_c")
    M.glow(s("08-03") + 0.3, 0.35, 0.6)
    M.glow(s("09-01") - 0.3, 0.9, 0.4)
    # 09：「起き上がって」で起きる → 押すと開く → カードがすべり出て床へ（まるロボと金庫の間）→ とびらが閉まる。全部 09-01 の言葉の中
    M.flip_back(w("09-01", "起き上がって") - 0.2, 0.6); ev(w("09-01", "起き上がって") + 0.4, "land", 0.25, "maru_c")
    t_o2 = w("09-01", "金庫から")                                         # 「金庫から」で押して開ける（v1 の点検：前は文の終わりで、言葉より 2 秒遅れた）
    M.push(t_o2 - 0.25, 0.15)
    safe_open(sf, t_o2, 0.6); ev(t_o2, "click", 0.4, "safe")
    key(cshelf, "location", t_o2 + 0.5, (0, 0, 0)); key(cshelf, "location", t_o2 + 1.2, (0, -0.30, 0.02))
    hide_key(cshelf, t_o2 + 1.3, True)
    for o in cshelf.children: hide_key(o, -100.0, False); hide_key(o, t_o2 + 1.3, True)
    cf = card_obj((CARD_FLOOR[0], CARD_FLOOR[1] + 0.1, 0.24), (0, 0, R(90))); track("card_floor", cf, 0.0)      # 横の寄り（東から）で番号がさかさにならない向き
    for o in [cf] + list(cf.children): hide_key(o, -100.0, True); hide_key(o, t_o2 + 1.3, False)
    key(cf, "location", t_o2 + 1.3, (CARD_FLOOR[0], CARD_FLOOR[1] + 0.1, 0.24)); key(cf, "location", t_o2 + 1.8, (CARD_FLOOR[0], CARD_FLOOR[1], 0.003)); ev(t_o2 + 1.8, "tap", 0.3, "card_floor")
    safe_close(sf, t_o2 + 2.2, 0.5); ev(t_o2 + 2.7, "click", 0.3, "safe")
    M.peer(t_o2 + 2.0, 1.2)
    # 10：虫めがねでのぞく → タイルが浮かぶ
    M.peer(s("10-01") + 0.2, 1.4)
    base, tl = tile_row(TILE_C, face=0.0)
    for k_, d_ in enumerate(tl):
        r_ = d_["root"]; p1 = tuple(r_.location)
        track("tile%d" % k_, r_, 0.0)
        t_ = w("10-02", "数字が") + 0.15 * k_
        key(r_, "location", -100.0, (CARD_FLOOR[0] - TILE_C[0] + (k_ - 3.5) * 0.02, -(CARD_FLOOR[1] - TILE_C[1]), -TILE_C[2]), "CONSTANT")
        key(r_, "location", t_, (CARD_FLOOR[0] - TILE_C[0] + (k_ - 3.5) * 0.02, -(CARD_FLOOR[1] - TILE_C[1]), -TILE_C[2]))
        key(r_, "location", t_ + 0.8, p1)
        key(r_, "scale", -100.0, (0.15, 0.15, 0.15), "CONSTANT"); key(r_, "scale", t_, (0.15, 0.15, 0.15)); key(r_, "scale", t_ + 0.8, (1, 1, 1))
    ev(w("10-02", "数字が"), "float", 0.4, "tile3")
    M.at(e("10-02") + 0.2, look=20)
    M.at(s("10-06") + 0.2, look=22)
    # 11：はじめの 2 枚が青く → 窓の外の塔 → 青い光の点が塔へ → 紫のカードの列
    for k_ in (0, 1): tile_color(tl[k_], w("11-01", "はじめ") - 0.1, BLUE_C)
    ev(w("11-01", "はじめ"), "pi", 0.35, "tile0")
    dot = sphere(glow_mat("dotblue", BLUE_C, 6.0), (0, 0, 0), 0.08, seg=16); track("dot", dot, 0.0)   # v1 の点検：0.035 m では見えなかった
    t_d = w("11-05", "同じ塔") - 0.3
    p0 = (TILE_C[0] - 0.5, TILE_C[1] - 0.02, TILE_C[2]); p1 = (TWR_B[0] - 0.6, TWR_B[1], 1.9)
    key(dot, "location", -100.0, p0, "CONSTANT"); key(dot, "location", t_d, p0); key(dot, "location", t_d + 1.4, p1)
    hide_key(dot, -100.0, True); hide_key(dot, t_d, False); hide_key(dot, t_d + 1.5, True)
    ev(t_d, "whoosh", 0.3, "dot")
    base2, tl2 = tile_row(TILE_C2, face=0.0, num=OTHER)   # v1 の点検：上の段も同じ数字で、「別の印」が絵に出ていなかった → はじめの 2 けただけちがう
    t_p = w("11-06", "別の") - 0.2
    pop_in(base2, t_p, 1.0, 0.35); ev(t_p, "pop", 0.35, "tile3")
    for k_ in (0, 1): tile_color(tl2[k_], t_p + 0.5, PURP_C)
    ev(t_p + 0.5, "pi", 0.35, "tile3")
    pop_out(base2, s("12-01") - 0.1, 1.0, 0.3)
    tp = tower(TWR_P, flag=PURP_C, s=0.6)
    pop_in(tp["root"], t_p + 0.4, 0.75, 0.4)
    # 12：青の 2 枚は消え、最後の 1 枚が橙 → 前の 7 枚から光が集まる
    for k_ in (0, 1): tile_off(tl[k_], s("12-01") - 0.1)
    tile_color(tl[7], w("12-01", "最後") - 0.1, ORANGE_C); ev(w("12-01", "最後"), "pi", 0.35, "tile7")
    M.at(s("12-02") + 0.3, look=10); M.confused(w("12-02", "役目") - 0.2)
    t_g = w("12-03", "前に") + 0.1
    for k_ in range(7):
        g = sphere(glow_mat("gath", "#FFF2C8", 10.0), (0, 0, 0), 0.022, seg=12)
        a_ = tl[k_]["root"].location; q0 = (TILE_C[0] + a_[0], TILE_C[1] - 0.03, TILE_C[2] + 0.07); q1 = (TILE_C[0] + tl[7]["root"].location[0], TILE_C[1] - 0.03, TILE_C[2])
        key(g, "location", -100.0, q0, "CONSTANT"); key(g, "location", t_g + 0.12 * k_, q0); key(g, "location", t_g + 0.12 * k_ + 1.1, q1)
        hide_key(g, -100.0, True); hide_key(g, t_g + 0.12 * k_, False); hide_key(g, t_g + 0.12 * k_ + 1.15, True)
    ev(t_g, "shimmer", 0.3, "tile7")
    M.nod(s("12-06") + 0.4, n=1)


# ======================================================================== C：ネットのお店（S13〜S14）
SHOP_S = 0.72
TWR_SHOP = (7.5, 8.0, 0.0)        # v1 の点検：13-07 の引きで、遠くの塔が建物にかくれて小さかった → 近く・大きく
SHOP_TILE_C = (0.0, 2.15, 1.95)     # レジの奥の宙（門の外からも、門の中に見える）


def b_shop(cl):
    S_ = shop(); track("register", S_["screen"], 0.0); track("gate", S_["lamp"], 0.0)
    tw = tower(TWR_SHOP, flag=BLUE_C, s=1.6); track("tower", tw["top"], 0.0)
    keys = S_["keys"]
    for ch_, ke_ in keys.items(): track("key" + ch_, ke_, 0.0)
    # 画面：打つたびに 1 つずつ入る → 7 つ目をまちがえる → 赤 → 打ち直す → 緑
    seq = []
    t3 = w("13-03", "1けたずつ") - 0.1
    press = []
    for k_ in range(6): press.append((t3 + 0.55 * k_, NUM[k_], "reg_%d" % (k_ + 1)))
    t4 = w("13-04", "となり") - 0.2
    press.append((t4, WRONG[6], "reg_w7"))
    press.append((s("13-05") + 0.2, NUM[7], "reg_w8"))
    states = [(0.0, "reg_0")] + [(t + 0.08, img) for t, _, img in press]
    t_bad = s("13-06") - 0.05
    states.append((t_bad, "reg_wrong"))
    t10 = w("13-10", "打ち直す") - 0.3
    re_ = [(t10, "reg_6"), (t10 + 0.5, "reg_7"), (t10 + 1.0, "reg_8")]
    for t, nm in re_: press.append((t, NUM[int(nm.split("_")[1]) - 1], nm))
    states += [(t + 0.08, nm) for t, nm in re_]
    t_ok = s("13-11") + 0.1
    states.append((t_ok, "reg_ok"))
    states.append((s("14-01") + 0.3, "reg_nocheck"))
    states.append((s("14-04") - 0.1, "reg_wrong"))
    states.append((e("14-04") + 0.5, "reg_0"))
    reg_screen(S_["screen"], sorted(states))
    for t, ch, _ in press:
        press_key(keys[ch], t); ev(t + 0.05, "key", 0.3, "key" + ch)   # v1 の点検：画面が映っていないキーの寄りで音が消えた → 押したキーで「映っているか」を見る
    ev(t_bad + 0.05, "buzz_ng", 0.45, "register"); ev(t_ok + 0.05, "chime_ok", 0.45, "register")
    # 13-07：会社（遠くの塔）に聞くまでもなく、その場ではじかれる → レジから塔のほうへ出かけた光の点が、門で止まって消える（v1 の点検：何も起きず、言葉が絵に出ていなかった）
    t_q = w("13-07", "聞く") - 0.2
    dq = sphere(glow_mat("dotq", BLUE_C, 6.0), (0, 0, 0), 0.12, seg=16); track("dotq", dq, 0.0)
    key(dq, "location", -100.0, (0.0, 1.2, 1.5), "CONSTANT"); key(dq, "location", t_q, (0.0, 1.2, 1.5)); key(dq, "location", t_q + 0.9, (0.0, -0.05, 2.15))
    hide_key(dq, -100.0, True); hide_key(dq, t_q, False)
    pop_out(dq, w("13-07", "その場") + 0.1, 1.0, 0.35); ev(w("13-07", "その場") + 0.1, "x_mark", 0.3, "gate")
    ev(s("14-04") + 0.05, "buzz_ng", 0.3, "register")
    # まるロボ（0.72 倍）：門の前 → 中へ歩く → キーの前で押す → むっ → 打ち直す → うなずく
    M = MaruR((0.0, -1.3, 0.0), face=180.0, s=SHOP_S); track("maru", M.body, 0.6); track("maru_top", M.body, 0.75)
    M.at(s("13-01") + 0.3, look=12)
    M.walk(s("13-02") + 0.1, s("13-02") + 3.0, (0.0, 0.62, 0.0))
    M.at(s("13-02") + 3.1, face=180.0)
    for t, _, _ in press: M.push(t - 0.12, 0.12)
    M.surprise(t_bad + 0.1)
    M.at(s("13-08") + 0.2, face=150.0)
    M.blink(w("13-08", "むっと") - 0.1, d=0.5); ev(w("13-08", "むっと"), "beep_hmph", 0.35, "maru_c")
    M.at(t10 - 0.4, face=180.0)
    M.hops(t_ok + 0.3, n=2)
    M.at(e("14-04") + 0.3, face=180.0, look=0)
    M.at(s("14-05") + 0.2, face=180.0, look=22)                         # レジの奥の宙のタイルを見上げる（歩かない）
    M.nod(w("14-08", "決まり") + 0.2, n=2)
    # 14-05〜：門の上の宙にタイルの列
    base, tl = tile_row(SHOP_TILE_C, face=0.0, size=0.2, gap=0.04)
    for k_, d_ in enumerate(tl): track("stile%d" % k_, d_["root"], 0.0)
    pop_in(base, s("14-05") - 0.4, 1.0, 0.5); ev(s("14-05") - 0.3, "float", 0.35, "stile3")
    for k_ in range(2, 7): tile_color(tl[k_], w("14-06", "1人1人") - 0.1, "#FFFFFF", 4.0)
    ev(w("14-06", "1人1人"), "pi", 0.3, "stile4")
    for k_ in range(2, 7): tile_off(tl[k_], s("14-07") - 0.05, s0=4.0)
    for k_ in (0, 1): tile_color(tl[k_], w("14-07", "会社") - 0.1, BLUE_C)
    for k_ in range(2, 7): tile_color(tl[k_], w("14-07", "1人1人") - 0.1, "#FFFFFF", 4.0)
    tile_color(tl[7], w("14-07", "検算") - 0.1, ORANGE_C)
    for wd in ("会社", "1人1人", "検算"): ev(w("14-07", wd), "pi", 0.3, "stile4")
    # 14-09：空が少し暗く → 14-10：門の内側の奥に、黒い影がうっすら
    bg = bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"]
    for t, v in ((s("14-09") - 0.1, 0.9), (s("14-09") + 1.2, 0.35)):
        bg.default_value = v; bg.keyframe_insert("default_value", frame=f(t))
    sh = shadow((0.0, 3.7, 0.0), face=0.0, s=1.0); track("shadow", sh.root, 1.5)
    pop_in(sh.root, w("14-10", "悪いこと") - 0.2, 1.0, 1.2); ev(w("14-10", "悪いこと"), "low_wind", 0.3, "shadow")
    # v1 の点検：カットごとに鳴らした町の音が、4〜5 秒ごとの「プツッ」に聞こえた。SKILL §3「ずっと流す効果音（町の音など）は入れない」→ 鳴らさない


def cl_t0():
    return CLOCK["T0"]


# ======================================================================== I：想像の場面（14-02・14-03。組み立てで青っぽくする）
def b_imag14(cl):
    world("#D7E6F2", 0.8)
    plane(noise_mat("imgground", "#C9D3C0", "#BFC9B6", 5.0, 0.9), (0, 0, 0), (60, 60))
    sun(rot=(50, 0, -25), energy=3.0, col="#FFF1DC", angle=6)
    tw = tower((0.0, 6.0, 0.0), flag=BLUE_C, s=1.0); track("tower", tw["top"], 0.0)
    lh = little_house((4.2, 2.6, 0.0), face=-20.0); track("post", lh["post"], 1.0)
    p = walker((3.9, 1.2, 0.0), 160.0, shirt="#C77D4A")
    track("stranger", p.head, 0.0)
    # 打ちまちがえた番号の札（小さなタイルの列）が、塔へ飛び、塔の窓の前で別の札と重なる
    # v1 の点検：0.12 m のタイルは、9 m 先のカメラから細い線にしか見えず、飛ぶのが分からなかった → 0.32 m に。数字は打ちまちがえた番号
    base, tl = tile_row((-3.0, 0.0, 1.2), face=0.0, size=0.32, gap=0.04, num=WRONG)
    base2, tl2 = tile_row((0.0, 5.0, 3.0), face=0.0, size=0.32, gap=0.04, num=WRONG)
    for d_ in tl2: tile_color(d_, -100.0, "#FFFFFF", 2.0, 0.01)
    t_f = w("14-02", "ほかの人") - 0.3
    key(base, "location", -100.0, (-3.0, 0.0, 1.2), "CONSTANT"); key(base, "location", t_f, (-3.0, 0.0, 1.2)); key(base, "location", t_f + 1.6, (0.0, 4.98, 3.0))
    ev(t_f, "whoosh", 0.3, "tower")
    for d_ in tl: tile_color(d_, t_f + 1.6, "#FFD24A", 4.0)
    # 14-03：封筒（買い物ぶくろの絵）が塔からポストへ → 知らない人が首をかしげる
    env = envelope((0, 0, 0), 0.0); env.scale = (1.6, 1.6, 1.6); track("bill", env, 0.0)   # v1 の点検：3 倍ではポストより大きく、宙に浮いて見えた → ポストの口に入る大きさ
    t_b = w("14-03", "代金") - 0.2
    pa = (0.0, 5.2, 3.0); pb = (2.875, 1.592, 1.35); pc = (2.875, 1.592, 0.98)      # ポスト（家の左手前。箱の上 1.11 m）の上 → 口から中へ
    key(env, "location", -100.0, pa, "CONSTANT"); key(env, "location", t_b, pa); key(env, "location", t_b + 1.3, pb); key(env, "location", t_b + 1.7, pc)
    key(env, "rotation_euler", t_b, (0, 0, 0)); key(env, "rotation_euler", t_b + 1.2, (R(90), 0, R(-20)))
    hide_key(env, -100.0, True); hide_key(env, t_b, False); hide_key(env, t_b + 1.75, True)
    for o in env.children: hide_key(o, -100.0, True); hide_key(o, t_b, False); hide_key(o, t_b + 1.75, True)
    ev(t_b + 1.7, "thud", 0.3, "post")
    key(p.head, "rotation_euler", w("14-03", "知らない人") + 0.3, (0, 0, 0)); key(p.head, "rotation_euler", w("14-03", "知らない人") + 0.8, (0, R(14), 0))


# ======================================================================== 小窓（想像。青っぽくする）：05 のぞき見・06 捨てた紙・07 お店で使う
def b_pip05(cl):
    """窓の外から、人がのぞきこむ（家の中から窓を見る）"""
    room(window=True); door17(); town_view17()
    p = walker((3.6, -0.2, 0.0), -90.0, shirt="#3A4A5E"); track("peeker", p.head, 0.0)
    key(p.root, "location", s("05-01") - 0.2, (3.9, 0.6, 0.0)); key(p.root, "location", s("05-01") + 1.2, (3.6, -0.2, 0.0))


def b_pip06(cl):
    """番号を書いた紙が、ゴミ箱へひらひら落ちる"""
    room(window=True); door17(); tr = trash_can(TRASH)
    pp = card_obj((0, 0, 0), (0, 0, 0), tex="card_blue", w=0.2); track("paper", pp, 0.0)      # 番号を書いた紙（カードの番号の写し。大きく）
    t0 = s("06-01") + 0.3
    for k in range(6):
        key(pp, "location", t0 + k * 0.35, (TRASH[0] + 0.06 * (1 if k % 2 else -1), TRASH[1], 0.9 - k * 0.12))
        key(pp, "rotation_euler", t0 + k * 0.35, (R(25 * (1 if k % 2 else -1)), 0, R(20 * k)))


def b_pip07(cl):
    """お店のレジで、カードを出す（人は出さず、レジに差し出したカードを前から。番号を打つ画面も見える）"""
    S_ = shop()
    reg_screen(S_["screen"], [(0.0, "reg_0"), (s("07-01") + 1.6, "reg_4"), (s("07-01") + 2.4, "reg_8")])
    c_ = card_obj((0.0, 1.0, 1.05), (R(80), 0, 0), w=0.24); track("card", c_, 0.0)
    key(c_, "location", -100.0, (0.0, 0.7, 1.05), "CONSTANT"); key(c_, "location", s("07-01") + 0.3, (0.0, 0.7, 1.05)); key(c_, "location", s("07-01") + 1.3, (0.0, 1.0, 1.05))


# ======================================================================== 3章（S15〜S19）。絵コンテ表 ../絵コンテ_v1.md の 3章
#   言葉に合わせる時刻は wp()（声の本当の間から。SKILL §3）。動きは言い終えてから／その言葉の時刻に
if KIT_HERE not in sys.path: sys.path.insert(0, KIT_HERE)
from timing import wp
import random as _rnd
MCH = (0.25, 1.8, 0.0)          # 箱の機械（前＝−y。口は y≈1.50、高さ 0.34）
SH_B = (-0.55, 0.95, 0.0)       # 影（機械を見ている）
PILE = (0.25, 1.12)             # 札の山（機械の口の前の床）
MARU_WIN = (-1.2, 3.45)         # 窓の外のまるロボ（台の上 z=0.34）
SLIP_W = 0.26


def _glow0(name, col):
    """光らない所から時刻で光らせる材質（光の色＝地の色）。試しの絵の点検：glow_mat(…, 0.0) は光の色が白のままで、赤く光らせた板が白く光っていた"""
    m = glow_mat(name, col, 0.0)
    b = m.node_tree.nodes["Principled BSDF"]; c = srgb(col); b.inputs["Emission Color"].default_value = tuple(c)[:3] + (1.0,)
    return m


def _slip_out(t, k, tex, pile, n_on_pile, fall=0.6, sound=True, gain=0.18):
    """機械の口から札が 1 枚すべり出て、山へ落ちる（t に出始める）。山の上の何枚目か＝n_on_pile"""
    r = _rnd.Random(1000 + k)
    sl = slip_obj((MCH[0], 1.56, 0.34), (0, 0, 0), tex=tex, w=SLIP_W)
    dx, dy, rz = r.uniform(-0.13, 0.13), r.uniform(-0.09, 0.09), r.uniform(-35, 35)
    p_end = (pile[0] + dx, pile[1] + dy, 0.003 + 0.0045 * n_on_pile)
    key(sl, "location", -100.0, (MCH[0], 1.56, 0.34), "CONSTANT"); key(sl, "location", t, (MCH[0], 1.56, 0.34))
    key(sl, "location", t + 0.22, (MCH[0], 1.36, 0.33)); key(sl, "location", t + fall, p_end)
    key(sl, "rotation_euler", t + 0.22, (0, 0, 0)); key(sl, "rotation_euler", t + fall, (0, 0, R(rz)))
    hide_key(sl, -100.0, True); hide_key(sl, t, False)
    if sound: ev(t + 0.05, "slip", gain, "slot")
    return sl, p_end


def _rattle(body, t0, t1, amp=2.5, step=0.07):
    n = max(2, int((t1 - t0) / step))
    key(body, "rotation_euler", t0 - 0.01, (0, 0, 0))
    for k in range(n):
        key(body, "rotation_euler", t0 + k * step, (R(amp * 0.4 * (1 if k % 3 else -1)), R(amp * (1 if k % 2 else -1)), 0))
        key(body, "location", t0 + k * step, (0, 0, 0.006 if k % 2 else 0.0))
    key(body, "rotation_euler", t1, (0, 0, 0)); key(body, "location", t1, (0, 0, 0))


def b_dark(cl):
    """S15：影の部屋（夜）。窓の外からまるロボがのぞく → 機械がカタカタ → 札が次々に出て山に → 1 枚に寄る → 影が山を持って出かける"""
    RM = dark_room()
    mc = machine(MCH, 0.0); track("machine", mc["body"], 0.5); track("slot", mc["slot"], 0.0)
    sh = shadow(SH_B, face=141.0, s=0.8); track("shadow", sh.root, 1.2)
    ev(w("15-02", "黒い影") , "low_wind", 0.3, "shadow")
    # 機械：「カタカタ」の言葉の時刻にランプがつき、ゆれる（15-04・15-05）→ 15-06 も出つづける → 15-08 は小さく → 15-09 で止まる
    k1, k2 = wp("15-04", "カタカタ", 0), wp("15-04", "カタカタ", 1)
    emit_key(mc["lamp"], -100.0, 0.0); emit_key(mc["lamp"], k1 - 0.05, 0.0); emit_key(mc["lamp"], k1 + 0.1, 6.0)
    emit_key(mc["lamp"], s("15-09") - 0.3, 6.0); emit_key(mc["lamp"], s("15-09") + 0.1, 0.0)
    _rattle(mc["body"], k1, e("15-06") + 0.3)
    _rattle(mc["body"], s("15-08") + 0.1, e("15-08"), amp=1.2)
    ev(k1, "rattle", 0.35, "machine"); ev(k2, "rattle", 0.35, "machine")
    for t_ in (s("15-05") + 0.1, s("15-06") + 0.4, s("15-06") + 2.6): ev(t_, "rattle", 0.22, "machine")
    for t_ in (s("15-08") + 0.3, s("15-08") + 2.8): ev(t_, "rattle", 0.12, "machine")
    # 札：15-05 で 1 枚ずつ（7 枚）→ 15-06 で速く（26 枚）→ 15-08 でゆっくり（10 枚）。山の上に重なる
    pile = []; n = 0
    ts = [wp("15-05", "札") - 0.2 + 0.5 * k for k in range(7)]
    ts += [s("15-06") + 0.1 + 0.19 * k for k in range(26)]
    ts += [s("15-08") + 0.2 + 0.6 * k for k in range(10)]
    for k, t_ in enumerate(ts):
        sl, pe = _slip_out(t_, k, "slip_%d" % (k % 8), PILE, n, sound=(k < 7 or k % 3 == 0), gain=0.2 if k < 7 else 0.1)
        pile.append(sl); n += 1
    track("pile", pile[6], 0.05)
    # 15-09：山のいちばん上に、寄る札（はじめ 2 つが青 → 最後が橙）
    top_z = 0.003 + 0.0045 * n + 0.004
    HERO_P = (PILE[0] + 0.02, PILE[1] - 0.04, top_z)
    hs = []
    for tex, a_, b_ in (("slip_0", -100.0, wp("15-09", "会社") - 0.05), ("slip_hero_b", wp("15-09", "会社") - 0.05, wp("15-09", "検算") - 0.05), ("slip_hero", wp("15-09", "検算") - 0.05, 1e5)):
        h_ = slip_obj(HERO_P, (0, 0, R(4)), tex=tex, w=SLIP_W); hs.append(h_)
        hide_key(h_, -100.0, True); hide_key(h_, max(a_, s("15-08") + 0.2 + 0.6 * 9 + 0.7), False); hide_key(h_, b_, True)
    track("hero", hs[0], 0.0)
    ev(wp("15-09", "会社"), "pi", 0.3, "hero"); ev(wp("15-09", "検算"), "pi", 0.3, "hero")
    # 15-12：影が山のそばへ → 山を抱える（山がまとめて持ち上がる）→ ドアが開いて、出ていく
    t_go = s("15-12") + 0.2
    p_pick = (PILE[0] - 0.05, PILE[1] - 0.55, 0.0)
    key(sh.root, "location", t_go, SH_B); key(sh.root, "rotation_euler", t_go, (0, 0, R(141)))
    key(sh.root, "location", t_go + 0.9, p_pick); key(sh.root, "rotation_euler", t_go + 0.9, (0, 0, R(180)))
    t_up = wp("15-12", "持って")
    key(sh.arm, "rotation_euler", t_up - 0.3, (R(-60), 0, 0)); key(sh.arm, "rotation_euler", t_up + 0.2, (R(10), 0, 0))
    bund = empty((PILE[0], PILE[1], 0.0))                # 山をまとめて動かす親（はじめは山のまん中の床）
    for o in pile + hs:
        o.parent = bund; o.location = (o.location[0] - PILE[0], o.location[1] - PILE[1], o.location[2])
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                if fc.data_path == "location" and fc.array_index < 2:
                    off_ = PILE[fc.array_index]
                    for kp in fc.keyframe_points:
                        kp.co[1] -= off_; kp.handle_left[1] -= off_; kp.handle_right[1] -= off_
    track("pile", bund, 0.05)
    key(bund, "location", -100.0, (PILE[0], PILE[1], 0.0), "CONSTANT"); key(bund, "location", t_up, (PILE[0], PILE[1], 0.0))
    key(bund, "location", t_up + 0.4, (p_pick[0], p_pick[1] + 0.32, 0.82))
    hinge = RM["hinge"]; track("ddoor", hinge, 0.0)
    key(hinge, "rotation_euler", t_up + 0.3, (0, 0, 0)); key(hinge, "rotation_euler", t_up + 1.0, (0, 0, R(95))); ev(t_up + 0.3, "creak_s", 0.3, "shadow")
    pA = (-1.6, 0.65, 0.0); pB = (-3.3, 0.65, 0.0); tA = t_up + 1.6; tB = t_up + 3.0
    key(sh.root, "location", t_up + 0.4, p_pick); key(sh.root, "rotation_euler", t_up + 0.4, (0, 0, R(180)))
    key(sh.root, "rotation_euler", t_up + 1.0, (0, 0, R(90)))
    key(sh.root, "location", tA, pA); key(sh.root, "location", tB, pB)
    key(bund, "location", tA, (pA[0] - 0.32, pA[1], 0.82)); key(bund, "location", tB, (pB[0] - 0.32, pB[1], 0.82))
    hide_key(sh.root, -100.0, False); hide_key(sh.root, tB, True); hide_key(bund, tB, True)   # 試しの絵の点検：はじめのキーが「隠す」だけで、影が部屋でずっと見えなかった
    # まるロボ（0.72 倍）：窓の外の台の上。15-01 で窓わくの下から上がってのぞく → 15-12 で横へ歩いて窓から外れる（あとを追う）
    M = MaruR((MARU_WIN[0], MARU_WIN[1], 0.34 - 0.9), face=0.0, s=SHOP_S); track("maru", M.body, 0.6); track("maru_top", M.body, 0.75)     # 試しの絵の点検：0.62 下げても帽子とアンテナが窓わくの上に出ていた
    hat_on_maru(M, -50.0)
    t_pk = wp("15-01", "のぞいて") - 0.5
    M.carry(t_pk, t_pk + 1.3, lambda t: (0.0, 0.0, 0.9 * min(1.0, max(0.0, (t - t_pk) / 1.3)) ** 0.7))
    M.at(t_pk + 1.3, look=-8)
    M.blink(s("15-02") + 0.3)
    M.at(s("15-05") + 0.5, look=-18)                     # 札の山を見下ろす
    M.tilt(wp("15-11", "本当に") , 12.0); M.tilt(e("15-11") + 0.2, 0.0)
    # 動画の点検：横へ歩かせると向き直りに 2 秒かかり、影が出ていったあとも窓に残っていた → 影がドアへ向かうのを見て、窓の下へさっと引っこむ（あとを追う）
    t_dn = tB - 0.9
    M.carry(t_dn, t_dn + 0.6, lambda t: (0.0, 0.0, -0.9 * min(1.0, max(0.0, (t - t_dn) / 0.6)) ** 1.5))


# ---------------------------------------------------------------- C：ネットのお店で試す（S16〜S18-03）
GATE_Q = (0.0, -1.15, 2.45)        # 門の前・日よけの前の宙（光の玉が出入りする所。当たりの点検：門の上の 2.72 m は日よけの下で、塔へ飛ぶと日よけと店のかべを通りぬけた）
GATE_UP = (0.0, -1.15, 4.3)        # いったん店の屋根より上へ上がってから塔へ
SH_REG = (0.0, 0.72, 0.0)          # レジの前の影
MARU_BUSH = (-2.15, -0.62, 0.0)    # 左の植え込みの左わき（当たりの点検：-1.78,-0.32 では窓の花の箱と植え込みに体が入っていた）
DROP0 = (0.15, -0.8)               # 赤い札が落ちる所（門の前の歩道。落ちる所が見えるカメラは ptcheck.py で数えて決めた）


def _ball(col, t0, t1, p0, p1, r=0.13, name=None, arc=0.0, strength=8.0):
    b = sphere(glow_mat("ball" + col, col, strength), (0, 0, 0), r, seg=16)
    if name: track(name, b, 0.0)
    key(b, "location", -100.0, p0, "CONSTANT"); key(b, "location", t0, p0)
    if p0 == GATE_Q or p1 == GATE_Q:          # 門と塔のあいだ：門の前ではまっすぐ上下（屋根の上を通る）
        up_t = t0 + 0.3 * (t1 - t0) if p0 == GATE_Q else t0 + 0.7 * (t1 - t0)
        key(b, "location", up_t, GATE_UP); arc = 0.0
    if arc:
        mid = tuple((p0[i] + p1[i]) / 2 for i in range(3)); mid = (mid[0], mid[1], mid[2] + arc)
        key(b, "location", (t0 + t1) / 2, mid)
    key(b, "location", t1, p1)
    hide_key(b, -100.0, True); hide_key(b, t0, False); hide_key(b, t1 + 0.05, True)
    return b


def b_shop3(cl):
    S_ = shop(); track("register", S_["screen"], 0.0); track("gate", S_["lamp"], 0.0)
    tw = tower(TWR_SHOP, flag=BLUE_C, s=1.6); track("tower", tw["top"], 0.0)
    bpy.context.view_layer.update()
    TOP = tuple(tw["top"].matrix_world.translation); TOPQ = (TOP[0], TOP[1], TOP[2] + 1.0)
    regp = S_["reg"]
    cube(_m("regslot", "#15171B", rough=0.9), (0, -0.05, 0.905), (0.34, 0.03, 0.012), parent=regp)       # 札を入れる口（レジの上）
    SLOT = (REG[0], REG[1] - 0.05, 0.91)
    # 塔のてっぺんの光（16-03「どの塔」で）
    tg = sphere(glow_mat("towerglow", "#9CC2FF", 6.0), TOPQ, 0.45, seg=20); track("towerglow", tg, 0.0)
    pop_in(tg, wp("16-03", "どの塔") - 0.1, 1.0, 0.3); pop_out(tg, wp("16-04", "光の") - 0.5, 1.0, 0.3)   # 別の目の点検：塔の光が残り、飛んできた問い合わせの玉と見分けがつかなかった → 玉を飛ばす前に消す
    ev(wp("16-03", "どの塔"), "pi", 0.3, "tower")
    # 影：16-01 で門の前へ → 16-02 でレジの前へ。足もとに札の山（持ってきた物）
    sh = shadow((0.0, -2.6, 0.0), face=180.0, s=0.8); track("shadow", sh.root, 1.2); track("shadow_hand", sh.hand, 0.0)
    key(sh.root, "location", s("16-01") - 0.5, (0.0, -2.6, 0.0)); key(sh.root, "location", s("16-01") + 2.2, (0.0, -0.9, 0.0))
    key(sh.root, "location", s("16-01") + 2.4, (0.0, -0.9, 0.0)); key(sh.root, "location", s("16-02") + 0.7, SH_REG)   # 点検（flash_check）：0.9 秒で 1.6 m 動き、ワープに見えた → 門の前に着いたら、そのまま 2.6 秒かけて中へ
    pileE = empty((0.0, 0.0, 0.0)); track("spile", pileE, 0.05)
    _r = _rnd.Random(5)
    for k in range(22):
        sl = slip_obj((_r.uniform(-0.12, 0.12), _r.uniform(-0.08, 0.08), 0.003 + 0.0045 * k), (0, 0, R(_r.uniform(-35, 35))), tex="slip_%d" % (k % 8), w=SLIP_W, parent=pileE)
    key(pileE, "location", -100.0, (0.0, -2.28, 0.82), "CONSTANT")       # 影が抱えて運ぶ
    key(pileE, "location", s("16-01") - 0.5, (0.0, -2.28, 0.82)); key(pileE, "location", s("16-01") + 2.2, (0.0, -0.58, 0.82))
    key(pileE, "location", s("16-01") + 2.4, (0.0, -0.58, 0.82)); key(pileE, "location", s("16-02") + 0.2, (0.0, 1.04 - 0.32, 0.82)); key(pileE, "location", s("16-02") + 0.7, (0.42, 0.62, 0.0))   # レジのわきの床へ置く
    # 札を入れる時刻・返事（赤／緑）の時刻（声の間から）
    bu = [wp("16-08", "ブッブー"), wp("16-10", "ブッブー", 0), wp("16-10", "ブッブー", 1), wp("17-02", "ブッブー", 0), wp("17-02", "ブッブー", 1)]
    ins = [wp("16-02", "入れ") - 0.3, wp("16-09", "次の札") + 0.2, wp("16-10", "その次") - 0.35, wp("17-02", "カタカタ", 0), wp("17-02", "カタカタ", 1)]
    # 1 回目は門から塔へゆっくり（16-04 で飛ばし 16-05 で着く）、塔から戻るのは 16-07
    q_go = [(wp("16-04", "光の") - 0.1, s("16-05") + 0.4), None, None, None, None]
    q_back = [(s("16-07") - 0.2, bu[0] - 0.05), None, None, None, None]
    for i in range(1, 5):
        a_ = ins[i] + 0.25; b_ = bu[i] - 0.05; m_ = (a_ + b_) / 2
        q_go[i] = (a_, m_ - 0.03); q_back[i] = (m_ + 0.03, b_)
    # 17-03〜17-05：だんだん速く（間 0.55 → 0.16 秒）。17-06 の頭で止まる
    t_ = s("17-03") + 0.05; gap = 0.55; fast = []
    while t_ < s("17-06") - 0.9:
        fast.append(t_); t_ += gap; gap = max(0.16, gap * 0.86)
    # 最後（当たり）：17-06 のあいだに飛んで、「ピンポン」で戻る
    t_hit = wp("17-07", "ピンポン")
    hit_ins = s("17-06") - 0.6
    # 画面
    states = [(0.0, "reg_0")]
    for i in range(5):
        k = i % 3
        states.append((ins[i] + 0.2, "reg_q%d" % k)); states.append((bu[i], "reg_n%d" % k))
    for j, tf in enumerate(fast):
        states.append((tf + 0.05, "reg_q%d" % (j % 3))); states.append((tf + 0.15, "reg_n%d" % (j % 3)))
    states.append((hit_ins + 0.2, "reg_qhit")); states.append((t_hit, "reg_hit"))
    reg_screen(S_["screen"], sorted(states))
    # 入れる札（影の手 → レジの口）と、はじかれた赤い札（口から出て、門の前へ落ちる）
    drops = []
    _r2 = _rnd.Random(9)

    def insert(t, tex="slip_%d", k=0, quiet=False):
        sl = slip_obj(SLOT, (R(90), 0, 0), tex=tex % ((k + 1) % 8) if "%d" in tex else tex, w=SLIP_W)
        p0 = (0.18, 0.62, 1.02)
        key(sl, "location", -100.0, p0, "CONSTANT"); key(sl, "location", t - 0.35, p0); key(sl, "location", t - 0.1, (SLOT[0], SLOT[1], SLOT[2] + 0.16)); key(sl, "location", t + 0.1, (SLOT[0], SLOT[1], SLOT[2] - 0.12))
        hide_key(sl, -100.0, True); hide_key(sl, t - 0.35, False); hide_key(sl, t + 0.12, True)
        key(sh.arm, "rotation_euler", t - 0.55, (R(-60), 0, 0)); key(sh.arm, "rotation_euler", t - 0.3, (R(-5), 0, R(-25))); key(sh.arm, "rotation_euler", t + 0.15, (R(-5), 0, R(-25))); key(sh.arm, "rotation_euler", t + 0.4, (R(-60), 0, 0))
        if not quiet: ev(t, "slip", 0.3, "register")

    def reject(t, n, quiet=False, big=True):
        """赤い札が口から上へ出て、門の外へ飛び、歩道に落ちて重なる（n＝山の何枚目）"""
        sl = slip_obj(SLOT, (R(90), 0, 0), tex="slip_red", w=0.45)   # 通しの点検：0.34 m では、引きの絵で地面に寝た札が細い線にしか見えなかった
        dx, dy = _r2.uniform(-0.45, 0.45), _r2.uniform(-0.2, 0.15)
        pe = (DROP0[0] + dx, DROP0[1] + dy, 0.003 + 0.0045 * n)
        key(sl, "location", -100.0, (SLOT[0], SLOT[1], SLOT[2] - 0.1), "CONSTANT"); key(sl, "location", t, (SLOT[0], SLOT[1], SLOT[2] - 0.1))
        # 動画の点検：レジから門へまっすぐ飛ぶと、前に立つ影の体を通りぬけた。頭の上を越えると、門の前の寄りで画面の上の外へ出た
        #   → 影の右わき（体の半径 0.32 m の外）を、札が見える高さ（1.25 m）で通って門を出て、落ちる
        key(sl, "location", t + 0.25, (SLOT[0], SLOT[1] - 0.05, 1.25)); key(sl, "location", t + 0.5, (0.58, 0.72, 1.25)); key(sl, "location", t + 0.75, (0.45, -0.15, 1.1)); key(sl, "location", t + 1.1, pe)
        key(sl, "rotation_euler", t + 0.25, (R(90), 0, 0)); key(sl, "rotation_euler", t + 1.1, (0, 0, R(_r2.uniform(-40, 40))))
        hide_key(sl, -100.0, True); hide_key(sl, t, False)
        if not quiet: ev(t + 1.1, "drop", 0.25, "drops")
        drops.append(sl)
    nd = 0
    for i in range(5):
        insert(ins[i], k=i)
        go, bk = q_go[i], q_back[i]
        _ball("#FFFFFF", go[0], go[1], GATE_Q, TOPQ, r=(0.26 if i == 0 else 0.16), name="qball" if i == 0 else None, arc=1.0 if i == 0 else 0.4)   # 別の目の点検：玉が小さく追いにくかった
        _ball(RED_C, bk[0], bk[1], TOPQ, GATE_Q, r=(0.24 if i == 0 else 0.16), name="rball" if i == 0 else None, arc=0.4)
        if i == 0: ev(go[0], "whoosh", 0.3, "gate")
        ev(bu[i], "bubu", 0.4, "register")
        reject(bu[i] + 0.1, nd); nd += 1
    track("drops", drops[0], 0.0)
    for j, tf in enumerate(fast):
        insert(tf, k=j + 5, quiet=True)
        _ball("#FFFFFF", tf + 0.02, tf + 0.18, GATE_Q, TOPQ, r=0.09, arc=0.3); _ball(RED_C, tf + 0.2, tf + 0.36, TOPQ, GATE_Q, r=0.09, arc=0.3)
        reject(tf + 0.15, nd, quiet=True); nd += 1
        if tf < s("17-04") and j % 2 == 0: ev(tf + 0.15, "bubu", 0.12, "register")   # 通しの点検：17-05 の終わりまで 0.3 秒ごとに 38 回鳴り、語りにかぶっていた → 速くなる 17-03 の間だけ
        elif tf >= s("17-04") and j % 5 == 0: ev(tf + 0.15, "bubu", 0.06, "register")
    # 16-06：ほかのお客さんの問い合わせ（遠くから塔へ、行き来する小さな白い玉）
    # 別の目の点検：空の何もない所から出て、ほかのお店から来たように見えなかった → となりの建物の入口の前から上がって、塔へ
    for j, (sx_, sy_) in enumerate(((-6.0, -0.45), (6.1, -0.45), (-9.2, -0.45), (9.3, -0.45), (-6.0, -0.45))):
        a_ = s("16-06") + 0.3 + 1.3 * j
        src = (sx_, sy_, 1.2); up = (sx_, sy_, 5.6)
        for (p0, p1, t0_) in ((src, TOPQ, a_), (TOPQ, src, a_ + 1.4)):
            b_ = sphere(glow_mat("ballcust", "#FFFFFF", 8.0), (0, 0, 0), 0.14, seg=16)
            mid = up
            key(b_, "location", -100.0, p0, "CONSTANT"); key(b_, "location", t0_, p0); key(b_, "location", t0_ + 0.4, mid); key(b_, "location", t0_ + 1.2, p1)
            hide_key(b_, -100.0, True); hide_key(b_, t0_, False); hide_key(b_, t0_ + 1.25, True)
    # 当たり：17-06 で入れ、塔へ → 緑で戻り（ピンポン）、緑の札がレジから浮かぶ → 18-01 影が拾う → 18-02 番号 → 18-03 光の玉になって空へ
    insert(hit_ins, k=99, quiet=True)
    _ball("#FFFFFF", hit_ins + 0.2, t_hit - 0.95, GATE_Q, TOPQ, r=0.11, arc=0.4)
    _ball("#46D27A", t_hit - 0.9, t_hit - 0.05, TOPQ, GATE_Q, r=0.13, arc=0.4, name="gball", strength=10.0)
    ev(t_hit, "chime_ok", 0.45, "register")
    gs = slip_obj(SLOT, (R(90), 0, 0), tex="slip_green", w=SLIP_W); track("gslip", gs, 0.0)
    cube(glow_mat("gslipback", "#46D27A", 2.0), (0, 0, -0.006), (SLIP_W + 0.06, SLIP_W * 0.18 + 0.05, 0.004), parent=gs)   # 文ごとの点検：緑の札が小さく淡く、レジの画面の上で分かりにくかった → 緑に光る板
    t_g = wp("17-08", "緑") - 0.2
    HOLD = (0.2, 0.3, 1.07)                               # 影が持ち上げて見せる所（右手の先。試しの絵の点検：体のまん中の前に浮いて、手と離れていた）
    key(gs, "location", -100.0, (SLOT[0], SLOT[1], SLOT[2] - 0.1), "CONSTANT"); key(gs, "location", t_g, (SLOT[0], SLOT[1], SLOT[2] - 0.1))
    key(gs, "location", t_g + 0.6, (SLOT[0], SLOT[1] - 0.12, SLOT[2] + 0.55))   # 画面の上の高さ（1.46 m）まで浮かぶ
    t_pu = wp("18-01", "そっと") - 0.1
    key(gs, "location", t_pu, (SLOT[0], SLOT[1] - 0.12, SLOT[2] + 0.55)); key(gs, "location", t_pu + 0.5, (0.27, 0.75, 1.65)); key(gs, "location", t_pu + 1.0, HOLD)   # 影の頭の横の上を通って手へ（体を通りぬけない）
    hide_key(gs, -100.0, True); hide_key(gs, t_g, False)
    ev(t_g, "shimmer", 0.3, "gslip")
    # 影は 18-01 でふり向き（手前を向く）、札を持ち上げる
    key(sh.root, "rotation_euler", t_pu - 0.6, (0, 0, R(180))); key(sh.root, "rotation_euler", t_pu + 0.6, (0, 0, 0))
    key(sh.arm, "rotation_euler", t_pu - 0.2, (R(-60), 0, 0)); key(sh.arm, "rotation_euler", t_pu + 0.9, (R(-25), 0, 0))   # 腕の向き：x の角度が − で上・+ で下
    # 18-03「これは……」：札の数字が光の玉になって、左の空へ（まるロボの家のほう）
    t_fly = wp("18-03", "これは") + 0.1
    lb = sphere(glow_mat("numball", "#FFE9A8", 12.0), (0, 0, 0), 0.16, seg=16); track("numball", lb, 0.0)   # 門から外へ出て、左の空へ（試しの絵の点検：店の天井を通りぬけ、小さくて見えなかった）
    for tt, pp in ((-100.0, HOLD), (t_fly + 0.3, HOLD), (t_fly + 0.9, (0.0, -0.6, 1.9)), (t_fly + 2.2, (-7.0, -4.0, 8.0))): key(lb, "location", tt, pp)
    hide_key(lb, -100.0, True); hide_key(lb, t_fly, False); hide_key(lb, t_fly + 2.25, True)
    pop_in(lb, t_fly, 1.0, 0.3)
    ev(t_fly + 0.9, "whoosh", 0.35, "numball")     # 通しの点検：店の中（門の外のカメラから見えない所）で鳴らそうとして落ちていた → 門を出る所で
    for o in [gs] + list(gs.children): hide_key(o, t_fly + 0.4, True)
    # まるロボ（0.72 倍）：植え込みのうしろから門をのぞく
    M = MaruR(MARU_BUSH, face=70.0, s=SHOP_S); track("maru", M.body, 0.6); track("maru_top", M.body, 0.75)     # 別の目の点検：顔（レンズ）がカメラの反対を向き、首をかしげる・驚くが見えなかった → 門と手前の間を向く
    hat_on_maru(M, -50.0)
    M.at(s("16-04") + 0.3, look=25)                         # 塔へ飛ぶ光を見上げる
    M.at(s("16-07"), look=0)
    M.tilt(wp("16-12", "限らない") - 0.3, 14.0); M.confused(wp("16-12", "限らない") - 0.2); M.tilt(e("16-12") + 0.3, 0.0)
    M.wobble(s("17-05") + 0.2, e("17-05") + 0.2, deg=9, period=0.5)
    M.surprise(wp("17-08", "通って") - 0.1)        # 17-08 の前半は緑の札の寄り。まるロボが映る後半で驚く
    M.at(s("18-03") + 0.2, look=30)                         # 空へ飛ぶ光を見上げる


# ---------------------------------------------------------------- A：まるロボの家（18-04〜19-05）
def b_house18(cl):
    sf, tr, tb = _house_common()
    cshelf = card_obj((0, 0, 0), (0, 0, 0), parent=sf["shelf"]); track("card_safe", cshelf, 0.0)
    # 赤く光る：カードのうしろに赤い光の板・金庫の中に赤い光
    rg = plane(_glow0("cardred", "#FF3B30"), (0, 0.0, 0.004), (0.2, 0.14), parent=sf["shelf"])
    t_hitc = wp("18-04", "まるロボのカード")      # 「まるロボのカード」の言葉で赤く光る（通しの点検：「金庫」の時刻では、店から家への替わり目の中で、光の玉が金庫に入るのも「ドン」も見えなかった）
    hide_key(rg, -100.0, True); hide_key(rg, t_hitc, False)        # 動画の点検：光らせる前から、板の地の色（赤）でカードが赤く見えていた
    emit_key(rg.data.materials[0], -100.0, 0.0); emit_key(rg.data.materials[0], t_hitc, 0.0); emit_key(rg.data.materials[0], t_hitc + 0.4, 6.0)
    l = sf["glow"].data; l.color = (1.0, 0.25, 0.2)
    l.energy = 0.0; l.keyframe_insert("energy", frame=f(t_hitc)); l.energy = 3.0; l.keyframe_insert("energy", frame=f(t_hitc + 0.4))
    # とびらが少し透ける（とびらの板だけ別の材質にして、すき通る強さを時刻で）
    plate = max([c for c in sf["door"].children if c.type == 'MESH'], key=lambda c: c.dimensions[0] * c.dimensions[2])
    dm = plate.data.materials[0].copy(); dm.name = "safedoor_t"; plate.data.materials[0] = dm
    a_in = dm.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
    for tt, v in ((-100.0, 1.0), (t_hitc - 0.4, 1.0), (t_hitc, 0.35), (e("18-05") - 0.5, 0.35), (e("18-05"), 1.0)):
        a_in.default_value = v; a_in.keyframe_insert("default_value", frame=f(tt))
    # 光の玉：窓から入って、閉まった金庫のとびらを通りぬける
    t_in = s("18-04") - 0.3
    b = _ball("#FFE9A8", t_in, t_hitc, (3.4, -0.3, 1.5), (SAFE[0], SAFE[1], 0.24), r=0.06, name="hball", arc=0.3, strength=12.0)
    ev(t_in, "whoosh", 0.3, "hball"); ev(t_hitc, "thump", 0.45, "safe")
    # まるロボ（0.40 倍）：窓の下から金庫の前へ走って戻る → びっくりして後ろへころん → 3 つの小窓 → 起き上がって帽子のつばを上げる
    M = MaruR(DOOR_SPOT, face=90.0, s=HOUSE_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    hm = hat_on_maru(M, -50.0)
    M.walk(s("18-04") - 0.5, s("18-04") + 2.3, SAFE_FRONT)     # 別の目の点検：店にいたまるロボが、家の場面の頭で金庫の前に立っていてワープに見えた → とびらの前から走ってくる所を見せる
    M.at(s("18-04") + 2.4, face=180.0)
    M.surprise(wp("18-05", "びっくり") - 0.1)
    t_fl = wp("18-05", "後ろへ")
    M.flip(t_fl, 0.75); ev(t_fl + 0.5, "boing", 0.35, "maru_c"); ev(t_fl + 0.75, "land", 0.3, "maru_c")
    M.glow(s("18-06") + 0.3, 0.4, 0.6)
    t_up = s("18-08") + 0.15
    M.flip_back(t_up, 0.6); ev(t_up + 0.6, "land", 0.25, "maru_c")
    M.glow(t_up + 0.7, 0.9, 0.4)
    t_brim = wp("18-08", "当てられて") - 0.1
    key(hm, "rotation_euler", t_brim, (R(8), 0, 0)); key(hm, "rotation_euler", t_brim + 0.3, (R(-14), 0, 0)); ev(t_brim + 0.1, "snap", 0.3, "maru_c")
    M.at(t_brim + 0.6, face=200.0)
    M.nod(s("18-10") + 0.3, n=1)
    # 19-01：まるロボの前に大きなカード（架空）。「期限」で表の欄が光り → 裏返って「うら側」の短い数字の欄が光る
    CP = (SAFE_FRONT[0] - 0.05, SAFE_FRONT[1] - 0.42, 0.34)
    cr = empty(CP)
    hide_key(cr, -100.0, True)
    fr_ = card_obj((0, 0, 0), (R(90), 0, 0), tex="card_front19", w=0.34, parent=cr)        # 表（−y を向く）
    bk_ = card_obj((0, 0.003, 0), (R(90), 0, R(180)), tex="card_back", w=0.34, parent=cr)    # うら（+y を向く）
    track("bigcard", cr, 0.0)
    h_ = 0.34 * 540 / 856
    gx1 = plane(_glow0("fieldglow", "#FF9A00"), ((650 - 428) / 856 * 0.34, -0.0025, -(450 - 270) / 540 * h_), (220 / 856 * 0.34, 60 / 540 * h_), rot=(R(90), 0, 0), parent=cr)
    gx2 = plane(_glow0("fieldglow2", "#FF9A00"), (-(670 - 428) / 856 * 0.34, 0.0055, (270 - 250) / 540 * h_), (180 / 856 * 0.34, 80 / 540 * h_), rot=(R(-90), 0, 0), parent=cr)
    t_c = s("19-01") - 0.1
    hide_key(cr, t_c, False); pop_in(cr, t_c, 1.0, 0.35); ev(t_c, "pop", 0.3, "bigcard")
    t_ex = wp("19-01", "期限"); t_ura = wp("19-01", "うら側")
    for g_, tt in ((gx1, t_ex), (gx2, t_ura + 0.55)):
        hide_key(g_, -100.0, True); hide_key(g_, t_c + 0.001, True); hide_key(g_, tt - 0.05, False)     # 動画の点検：光らせる前から、板の地の色（橙）で欄が橙に見えていた
        m_ = g_.data.materials[0]; emit_key(m_, -100.0, 0.0); emit_key(m_, tt - 0.05, 0.0); emit_key(m_, tt + 0.2, 2.0); emit_key(m_, e("19-01") + 0.2, 2.0); emit_key(m_, e("19-01") + 0.5, 0.0)
        ev(tt, "pi", 0.3, "bigcard")
    key(cr, "rotation_euler", t_ura - 0.1, (0, 0, 0)); key(cr, "rotation_euler", t_ura + 0.5, (0, 0, R(180))); ev(t_ura - 0.1, "swish", 0.25, "bigcard")   # 「うら側」の言葉で裏返す（試しの絵の点検：言葉の前から回り、表の欄が光るのが一瞬だった）
    pop_out(cr, s("19-02") + 0.2, 1.0, 0.3)
    M.at(t_c + 0.3, look=10)
    M.at(s("19-03"), look=0, face=30.0)          # 19-05 のぶるっとを、顔の見える向きで（別の目の点検：背中側からかすかにしか見えなかった）
    # 19-05：ぶるっと震える
    M.wobble(wp("19-05", "正体") - 0.4, wp("19-05", "正体") + 0.9, deg=5, period=0.12); ev(wp("19-05", "正体") - 0.4, "rattle", 0.15, "maru_c")


# ---------------------------------------------------------------- 小窓（想像）：18-09 機械と門（赤・赤・緑）／19-02 短い札
def _pip_set():
    world("#D7E6F2", 0.8)
    plane(noise_mat("pipground", "#C9D3C0", "#BFC9B6", 5.0, 0.9), (0, 0, 0), (40, 40))
    sun(rot=(50, 0, -25), energy=3.0, col="#FFF1DC", angle=6)
    mc = machine((-1.0, 0.0, 0.0), 0.0)        # 390px の点検：小窓の中で札が細い線にしか見えなかった → 機械と門を近づけ、札を大きく、カメラを近く
    fr = noise_mat("pgatefr", "#8A6A48", "#7A5A40", 2.0, 0.6, wave=True)
    for sx in (-1, 1): cube(fr, (1.1 + sx * 0.6, 0.0, 0.8), (0.12, 0.2, 1.6))
    cube(fr, (1.1, 0.0, 1.66), (1.35, 0.2, 0.14))
    for j in range(8):                           # しまの日よけ（お店の門と分かるように。別の目の点検：柱 2 本にしか見えなかった）
        cube(_m("pawn%d" % (j % 2), "#E06A5A" if j % 2 == 0 else "#FFFFFF", rough=0.6), (1.1 - 0.7 + j * 0.2 + 0.1, -0.2, 1.86), (0.2, 0.5, 0.06), rot=(R(-18), 0, 0))
    cube(_m("pshopwall", "#E9C9A8", rough=0.85), (1.1, 0.25, 1.0), (2.6, 0.1, 2.2))       # 門のうしろのお店のかべ（門の中は明るい床）
    plane(_m("pshopin", "#F4E8D6", rough=0.8), (1.1, 0.19, 0.8), (1.08, 1.6), rot=(R(90), 0, 0))
    return mc


def b_pip18(cl):
    mc = _pip_set(); track("pmach", mc["body"], 0.4)
    emit_key(mc["lamp"], -100.0, 6.0)
    t0 = s("18-09") + 0.2
    for k, (tex, ok) in enumerate((("slip_red", False), ("slip_red", False), ("slip_green", True))):
        a_ = t0 + 1.5 * k
        sl = slip_obj((-1.0, -0.3, 0.34), (R(90), 0, 0), tex="slip_%d" % (k + 1), w=1.0)
        key(sl, "location", -100.0, (-1.0, -0.3, 0.34), "CONSTANT"); key(sl, "location", a_, (-1.0, -0.3, 0.34)); key(sl, "location", a_ + 0.9, (0.7, -0.2, 0.8))
        hide_key(sl, -100.0, True); hide_key(sl, a_, False); hide_key(sl, a_ + 0.9, True)
        s2 = slip_obj((0.7, -0.2, 0.8), (R(90), 0, 0), tex=tex, w=0.9 if ok else 1.0)
        cube(glow_mat("pipback" + tex, "#46D27A" if ok else "#E02020", 1.6), (0, 0, -0.012), ((0.98 if ok else 1.12), 0.36, 0.01), parent=s2)   # 緑は門のあいだ（1.08 m）を通れる幅   # 390px の点検：小さな窓では札の色が淡く、赤・緑が分からなかった → うしろに光る色の板
        hide_key(s2, -100.0, True); hide_key(s2, a_ + 0.9, False)
        if ok:
            key(s2, "location", a_ + 0.9, (0.7, -0.2, 0.8)); key(s2, "location", a_ + 1.2, (1.1, -0.35, 0.8)); key(s2, "location", a_ + 1.9, (1.1, 0.12, 0.8)); key(s2, "location", 1e4, (1.1, 0.12, 0.8))   # 門のまん中で止まる（うしろのかべ y=0.2 の手前）   # 門の正面に回ってから、門のまん中を通る（柱を通りぬけない）
        else:
            key(s2, "location", a_ + 1.0, (0.7, -0.2, 0.8)); key(s2, "location", a_ + 1.4, (0.2 + 0.25 * k, -0.75 + 0.2 * k, 0.01 + 0.01 * k)); key(s2, "rotation_euler", a_ + 1.0, (R(90), 0, 0)); key(s2, "rotation_euler", a_ + 1.4, (R(-60), 0, R(8 * k)))   # 落ちた札は少し起こして、カメラに向ける


def b_pip19(cl):
    mc = _pip_set(); track("pmach", mc["body"], 0.4)
    emit_key(mc["lamp"], -100.0, 6.0)
    t0 = s("19-02") + 0.2
    for k in range(5):
        a_ = t0 + 1.1 * k
        sl = slip_obj((-1.0, -0.3, 0.34), (R(90), 0, 0), tex="slip_short", w=0.6)
        cube(glow_mat("pipbackshort", "#FFD24A", 1.2), (0, 0, -0.012), (0.66, 0.32, 0.01), parent=sl)
        key(sl, "location", -100.0, (-1.0, -0.3, 0.34), "CONSTANT"); key(sl, "location", a_, (-1.0, -0.3, 0.34)); key(sl, "location", a_ + 1.0, (0.9, -0.2, 0.9))
        hide_key(sl, -100.0, True); hide_key(sl, a_, False); hide_key(sl, a_ + 1.05, True)



# ======================================================================== 4章（S20〜S22）。絵コンテ表 ../絵コンテ_v1.md の 4章（2026-11-26）
def b_house20(cl):
    """S20・S22：昼の家。金庫の前のまるロボ（小窓は 2D で冒頭の絵）→ 首をかしげる ／ 金庫をぺたぺた → しょんぼり → 数字の図 → 金庫と窓の外の塔を見比べる"""
    sf, tr, tb = _house_common()
    cshelf = card_obj((0, 0, 0), (0, 0, 0), parent=sf["shelf"]); track("card_safe", cshelf, 0.0)
    M = MaruR(SAFE_FRONT, face=66.0, s=HOUSE_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)   # 別の目の点検：右（金庫）を向き、左上の小窓を見上げていなかった → カメラの左手前を向く
    hat_on_maru(M, -50.0)
    # S20：小窓（左上の 2D）を見上げる → うなずく → 首をかしげる
    M.at(s("20-01") + 0.3, look=18)
    M.nod(wp("20-02", "一度も") + 0.2, n=1)
    M.at(s("20-03") + 0.1, look=0)
    M.at(e("20-02") - 1.2, face=150.0)              # 20-03 は前のカメラ（顔が見える）で首をかしげる
    M.confused(wp("20-03", "なぜ") - 0.1)
    # S22：金庫にぺたぺた（3 回）→ しょんぼり（目の光が下がる）→ 顔を上げる → 目を大きく → 窓の外の塔と金庫を見比べる
    t_p = wp("22-01", "ぺたぺた")
    M.at(s("22-01") - 1.5, face=180.0)                # 金庫に向き直る（2 秒近くかかるので早めに）
    # 動画の点検：金庫の前 0.7 m のまま押していて、さわっていなかった → 金庫のすぐ前（1 章のダイヤルの所）へ跳んで近づき、体を押し当てる
    M.hopto(t_p - 0.15, (DIAL_SPOT[0], DIAL_SPOT[1] - 0.02) + tuple(DIAL_SPOT[2:]))   # v8 の当たりの点検（うすい物も数える）：押したときダイヤルに 1 コマ入った → 2 cm 手前
    for k in range(3):
        M.push(t_p + 0.22 * k, 0.12); ev(t_p + 0.22 * k + 0.08, "tap", 0.3, "safe")
    M.hopto(s("22-02") + 0.5, SAFE_FRONT, silent=True)   # 元の場所へ下がる
    M.glow(wp("22-01", "しょんぼり"), 0.35, 0.5); M.at(wp("22-01", "しょんぼり"), look=-15)
    M.glow(s("22-02") + 0.2, 0.9, 0.4); M.at(s("22-02") + 0.2, look=10)
    M.at(s("22-02") + 0.6, face=150.0)
    # 別の目の点検：見比べる動きが 22-07 の 2 枚並べにかくれ、22-08 では後ろ向きで止まっていた → 22-08 の中で、窓の外の塔を見てから金庫を見る（窓の側のカメラで顔を見せる）
    M.at(s("22-08") - 0.3, face=60.0, look=8)          # 窓の外の塔を見る
    M.at(wp("22-08", "番号を") - 0.2, face=170.0, look=0)   # 金庫を見る
    M.at(e("22-08") - 0.6, look=-10)


def b_ledger(cl):
    """S21：塔の中。まるロボが入口から入って台帳を見上げる → ランプがぽっと青く → 虫めがねを向ける → 光の問い合わせがランプを照らして緑 → うなずく"""
    LR = ledger_room()
    track("mylamp", LR["my_ob"], 0.0)
    my = ledger_lamp_pos(*MY_LAMP)
    t_on = wp("21-05", "ぽっと") - 0.05
    lamp_color(LR["my"], t_on, "#2FD9C8", 6.0, 0.25); ev(t_on, "pop", 0.4, "mylamp")      # v5 のコメント：まるロボのランプは青緑（ほかはあたたかい白）
    hide_key(LR["my_ring"], -100.0, True); hide_key(LR["my_ring"], t_on, False)
    # 21-08：光の問い合わせ（丸い窓から入り、上の段を左から右へ、まるロボの段へ下りて、ランプで止まる）
    tq = s("21-08") + 0.1
    b = sphere(glow_mat("ledball", "#FFFFFF", 9.0), (0, 0, 0), 0.14, seg=16); track("lball", b, 0.0)
    pts = [(tq, LR["win"]), (tq + 0.8, (-3.0, 3.6, 3.8)), (tq + 2.0, (3.0, 3.6, 3.8)), (tq + 2.6, (-3.0, 3.6, my[2])), (wp("21-08", "台帳") + 0.3, (my[0], 3.6, my[2]))]
    for t_, p_ in [(-100.0, LR["win"])] + pts: key(b, "location", t_, p_)
    hide_key(b, -100.0, True); hide_key(b, tq, False); hide_key(b, pts[-1][0] + 0.05, True)   # 試しの絵の点検：玉がランプの前に残り、緑が見えなかった → 着いたら消す
    ev(tq + 0.4, "whoosh", 0.3, "lball")     # 組み立ての一覧：カットの替わり目の中で鳴らずに落ちていた
    t_g = pts[-1][0]
    # 着いたら、緑に替えず（色が替わると、どれがまるロボのか分からなくなる）、白く強く光ってから青緑にもどる
    lamp_color(LR["my"], t_g, "#E8FFFC", 16.0, 0.12); lamp_color(LR["my"], t_g + 0.5, "#2FD9C8", 8.0, 0.4); ev(t_g, "pi", 0.35, "mylamp")
    # まるロボ（0.72 倍）：入口から台帳の前へ歩く → 見上げる → ランプを見る → 虫めがねを向ける → こちらを向いてうなずく
    M = MaruR((-4.55, 0.0, 0.0), face=-90.0, s=SHOP_S); track("maru", M.body, 0.6); track("maru_top", M.body, 0.75)     # 別の目の点検：入口から入ってくるように見えなかった → 入口の中（かべの穴）から歩き出す
    hat_on_maru(M, -50.0)
    M.walk(s("21-01") - 0.4, s("21-01") + 3.0, (0.2, 1.6, 0.0))
    M.at(s("21-01") + 3.1, face=170.0, look=25)
    M.at(t_on + 0.1, look=30)
    M.peer(s("21-06") + 0.4, 1.6)
    M.at(s("21-09") - 0.6, face=20.0, look=5)          # 顔が見える向きへ（21-09 のうなずきを前から）
    M.nod(wp("21-09", "だから") + 0.6, n=2)


def b_pip21(cl):
    """小窓（想像）：カードが作られた日。台の上に、まっさらのカードがすっと出てくる"""
    world("#D7E6F2", 0.8)
    plane(noise_mat("p21floor", "#C9D3C0", "#BFC9B6", 5.0, 0.9), (0, 0, 0), (20, 20))
    sun(rot=(50, 0, -25), energy=3.0, col="#FFF1DC", angle=6)
    cube(_m("p21table", "#8A9099", rough=0.5, metal=0.3), (0, 0, 0.45), (1.6, 0.8, 0.9), bevel=0.02)
    cube(_m("p21slot", "#5A6475", rough=0.6), (-0.5, 0, 1.0), (0.4, 0.7, 0.2))      # カードが出てくる機械の口（別の目の点検：こい箱が何か分からなかった → 明るい色に、光るすき間）
    cube(glow_mat("p21slit", "#9FD3FF", 4.0), (-0.295, 0, 0.925), (0.01, 0.56, 0.03))
    c = card_obj((0, 0, 0), (0, 0, R(90)), w=0.5); track("newcard", c, 0.0)
    t0 = s("21-04") + 0.4
    key(c, "location", -100.0, (-0.55, 0, 0.92), "CONSTANT"); key(c, "location", t0, (-0.55, 0, 0.92)); key(c, "location", t0 + 0.9, (0.25, 0, 0.905))
    hide_key(c, -100.0, True); hide_key(c, t0, False)
    sp = sphere(glow_mat("p21spark", "#FFF2C8", 6.0), (0.25, 0, 1.15), 0.05, seg=12)
    pop_in(sp, t0 + 1.0, 1.0, 0.2); pop_out(sp, t0 + 1.5, 1.0, 0.3)


# ======================================================================== 5章（2026-11-27）：C お店（門番さん）→ C2 別のお店 → A 家（絵コンテ表の 5章）
GD5 = (1.0, -1.1, 0.0)        # 門番さん（門の右わき。植え込み (1.35,-0.6) の前）
GD5_T = (-0.05, -0.8, 0.0)     # 25 章：テストの板を機械の前に出す所
MR5 = (0.2, -1.3, 0.0)         # 門番さんのとなりのまるロボ（試しの絵の点検：0.45 では門番さんと重なって見えた）
MCH5 = (-0.55, -1.5, 0.0)      # 影の機械（口を門へ向ける。0.6 倍）
SH5 = (-1.05, -2.1, 0.0)       # 影（機械のうしろ）
DROP5 = (-0.6, -0.7)           # はじかれた赤い札が落ちる所（門の前の左。別の目の点検：× がまるロボの目のわきに出た → まるロボから離す）
PH5_FLOAT = (MR5[0] - 0.42, MR5[1] - 0.3, 0.78)   # 26-07：まるロボの右前に浮かぶスマホ（試しの絵の点検：目の前で裏を見せて、目をかくした）


def _stand_phone(loc, states, rx=90.0, rz=-35.0, glow=1.8):
    """立てたスマホ（rx=90 で画面を −y 側＝カメラのほうへ。rz で、まるロボのほうへ少し向ける）"""
    ph, sc = phone_seq(loc, 0.0, states, glow=glow)
    ph.rotation_euler = (R(rx), 0, R(rz))
    return ph


def _maru5(loc, face):
    M = MaruR(loc, face=face, s=SHOP_S); track("maru", M.body, 0.6); track("maru_top", M.body, 0.75)
    hat_on_maru(M, -50.0)
    bag = empty((0, 0, 0)); bag.parent = M.body                     # わきの小さなかばん（スマホを入れて持ち歩く）
    cube(_m("bag5", "#D9822B", rough=0.6), (0.0, 0.0, 0.0), (0.14, 0.07, 0.12), bevel=0.012, parent=bag)   # 別の目の点検：小さくて見分けられなかった → 大きく明るい色に
    bag.location = (0.29, -0.02, 0.05)
    track("bag", bag, 0.0)
    return M, bag


def _fire(t_in, t_bu, slot_w, SLOT, TOPQ, big=False, quiet=False, drops=None, n=0, rng=None, grille_t=None):
    """機械の口 → 門をくぐってレジの口へ札が飛ぶ（t_in に着く）→ 白い光が塔へ → 赤い光が戻る → t_bu に赤い札が門の前へ落ちる"""
    sl = slip_obj(slot_w, (0, 0, 0), tex="slip_%d" % (n % 8), w=0.4)      # 動画の点検：0.26 m では飛ぶ札が見えなかった
    t0 = t_in - 0.5
    key(sl, "location", -100.0, slot_w, "CONSTANT"); key(sl, "location", t0, slot_w)
    key(sl, "location", t0 + 0.25, (-0.2, -0.6, 1.0)); key(sl, "location", t_in, (SLOT[0], SLOT[1], SLOT[2] + 0.05))
    key(sl, "rotation_euler", t0, (0, 0, 0)); key(sl, "rotation_euler", t_in, (R(90), 0, 0))
    hide_key(sl, -100.0, True); hide_key(sl, t0, False); hide_key(sl, t_in + 0.03, True)
    if not quiet: ev(t0 + 0.05, "slip", 0.25, "slot5")
    mid = (t_in + t_bu) / 2
    _ball("#FFFFFF", t_in + 0.02, mid - 0.03, GATE_Q, TOPQ, r=0.16 if big else 0.1, arc=0.4)
    _ball(RED_C, mid + 0.03, t_bu - 0.05, TOPQ, GATE_Q, r=0.16 if big else 0.1, arc=0.4)
    rs = slip_obj(SLOT, (R(90), 0, 0), tex="slip_red", w=0.45)
    cube(glow_mat("rslipback", RED_C, 2.5), (0, 0, -0.006), (0.51, 0.45 * 0.18 + 0.05, 0.004), parent=rs)   # 別の目の点検：うすい桃色で、はじかれた赤に見えなかった → 赤く光る板
    pe = (DROP5[0] + rng.uniform(-0.25, 0.25), DROP5[1] + rng.uniform(-0.15, 0.15), 0.003 + 0.0045 * n)
    key(rs, "location", -100.0, (SLOT[0], SLOT[1], SLOT[2] - 0.1), "CONSTANT"); key(rs, "location", t_bu, (SLOT[0], SLOT[1], SLOT[2] - 0.1))
    key(rs, "location", t_bu + 0.25, (SLOT[0], SLOT[1] - 0.05, 1.3)); key(rs, "location", t_bu + 0.55, (-0.25, -0.1, 1.2)); key(rs, "location", t_bu + 0.9, pe)
    key(rs, "rotation_euler", t_bu + 0.25, (R(90), 0, 0)); key(rs, "rotation_euler", t_bu + 0.9, (0, 0, R(rng.uniform(-40, 40))))
    hide_key(rs, -100.0, True); hide_key(rs, t_bu, False)
    if not quiet: ev(t_bu, "bubu", 0.4, "register"); ev(t_bu + 0.9, "drop", 0.25, "drops5")
    if drops is not None: drops.append(rs)
    return [(t_in + 0.05, "reg_q%d" % (n % 3)), (t_bu, "reg_n%d" % (n % 3))]


def _shop5_common(recolor=False):
    S_ = shop(); track("register", S_["screen"], 0.0)
    if recolor: shop_recolor()
    tw = tower(TWR_SHOP, flag=BLUE_C, s=1.6); track("tower", tw["top"], 0.0)
    bpy.context.view_layer.update()
    TOP = tuple(tw["top"].matrix_world.translation); TOPQ = (TOP[0], TOP[1], TOP[2] + 1.0)
    cube(_m("regslot", "#15171B", rough=0.9), (0, -0.05, 0.905), (0.34, 0.03, 0.012), parent=S_["reg"])
    SLOT = (REG[0], REG[1] - 0.05, 0.91)
    lm, lo = gate_bar_lamp(); track("gatelamp", lo, 0.0)
    return S_, TOPQ, SLOT, lm


def b_shop5(cl):
    """S23〜S27（最初のお店）：門番さん・影の機械・閉まる門・絵のテスト・スマホの本人確認・得意顔・気づき"""
    S_, TOPQ, SLOT, lm = _shop5_common()
    lamp_color(lm, s("23-01") - 5.0, "#FFF4DA", 3.0, 0.1)          # ふだんは白く光る
    # 門番さん：23-02 の終わりに門の中から出てきて、わきに立つ
    G0 = (2.0, 2.6, 0.0)                      # 試しの絵の点検：はじめから門の中に見えていた → 店の奥（棚のわき）から出てくる
    g = guard(G0, face=0.0, s=0.85); track("guard", g.root, 1.2); track("guard_head", g.head, 0.0); track("guard_hand", g.hand, 0.0)
    t_g = s("23-02") + 0.6
    key(g.root, "location", -100.0, G0, "CONSTANT"); key(g.root, "location", t_g, G0)
    key(g.root, "location", t_g + 1.0, (0.65, 0.6, 0.0)); key(g.root, "location", t_g + 1.8, (0.2, -0.6, 0.0)); key(g.root, "location", t_g + 2.8, GD5)
    key(g.root, "rotation_euler", t_g, (0, 0, R(15))); key(g.root, "rotation_euler", t_g + 1.8, (0, 0, R(-30))); key(g.root, "rotation_euler", t_g + 3.0, (0, 0, R(-15)))
    # 23-04：見張り（目が左右を見回す）
    guard_look(g, wp("23-04", "お店や") - 0.1, 0.035); guard_look(g, wp("23-04", "見張り") - 0.3, -0.035); guard_look(g, e("23-04") + 0.2, 0.0)
    # まるロボ：歩道を左から門の前へ → 門番さんを見上げる → となりへ跳んで並び、胸を張る
    M, bag = _maru5((-3.2, -1.9, 0.0), 90.0)
    M.walk(s("23-02") + 0.2, s("23-02") + 3.4, (0.1, -1.75, 0.0))
    M.at(s("23-03") + 0.3, face=120.0, look=22)
    M.at(s("23-04") + 0.8, face=0.0, look=0)                        # 道具の点検（MARU_LATE）：跳んだあとに 120 度向き直ると 2.2 秒遅れた → まるロボが映らない 23-04（門番さんの寄り）のうちに向き直る
    M.hopto(s("23-05") + 0.9, MR5)
    M.lean(wp("23-05", "門番さんの") + 1.2, wp("23-05", "門番さんの") + 1.6, -12.0, hold=1.2); M.glow(wp("23-05", "門番さんの") + 1.2, 1.25); M.glow(e("23-05") + 0.6, 0.9)   # 胸を張る（体をそらせ、目を明るく）
    # 24-01：影が機械を抱えて来て、門の前の左に置く。まるロボがにらむ
    sh = shadow((-4.6, -2.2, 0.0), face=90.0, s=0.8); track("shadow", sh.root, 1.2); track("shadow_hand", sh.hand, 0.0)
    mc = machine((0, 0, 0), 180.0); mc["root"].scale = (0.6, 0.6, 0.6); track("machine5", mc["body"], 0.3)
    bpy.context.view_layer.update()
    t_a = s("24-01") - 0.3; t_set = wp("24-01", "やってきました") + 0.4
    key(sh.root, "location", -100.0, (-4.6, -2.2, 0.0), "CONSTANT"); key(sh.root, "location", t_a, (-4.6, -2.2, 0.0)); key(sh.root, "location", t_set - 0.3, SH5)
    key(sh.root, "rotation_euler", t_set - 0.3, (0, 0, R(90))); key(sh.root, "rotation_euler", t_set + 0.3, (0, 0, R(160)))
    key(sh.arm, "rotation_euler", t_a, (R(-25), 0, 0)); key(sh.arm, "rotation_euler", t_set, (R(-25), 0, 0)); key(sh.arm, "rotation_euler", t_set + 0.4, (R(40), 0, 0))
    carry_off = (0.0, 0.45, 0.25)                                   # 影の前に抱える
    for tt in (-100.0, t_a):
        key(mc["root"], "location", tt, (-4.6 + 0.45, -2.2, 0.25), "CONSTANT" if tt < 0 else "BEZIER")
    key(mc["root"], "location", t_set - 0.3, (SH5[0] + 0.45, SH5[1], 0.25)); key(mc["root"], "location", t_set, MCH5)
    key(mc["root"], "rotation_euler", t_set - 0.3, (0, 0, R(90))); key(mc["root"], "rotation_euler", t_set, (0, 0, R(180)))
    ev(t_set, "thud", 0.35, "machine5"); ev(t_a + 0.3, "low_wind", 0.3, "shadow")
    M.at(s("24-01") + 0.6, face=-60.0, look=-5); M.lean(s("24-01") + 1.6, s("24-01") + 2.0, 8.0, hold=1.0); M.glow(s("24-01") + 1.6, 0.55)   # にらむ（前へ少し乗り出し、目を細く暗く）
    # 24-02〜24-05：カタカタ（機械がゆれる）→ 札が門をくぐってレジへ → ブッブー → 赤い札が落ちる。だんだん速く → ランプが赤 → ガシャン
    slot_w = (MCH5[0], MCH5[1] + 0.18, 0.2)
    track("slot5", mc["slot"], 0.0)
    rng = _rnd.Random(55); drops = []
    k1, k2 = wp("24-02", "カタカタ", 0), wp("24-02", "カタカタ", 1)
    b1, b2 = wp("24-02", "ブッブー", 0), wp("24-02", "ブッブー", 1)
    emit_key(mc["lamp"], -100.0, 0.0); emit_key(mc["lamp"], k1 - 0.05, 0.0); emit_key(mc["lamp"], k1 + 0.1, 6.0)
    _rattle(mc["body"], k1, k1 + 0.5); _rattle(mc["body"], k2, k2 + 0.5)
    ev(k1, "rattle", 0.35, "machine5"); ev(k2, "rattle", 0.35, "machine5")
    st = [(0.0, "reg_0")]                                             # 動画の点検：レジの画面が変わらず、はじかれたのが分からなかった → 3章と同じく、入るたびに「？」→ 赤
    st += _fire(k1 + 0.5, b1, slot_w, SLOT, TOPQ, big=True, drops=drops, n=0, rng=rng)
    st += _fire(k2 + 0.5, b2, slot_w, SLOT, TOPQ, big=True, drops=drops, n=1, rng=rng)
    track("drops5", empty((DROP5[0], DROP5[1], 0.02)), 0.0)
    t_lamp = wp("24-04", "赤く") - 0.1
    fast = [b2 + 0.5 + 0.42 * k for k in range(int((t_lamp + 1.0 - (b2 + 0.5)) / 0.42))]
    _rattle(mc["body"], fast[0] - 0.5, fast[-1] + 0.3)
    for j_, tf in enumerate(fast):
        st += _fire(tf, tf + 0.36, slot_w, SLOT, TOPQ, quiet=True, drops=drops, n=2 + j_, rng=rng)
        if j_ % 2 == 0: ev(tf + 0.36, "bubu", 0.12, "register")
    ev(fast[0] - 0.5, "rattle", 0.25, "machine5")
    reg_screen(S_["screen"], sorted(st) + [(fast[-1] + 0.8, "reg_wrong")])
    lamp_color(lm, t_lamp, RED_C, 12.0, 0.15); ev(t_lamp + 0.05, "warn", 0.4, "gatelamp")
    M.surprise(t_lamp + 0.15)
    t_sh = wp("24-05", "ガシャン")
    grille = gate_grille(t_sh - 0.45, d=0.42); track("grille", grille, 0.0)   # 動画の点検：0.26 秒では落ちる所が 2 コマで、つなぎにかくれた
    ev(t_sh - 0.04, "gashan", 0.5, "grille")
    # 閉まる前に出た最後の札が、格子に当たって落ちる
    lst = slip_obj(slot_w, (0, 0, 0), tex="slip_3", w=SLIP_W)
    key(lst, "location", -100.0, slot_w, "CONSTANT"); key(lst, "location", t_sh - 0.55, slot_w); key(lst, "location", t_sh - 0.02, (-0.15, -0.45, 1.0))
    key(lst, "location", t_sh + 0.45, (-0.25, -0.62, 0.01)); key(lst, "rotation_euler", t_sh - 0.02, (R(60), 0, 0)); key(lst, "rotation_euler", t_sh + 0.45, (0, 0, R(25)))
    hide_key(lst, -100.0, True); hide_key(lst, t_sh - 0.55, False)
    emit_key(mc["lamp"], t_sh + 0.2, 6.0); emit_key(mc["lamp"], t_sh + 0.5, 1.5)
    # 24-06：まるロボが跳ねて喜ぶ。24-07：門番さんが手を上げて止める
    M.at(s("24-06") - 0.2, face=0.0, look=0); M.glow(s("24-04") - 0.3, 0.9)
    M.hops(s("24-06") + 0.4, n=2); ev(s("24-06") + 0.4, "beep_happy", 0.4, "maru_c")
    key(g.root, "rotation_euler", s("24-07") - 0.2, (0, 0, R(-15))); key(g.root, "rotation_euler", s("24-07") + 0.5, (0, 0, R(30)))
    key(g.arm, "rotation_euler", s("24-07") + 0.2, (R(60), 0, 0)); key(g.arm, "rotation_euler", s("24-07") + 0.7, (R(-80), 0, 0))
    key(g.arm, "rotation_euler", e("24-07") + 0.4, (R(-80), 0, 0)); key(g.arm, "rotation_euler", e("24-07") + 1.0, (R(60), 0, 0))
    # 25：門番さんが機械の前へ出て、絵のテストの板を出す → 機械が迷って（点滅）→ ぴたっと止まる → 板を下ろす
    t_w = s("25-01") + 0.1
    key(g.root, "location", t_w, GD5); key(g.root, "location", t_w + 1.4, GD5_T)
    key(g.root, "rotation_euler", t_w, (0, 0, R(30))); key(g.root, "rotation_euler", t_w + 1.4, (0, 0, R(-40)))
    tb = test_board(loc=(MCH5[0] + 0.1, MCH5[1] + 0.55, 0.5), rot=(R(90), 0, R(20)), w=0.5); track("board", tb, 0.0)
    t_b = wp("25-01", "絵のテスト") - 0.1
    key(tb, "location", -100.0, (GD5_T[0] - 0.1, GD5_T[1] - 0.25, 0.95), "CONSTANT"); key(tb, "location", t_b, (GD5_T[0] - 0.1, GD5_T[1] - 0.25, 0.95))
    key(tb, "location", t_b + 0.5, (MCH5[0] + 0.15, MCH5[1] + 0.55, 0.5))
    hide_key(tb, -100.0, True); hide_key(tb, t_b, False); ev(t_b, "swish", 0.3, "board")
    key(g.arm, "rotation_euler", t_b - 0.1, (R(60), 0, 0)); key(g.arm, "rotation_euler", t_b + 0.5, (R(-5), 0, 0))
    M.at(t_b + 0.6, face=-45.0, look=-12)                           # 板と機械をのぞきこむ
    t_m = s("25-02") + 0.2; t_stop = wp("25-03", "ぴたっと")
    for k in range(int((t_stop - t_m) / 0.25)):
        emit_key(mc["lamp"], t_m + 0.25 * k, 6.0 if k % 2 == 0 else 0.3)
    _rattle(mc["body"], t_m, t_stop, amp=1.5); ev(t_m, "rattle", 0.2, "machine5")
    emit_key(mc["lamp"], t_stop, 0.0); ev(t_stop + 0.02, "stop", 0.35, "machine5")
    _bc = mc["lamp"].node_tree.nodes["Principled BSDF"].inputs["Base Color"]          # 別の目の点検：止まってもランプがだいだい色のままで、止まったと分からなかった → 灰色へ
    _bc.default_value = tuple(srgb("#FFB347"))[:3] + (1.0,); _bc.keyframe_insert("default_value", frame=f(t_stop))
    _bc.default_value = tuple(srgb("#4A4F58"))[:3] + (1.0,); _bc.keyframe_insert("default_value", frame=f(t_stop + 0.1))
    M.at(t_stop + 0.6, face=30.0, look=20)                          # 門番さんを見上げる
    t_dn = s("25-04") + 1.2
    key(tb, "location", t_dn, (MCH5[0] + 0.15, MCH5[1] + 0.55, 0.5)); key(tb, "location", t_dn + 0.5, (GD5_T[0] - 0.1, GD5_T[1] - 0.25, 0.95)); hide_key(tb, t_dn + 0.5, True)
    key(g.arm, "rotation_euler", t_dn + 0.1, (R(-5), 0, 0)); key(g.arm, "rotation_euler", t_dn + 0.6, (R(60), 0, 0))
    key(g.root, "location", t_dn + 0.8, GD5_T); key(g.root, "location", t_dn + 2.2, GD5)
    key(g.root, "rotation_euler", t_dn + 0.8, (0, 0, R(-40))); key(g.root, "rotation_euler", t_dn + 2.2, (0, 0, R(-15)))
    # 25-04 の終わり：影が機械を抱えて去る → 26-01 で立ち止まり、ふり向く → 26-02 で緑の札（当たった札）を持ち上げる → 左へ去る
    t_go = wp("25-04", "それを") + 0.2; P_STOP = (-3.4, -2.3, 0.0)
    key(sh.root, "location", t_go, SH5); key(sh.root, "rotation_euler", t_go, (0, 0, R(160)))
    key(sh.root, "rotation_euler", t_go + 0.5, (0, 0, R(270))); key(sh.root, "location", t_go + 0.9, (SH5[0] + 0.1, SH5[1] + 0.25, 0.0))
    key(mc["root"], "location", t_go + 0.4, MCH5); key(mc["root"], "location", t_go + 0.9, (SH5[0] - 0.35, SH5[1] + 0.25, 0.25))
    key(mc["root"], "rotation_euler", t_go + 0.4, (0, 0, R(180))); key(mc["root"], "rotation_euler", t_go + 0.9, (0, 0, R(270)))
    key(sh.root, "location", s("26-01") + 0.3, P_STOP); key(mc["root"], "location", s("26-01") + 0.3, (P_STOP[0] - 0.45, P_STOP[1], 0.25))
    key(sh.root, "rotation_euler", s("26-01") + 0.3, (0, 0, R(270))); key(sh.root, "rotation_euler", s("26-01") + 1.1, (0, 0, R(20)))
    ev(s("26-01") + 0.4, "low_wind", 0.3, "shadow")
    gs = slip_obj((0, 0, 0), (R(90), 0, 0), tex="slip_green", w=SLIP_W); track("gslip5", gs, 0.0)
    cube(glow_mat("gslipback5", "#46D27A", 2.0), (0, 0, -0.006), (SLIP_W + 0.06, SLIP_W * 0.18 + 0.05, 0.004), parent=gs)
    t_up = s("26-02") + 0.3
    key(sh.arm, "rotation_euler", t_up - 0.1, (R(40), 0, 0)); key(sh.arm, "rotation_euler", t_up + 0.6, (R(-40), 0, 0))
    gs.parent = sh.hand; gs.location = (0.0, -0.05, 0.12)
    hide_key(gs, -100.0, True); hide_key(gs, t_up, False); pop_in(gs, t_up, 1.0, 0.3); ev(t_up, "shimmer", 0.3, "gslip5")
    key(sh.root, "rotation_euler", wp("26-02", "別のお店") + 0.2, (0, 0, R(20))); key(sh.root, "rotation_euler", wp("26-02", "別のお店") + 0.7, (0, 0, R(270)))
    key(sh.root, "location", wp("26-02", "別のお店") + 0.7, P_STOP); key(sh.root, "location", wp("26-02", "別のお店") + 3.0, (-7.5, -2.3, 0.0))
    key(mc["root"], "location", wp("26-02", "別のお店") + 0.7, (P_STOP[0] - 0.45, P_STOP[1], 0.25)); key(mc["root"], "location", wp("26-02", "別のお店") + 3.0, (-7.95, -2.3, 0.25))
    lamp_color(lm, t_go + 1.0, "#FFF4DA", 3.0, 0.4)                 # 影が去ったら白に戻る
    # 26-05：はらはら → 26-06：塔から白い光がまるロボへ → 26-07：スマホが震えて目の前に浮かぶ → 26-09：首をぶんぶん → 26-10：赤い ×、赤い光が空へ
    M.at(s("26-05") - 0.3, face=0.0, look=0)
    M.wobble(s("26-05") + 0.1, e("26-05") + 0.3, deg=9, period=0.45)
    bpy.context.view_layer.update()
    t6 = s("26-06") + 0.1; bag_w = (MR5[0] + 0.21, MR5[1] - 0.02, 0.42)
    lb = sphere(glow_mat("ball6", "#FFFFFF", 9.0), (0, 0, 0), 0.14, seg=16); track("ball6", lb, 0.0)
    for tt, pp in ((-100.0, TOPQ), (t6, TOPQ), (t6 + 0.7, (3.5, -2.0, 4.0)), (s("26-07") + 0.1, bag_w)): key(lb, "location", tt, pp)
    hide_key(lb, -100.0, True); hide_key(lb, t6, False); hide_key(lb, s("26-07") + 0.15, True)
    ev(t6 + 0.3, "whoosh", 0.3, "ball6")
    M.at(t6 + 0.2, look=25); M.at(s("26-07") - 0.2, look=-5); M.at(s("26-07") + 1.6, face=-35.0)   # 浮かんだスマホのほうを向く
    t_bz = s("26-07") + 0.2
    ph = _stand_phone(bag_w, [(0.0, os.path.join(TEX, "ph_home.png")), (t_bz + 1.4, os.path.join(TEX, "ph_ask.png")), (s("26-10") + 0.15, os.path.join(TEX, "ph_no.png"))])
    track("phone5", ph, 0.0)
    key(ph, "location", -100.0, bag_w, "CONSTANT"); key(ph, "location", t_bz + 0.5, bag_w); key(ph, "location", t_bz + 1.3, PH5_FLOAT)
    key(ph, "scale", t_bz + 0.5, (0.4, 0.4, 0.4)); key(ph, "scale", t_bz + 1.3, (3.0, 3.0, 3.0))
    hide_key(ph, -100.0, True); hide_key(ph, t_bz, False)
    for k in range(4): key(ph, "rotation_euler", t_bz + 0.08 * k, (R(90), R(6 if k % 2 else -6), R(-35)))
    key(ph, "rotation_euler", t_bz + 0.4, (R(90), 0, R(-35)))
    ev(t_bz, "buzz", 0.45, "phone5")
    t_sk = wp("26-09", "首を")
    M.act(t_sk + 0.1, "shake", amp=26.0); M.act(t_sk + 1.4, "shake", amp=20.0); ev(t_sk + 0.1, "beep_no", 0.45, "maru_c")
    rb = sphere(glow_mat("ball10", RED_C, 9.0), (0, 0, 0), 0.07, seg=16); track("ball10", rb, 0.0)   # 文ごとの点検：カメラの近くで大きくぼやけた
    t10 = s("26-10") + 0.3
    for tt, pp in ((-100.0, PH5_FLOAT), (t10, PH5_FLOAT), (t10 + 0.5, (PH5_FLOAT[0] - 0.3, PH5_FLOAT[1] + 0.6, 2.2)), (t10 + 1.1, (-4.0, 2.0, 6.5))): key(rb, "location", tt, pp)   # 別の目の点検：カメラの前を大きなぼやけた丸が通った → 上の奥へ
    hide_key(rb, -100.0, True); hide_key(rb, t10, False); hide_key(rb, t10 + 1.15, True)
    ev(t10 + 0.1, "whoosh", 0.3, "ball10")
    # 26-13 のあと、スマホはかばんへ戻る（別のお店の絵の間）
    t_back = s("26-15") + 0.5
    key(ph, "location", t_back, PH5_FLOAT); key(ph, "location", t_back + 0.6, bag_w); key(ph, "scale", t_back, (3.0, 3.0, 3.0)); key(ph, "scale", t_back + 0.6, (0.4, 0.4, 0.4)); hide_key(ph, t_back + 0.62, True)
    # 26-17：門番さんのとなりで得意顔。27：小窓を見上げる → 27-03 でうなずく
    t_pr = wp("26-17", "すっかり") - 0.1
    M.at(s("26-17") + 0.2, face=25.0, look=15); M.at(t_pr - 0.4, face=0.0, look=0)
    M.lean(t_pr, t_pr + 0.4, -12.0, hold=2.0); M.glow(t_pr, 1.25); M.glow(e("26-17") + 0.8, 0.9); ev(t_pr, "beep_happy", 0.4, "maru_c")
    M.at(s("27-01") + 0.3, face=-20.0, look=22)
    M.at(s("27-03") + 0.2, look=5); M.nod(wp("27-03", "本人確認") + 0.2, n=2)


def b_shop5b(cl):
    """S26（別のお店 C2）：影が当たった札をレジに入れる → 返事は緑（通ってしまう）→ スマホからの赤い光 → パチン、札がはじかれる → 影が去る。町の引き"""
    S_, TOPQ, SLOT, lm = _shop5_common(recolor=True)
    lamp_color(lm, s("26-02") - 5.0, "#FFF4DA", 3.0, 0.1)
    sh = shadow((-4.2, -2.0, 0.0), face=90.0, s=0.8); track("shadow", sh.root, 1.2); track("shadow_hand", sh.hand, 0.0)
    gs = slip_obj((0, 0, 0), (R(90), 0, 0), tex="slip_green", w=SLIP_W); track("gslip6", gs, 0.0)
    cube(glow_mat("gslipback6", "#46D27A", 2.0), (0, 0, -0.006), (SLIP_W + 0.06, SLIP_W * 0.18 + 0.05, 0.004), parent=gs)
    gs.parent = sh.hand; gs.location = (0.0, -0.05, 0.12)
    key(sh.arm, "rotation_euler", -100.0, (R(-25), 0, 0), "CONSTANT")
    t0 = wp("26-02", "別のお店") + 0.3
    key(sh.root, "location", -100.0, (-4.2, -2.0, 0.0), "CONSTANT"); key(sh.root, "location", t0, (-4.2, -2.0, 0.0))
    key(sh.root, "location", t0 + 2.2, (0.0, -1.2, 0.0)); key(sh.root, "rotation_euler", t0 + 2.2, (0, 0, R(90)))
    SH6 = (-0.5, 0.75, 0.0)                    # 動画の点検：レジの正面に立つと、はじかれる札が影にかくれた → レジの左わきに立つ
    key(sh.root, "rotation_euler", t0 + 2.6, (0, 0, R(180))); key(sh.root, "location", s("26-03") + 0.9, SH6)
    t_in = e("26-03") - 0.1
    key(sh.arm, "rotation_euler", t_in - 0.5, (R(-25), 0, 0)); key(sh.arm, "rotation_euler", t_in - 0.2, (R(-5), 0, R(-25)))
    hide_key(gs, -100.0, False); hide_key(gs, t_in, True); ev(t_in, "slip", 0.3, "register")
    key(sh.arm, "rotation_euler", t_in + 0.4, (R(40), 0, 0))
    # 26-04：塔へ白い光 → 緑の光が戻る（通ってしまう）
    tq = s("26-04") + 0.1; t_ok = wp("26-04", "塔から") + 0.6
    _ball("#FFFFFF", tq, tq + 1.3, GATE_Q, TOPQ, r=0.32, arc=1.0, name="qball6")          # 別の目の点検：小さくて見つけにくかった
    _ball("#46D27A", t_ok - 1.4, t_ok - 0.05, TOPQ, GATE_Q, r=0.32, arc=0.6, name="gball6", strength=12.0)
    ev(tq + 0.1, "whoosh", 0.3, "gatelamp"); ev(t_ok, "chime_ok", 0.45, "register")
    reg_screen(S_["screen"], [(0.0, "reg_0"), (t_in + 0.1, "reg_qhit"), (t_ok, "reg_hit"), (wp("26-11", "パチン") - 0.05, "reg_wrong")])
    # 26-11：スマホからの赤い光が空から門へ → パチン！ 札が赤くはじかれて歩道へ → 影がのけぞる
    t_p = wp("26-11", "パチン")
    rb = sphere(glow_mat("ball11", RED_C, 10.0), (0, 0, 0), 0.2, seg=16); track("ball11", rb, 0.0)
    for tt, pp in ((-100.0, (-8.0, -6.0, 7.0)), (t_p - 1.3, (-8.0, -6.0, 7.0)), (t_p - 0.5, GATE_UP), (t_p - 0.15, GATE_Q)): key(rb, "location", tt, pp)
    hide_key(rb, -100.0, True); hide_key(rb, t_p - 1.3, False); hide_key(rb, t_p - 0.1, True)
    rs = slip_obj(SLOT, (R(90), 0, 0), tex="slip_red", w=0.6); track("rslip6", rs, 0.0)
    cube(glow_mat("rslipback6", RED_C, 3.0), (0, 0, -0.006), (0.66, 0.6 * 0.18 + 0.06, 0.004), parent=rs)     # 別の目の点検：札が見えず × だけ浮いていた
    pe = (0.35, 0.2, 0.004)                    # 門の内側に落ちる（落ちる所が字幕の帯に入らない。画面の位置は計算で決めた）
    key(rs, "location", -100.0, (SLOT[0], SLOT[1], SLOT[2] - 0.1), "CONSTANT"); key(rs, "location", t_p - 0.05, (SLOT[0], SLOT[1], SLOT[2] - 0.1))
    key(rs, "location", t_p + 0.2, (SLOT[0], SLOT[1] - 0.05, 1.3)); key(rs, "location", t_p + 0.5, (0.5, 0.7, 1.3)); key(rs, "location", t_p + 1.05, pe)
    key(rs, "rotation_euler", t_p + 0.2, (R(90), 0, 0)); key(rs, "rotation_euler", t_p + 1.05, (0, 0, R(20)))
    hide_key(rs, -100.0, True); hide_key(rs, t_p - 0.05, False)
    ev(t_p, "pachin", 0.5, "register"); ev(t_p + 1.05, "drop", 0.25, "rslip6")
    key(sh.root, "rotation_euler", t_p, (0, 0, R(180))); key(sh.root, "rotation_euler", t_p + 0.15, (R(-28), 0, R(180))); key(sh.root, "rotation_euler", t_p + 1.0, (R(-28), 0, R(180))); key(sh.root, "rotation_euler", t_p + 1.5, (0, 0, R(180)))   # はっきりのけぞる
    # 26-12：町の高い引き：塔 → 空（まるロボのスマホのほう）の白い点の道、空 → 門の赤い点の道
    t12 = s("26-12") + 0.3
    for k in range(10):
        u = k / 9.0
        p_ = (TOPQ[0] + (-8.0 - TOPQ[0]) * u, TOPQ[1] + (-6.0 - TOPQ[1]) * u, TOPQ[2] + (7.0 - TOPQ[2]) * u + 2.0 * math.sin(math.pi * u))
        d_ = sphere(glow_mat("trailw", "#FFFFFF", 6.0), p_, 0.09, seg=12); pop_in(d_, t12 + 0.08 * k, 1.0, 0.2); pop_out(d_, e("26-12") + 0.3, 1.0, 0.3)
        q_ = (-8.0 + (GATE_Q[0] + 8.0) * u, -6.0 + (GATE_Q[1] + 6.0) * u, 7.0 + (GATE_Q[2] - 7.0) * u + 1.0 * math.sin(math.pi * u))
        r_ = sphere(glow_mat("trailr", RED_C, 6.0), q_, 0.09, seg=12); pop_in(r_, t12 + 1.0 + 0.08 * k, 1.0, 0.2); pop_out(r_, e("26-12") + 0.3, 1.0, 0.3)
    track("trail", empty((-3.0, -3.0, 5.0)), 0.0); track("trailend", empty((-6.6, -5.2, 6.6)), 0.0)
    # 26-15：影ががっくりして、門から出て左へ去る
    t15 = s("26-15") + 0.3
    # v8 の当たりの点検：レジの方（R(160)）を向いておじぎし、頭がレジに入っていた → 落ちた札（pe）の方へ、レジと反対回りに向いて見下ろす（180 → 420＝60 度）
    key(sh.root, "rotation_euler", t15, (0, 0, R(180))); key(sh.root, "rotation_euler", t15 + 0.5, (R(25), 0, R(420))); key(sh.root, "rotation_euler", t15 + 0.9, (R(25), 0, R(420)))   # 落ちた札を見下ろす
    key(sh.root, "scale", t15 + 0.9, (0.8, 0.8, 0.8)); key(sh.root, "scale", t15 + 1.3, (0.8, 0.8, 0.68))
    key(sh.root, "location", t15 + 1.3, SH6); key(sh.root, "rotation_euler", t15 + 1.3, (R(10), 0, R(420))); key(sh.root, "rotation_euler", t15 + 1.8, (R(10), 0, R(360)))
    key(sh.root, "location", t15 + 3.1, (0.0, -1.3, 0.0)); key(sh.root, "rotation_euler", t15 + 3.3, (R(10), 0, R(270)))
    key(sh.root, "location", t15 + 5.6, (-4.8, -1.9, 0.0)); ev(t15 + 0.4, "low_wind", 0.25, "shadow")
    # 26-16：町の高い引き。となりの建物の入口の上の小さなランプが、1 つずつ青く光る（多くのお店に入っている）
    t16 = wp("26-16", "多くの") - 0.1
    for k, x0 in enumerate((-6.0, 6.1, -9.2, 9.3, 0.0)):
        y_ = -0.25 if x0 else -0.32
        m_ = mat("nlamp%d" % k, "#9AA4B2", rough=0.3, emit=0.0)
        o_ = cyl(m_, (x0, y_ - 0.05, 2.75), 0.14, 1.2, rot=(0, R(90), 0), verts=16)    # 文ごとの点検：小さくて町の引きで見えなかった
        lamp_color(m_, t16 + 0.45 * k, BLUE_C, 12.0, 0.2); ev(t16 + 0.45 * k, "pi", 0.12, "trail")


PRESS28_REST = (1.50, 1.20, 0.0)          # 押す前に立つ所（スマホの右の斜め前）
PRESS28_AT = (1.43, 1.31, 0.0)            # 押すときの所（体の前がスイッチに当たる。maru_gap で板の中に入らないかを数えて決めた）


def b_house28(cl):
    """S28（家・昼）：大きな設定のスマホ（4 つの段）。まるロボがスイッチを 1 つずつ体で押す（ピポ）→ うなずく"""
    sf, tr, tb = _house_common()
    SP = (1.2, 1.55, 0.0)
    sp = settings_phone(SP, face=0.0, h=0.56); track("setphone", sp["root"], 0.35)
    for k in range(4): track("row%d" % k, sp["rows"][k], 0.0)
    M = MaruR((1.15, 0.55, 0.0), face=150.0, s=HOUSE_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    hat_on_maru(M, -50.0)
    # v7 のコメント（14:49「まるロボがスマホに貫通」「スマホを見ている角度に見えない」）：右わき（1.47, 1.45）に立ち、横（−x）を向いて押していた
    #   → 体がスマホの板に 10 cm 入っていた。スマホの右の斜め前に立ち、体と目をスイッチの列へ向ける。押すときは少し前へ出て、体の前をスイッチに当てて戻る
    FACE28 = -150.0                           # 前＝(sin f, −cos f)＝(−0.5, 0.87)：スイッチの列（x 1.28）の方
    REST = PRESS28_REST; PRESS = PRESS28_AT
    M.walk(s("28-02") + 0.3, s("28-02") + 3.0, REST); M.at(s("28-02") + 3.1, face=FACE28, look=8)
    LOOK = (22, 12, 2, -8)                    # 押す段の高さ（上から 0.53・0.40・0.28・0.15 m）へ目を向ける
    for k, (lid, word) in enumerate((("28-03", "カードを使った"), ("28-05", "明細を"), ("28-06", "ネットの"), ("28-07", "すぐに"))):
        t_ = wp(lid, word) - 0.2
        M.at(t_ - 1.2, look=LOOK[k])
        pk = PRESS if k < 3 else (PRESS[0] + 0.008, PRESS[1] - 0.014, 0.0)   # いちばん下の段は下を向くぶん体が前へ出て、板に 6 点入った（maru_gap）→ 1.5 cm 手前
        M.walk(t_ - 0.6, t_ - 0.05, pk)        # 前へ出て、体の前をスイッチに当てる
        switch_on(sp, k, t_); ev(t_ + 0.02, "pipo", 0.4, "row%d" % k)
        M.backstep(t_ + 0.35, 0.13)            # 向きを変えずに後ずさりで戻って、緑になったスイッチを見る
    M.at(e("28-07") + 0.1, face=-49.0, look=10); M.nod(s("28-08") + 0.6, n=2)   # v8 の点検：背中を向けたままうなずいていた → 押し終えたら、カメラ（左の前）の方へ向き直ってうなずく
    M.at(s("28-09") + 0.3, look=22); M.nod(s("28-09") + 2.6, n=1)


# ======================================================================== まとめ・オチ（S29〜S31）：家（昼）
PH30 = (1.0, 0.25, 0.0)           # オチの床のスマホ（箱の通り道 x 1.37〜2.13 の外。まるロボの立つ所の手前）
BOX0 = (1.75, 0.60, 0.0)          # 箱を押し始める所（箱の手前のふち y 0.18。押すまるロボの体は y −0.28 まで。ベッドは y −0.35 まで）
BOX1 = (1.75, 1.31, 0.0)          # 箱を置く所＝大きな金庫の場所（箱の奥のふち y 1.73。机は y 1.75 から。小さな金庫は x 1.03 まで）
PUSH_OFF = 0.70                    # 箱のまん中から、押すまるロボのまん中まで（箱の半分 0.42 ＋ 体の前まで。maru_gap で押す間の中の点 0・すき間 1〜5 cm）
STAND30 = (1.02, 0.55, 0.0)       # 大きな金庫の左前：とびら（右の蝶つがい x 2.08・y 1.01、はば 0.67）が回る所の外。開いたとびらは右に寄るので、あいた口が見える
DIAL30 = (1.71, 0.69, 0.0)        # 大きな金庫のダイヤル（左右を入れかえたので x 1.71・y 0.95・高さ 0.42）に頭を押し当てる所（maru_gap：向き 150 度で、とびらの中の点 0・ダイヤルまで 0 cm）
FLAT30 = (2.55, 1.45, 0.0)        # たたんだ段ボールを置く所（窓のかべの手前。2.45, 1.30 では開いた大きな金庫のとびらにかかった）


def b_house29(cl):
    """S29（家・昼）：まとめ。小さな金庫の前 → 小窓（2D）で前の場面を指す → スマホの前へ → 窓の外の塔 → 床のスマホ（設定が全部緑）→ 引きでうなずく"""
    sf, tr, tb = _house_common()
    ph, scr = phone_seq(PH, 90.0, [(0.0, os.path.join(TEX, "ph_set_on.png"))], glow=2.6); track("phone", ph, 0.0)
    M = MaruR(SAFE_FRONT, face=180.0, s=HOUSE_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    hat_on_maru(M, -50.0)
    M.at(s("29-01") + 0.2, look=6)                                    # 金庫を見る
    M.at(s("29-02") + 0.3, look=16); M.nod(e("29-02") - 0.5, n=1)     # 小窓（数字のタイル）を見上げて、うなずく
    M.at(s("29-03") + 0.3, look=10)
    M.walk(e("29-03") - 2.3, e("29-03") - 0.7, PH_SPOT)             # スマホのそばへ（0.36 m。向き直りが 29-04 に間に合うように早めに）
    M.at(s("29-04") - 0.4, face=57.0, look=14)                        # 窓の外の遠くの塔（番号の台帳）の方を向く
    M.at(s("29-05") - 0.2, face=90.0, look=-25)                       # 床のスマホを見下ろす
    M.at(s("29-06") - 0.2, face=-49.0, look=6); M.nod(wp("29-06", "いちばん") + 0.2, n=2)   # 引きのカメラの方へ向いて、うなずく


def b_house30(cl):
    """S30 前半（家・昼）：オチ。数日後、まるロボ（頭にカード）が大きな段ボール箱を押してくる → 少し下がる → ふたがぱかっと開いて、中が光る"""
    sf, tr, tb = _house_common()
    tr["root"].location = (-0.4, 1.9, 0.0)                            # ゴミ箱は机の左へ（箱の置き場所をあける）
    ph, scr = phone_seq(PH30, 90.0, [(0.0, os.path.join(TEX, "ph_set_on.png"))], glow=2.6); track("phone", ph, 0.0)
    bx = cardboard_box(BOX0); track("box", bx["root"], 0.4)
    bs = big_safe((0.0, 0.0, 0.0), 0.0); bs["root"].parent = bx["root"]
    M = MaruR((BOX0[0], BOX0[1] - PUSH_OFF, 0.0), face=180.0, s=HOUSE_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)
    hc = empty((0, 0, 0)); hc.parent = M.torso; hc.location = (0, 0.0, CARD_ON_HEAD_Z)
    card_obj((0, 0, 0), (0, 0, R(90)), w=0.17 / HOUSE_S, parent=hc)            # 頭の上のカード（冒頭と同じ持ち方）
    # 30-01：うしろから体で押して、手前から運ぶ（箱は、まるロボの歩きにコマごとに合わせる：M.follow）
    t_p0 = s("30-01") + 0.4; t_p1 = e("30-01") - 0.1
    M.walk(t_p0, t_p1, (BOX1[0], BOX1[1] - PUSH_OFF, 0.0))
    M.follow(bx["root"], t_p0 - 0.1, t_p1 + 0.6, (0.0, PUSH_OFF))
    M.lean(t_p0 - 0.5, t_p0 - 0.1, 4.0, hold=t_p1 - t_p0 + 0.1)              # 体を前へ少し傾けて押す（7 度では箱に 18 点入った → 4 度。maru_gap で中の点 0）
    for k in range(5): ev(t_p1 - 2.1 + 0.42 * k, "push", 0.22, "box")
    # 30-02：少し下がって見上げる → ふたがぱかっと開いて、中から光
    M.backstep(e("30-01") + 0.15, 0.22); M.at(s("30-02") + 0.1, look=18)
    t_fl = s("30-02") + 0.35
    box_flaps_open(bx, t_fl); ev(t_fl, "paper", 0.35, "box")
    bpy.ops.object.light_add(type='POINT', location=(0, 0, BOX_H * 0.9)); gl = bpy.context.object; gl.parent = bx["root"]
    gl.data.color = (1.0, 0.95, 0.8); gl.data.shadow_soft_size = 0.2
    gl.data.energy = 0.0; gl.data.keyframe_insert("energy", frame=f(t_fl + 0.2)); gl.data.energy = 150.0; gl.data.keyframe_insert("energy", frame=f(t_fl + 0.8))
    ev(t_fl + 0.4, "shimmer", 0.3, "box")


def b_house30r(cl):
    """S30 後半〜S31（家・昼）：（カットが替わって少し後）箱はたたんで窓のかべの手前。大きな金庫 → カードをしまってダイヤル → 得意顔 → がくっ → 床のスマホの設定を見て、うなずく"""
    sf, tr, tb = _house_common()
    tr["root"].location = (-0.4, 1.9, 0.0)
    ph, scr = phone_seq(PH30, 90.0, [(0.0, os.path.join(TEX, "ph_set_on.png"))], glow=2.6); track("phone", ph, 0.0)
    flat_boxes(FLAT30, 8.0)
    bs = big_safe(BOX1, 0.0); track("bigsafe", bs["root"], 0.36); track("bigsafe_in", bs["shelf"], 0.0)
    M = MaruR(STAND30, face=150.0, s=HOUSE_S); track("maru", M.body, 0.25); track("maru_top", M.body, 0.32)   # 大きな金庫の方を向く（135 度では目のふちが先にとびらに当たり、頭がダイヤルに届かなかった → 150 度）
    hc = empty((0, 0, 0)); hc.parent = M.torso; hc.location = (0, 0.0, CARD_ON_HEAD_Z)
    chead = card_obj((0, 0, 0), (0, 0, R(90)), w=0.17 / HOUSE_S, parent=hc)
    t_in = wp("30-04", "しまって") - 0.1                              # 「しまって」の言葉で飛ぶ
    for o in [chead] + list(chead.children): hide_key(o, -100.0, False); hide_key(o, t_in, True)
    # 30-03：2 つの金庫の前で、ぴょんぴょん
    ev(s("30-03") + 0.1, "shimmer", 0.35, "bigsafe")
    M.hops(wp("30-03", "大きな") + 0.2, n=2); ev(wp("30-03", "大きな") + 0.2, "beep_happy", 0.4, "maru_c")
    # 30-04：とびらが開く（95 度）→ 頭のカードが棚へ → 閉まる → 2 回跳んでダイヤルの前へ → 頭を押し当てて回す → 下がって胸を張る
    t_do = s("30-04") - 1.1
    safe_open(bs, t_do, 0.9, deg=-95); ev(t_do, "click", 0.4, "bigsafe"); ev(t_do + 0.15, "creak_s", 0.3, "bigsafe")
    sh_w = (BOX1[0], BOX1[1] - 0.02 * 1.45, (SAFE_H * 0.42 + 0.012) * 1.45)
    hp_ = (STAND30[0], STAND30[1], 0.486)     # v11：頭のカードの高さから飛ぶ
    cfly = card_obj((0, 0, 0), (0, 0, R(90))); track("cardfly", cfly, 0.0)
    key(cfly, "location", -100.0, hp_, "CONSTANT"); key(cfly, "location", t_in, hp_)
    key(cfly, "location", t_in + 0.3, ((hp_[0] + sh_w[0]) / 2, (hp_[1] + sh_w[1]) / 2, 0.66)); key(cfly, "location", t_in + 0.6, sh_w)
    key(cfly, "rotation_euler", t_in, (0, 0, R(90))); key(cfly, "rotation_euler", t_in + 0.6, (0, 0, 0))
    for o in [cfly] + list(cfly.children): hide_key(o, -100.0, True); hide_key(o, t_in, False)
    ev(t_in, "swish", 0.3, "cardfly"); ev(t_in + 0.55, "slide", 0.3, "bigsafe")
    t_cl = t_in + 0.65                                              # とびらは、跳んで近づく前に閉まりきる（ダイヤルの前は、とびらが回る所の中）
    safe_close(bs, t_cl, 0.5, deg=-95); ev(t_cl + 0.5, "click", 0.4, "bigsafe")
    t_dl = wp("30-04", "くるくる") - 0.05                            # 「くるくる」の言葉で回し始める（v9 の点検：「ダイヤル」+0.9 では 0.4 秒遅れた）。とびらはその前に閉まりきる
    M.path([((STAND30[0] + DIAL30[0]) / 2, (STAND30[1] + DIAL30[1]) / 2, 0.0), DIAL30], [t_dl - 0.4, t_dl])
    M.wobble(t_dl + 0.05, t_dl + 1.0, deg=16, period=0.45)
    safe_dial(bs, t_dl + 0.05, 1.05, 0.9); ev(t_dl + 0.05, "dial", 0.35, "bigsafe")
    t_pr = wp("30-04", "すっかり") + 0.1                          # 「すっかり得意顔」
    M.backstep(t_pr - 0.1, 0.4)                                   # 2 回目の確認役：0.25 m では下がって見えなかった
    M.lean(t_pr + 0.4, t_pr + 0.8, -20.0, hold=4.0); M.glow(t_pr + 0.4, 1.25); ev(t_pr + 0.4, "beep_happy", 0.4, "maru_c")
    # 30-06：がくっ（前へ傾き、目の光が下がる）
    t_g = wp("30-06", "変わり") + 0.1
    M.glow(t_g - 0.4, 0.9); M.lean(t_g, t_g + 0.3, 22.0, hold=1.0); M.glow(t_g, 0.35, 0.3)   # v9 の点検：14 度では、がくっが分からなかった
    # 31-01：床のスマホ（設定が全部緑）の方を向いて、こくんとうなずく
    M.glow(t_g + 1.6, 0.9, 0.4)
    M.at(t_g + 3.1, face=-80.0, look=-25)                         # 床のスマホ（PH30）の方（向き直りは「向き終わる時刻」で決める。がくっが終わってから回る）
    M.nod(s("31-01") + 0.3, n=1)


# ======================================================================== カット割り：(名前, 舞台, 切り替わる時刻, カメラ, 親)
#   同じ絵を 8 秒以上続けない。文の切れ目で、寄り・引き・横・まるロボを追う絵に替える。家の中は、まるロボから 0.9 m 以上離す
SX, SY = SAFE[0], SAFE[1]
CUTS = [
    # 冒頭（夜）
    ("A01", b_night, 0.0, C((-0.4, -1.3, 1.25), (1.2, 1.2, 0.25), 26, (-0.2, -1.1, 1.15)), "A"),
    ("A01b", b_night, w("01-01", "1枚") - 0.3, C((0.15, 1.45, 0.8), (0.8, 0.66, 0.3), 30), "A"),   # v1 の点検：横の低い所からで、頭のカードと喜ぶ顔が見えなかった → 斜め前の少し上から
    ("A01c", b_night, s("01-03"), C((1.6, 0.35, 0.7), (0.8, 1.35, 0.25), 26), "A"),
    ("A01d", b_night, s("01-04"), C((0.1, 0.55, 1.05), (0.85, 1.45, 0.3), 28), "A"),   # 左前の少し上から：とびらの面・ダイヤル・頭を押し当てるまるロボ（v1 のコメント「くるくるは頭で」）
    # 冒頭（朝）
    ("A02", b_house, s("02-01"), C((1.65, 0.72, 0.45), (1.42, 0.98, 0.0), 34), "A"),
    ("A02b", b_house, s("02-02"), C((2.2, 0.4, 0.55), (1.3, 0.85, 0.2), 28), "A"),
    ("A02c", b_house, s("02-03"), C((1.55, 0.82, 0.38), (1.42, 0.98, 0.0), 36), "A"),
    ("A02d", b_house, s("02-04"), C((2.25, 0.85, 0.42), (1.16, 0.98, 0.22), 30), "A"),
    ("A02e", b_house, s("02-05"), C((1.9, 0.3, 0.8), (1.0, 1.2, 0.25), 26), "A"),
    ("A02f", b_house, s("02-06"), C((1.7, 0.85, 0.85), (0.8, 1.8, 0.25), 30), "A"),   # v1 の点検：寄りの左のすみに、まるロボの目のはしだけ映っていた → まるロボの肩ごしに金庫の中を見る
    ("A02g", b_house, s("02-07"), C((1.6, 0.4, 0.5), (0.8, 1.12, 0.25), 28), "A"),
    ("A02h", b_house, s("02-08"), C((1.55, 0.82, 0.38), (1.42, 0.98, 0.0), 36), "A"),
    ("A03", b_house, s("03-01"), C((-0.6, -1.4, 1.3), (1.2, 1.0, 0.4), 30, (-0.4, -1.2, 1.25)), "A"),
    ("A03b", b_house, s("03-03"), C((1.9, 0.0, 0.8), (0.8, 1.4, 0.3), 26, (1.7, 0.2, 0.75)), "A"),
    ("A03c", b_house, s("03-05"), C((-0.35, 0.55, 0.55), (0.75, 1.12, 0.3), 28), "A"),
    # 1章
    ("A04", b_house, s("04-01"), C((1.2, 0.35, 0.8), (0.3, 1.25, 0.5), 26), "A"),
    ("A04b", b_house, s("04-02"), C((-0.1, 0.3, 0.5), (0.34, 1.2, 0.4), 30), "A"),
    ("A04c", b_house, s("04-03"), C((1.25, 0.4, 0.6), (0.34, 1.2, 0.25), 28), "A"),
    ("A04d", b_house, s("04-04"), C((-1.2, -1.8, 2.0), (1.4, 0.7, 0.3), 24), "A"),
    ("A05", b_house, s("05-01"), C((0.5, -0.4, 1.0), (2.6, 0.1, 0.75), 26, (0.6, -0.35, 0.98)), "A"),
    ("A05b", b_house, s("05-02") + 0.6, C((1.3, -0.1, 0.65), (2.75, 0.8, 0.6), 26), "A"),   # 窓ととびらを 1 枚に
    ("A05b2", b_house, w("05-02", "とびら") + 0.2, C((2.05, 1.95, 0.35), (2.9, 1.25, 0.06), 30), "A"),   # とびらの下のすき間をのぞく寄り（横から、まるロボとすき間）
    ("A05c", b_house, s("05-03"), C((1.5, 0.15, 0.6), (2.55, 0.9, 0.3), 30), "A"),
    ("A05d", b_house, s("05-04"), C((1.6, 0.2, 0.8), (0.8, 1.75, 0.3), 26), "A"),
    ("A06", b_house, s("06-01"), C((2.75, 1.75, 0.95), (2.0, 1.0, 0.2), 28), "A"),   # v1 の点検：足したとびらの中にカメラが入っていた（camcheck）
    ("A06b", b_house, s("06-02"), C((2.7, 1.9, 0.5), (1.95, 1.45, 0.12), 28), "A"),   # v1 の点検：倒れたゴミ箱の口と紙くず・押すまるロボの前が見える向き
    ("A06c", b_house, s("06-03"), C((2.85, 0.4, 0.5), (1.95, 1.08, 0.22), 30), "A"),
    ("A07", b_house, s("07-01"), C((0.75, 0.15, 0.85), (1.75, 1.05, 0.25), 26), "A"),   # v1 の点検：同じ寄りが 14 秒続き、体が切れていた → 07-01 は引き
    ("A07b", b_house, s("07-02"), C((1.0, 0.8, 0.45), (1.95, 1.08, 0.25), 30), "A"),
    ("A08", b_house, s("08-01"), C((-0.6, -1.4, 1.5), (1.3, 0.8, 0.3), 28), "A"),
    ("A08b", b_house, s("08-02"), C((1.9, 0.75, 0.45), (0.8, 1.0, 0.2), 28), "A"),   # v1 の点検：金庫の前でひっくり返るのを横から
    ("A08c", b_house, s("08-03"), C((1.55, 0.3, 0.3), (0.8, 0.95, 0.12), 30), "A"),
    ("A08d", b_house, s("08-04"), C((-1.2, -1.8, 2.0), (1.6, 0.6, 0.3), 24), "A"),
    ("A08e", b_house, s("08-05"), C((1.45, 0.2, 0.6), (0.8, 1.0, 0.2), 30), "A"),
    ("A09", b_house, s("09-01"), C((1.75, 0.15, 0.75), (0.95, 1.35, 0.25), 26), "A"),
    ("A09b", b_house, s("09-02"), C((1.6, 1.75, 0.6), (0.8, 1.3, 0.12), 30), "A"),   # v1 の点検：背中のアップ → 金庫のわきの斜め前から、顔と床のカード
    ("A09c", b_house, s("09-03"), C((1.5, 1.75, 0.35), (0.8, 1.4, 0.0), 50), "A"),   # v1 の点検：まるロボから 0.72 m で近かった
    # 2章（家）
    ("A10", b_house, s("10-01"), C((1.85, 0.75, 0.7), (0.85, 1.35, 0.35), 30), "A"),   # v1 の点検：背中のアップで、タイルがカードから出るのが見えなかった → 右前から、10-02 の頭まで（列の端から離す）
    ("A10b", b_house, s("10-02") + 2.0, C((0.92, 0.15, 1.0), (0.92, 1.48, 0.66), 30), "A"),
    ("A10c", b_house, s("10-05"), C((0.12, 0.2, 1.0), (0.92, 1.48, 0.7), 32, (1.72, 0.2, 1.0)), "A"),
    ("A10d", b_house, s("10-06"), C((1.75, 1.0, 0.4), (0.8, 1.3, 0.5), 28), "A"),
    ("A11", b_house, s("11-01"), C((0.47, 0.85, 0.72), (0.49, 1.48, 0.70), 34), "A"),
    ("A11b", b_house, s("11-04"), C((1.6, 0.5, 0.9), (TWR_B[0], TWR_B[1], 2.4), 24), "A"),   # v1 の点検：窓から遠いカメラでは、塔が窓いっぱいの白い柱で旗が見えなかった → 窓に寄って屋根と旗まで入れる
    ("A11c", b_house, s("11-05"), C((0.2, -0.6, 1.5), (2.4, 0.9, 1.15), 24), "A"),   # v1 の点検：タイルが映らず、塔の上の点が何か分からなかった → タイルの列と窓を 1 枚に入れ、点が飛ぶのを見せる
    ("A11d", b_house, s("11-06"), C((0.92, 0.2, 1.05), (0.92, 1.48, 0.8), 30), "A"),
    ("A12", b_house, s("12-01"), C((1.37, 0.85, 0.72), (1.43, 1.48, 0.70), 34), "A"),
    ("A12b", b_house, s("12-02"), C((1.75, 1.35, 0.5), (0.95, 1.2, 0.45), 30), "A"),
    ("A12c", b_house, s("12-03"), C((0.92, 0.2, 1.0), (0.92, 1.48, 0.70), 30), "A"),
    ("A12d", b_house, s("12-05"), C((1.37, 0.85, 0.72), (1.43, 1.48, 0.70), 34), "A"),
    ("A12e", b_house, s("12-06"), C((1.75, 1.0, 0.45), (0.8, 1.12, 0.25), 30), "A"),
    # 2章（お店）
    ("C13", b_shop, s("13-01"), C((-3.2, -6.5, 1.9), (0.0, 0.2, 1.4), 28, (-2.8, -6.0, 1.8)), "C"),
    ("C13b", b_shop, s("13-02"), C((1.6, 0.7, 1.5), (0.0, 1.35, 1.0), 30), "C"),
    ("C13c", b_shop, s("13-03"), C((-1.5, 0.5, 1.2), (0.0, 1.05, 0.8), 30), "C"),
    ("C13d", b_shop, s("13-04"), C((0.9, 0.45, 1.1), (0.0, 1.15, 0.8), 32), "C"),   # v1 の点検：まるロボから 0.76 m で近かった
    ("C13e", b_shop, s("13-05"), C((0.0, 0.3, 1.5), (0.0, 1.45, 1.12), 36), "C"),
    ("C13f", b_shop, s("13-07"), C((-5.0, -7.5, 2.6), (3.0, 3.0, 2.0), 24), "C"),
    ("C13g", b_shop, s("13-08"), C((0.9, 1.35, 0.95), (0.0, 0.62, 0.6), 30), "C"),
    ("C13h", b_shop, s("13-09"), C((0.0, 0.3, 1.5), (0.0, 1.45, 1.12), 36), "C"),
    ("C13i", b_shop, s("13-10"), C((-1.5, 0.5, 1.2), (0.0, 1.05, 0.8), 30), "C"),
    ("C13j", b_shop, s("13-11"), C((0.0, 0.3, 1.5), (0.0, 1.45, 1.12), 36), "C"),
    ("I14", b_imag14, s("14-02"), C((-1.0, -7.5, 3.0), (0.8, 3.5, 2.0), 26), "I"),
    ("I14c", b_imag14, w("14-02", "ほかの人") + 0.6, C((0.0, 1.9, 3.0), (0.0, 5.0, 3.0), 35), "I"),   # v1 の点検：塔の前で番号が重なる所が小さくて見えなかった → 重なる瞬間の寄り
    ("I14b", b_imag14, s("14-03"), C((1.6, -3.0, 1.8), (4.0, 2.0, 1.0), 28), "I"),
    ("C14", b_shop, s("14-04"), C((0.0, 0.3, 1.5), (0.0, 1.45, 1.12), 36), "C"),
    ("C14b", b_shop, s("14-05"), C((2.9, 0.4, 1.1), (-0.35, 1.2, 1.05), 28), "C"),   # v1 の点検：まるロボがアンテナの先だけ → お店の中の斜め後ろから、見上げるまるロボと宙の列
    ("C14c", b_shop, s("14-07"), C((0.0, -0.8, 1.35), (0.0, 2.15, 1.9), 28), "C"),
    ("C14d", b_shop, s("14-08"), C((-2.9, 0.4, 1.1), (0.35, 1.2, 1.05), 28), "C"),   # v1 の点検：列が映らず、何にうなずくか分からなかった → お店の中の左から、まるロボと列
    ("C14e", b_shop, s("14-09"), C((0.0, -6.0, 2.0), (0.0, 1.0, 2.0), 26, (0.0, -5.4, 2.0)), "C"),
    # 8 秒をこえるカットを、文の切れ目で替える（下書きの最初の点検）
    ("A03a", b_house, s("03-02"), C((2.4, 1.0, 1.1), (0.8, 1.6, 0.3), 26), "A"),
    ("A03b2", b_house, s("03-04"), C((1.5, 0.35, 0.5), (0.8, 1.35, 0.3), 30, (1.45, 0.42, 0.48)), "A"),
    ("A07c", b_house, s("07-03"), C((1.3, 0.2, 0.6), (1.9, 1.08, 0.2), 28), "A"),
    ("A10b2", b_house, s("10-03"), C((0.92, 0.1, 1.0), (0.92, 1.48, 0.68), 28), "A"),
    ("A10b3", b_house, s("10-04"), C((0.02, 0.5, 1.0), (0.92, 1.48, 0.7), 28), "A"),
    ("A10e", b_house, s("10-07"), C((0.22, 0.45, 1.0), (0.97, 1.45, 0.66), 30), "A"),
    ("A11a", b_house, s("11-02"), C((0.92, 0.2, 1.0), (0.67, 1.48, 0.7), 30), "A"),
    ("A11a2", b_house, s("11-03"), C((0.27, 0.95, 0.62), (0.49, 1.48, 0.7), 36), "A"),
    ("A12c2", b_house, s("12-04"), C((1.72, 0.6, 0.6), (0.92, 1.48, 0.66), 30), "A"),
    ("C14b2", b_shop, s("14-06"), C((0.9, 0.4, 1.4), (0.0, 2.15, 1.95), 30), "C"),
    # 3章（B 影の部屋）
    ("B15", b_dark, s("15-01") - 0.5, C((1.0, 0.2, 1.25), (-1.2, 2.85, 1.05), 30), "B"),   # 試しの絵の点検：影の体が窓の前をふさいだ → 右から
    ("B15b", b_dark, s("15-02"), C((1.7, -1.5, 1.7), (-0.2, 1.5, 0.6), 24), "B"),
    ("B15c", b_dark, s("15-03"), C((1.7, 0.75, 1.1), (0.25, 1.75, 0.5), 30), "B"),
    ("B15d", b_dark, s("15-05"), C((0.95, 0.45, 0.75), (0.25, 1.3, 0.15), 30), "B"),
    ("B15e", b_dark, s("15-06"), C((0.6, -1.7, 1.7), (0.0, 1.4, 0.4), 24, (0.5, -1.4, 1.6)), "B"),
    ("B15f", b_dark, s("15-07"), C((-1.5, -0.3, 1.25), (-0.55, 0.95, 0.95), 30), "B"),
    ("B15g", b_dark, s("15-08"), C((-0.85, 0.04, 1.75), (0.25, 1.5, 0.15), 26), "B"),   # 文ごとの点検：影の体で画面がふさがり、機械が見えなかった → 影の右肩の上から
    ("B15h", b_dark, s("15-09"), C((0.27, 0.72, 0.62), (0.27, 1.08, 0.2), 35), "B"),
    ("B15h2", b_dark, s("15-10"), C((0.15, 0.74, 0.6), (0.27, 1.08, 0.2), 33), "B"),   # 別の目の点検：最後のけたの橙が、スタンドの光の白とびで見えなかった
    ("B15i", b_dark, s("15-11"), C((0.9, -0.6, 1.3), (0.1, 1.3, 0.3), 26), "B"),
    ("B15j", b_dark, s("15-12"), C((1.8, -1.8, 1.7), (-1.2, 1.0, 0.8), 24), "B"),
    # 3章（C お店で試す）
    ("C16", b_shop3, s("16-01") - 0.5, C((-3.5, -7.8, 2.0), (2.0, 2.5, 2.6), 24), "C"),
    ("C16b", b_shop3, s("16-02"), C((1.6, 0.3, 1.45), (0.0, 1.2, 0.95), 30), "C"),
    ("C16c", b_shop3, s("16-03"), C((0.75, 0.55, 1.35), (0.0, 1.45, 1.12), 34), "C"),
    ("C16c2", b_shop3, wp("16-03", "どの塔") - 0.3, C((4.0, -4.0, 3.8), (7.5, 8.0, 5.5), 35), "C"),
    ("C16d", b_shop3, s("16-04"), C((-5.0, -7.5, 2.6), (3.0, 3.0, 2.5), 24), "C"),
    ("C16e", b_shop3, s("16-05"), C((2.0, -2.0, 4.5), (7.5, 8.0, 6.2), 40), "C"),
    ("C16f", b_shop3, s("16-06"), C((-7.0, -10.0, 5.5), (2.5, 3.0, 3.0), 24), "C"),
    ("C16g", b_shop3, s("16-07"), C((1.2, -6.4, 1.3), (0.0, -0.6, 2.5), 26), "C"),   # 通しの点検：塔から戻る玉（門の前の宙・屋根の上）が画面の上の外だった（ptcheck.py で数えた）
    ("C16h", b_shop3, s("16-08"), C((0.45, -3.9, 2.6), (0.0, -0.4, 0.3), 30), "C"),   # 動画・通しの点検：落ちる赤い札（歩道）が画面の下の外・字幕の帯の下だった → 引いて、札の飛ぶ道すじと落ちる所を字幕の上に入れる（ptcheck.py で数えた。戻る玉は 16-07 で見せる）
    ("C16i", b_shop3, s("16-09"), C((1.6, 0.3, 1.45), (0.0, 1.2, 0.95), 30), "C"),
    ("C16j", b_shop3, s("16-10"), C((-0.45, -3.9, 2.6), (0.0, -0.4, 0.3), 30), "C"),   # 通しの点検：2 枚目・3 枚目の赤い札が落ちる歩道が画面の下の外で、落ちる音も鳴らなかった
    ("C16k", b_shop3, s("16-11"), C((0.45, -2.15, 1.4), (0.15, -0.8, 0.0), 34), "C"),
    ("C16l", b_shop3, s("16-12"), C((-0.6, -1.95, 0.9), (-2.1, -0.6, 0.55), 32), "C"),
    ("C17", b_shop3, s("17-01"), C((1.9, -4.0, 1.5), (0.0, 0.2, 0.9), 28), "C"),
    ("C17b", b_shop3, s("17-02"), C((0.1, -4.1, 2.7), (0.0, -0.4, 0.3), 30), "C"),   # 16-08 と同じ種類：落ちる赤い札が画面の下の外だった
    ("C17c", b_shop3, s("17-03"), C((-5.0, -7.5, 2.6), (3.0, 3.0, 2.5), 24), "C"),
    ("C17d", b_shop3, s("17-04"), C((0.3, -4.6, 4.5), (0.0, -0.7, 0.2), 28), "C"),
    ("C17e", b_shop3, s("17-05"), C((-0.55, -2.0, 1.0), (-2.1, -0.6, 0.55), 30), "C"),
    ("C17f", b_shop3, s("17-06"), C((0.75, 0.55, 1.35), (0.0, 1.45, 1.12), 34), "C"),
    ("C17h", b_shop3, s("17-08"), C((0.7, 0.45, 1.5), (0.0, 1.3, 1.15), 30), "C"),   # 別の目の点検：「緑に光って」の緑の札が一度も映らなかった → レジの口から緑の札が浮かぶ寄り
    ("C17g", b_shop3, wp("17-08", "門を") - 0.3, C((0.2, -3.3, 1.4), (-1.0, -0.2, 0.85), 26), "C"),   # 門と、顔の見えるまるロボ（「！」）
    ("C18", b_shop3, s("18-01"), C((1.0, -0.8, 1.35), (0.05, 0.55, 1.1), 30), "C"),
    ("C18b", b_shop3, s("18-02"), C((0.2, -0.3, 1.07), (0.2, 0.3, 1.07), 40), "C"),
    ("C18c", b_shop3, s("18-03"), C((2.0, -4.5, 1.3), (-1.0, -1.0, 3.0), 24), "C"),
    # 3章（A まるロボの家）
    ("A18", b_house18, s("18-04") - 0.6, C((-0.3, -0.9, 1.3), (1.6, 0.8, 0.5), 24), "A"),   # 別の目の点検：光の玉が机の上の宙から急に出た → 窓・とびら・金庫が入る引きで、窓から入る所から   # 通しの点検：場面の替わり目（0.6 秒）の中で、光の玉が金庫に入る「ドン」が鳴らなかった → 「これは……」のあと、光の玉が窓から入る所から
    ("A18b", b_house18, s("18-05"), C((1.9, 0.75, 0.45), (0.8, 1.0, 0.2), 28), "A"),
    ("A18c", b_house18, s("18-06"), C((-0.6, -1.4, 1.5), (1.3, 0.8, 0.3), 28), "A"),
    ("A18d", b_house18, s("18-08"), C((2.0, 1.3, 0.55), (0.8, 1.05, 0.3), 30), "A"),   # 別の目の点検：背中から映していて、帽子のつばを上げるのが見えなかった → 横から（レンズと、つば）
    ("A18e", b_house18, s("18-09"), C((2.1, 0.5, 0.6), (0.6, 1.0, 0.25), 26), "A"),
    ("A18f", b_house18, s("18-11"), C((2.1, 0.0, 0.65), (0.8, 1.0, 0.25), 30), "A"),
    ("A19", b_house18, s("19-01"), C((0.75, -0.35, 0.42), (0.75, 0.53, 0.34), 35), "A"),
    ("A19b", b_house18, s("19-02"), C((1.9, 0.3, 0.7), (0.6, 1.1, 0.3), 26), "A"),
    ("A19c", b_house18, s("19-03"), C((-0.6, -1.4, 1.5), (1.3, 0.8, 0.3), 28), "A"),
    ("A19d", b_house18, s("19-05"), C((1.75, 0.05, 0.6), (0.8, 0.95, 0.25), 30), "A"),
    ("P18", b_pip18, s("18-09") - 0.2, C((0.05, -3.7, 1.25), (0.1, -0.1, 0.95), 28), "I"),   # 文ごと・390px の点検：小窓の中で札が小さすぎて見えなかった
    ("P19", b_pip19, s("19-02") - 0.2, C((0.05, -3.7, 1.25), (0.1, -0.1, 0.95), 28), "I"),
    # 4章（A 家 → D 塔の中 → A 家）
    ("A20", b_house20, s("20-01") - 0.5, C((2.3, 1.2, 0.6), (0.75, 0.75, 0.35), 26), "A"),
    ("A20b", b_house20, s("20-03"), C((1.8, 1.6, 0.7), (0.8, 1.05, 0.3), 26), "A"),
    ("D21", b_ledger, s("21-01") - 0.5, C((2.5, -2.8, 1.8), (-0.5, 2.0, 1.8), 24), "D"),
    ("D21b", b_ledger, s("21-02"), C((-1.3, 1.0, 0.7), (-0.8, 3.9, 2.6), 30), "D"),   # 試しの絵の点検：まるロボの頭が手前に大きく入った → 左から
    ("D21c", b_ledger, s("21-03"), C((3.8, -0.6, 2.2), (0.0, 2.4, 1.2), 28), "D"),
    ("D21d", b_ledger, s("21-04"), C((0.6, 1.5, 2.0), (0.6, 3.9, 2.4), 34), "D"),
    ("D21e", b_ledger, s("21-05"), C((1.2, 2.6, 2.3), (1.0, 3.9, 2.6), 35), "D"),
    ("D21f", b_ledger, s("21-06"), C((2.9, 0.6, 1.3), (0.6, 2.4, 1.35), 22), "D"),
    ("D21g", b_ledger, s("21-07"), C((0.0, -1.5, 2.0), (0.0, 3.9, 2.4), 30), "D"),
    ("D21h", b_ledger, s("21-08"), C((1.5, -2.6, 2.2), (-1.0, 3.0, 2.8), 26), "D"),
    ("D21i", b_ledger, s("21-09"), C((0.9, -0.4, 0.9), (0.2, 1.6, 0.55), 30), "D"),
    ("A22", b_house20, s("22-01") - 0.5, C((1.8, 1.85, 0.7), (0.85, 1.35, 0.42), 30), "A"),
    ("A22b", b_house20, s("22-02"), C((2.0, 1.3, 0.55), (0.8, 1.05, 0.3), 30), "A"),
    ("A22c", b_house20, s("22-03"), C((-0.6, -1.4, 1.5), (1.3, 0.8, 0.3), 28), "A"),
    ("A22d", b_house20, s("22-08"), C((2.4, 0.1, 0.85), (0.8, 1.05, 0.35), 28), "A"),
    ("P21", b_pip21, s("21-04") - 0.2, C((0.1, -1.3, 1.6), (0.0, 0.0, 0.95), 32), "I"),   # 試しの絵の点検：カードが小さかった
    # 5章（2026-11-27）
    ("C23", b_shop5, s("23-01") - 0.5, C((-3.0, -7.0, 2.2), (1.5, 1.5, 2.4), 26), "C"),
    ("C23b", b_shop5, s("23-02"), C((-1.0, -6.0, 1.4), (-1.2, -1.5, 0.6), 28), "C"),
    ("C23c", b_shop5, s("23-03"), C((1.8, -3.6, 0.8), (0.5, -1.3, 1.0), 28), "C"),   # 試しの絵の点検：まるロボの頭が手前に大きく入った
    ("C23d", b_shop5, s("23-04"), C((0.7, -2.7, 1.3), (1.0, -1.1, 1.3), 35), "C"),
    ("C23e", b_shop5, s("23-05"), C((0.4, -4.6, 1.1), (0.5, -1.0, 0.8), 28), "C"),
    ("C24", b_shop5, s("24-01") - 0.3, C((0.6, -5.5, 1.6), (-1.6, -1.5, 0.7), 26), "C"),
    ("C24b", b_shop5, s("24-02"), C((-0.6, -4.4, 3.3), (-0.2, -0.5, 0.4), 26), "C"),   # 別の目の点検：影の頭で機械がかくれた → 前の高い所から（計算で決めた）   # 試しの絵の点検：影の体が手前をふさいだ → 左上から
    ("C24c", b_shop5, s("24-04"), C((1.4, -5.2, 0.7), (0.1, -0.8, 1.45), 26), "C"),   # 文ごとの点検：まるロボが映らず「びくっ」が見えなかった → ランプとまるロボを 1 枚に（画面の位置は計算で決めた）
    ("C24d", b_shop5, s("24-05") - 0.9, C((0.0, -4.2, 1.3), (0.0, -0.3, 1.2), 30), "C"),   # 格子が落ちる前に、つなぎを終える
    ("C24e", b_shop5, s("24-06"), C((1.6, -4.8, 1.5), (-0.2, -1.0, 0.6), 28), "C"),
    ("C24f", b_shop5, s("24-07"), C((2.6, -3.6, 1.4), (0.3, -0.8, 1.6), 26), "C"),   # 赤いランプが上で切れた
    ("C25", b_shop5, s("25-01"), C((0.1, -4.6, 1.9), (-0.35, -1.0, 0.55), 34), "C"),   # 別の目の点検：手前の影が左をふさいだ → 後ろの高い所から（計算で決めた）   # 別の目の点検：手前の影が左をふさいだ・板が小さい   # 試しの絵の点検：植え込み・まるロボが手前をふさいだ → 影とまるロボのあいだから
    ("C25b", b_shop5, s("25-02"), C((-0.4, -2.4, 0.8), (-0.5, -1.3, 0.4), 32), "C"),   # 試しの絵の点検：影の体で画面がふさがった
    ("C25c", b_shop5, s("25-04"), C((0.2, -4.4, 1.3), (-0.2, -1.2, 0.8), 26), "C"),
    ("C26", b_shop5, s("26-01"), C((-1.5, -6.5, 1.5), (-3.2, -2.0, 0.9), 28), "C"),
    ("C26b", b_shop5, s("26-02"), C((-2.9, -3.6, 1.2), (-3.25, -2.75, 1.0), 32), "C"),
    ("C26c", b_shop5b, wp("26-02", "別のお店") + 0.3, C((-3.5, -7.8, 2.0), (0.5, 0.0, 1.5), 24), "C"),
    ("C26d", b_shop5b, s("26-03"), C((1.6, 0.3, 1.45), (0.0, 1.2, 0.95), 30), "C"),
    ("C26e", b_shop5b, s("26-04"), C((-5.0, -7.5, 2.6), (3.0, 3.0, 2.5), 24), "C"),
    ("C26f", b_shop5, s("26-05"), C((0.6, -3.6, 0.9), (0.2, -1.3, 0.6), 30), "C"),
    ("C26g", b_shop5, s("26-06"), C((-1.6, -4.4, 0.7), (2.0, 0.5, 1.9), 24), "C"),   # まるロボ・空・塔を 1 枚に
    ("C26h", b_shop5, s("26-07"), C((-0.2, -3.5, 0.9), (0.0, -1.5, 0.6), 30), "C"),
    ("C26i", b_shop5, s("26-08"), C((0.0, -2.85, 0.85), (-0.22, -1.6, 0.78), 32), "C"),   # 試しの絵の点検：肩ごしのカメラが帽子の中に入った → スマホの画面の前から
    ("C26j", b_shop5, s("26-09"), C((0.9, -3.4, 0.8), (0.2, -1.3, 0.6), 30), "C"),
    ("C26k", b_shop5, s("26-10"), C((-0.3, -3.0, 0.8), (-0.1, -1.5, 0.9), 26), "C"),   # 文ごとの点検：スマホの赤い × が見えなかった
    ("C26l", b_shop5b, s("26-11") - 0.6, C((1.3, -3.2, 1.3), (0.15, 0.2, 0.5), 26), "C"),   # 動画の点検：遠くて、はじかれる札が見えなかった
    ("C26m", b_shop5b, s("26-12"), C((-6.0, -16.0, 9.0), (0.0, 1.0, 3.0), 24), "C"),
    ("C26n", b_shop5, s("26-13"), C((0.6, -3.6, 0.9), (0.1, -1.4, 0.6), 30), "C"),
    ("C26o", b_shop5, s("26-14"), C((-0.6, -3.5, 1.0), (0.2, -1.3, 0.6), 30), "C"),
    ("C26p", b_shop5b, s("26-15"), C((1.5, -5.5, 1.4), (0.0, -0.5, 0.9), 26), "C"),
    ("C26q", b_shop5b, s("26-16"), C((0.0, -11.0, 5.5), (0.0, 0.0, 2.4), 26), "C"),
    ("C26r", b_shop5, s("26-17"), C((0.6, -4.3, 1.0), (0.6, -1.1, 0.85), 30), "C"),
    ("C27", b_shop5, s("27-01"), C((1.3, -3.6, 1.0), (0.3, -1.2, 0.75), 30), "C"),
    ("C27a", b_shop5, s("27-02"), C((-0.5, -3.7, 1.1), (0.3, -1.2, 0.8), 30), "C"),     # 同じ絵を 8 秒以上続けない
    ("C27b", b_shop5, s("27-03"), C((0.4, -3.4, 0.8), (0.2, -1.3, 0.6), 32), "C"),
    ("A28", b_house28, s("28-01") - 0.5, C((-0.6, -1.4, 1.3), (1.2, 1.0, 0.4), 30), "A"),
    ("A28b", b_house28, s("28-02"), C((2.0, 0.2, 0.8), (1.3, 1.25, 0.3), 30), "A"),
    ("A28c", b_house28, s("28-03"), C((0.6, 0.5, 0.5), (1.6, 1.3, 0.3), 26), "A"),   # v8 の点検：右上の一覧・28-04 の小窓が、まるロボの頭とスマホの上にかぶった → cam28 の計算（一覧の段の数ごと）で、両方をよけて決めた   # v7 のコメント「スマホを見ている角度に見えない」：前の右からで、まるロボの背中だった → 左の斜め前から、目が画面を向くのを横から   # 試しの絵の点検：近すぎ・うしろから → スマホの正面のやや右から、1.1 m 離す   # 試しの絵の点検：うしろからで、まるロボがスマホをかくした → 横から
    ("A28c2", b_house28, s("28-04"), C((0.7, 0.6, 0.5), (1.6, 1.3, 0.3), 22), "A"),
    ("A28d", b_house28, s("28-05"), C((0.6, 0.5, 0.5), (1.6, 1.3, 0.3), 26), "A"),
    ("A28e", b_house28, s("28-06"), C((0.7, 0.6, 0.5), (1.6, 1.3, 0.3), 22), "A"),
    ("A28f", b_house28, s("28-07"), C((0.7, 0.6, 0.3), (2.1, 1.4, 0.4), 18), "A"),
    ("A28g", b_house28, s("28-08"), C((0.7, 0.5, 0.3), (2.1, 1.4, 0.4), 20), "A"),   # 文ごとの点検：右上の 4 つの札が、うなずくまるロボをかくした → まるロボを画面の左寄りに
    ("A28h", b_house28, s("28-09"), C((0.6, 0.5, 0.3), (1.9, 1.2, 0.4), 20), "A"),
    # まとめ（S29）
    # カメラは cam_search.py の計算（小窓をよける・家具の中に入らない・0.95 m 以上・顔が見える向き）で決めた
    ("A29", b_house29, s("29-01") - 0.5, C((-0.15, 2.1, 0.7), (1.16, 1.24, 0.18), 28), "A"),
    ("A29b", b_house29, s("29-02"), C((0.0, 1.8, 0.45), (0.88, 1.18, 0.34), 28), "A"),
    ("A29c", b_house29, s("29-03"), C((1.5, 0.0, 1.0), (0.98, 0.67, 0.51), 30), "A"),
    ("A29d", b_house29, s("29-04"), C((-0.6, 0.9, 0.45), (3.5, -0.3, 0.6), 30), "A"),   # まるロボのうしろから。窓の外の塔が窓わくの中に入る所（塔への線が x=3 で窓の穴を通る）
    ("A29e", b_house29, s("29-05"), C((1.95, -0.15, 0.6), (1.0, 0.8, 0.2), 24), "A"),   # まるロボの前から。床のスマホが字幕の帯より上に入る
    ("A29f", b_house29, s("29-06"), C((-1.0, -0.9, 1.25), (1.9, 0.5, 0.6), 24), "A"),
    # オチ（S30〜S31）
    ("A30", b_house30, s("30-01") - 0.5, C((0.4, -0.6, 1.1), (1.75, 0.75, 0.15), 24), "A"),
    ("A30b", b_house30, s("30-02"), C((0.7, -0.9, 1.6), (1.72, 1.1, 0.25), 24), "A"),   # v9 の点検：低いカメラでは、ふたが画面の上で切れ、中の光が見えなかった → 上から
    ("A30c", b_house30r, s("30-03") - 0.3, C((1.3, -1.6, 1.6), (1.35, 1.4, 0.2), 26), "A"),
    ("A30d", b_house30r, s("30-04") - 1.25, C((0.4, -0.35, 0.8), (1.6, 1.15, 0.45), 40), "A"),
    ("A30d2", b_house30r, wp("30-04", "ダイヤル") + 0.55, C((2.7, 0.6, 0.8), (1.5, 0.83, 0.29), 28), "A"),   # ダイヤルに頭を押し当てる顔（とびらは閉まり終わる所）
    ("A30e", b_house30r, s("30-05") - 0.3, C((2.4, 0.9, 0.6), (1.53, 0.5, 0.22), 24), "A"),
    ("A31", b_house30r, wp("30-06", "変わり") + 1.4, C((-0.6, -1.4, 1.3), (1.4, 0.9, 0.4), 28), "A"),   # がくっのあと、スマホの方へ向き直る所から引きで（アップのままだと背中が 1.5 秒続いた）
    ("A31b", b_house30r, wp("31-01", "概要欄") - 0.3, C((0.6, 1.2, 0.75), (1.15, 0.42, 0.2), 24), "A"),   # 同じ絵を 8 秒以上続けない：うなずいたまるロボとスマホに寄る
    ("C13p", b_shop, s("13-01") - 0.1, None, "C"),
    # 小窓（想像）
    ("P05", b_pip05, s("05-01") - 0.2, C((1.4, -0.3, 1.1), (3.0, -0.2, 1.4), 30), "I"),
    ("P06", b_pip06, s("06-01") - 0.2, C((1.55, 0.85, 0.75), (1.95, 1.45, 0.35), 30), "I"),
    ("P07", b_pip07, s("07-01") - 0.2, C((0.75, 0.25, 1.45), (0.0, 1.15, 1.0), 30), "I"),
]
CUTS = [c for c in CUTS if c[3] is not None]
for i_, c_ in enumerate(CUTS):
    if len(c_) == 4: CUTS[i_] = c_ + ("B",)
PIP_ONLY = {"P05", "P06", "P07", "P18", "P19", "P21"}
END_T = e("31-01") + 2.5
CUTS.sort(key=lambda c: c[2])
_main = [c for c in CUTS if c[0] not in PIP_ONLY]
CLIPS = {}
for i, (nm, fn, tc, cm, par) in enumerate(_main):
    t0 = max(0.0, tc - 0.1)
    t1 = (_main[i + 1][2] + 0.75) if i + 1 < len(_main) else END_T
    CLIPS[nm] = (fn, t0, t1, cm, par)
for _p, _fn, _a, _b in (("P05", b_pip05, "05-01", "05-03"), ("P06", b_pip06, "06-01", "06-03"), ("P07", b_pip07, "07-01", "07-03"), ("P18", b_pip18, "18-09", "18-11"), ("P19", b_pip19, "19-02", "19-02"), ("P21", b_pip21, "21-04", "21-04")):
    CLIPS[_p] = (_fn, s(_a) - 0.2, e(_b) + 0.4, [c for c in CUTS if c[0] == _p][0][3], "I")


if __name__ == "__main__" or True:
    if CLIPNAME == "--list":
        print(json.dumps({k: [round(v[1], 3), round(v[2], 3), round(([c[2] for c in CUTS if c[0] == k] or [v[1]])[0], 3), v[4]] for k, v in CLIPS.items()}))
    else:
        fn, t0, t1, cm, par = CLIPS[CLIPNAME]
        CLOCK["T0"] = t0; CLOCK["T1"] = t1
        fn(par)
        # v10 のコメント「ソファの横が点滅」「ゴミ箱の上が点滅」：止まっている物どうしの、ぴったり同じ平面の面を 0.5 mm ずらす（anim/zfix.py。
        #   ユーザーの選択「重なりを全部直して描き直す」2026-11-30）。動く物は手で直す（カードの表・数字のタイルのふち）
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import zfix as _zfix; _zfix.fix()
        if os.environ.get("MARU_PLANONLY"):
            for m_ in MARU_ALL:
                m_.plan(END_T)
            print("MARU_LATE", json.dumps(MARU_LATE, ensure_ascii=False)); sys.exit(0)
        bake_maru(t0, t1)
        if cm is not None: cm(t0)
        FRS = tuple(int(x) for x in _opt("--frames", 2, ())) or None
        render_clip(CLIPNAME, t0, t1, OUTDIR, SAMPLES, RES, 1 if FRS else STEP, fr=FRS, stills=STILLS or None)
