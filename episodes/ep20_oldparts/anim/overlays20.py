# 20本目（80 年前の部品でスマホ）：3D の上に重ねる 2D（札・題・右上の「スイッチ ○個分」・8 通りの図・大きさくらべの図・時計）
#   19本目の overlays19.py の作りを写した。一覧 EVENTS：(始め, 終わり, 種類, 中身)。時刻は声の時刻（言葉に合わせる所は wp。plan20.py と同じ時刻）
#   決まり：札の答えは、その言葉を言う瞬間に出す。字幕の帯（y 560 より下）に置かない。下の字幕と同じことを上に書かない（単語・数字・ラベルだけ）
#   字の大きさ：数字は 56 以上、ほかは 44〜48（1280×720）。3D の中に字を書かないので、字は全部ここ
#   色（最後まで同じ）：昔のスイッチ＝橙／今のスイッチ＝青緑／オン＝黄／「熱い」＝赤／「切れる」＝灰。右上の札は紺の地に白い字、数字は黄色
import os, sys, math, random
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep04_robot", "look"))
import design as D
import timing as T
import plan20 as PL
s, e, w, wp = T.s, T.e, T.w, T.wp
YEL = (255, 201, 40); NAVY = D.NAVY; WHITE = (255, 255, 255); RED = (226, 58, 48)
ORANGE = (255, 138, 31); TEAL = (47, 200, 186); GREY = (150, 158, 170); LGREY = (214, 219, 226)
SUB_TOP = 560
TEX20 = os.environ.get("TEX20") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex20")
_cache = {}
EVENTS = None
CNT_POS = (995, 58)            # 右上の札「スイッチ ○個分」のまん中（06-03 から最後まで同じ所）


# ---------------------------------------------------------------- 一覧
def ev_list():
    E = []
    add = lambda *a: E.append(a)
    # ---- 冒頭
    add(wp("01-03", "いったい") + 0.1, e("01-03") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    add(wp("01-05", "黒くて") - 0.1, e("01-05") + 0.3, "ring", dict(obj="cpu", r=150))
    add(wp("01-06", "頭脳") - 0.1, e("01-06") + 0.4, "tag", dict(text="頭脳", obj="cpu", dy=-150, size=56, bg=YEL))
    add(wp("01-09", "小さなスイッチ") - 0.1, e("01-09") + 0.4, "arrowtag", dict(text="スイッチ", pos=(640, 96), to=(640, 300), size=52))
    add(PL.T_BLINK0, e("01-10") + 0.4, "onoff", {})
    add(wp("01-11", "写真") - 0.1, e("01-11") + 0.4, "screenpip", dict(t_msg=wp("01-11", "メッセージ") - 0.1))
    add(PL.T_190 - 0.05, e("01-14") + 0.5, "tag", dict(text="約 190 億個", pos=(640, 98), size=84, bg=YEL))
    add(wp("01-14", "2倍以上") - 0.1, e("01-14") + 0.5, "people", dict(pos=(640, 290)))   # v1 の cover_check：下のまるロボの頭にかかった → 40 上
    add(PL.T_OUT1 + 0.2, s("02-02") - 0.15, "bubble", dict(obj="maru_top", icon="!"))   # 下書きの点検：カットの替わり目をまたいで、位置が飛んだ
    add(PL.T_DOT_UP + 0.3, e("02-02") + 0.4, "arrowtag2", dict(text="今のスイッチ 1 つ", obj="dot", pos=(980, 330), size=48, bg=TEAL))   # 2 回目の確認役：札が点を隠した → 点の右下から矢印   # v1 の確認役：スマホの上の青緑の点が何か分からなかった → 名前と矢印
    add(e("02-03") + 0.1, s("02-04") - 0.15, "title", {})
    # 2 回目の確認役（言うことと絵のずれ）：04-03「細い金属の線」は太い板に見えた → 線を矢印で指す。03-13「昔のコンピューターも、今のスマホも」は何も映らなかった → 2 つの名前の札。
    #   05-03 の 1 本は札がなく、何か分からなかった → 名前の札
    add(wp("04-03", "細い") - 0.1, e("04-03") + 0.4, "arrowtag2", dict(text="細い金属の線", obj="tube_fil", pos=(980, 200), size=48, bg=NAVY))
    add(wp("03-13", "80年前") - 0.1, e("03-13") + 0.4, "same", dict(t_now=wp("03-13", "今の") - 0.1, t_eq=wp("03-13", "ここは同じ") - 0.1))   # 3 回目の確認役：名前の札だけでは指す物がなかった → 昔の機械とスマホの絵と「＝」
    add(PL.T_C1 + 0.2, PL.T_C10 - 0.1, "tag", dict(text="昔のスイッチ 1 本", obj="old_top", dy=-50, size=44, bg=ORANGE, fg=WHITE))   # v1 の確認役：声の途中（「どれくらい」）で出ていた。表は「声のあと 2 秒以上」→ 02-04 の前の間を 2.6 秒にして、声のあとに出す
    add(s("02-06") + 0.3, e("02-06") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    # ---- 1章
    add(wp("03-03", "大きな丸いボタン") - 0.1, e("03-03") + 0.4, "tag", dict(text="スイッチ（大きくした模型）", obj="btn0", dy=-150, size=46))
    add(wp("03-05", "オン") - 0.1, PL.T_CLICK2 - 0.05, "tag", dict(text="オン", obj="maru_top", dy=-70, size=60, bg=YEL))   # 下書きの点検：「カチッ」で出すと、声の「オン」より 3 秒早かった（答えを先に見せない）   # 下書きの点検：ボタンの上に置くと、乗ったまるロボの顔にかかった → 頭の上
    add(wp("03-06", "オフ") - 0.1, e("03-07") + 0.3, "tag", dict(text="オフ", obj="maru_top", dy=-70, size=60, bg=LGREY))
    add(PL.pat_t(0) - 0.05, e("03-10") + 0.4, "patterns", {})
    add(PL.pat_t(7) + 0.1, e("03-10") + 0.4, "tag", dict(text="3 つで 8 通り", pos=(250, 248), size=52, bg=YEL))
    t4, t5 = PL.more_btn_times()[0][1], PL.more_btn_times()[1][1]
    add(t4 + 0.2, e("03-10") + 0.4, "tag", dict(text="4 つで 16 通り", pos=(250, 330), size=48))   # まん中では、まるロボの頭にかかった（B03h）
    add(t5 + 0.2, e("03-10") + 0.4, "tag", dict(text="5 つで 32 通り", pos=(1030, 248), size=48))
    add(wp("04-02", "何か") + 0.1, wp("04-02", "何か") + 1.8, "bubble", dict(obj="maru_top", icon="?"))
    # v1 のコメント（191.8 秒「人の手は写さなくていい」）：手のひらの絵は出さない
    # v9 のコメント「一瞬まるロボ映るのやめて」：図が 04-10 の 0.5 秒あと（217.53）に消え終わり、次のカット（04-11 の頭 217.63）までの 0.3 秒、図の下の筒とまるロボが見えた
    #   → 次の文の頭（次のカットの頭）まで図を出し、そのあと 0.2 秒で消す（消える間は、次のカットの筒の寄りの上）
    add(s("04-07") - 0.05, s("04-11") + 0.2, "sizefig", dict(t_small=wp("04-08", "100万分の1") - 0.1, t_goma=wp("04-09", "ゴマ") - 0.1,
                                                            t_tall=wp("04-10", "何キロメートル") - 0.2, t_fuji=wp("04-10", "富士山") - 0.1))
    for k, tt in enumerate(PL.T_ONOFF):
        nxt = PL.T_ONOFF[k + 1] if k + 1 < len(PL.T_ONOFF) else e("04-11") + 0.4
        add(tt, nxt - 0.03, "tag", dict(text="オン" if k == 0 else "オフ", obj="tube_top", dy=-60, size=56, bg=YEL if k == 0 else LGREY))
    add(wp("04-12", "昔のスイッチ") - 0.1, e("04-12") + 0.5, "arrowtag2", dict(text="昔のスイッチ", obj="tube_top", pos=(860, 140), size=56))   # v1 の 3 秒ごとの点検：左上では札がまるロボの目にかかった → 右の空いた所   # 下書きの点検：筒の上に置くと、うしろのまるロボの顔にかかった → 左上に置き、矢印で筒を指す
    add(s("04-14") - 0.05, s("04-14") + 1.5, "bubble", dict(obj="maru_top", icon="!"))
    add(wp("04-16", "熱く") - 0.1, e("04-18") + 0.4, "tag", dict(text="熱い", pos=(150, 290), size=60, bg=RED, fg=WHITE))   # 下書きの点検：まん中では、まるロボの頭にかかった → 左上
    add(wp("04-17", "切れて") - 0.1, e("04-18") + 0.4, "tag", dict(text="切れる", pos=(150, 390), size=60, bg=GREY, fg=WHITE))
    add(wp("05-02", "今のスイッチ") - 0.1, PL.T_C1 - 0.1, "tag", dict(text="今のスイッチ", obj="now", dy=70, size=48, bg=TEAL, fg=WHITE))   # v1 の文ごとの点検：上に付けると、すぐうしろのまるロボの目にかかった → 下   # 05-03 からは表（今＝青緑・昔＝橙）が名前を言う（札どうしが重なった）
    add(PL.T_C1 - 0.05, e("05-05") + 0.4, "ratio", dict(rows=[(PL.T_C1 - 0.05, "1 個", "1 本"), (PL.T_C10 - 0.05, "10 個", "10 本"), (PL.T_C100 - 0.05, "100 個", "100 本")]))
    add(s("05-06") - 0.05, e("05-06") + 0.4, "neq", dict(t_x=wp("05-06", "わけではありません") - 0.2))
    add(wp("05-07", "数だけ") - 0.1, e("05-07") + 0.5, "tag", dict(text="数だけ そろえる", pos=(880, 300), size=64, bg=YEL))
    add(s("05-08") + 0.4, s("05-08") + 2.0, "bubble", dict(obj="maru_top", icon="?"))
    # ---- 2章
    add(s("06-03") - 0.05, 1e9, "counter", {})
    add(wp("06-04", "机") - 0.1, e("06-06") + 0.5, "desk", {})
    add(wp("06-08", "約190億個") - 0.1, 1e9, "goal", {})
    add(s("07-01") - 0.05, PL.T_17K + 0.6, "ff", {})
    add(wp("07-06", "有名な") - 0.2, e("07-06") + 0.4, "tag", dict(text="80 年前の有名なコンピューター 1 台", pos=(420, 150), size=46))   # 2 回目の確認役：長くした機械の奥のはしにかかった → 左上
    add(s("07-07") - 0.05, e("07-07") + 0.5, "clocks", dict(t2=wp("07-07", "30秒") - 0.1))
    add(s("07-08") + 0.2, e("07-08") + 0.4, "bubble", dict(obj="maru_top", icon="note"))
    # ---- 3章（絵コンテ表 ../絵コンテ_3章.md）
    add(wp("08-03", "線のたば"), e("08-03") + 0.4, "arrowtag2", dict(text="線のたば", obj="cable_v", pos=(1000, 330), size=52, bg=NAVY))   # 本番の点検：言葉の 0.1 秒前（394.50）では、カットが替わる 394.51 の 1 コマ前で、前のカットの上に矢印の線だけが長く出た → 言葉の頭に
    add(wp("08-04", "広さ") - 0.1, e("08-13") + 0.4, "memo", {})
    add(PL.T_CLS[0], s("08-06") - 0.05, "classes", {})
    add(wp("08-07", "約30トン") - 0.1, e("08-07") + 0.4, "elephants", {})
    add(PL.T_HOT2 + 0.2, e("08-08") + 0.4, "bubble", dict(obj="maru_top", icon="sweat", dx=150, side=True))   # tag_overlap_check：左上の表に重なった → 頭の右
    add(PL.T_HOT2, e("08-10") + 0.4, "heat", {})
    add(s("08-09") + 0.02, e("08-09") + 0.4, "pip", dict(clip="B04g", src=s("04-15") + 1.0, pos=(1040, 330), tag=("熱い", RED), crop=(0.30, 0.36, 0.78, 0.98)))   # 2 回目の確認役：筒が小さく光って見えない → 筒の所を切り抜いて大きく   # 確認役：04-16 の絵は筒が数ピクセルで「熱い筒」に見えなかった → 光る筒の寄り（04-15）
    add(PL.T_HOUSE0, e("08-12") + 0.4, "houses", {})
    add(PL.T_ONE, e("08-13") + 0.4, "tag", dict(text="1 台", obj="machine_top", dx=170, dy=-30, size=72, bg=YEL))   # 確認役：390px で小さめ → 72   # tag_overlap_check：左上の表にかかった → 右
    add(wp("09-01", "何台") - 0.1, e("09-01") + 0.4, "tag", dict(text="何台？", pos=(300, 200), size=60, bg=YEL))
    add(s("09-02") - 0.05, PL.T_190B - 0.05, "pip", dict(clip="N01d", src=e("01-09") - 0.5, pos=(210, 150), tag=("スマホの頭脳の中", TEAL), tsize=40))   # tag_overlap_check：わり算の図と重なった → 図が出るまで   # 文ごとの絵：01-13 の引いた絵は点が細かすぎて、何か分からなかった → 光の点が大きく見える 01-09 の終わり（点が出る前の絵にならないよう）
    add(PL.T_190B, s("09-07") - 0.3, "divide", {})   # 3 回目の確認役：消えかけの図が倒れる絵に残った → 切りかえの前に消し終わる
    add(PL.T_SURP, s("09-07") - 0.05, "bubble", dict(obj="maru_top", icon="!", dx=150, side=True))   # 確認役：驚く動きが目の暗くなる所だけで、驚いたと伝わらない → 「！」
    add(s("09-03") + 0.05, e("09-03") + 0.3, "ring", dict(obj="maru_c", r=46, col=(226, 58, 48)))   # 3 回目の確認役：1 台の全体の中でまるロボが 20px の点 → 赤い輪（白い床に白は見えない）
    add(wp("09-09", "あと109万台") - 0.1, e("09-09") + 0.4, "tag", dict(text="あと 約 109 万台", pos=(320, 330), size=60, bg=YEL))   # cover_check：倒れたまるロボを上から写したので、まん中ではまるロボにかかった → 左
    add(wp("09-10", "どれくらい") - 0.1, e("09-10") + 0.6, "bubble", dict(pos=(260, 300), icon="?"))   # 確認役：まん中では機械の奥のはしに重なった → 左の空いた所
    # ---- 4章（絵コンテ表 ../絵コンテ_4章.md）
    add(PL.T_DOME, e("10-09") + 0.4, "domestrips", dict(t_half=wp("10-08", "3つ半") - 0.05))   # 確認役：左上の小さなドームの絵では、1,000 台の四角とくらべられなかった → 四角を東京ドーム 1 つ分ずつに分けて見せる
    add(PL.T_109M + 0.6, e("12-08") + 0.4, "sqedge", {})
    add(PL.T_10 - 0.05, e("12-08") + 0.4, "machines", {})                       # 左上「昔の機械 ○ 台」（言った時に替わる）。tag_overlap_check：線の図（ドームの帯・四角のふち）より後に描く
    add(PL.T_GYM, e("10-04") + 0.4, "gyms", dict(t2=wp("10-04", "2つ分") - 0.05))
    add(wp("10-09", "109万台") - 0.1, e("10-09") + 0.4, "tag", dict(text="109 万台の 約 1,000 分の 1", pos=(760, 250), size=46, bg=YEL))   # 2 回目の確認役：声の「109万台」より 0.9 秒おそく、右から左へ跳んだ
    add(wp("11-03", "それでも") - 0.1, e("11-03") + 0.4, "tag", dict(text="全体の 10 分の 1 より少ない", pos=(900, 236), size=46, bg=WHITE))
    add(wp("11-04", "小さな点") - 0.1, e("11-04") + 0.4, "ring", dict(obj="maru4", r=64, col=(255, 70, 50), w=10, dot=True))   # 2 回目の確認役：輪の中に「点」がない → 点を描く   # 確認役：輪が 390px で 5px、色が弱い → 大きく太く
    add(wp("11-04", "小さな点") - 0.1, e("11-04") + 0.4, "arrowtag2", dict(text="まるロボ", obj="maru4", pos=(330, 430), size=46, bg=NAVY))
    add(wp("12-03", "約13.5キロメートル") - 0.1, e("12-03") + 0.4, "sqdims", {})   # 下書きの一覧：12-04 の時計の札と重なった → 12-03 だけ
    add(s("12-04") + 0.1, e("12-04") + 0.4, "walker", dict(t0=s("12-04") + 0.2, t1=e("12-04") - 0.3, t_clock=wp("12-04", "3時間近く") - 0.1))
    add(wp("12-05", "約180平方キロメートル") - 0.1, e("12-05") + 0.4, "tag", dict(text="約 180 平方 km", obj="sq_c", dy=-70, size=56, bg=YEL))   # 下書きの一覧：右下の小窓の札に重なった → 上
    add(PL.T_YAMA + 0.2, wp("12-06", "約3倍") - 0.15, "tag", dict(text="山手線", obj="yama_n", dy=-50, size=48, bg=(139, 210, 58), fg=NAVY))
    add(wp("12-06", "約3倍") - 0.1, e("12-06") + 0.4, "tag", dict(text="山手線の内側の", pos=(230, 300), size=44, bg=WHITE))   # 確認役：輪のまん中をかくした → 四角の外（左）
    add(wp("12-06", "約3倍") - 0.1, e("12-06") + 0.4, "tag", dict(text="約 3 倍", pos=(230, 384), size=64, bg=YEL))
    add(wp("12-07", "約2,900万トン") - 0.1, e("12-08") + 0.4, "tag", dict(text="重さ 約 2,900 万トン", pos=(270, 150), size=52, bg=WHITE))
    add(wp("12-08", "スカイツリー") - 0.1, e("12-08") + 0.4, "skytree", dict(t_x=wp("12-08", "約800倍") - 0.05))
    add(wp("13-04", "スマホ1台") - 0.1, e("13-04") + 0.4, "arrowtag2", dict(text="スマホ 1 台", obj="phone", pos=(1120, 330), size=48, bg=TEAL))   # tag_overlap_check：「スイッチの数は 同じ」に重なった
    add(s("13-04") + 0.1, e("13-04") + 0.4, "arrowtag2", dict(text="機械 約 109 万台", obj="row_far", pos=(250, 150), size=48, bg=ORANGE))   # 下書きの一覧：「スイッチの数は 同じ」に重なった
    add(wp("13-04", "同じ数") - 0.1, e("13-04") + 0.4, "tag", dict(text="スイッチの数は 同じ", pos=(640, 300), size=52, bg=YEL))   # 2 つの矢印のあいだ（スマホは右下・列は左上）
    add(s("13-05") + 0.5, e("13-05") + 0.4, "bubble", dict(obj="maru_top", icon="?", dx=150, side=True))   # 確認役：頭のスマホをかくした → 頭の横
    # ---- 5章（絵コンテ表 ../絵コンテ_5章.md）。14-04〜14-14 は想像の場面（日本の夜の地図。jp5.py）の上に置く
    add(PL.T_EI + 0.05, PL.T_LIGHT - 0.3, "tag", dict(text="オン", obj="maru_top", dy=-70, size=60, bg=YEL))   # 確認役：0.4 秒で消え、ちかっと光った → 光が走る前まで（1.9 秒）。2 回目：走る間も出すと、通りの奥（光が走る先）を隠した
    add(wp("14-05", "何が") - 0.1, e("14-05") + 0.4, "bubble", dict(pos=(880, 470), icon="?"))   # 試しの絵：上では右上の数の札をよけて動いた（吹き出しの絵は大きい）→ 確認役の直しで日本を左へ寄せたので、右の海
    add(s("14-06") + 0.05, e("14-06") + 0.4, "pip", dict(clip="C08j", src=s("08-12") + 1.5, pos=(185, 150), w=300, tag=("昔の機械 1 台", ORANGE), tsize=44))   # 3 回目の確認役：家の札に右 3 分の 1 が隠れた → 左上に小さく
    add(wp("14-06", "家50軒分") - 0.1, e("14-06") + 0.4, "houses5", dict(t0=wp("14-06", "家50軒分") - 0.1))
    add(wp("14-07", "109万台") - 0.03, e("14-07") + 0.4, "jparrow", dict(text="昔の機械 109 万台", pos=(330, 200), size=52, bg=ORANGE))
    add(wp("14-08", "一度に使う電気") - 0.1, s("14-10") - 0.05, "tag", dict(text="一度に使う電気", pos=(520, 205), size=48, bg=WHITE))
    add(wp("14-08", "約1億6千万キロワット") - 0.1, s("14-10") - 0.05, "tag", dict(text="約 1 億 6 千万 キロワット", pos=(520, 350), size=66, bg=YEL))   # 3 回目の確認役：右のはしが右下の小窓にかかった   # 試しの絵・文ごとの一覧：上の札（右上の数の札をよけて下がる）と重なった → 離す
    add(wp("14-09", "どれくらい") - 0.1, e("14-09") + 0.4, "bubble", dict(pos=(190, 335), icon="?"))   # tag_overlap_check：数の札の下では札にかかった → 左下（右下は小窓のまるロボ）
    add(wp("14-10", "2025年") - 0.1, e("14-10") + 0.4, "cal", dict(t_natsu=wp("14-10", "夏") - 0.1, t_day=wp("14-10", "8月5日") - 0.1, t_sun=wp("14-10", "暑かった") - 0.1, pos=(395, 340)))
    add(wp("14-10", "午後2時") - 0.1, e("14-10") + 0.4, "clock5", dict(pos=(760, 290), sector=True))   # 右下は小窓（まるロボ）
    add(wp("14-10", "午後2時") - 0.1, e("14-10") + 0.4, "tag", dict(text="午後 2 時〜3 時", pos=(745, 475), size=48, bg=YEL))
    for k_, (w_, nms) in enumerate((("家", ("札幌", "福岡")), ("会社", ("大阪", "仙台")), ("工場", ("広島", "鹿児島")))):
        add(wp("14-11", w_) - 0.1, e("14-11") + 0.4, "icons5", dict(kind=("house", "bldg", "factory")[k_], cities=nms))   # tag_overlap_check：3 つずつでは近い町どうし（名古屋・大阪・浜松）で重なり、札幌は右上の数の札にかかった → 離れた町を 2 つずつ
    add(s("14-12") + 0.05, e("14-12") + 0.4, "compare", dict(t2=wp("14-12", "日本中で") - 0.1, t_eq=wp("14-12", "ほぼ同じ") - 0.1, pos=(470, 350)))   # 試しの絵：上では右上の札に重なった → 下・左
    add(s("14-13") + 0.05, wp("14-13", "1日中") - 0.1, "jparrow", dict(text="昔の機械 109 万台", pos=(700, 495), size=48, bg=ORANGE))   # 確認役：「この機械は」の 2 秒、指す物がなかった（右下の小窓にかけない）
    add(wp("14-14", "スマホ1台") + 0.8, e("14-14") + 0.4, "jparrow", dict(text="昔の機械 109 万台", pos=(390, 200), size=46, bg=ORANGE, eq=(660, 210)))   # 2 回目：スマホから何も出ていない → スマホと札のあいだに「＝」   # 確認役：スマホ 1 台と 109 万台のつながりが画面にない → 東京の四角を指す
    add(PL.T_E0 + 0.25, e("14-14") + 0.3, "pip", dict(clip="P14m", live=True, pos=(1115, 455), w=300, zoom=(0.17, 0.06, 0.87, 0.76)))   # 2 回目の確認役：390px でまるロボが 15px → 顔のまわりを切り抜いて大きく   # 確認役：60 秒まるロボが出ない → 右下の小窓に、スイッチの上で反応するまるロボ
    add(wp("14-13", "その量") - 0.1, e("14-13") + 0.4, "tag", dict(text="約 1 億 6 千万 キロワット", pos=(330, 180), size=52, bg=YEL))   # 1 秒ごとの一覧：14-13 の頭 3 秒が暗い地図だけだった → 「その量を」で数をもう一度（右上の数の札にかからない左）
    add(wp("14-13", "1日中") - 0.1, e("14-13") + 0.4, "spin", dict(t_cal=wp("14-13", "毎日") - 0.1))
    add(s("14-14") + 0.05, e("14-14") + 0.4, "phone5", dict(pos=(780, 290)))   # 確認役：沖縄の枠に重なった → 右の海
    add(wp("14-14", "足りなく") - 0.1, e("14-14") + 0.4, "tag", dict(text="電気が 足りない", pos=(340, 515), size=56, bg=RED, fg=WHITE))   # 「スマホ 1 台」の札にかけない
    add(PL.T_SURP5 + 0.25, PL.T_OFF5 - 0.2, "bubble", dict(obj="maru_top", icon="!", dx=150, side=True))
    add(PL.T_BACK5 - 0.05, e("14-16") + 0.5, "jppip", dict(pos=(235, 195)))
    # ---- 6章（絵コンテ表 ../絵コンテ_6章.md）
    F6 = (PL.T_BRK1, wp("17-01", "遠すぎる") - 0.1, wp("18-01", "熱く") - 0.1)
    add(wp("15-02", "ちゃんと動く") - 0.1, e("15-02") + 0.4, "bubble", dict(pos=(980, 420), icon="?"))
    add(wp("15-04", "3つ") - 0.1, e("16-01") + 0.4, "reasons", dict(fills=F6, hi=0))   # 確認役：15-04 と 16-01 の間で一度消えて出直した → 出したまま（1 つ目は「切れて」で入る）
    add(PL.T_BRK1 + 0.1, s("16-02") - 0.05, "ring", dict(obj="dead_T1", r=40, col=(226, 58, 48), w=6))
    add(s("16-02") + 0.05, e("16-02") + 0.4, "pip", dict(clip="B04g3", play=PL.T_CUT - 0.9, play_end=251.7, pos=(1050, 330), crop=(0.28, 0.25, 0.72, 1.0), tag=("切れる", GREY), tsize=48))   # 組み立てた動画：筒が小さくて切れるのが見えない → 筒の所を切り抜いて大きく
    add(s("16-03") + 0.05, e("16-03") + 0.4, "ring", dict(obj="dead_T1", r=34, col=(226, 58, 48), w=6))
    add(wp("16-03", "1〜2日に1本") - 0.1, e("16-03") + 0.4, "tag", dict(text="1 台で 1〜2 日に 1 本", pos=(400, 150), size=52, bg=YEL))
    add(s("16-04") + 0.05, PL.T_FIX1 - 0.05, "ring", dict(obj="dead_T1", r=40, col=(226, 58, 48), w=6))
    add(PL.T_DOTS6, PL.T_DOTS6_END, "skydots", dict(t0=PL.T_DOTS6, rate=PL.DOTS6_RATE))
    add(wp("16-06", "1秒に") - 0.1, e("16-06") + 0.4, "tag", dict(text="1 秒に 6〜13 本", pos=(980, 245), size=60, bg=YEL))   # 四角を左へ寄せたので右の空いた所
    add(PL.T_DOTS6 + 0.3, e("16-07") + 0.4, "tag", dict(text="● ＝ 切れた所", pos=(170, 150), size=40, bg=WHITE))   # 確認役：黒い点が何か分からない
    add(s("16-07") + 0.05, e("16-07") + 0.4, "clock6", dict(pos=(175, 300), t_tick=PL.T_TICK6))
    add(s("16-06") + 0.15, e("16-07") + 0.3, "pip", dict(clip="P16m", live=True, crop=(0.30, 0.12, 0.78, 0.95), h=210, pos=(1140, 435)))   # 確認役：まるロボが枠の外で、反応が見えない → まるロボの所を切り抜く
    add(s("16-08") + 0.05, PL.T_FIX2 - 0.05, "ring", dict(obj="dead_T2", r=40, col=(226, 58, 48), w=6))
    for k_, t_ in enumerate(PL.T_BRK_MANY):   # 組み立てた動画：小さく細い輪が 0.85 秒で消え、何本切れたか分からなかった → 大きく太く、文の終わりまで残す
        add(t_ + 0.05, e("16-09" if k_ < 5 else "16-10") + 0.3, "ring", dict(obj="dead_%d" % k_, r=40, col=(226, 58, 48), w=7))
    add(wp("17-01", "2つ目") - 0.1, e("17-01") + 0.4, "reasons", dict(fills=F6, hi=1))
    add(wp("17-01", "はしからはしまで") - 0.1, e("17-01") + 0.4, "diag", dict(dot=None))
    add(wp("17-03", "合図") - 0.1, PL.T_SIG_B - 0.1, "arrowtag2", dict(text="合図", obj="sig_a", pos=(330, 160), size=52, bg=YEL))
    add(s("17-04") + 0.05, PL.T_SIG_C - 0.05, "bubble", dict(obj="demo2", icon="…", side=True, dy=-60))   # 組み立てた動画：右上の数の札をよけて、まん中のボタンの上へずれた → 右のボタンの真上（横の置き方）
    add(PL.T_DIAG6, s("17-10") + 0.3, "diag", dict(dot=(PL.T_DOT7_0, PL.T_DOT7_1)))   # 17-10 はくらべる図に替わる（重ねない）
    add(wp("17-06", "約19キロメートル") - 0.1, wp("17-08", "約0.00006秒") - 0.15, "tag", dict(text="ななめに 約 19 km", pos=(990, 245), size=56, bg=YEL))   # 四角を左へ寄せたので右の空いた所
    add(wp("17-08", "約0.00006秒") - 0.1, e("17-09") + 0.4, "tag", dict(text="約 0.00006 秒", pos=(990, 245), size=60, bg=WHITE))   # 確認役のあと：小窓を大きくしたので、「ななめに」の札と入れかえる   # 組み立てた動画：上の札が右上の札をよけて下がり、2 つが重なった → 上の札を下げ、この札を左へ・小さく
    add(s("17-05") + 0.15, s("17-11") - 0.1, "pip", dict(clip="P17m", live=True, crop=(0.30, 0.12, 0.78, 0.95), h=210, pos=(1140, 435)))
    add(wp("17-09", "それだけ") - 0.1, e("17-09") + 0.4, "bubble", dict(pos=(960, 560), icon="?"))   # 確認役：誰の「？」か分からない → 小窓のまるロボのとなり（上の数の札にかけない）   # 組み立てた動画：右上の札をよけて四角の上へずれた → 小窓の上
    add(s("17-10") + 0.05, e("17-10") + 0.4, "cmp17", dict(t_n=wp("17-10", "何十万回") - 0.1, t_s=wp("17-10", "その間に") - 0.05))
    add(s("17-11") + 0.05, e("17-11") + 0.4, "bubble", dict(obj="demo1", icon="…", side=True, dy=-60))   # 組み立てた動画：右上の数の札をよけて、まん中のボタンの上へずれた → 右のボタンの真上（横の置き方）
    add(wp("18-01", "3つ目") - 0.1, e("18-01") + 0.4, "reasons", dict(fills=F6, hi=2))
    add(wp("18-01", "熱く") - 0.1, s("18-02") - 0.05, "bubble", dict(obj="maru_top", icon="sweat", dx=150, side=True))   # 組み立てた動画：18-02 の小窓にかかった → 小窓が出るまで
    add(s("18-02") + 0.05, e("18-02") + 0.4, "pip", dict(clip="B04f", play=PL.T_ACHI - 0.9, play_end=236.3, pos=(1050, 330), crop=(0.18, 0.0, 0.72, 0.95), tag=("熱い", RED), tsize=48))   # 組み立てた動画：小さくて「あちっ」が見えない → まるロボと筒を切り抜いて大きく
    add(PL.T_HEAT6, e("18-04") + 0.4, "heat6", {})
    add(s("18-03") + 0.15, e("18-04") + 0.3, "pip", dict(clip="P17m", live=True, crop=(0.30, 0.12, 0.78, 0.95), h=210, pos=(1140, 435)))
    add(wp("18-04", "使った電気") - 0.1, e("18-04") + 0.4, "tag", dict(text="使った電気 → ほとんど 熱に", pos=(420, 150), size=52, bg=WHITE))
    add(wp("18-04", "ストーブ") - 0.1, e("18-04") + 0.4, "stove", dict(pos=(260, 400)))
    add(s("18-05") - 0.05, e("18-05") + 0.5, "big3", dict(ts=(wp("18-05", "切れる") - 0.05, wp("18-05", "遠い") - 0.05, wp("18-05", "熱い") - 0.05), t_end=wp("18-05", "作れても") - 0.1))
    # ---- 7章・まとめ（絵コンテ表 ../絵コンテ_7章.md）
    add(s("19-02") - 0.05, s("19-03") - 0.05, "pip", dict(clip="N01d", src=e("01-09") - 0.5, pos=(210, 150), tag=("スマホの頭脳の中", TEAL), tsize=40))
    F7 = (wp("19-05", "合図は") - 0.1, wp("19-06", "熱も") - 0.1, wp("19-07", "切れる") - 0.1)   # 裏返す時刻：遠い・熱い・切れる（言った文の、その言葉の時）
    add(wp("19-04", "3つのわけ") - 0.1, e("19-08") + 0.4, "flip7", dict(ts=F7, t_fast=PL.T_FAST7))
    add(PL.T_SMALL7 + 0.55, e("19-05") + 0.4, "tag", dict(text="すぐとなり", obj="near7__c", dx=265, dy=0, size=48, bg=TEAL, fg=WHITE))   # 確認役 v8 の 2：札の下に小さなボタンが隠れた・左の札と同じ言葉 → ボタンの横に（上では奥の列の線に重なった）、間の言葉で
    add(s("19-05") + 0.7, e("19-05") + 0.4, "tag", dict(text="はなれている", obj="far7__c", dy=-120, size=48, bg=BLUE6, fg=WHITE))   # 確認役 v8 の 23：場面の替わる途中に出て、機械の中のまるロボの目に重なった → 替わり終わってから
    add(PL.T_HOT7, e("19-06") + 0.4, "heat7", dict(obj="tube7_top"))
    for t0_, t1_, dxn, dyn, dyo in ((s("19-06") + 0.7, s("19-07") - 0.05, 90, -80, -20), (s("19-07") + 0.05, e("19-07") + 0.4, -250, 45, -5)):   # tag_overlap_check：19-06 の「昔のスイッチ」が左の札（切れる）に 30px 重なった → 下へ   # 390px で見た：右上の小窓にふれた → 小窓・筒をよけて   # 確認役 v8 の 3：どちらが昔か今か分からない → 札。熱のゆらぎ（筒の上）・左の札・右上の小窓をよけて、筒の左下・点の横に
        add(t0_, t1_, "tag", dict(text="昔のスイッチ", obj="tube7", dx=-220, dy=dyo, size=46, bg=WHITE))
        add(t0_, t1_, "tag", dict(text="今のスイッチ", obj="now7", dx=dxn, dy=dyn, size=46, bg=TEAL, fg=WHITE))
    add(s("19-05") + 0.7, e("19-08") + 0.3, "pip", dict(clip="P19m", live=True, crop=PIP7_CROP, h=230, pos=(1150, 300)))   # 確認役 v8 の 7：顔が 390px で 12px → 顔のまわりを切り抜いて大きく（P19m は顔の寄り）
    add(wp("19-09", "小さくする") - 0.1, PL.T_FASTW7, "tag", dict(text="小さく", pos=(400, 150), size=56, bg=WHITE))
    add(PL.T_FASTW7, e("19-09") + 0.4, "tag", dict(text="小さく → 速く", pos=(400, 150), size=56, bg=YEL))   # 確認役 v8 の 8：「速く」の 1.2 秒前に出た → 「速く」の声の頭で替える
    add(s("20-01") + 0.45, s("20-06") + 0.3, "tl7", {})   # flash_check：機械の中から空へ溶けて替わる途中に出ていた → 溶け終わってから
    add(s("20-01") + 0.45, s("20-06") + 0.3, "sw7", {})   # flash_check：機械の中から空へ溶けて替わる途中に出ていた → 溶け終わってから
    add(wp("21-01", "この先") - 0.1, e("21-01") + 0.4, "bubble", dict(pos=(200, 190), icon="?"))   # 語り手の問い：画面のすみ（一覧：右上の札をよけて、まるロボの頭の横へずれた）
    add(PL.T_BOX7 + 0.4, PL.T_LIMIT7 - 0.05, "tag", dict(text="今のスイッチの模型", obj="box7", dy=-130, size=46, bg=TEAL, fg=WHITE))   # 確認役 v8 の 16：青緑の箱が何か分からない
    add(PL.T_LIMIT7 - 0.05, e("21-02") + 0.4, "tag", dict(text="限界", obj="limit7_top", dy=-60, size=56, bg=RED, fg=WHITE))   # 確認役 v8 の 15：札は赤い線（壁）の上
    add(PL.T_ATOM7, e("21-03") + 0.4, "tag", dict(text="原子（とても小さな粒）", pos=(430, 150), size=50, bg=WHITE))
    add(wp("21-04", "数十個") - 0.05, e("21-04") + 0.4, "span7", dict(a="row7_a", b="row7_b", t_end=PL.T_ROW7_1, text="粒 数十個ほど"))   # 確認役 v8 の 2 回目 D：「数十個」の声の 1.2 秒前に出た → 声の頭で
    add(PL.T_NARROW7 - 0.05, PL.T_ROW7, "tag", dict(text="いちばん細い所", obj="neck7", dy=-120, size=50, bg=YEL))   # 確認役 v8 の 9：どこか分からない → 細い所を枠で光らせて札
    add(PL.T_OFF7, e("21-05") + 0.4, "tag", dict(text="オフ（閉じた門）", obj="gate7_top", dx=-280, dy=-30, size=48, bg=WHITE))   # 4 回目：光の点が門を通る所を札が隠した → 横へ   # 確認役 v8 の 10：灰色の棒が何か分からない → 閉じた門の形と札
    add(s("21-03") + 0.7, e("21-06") + 0.3, "pip", dict(clip="P21m", live=True, crop=PIP7_CROP, h=230, pos=(1150, 300)))   # 確認役 v8 の 10：97〜120 秒まるロボが出ない → 小窓
    add(wp("21-06", "粒") - 0.05, e("21-06") + 0.4, "tag", dict(text="粒（原子）", obj="one7", dy=-160, size=48, bg=WHITE))   # 確認役 v8 の 17
    add(PL.T_X7 - 0.05, e("21-06") + 0.4, "x7", dict(obj="one7"))
    add(wp("21-07", "積み上げ") - 0.05, e("21-07") + 0.4, "tag", dict(text="積み上げる", pos=(330, 110), size=52, bg=TEAL, fg=WHITE))
    add(PL.T_ARR7, e("21-07") + 0.4, "tag", dict(text="並べ方を くふう", pos=(330, 205), size=52, bg=TEAL, fg=WHITE))
    add(PL.T_STACK7[0] + 0.1, e("21-07") + 0.4, "tag", dict(text="スイッチの板", obj="plates7", dx=250, dy=-20, size=44, bg=WHITE))   # 5 回目：すべりこむ道の上 → 右   # 確認役 v8 の 11：板がスイッチと分からない
    add(wp("22-02", "東京の真ん中") - 0.1, e("22-02") + 0.4, "pip", dict(clip="G15a", src=PL.T_FIELD6 + 1.5, pos=(250, 190), w=420, tag=("東京の真ん中", ORANGE), tsize=44))   # 確認役 v8 の 12：灰色の四角は 20章の橙とつながらず、小さくて地図に見えない → 光る橙の四角（6章の空）を大きく
    add(wp("22-02", "まともに") - 0.1, e("22-02") + 0.4, "tag", dict(text="動かない", pos=(250, 470), size=52, bg=GREY, fg=WHITE))   # 一覧：小窓の札に重なった → 下へ
    add(wp("22-03", "持ち運ぶ") - 0.1, e("22-03") + 0.4, "tag", dict(text="持ち運ぶため", pos=(215, 140), size=50, bg=WHITE))   # 確認役 v8 の 2 回目 L：目・頭にふれた → 左へ
    add(wp("22-03", "速くする") - 0.1, e("22-03") + 0.4, "tag", dict(text="速くするため", pos=(215, 245), size=56, bg=YEL))
    # 22-04 の町の四角は 3D のスマホの画面で（確認役 5 回目）。2D の town7 は使わない
    add(s("20-06") + 0.8, PL.T_LAND7 - 0.6, "ring", dict(obj="tile7", r=46, col=(255, 154, 60), w=8))   # 確認役 v8 の 2 回目 K：白い画面に橙の点だけが 1.5 秒 → 縮む四角を輪で指す
    add(PL.T_BRK7 + 0.25, e("19-07") + 0.4, "ring", dict(obj="tube7_mid", r=58, col=(226, 58, 48), w=8))   # 確認役 v8 の 2 回目 H：切れたことが灰色になるだけ → 6章と同じ赤い輪   # 確認役 v8 の 13：「町 1 つ分」と結びつく物がない → スマホに橙の四角（空から見た町）をうっすら
    add(PL.T_FADE7, T.END + 0.5, "fade7", dict(t0=PL.T_FADE7, t1=T.END))
    return E


def sfx_list():
    """札・図に合わせて鳴らす音：(時刻, 種類, 大きさ)。3D の物が鳴らす音（ボタン・コトッ）は scenes20.py の記録から"""
    L = []
    L.append((wp("01-06", "頭脳") - 0.1, "pop", 0.25)); L.append((wp("01-09", "小さなスイッチ") - 0.1, "pop", 0.22))
    L.append((PL.T_190 - 0.05, "jaan", 0.3)); L.append((wp("01-14", "2倍以上") - 0.1, "pop_many", 0.22))
    L.append((e("02-03") + 0.1, "jaan", 0.3))   # 表：題の「ジャン」
    L.append((wp("03-03", "大きな丸いボタン") - 0.1, "pop", 0.22)); L.append((PL.T_8, "pi", 0.3))
    L.append((s("04-07") - 0.05, "swish", 0.22)); L.append((wp("04-08", "100万分の1") - 0.1, "pi", 0.25)); L.append((wp("04-09", "ゴマ") - 0.1, "pop", 0.22))
    L.append((wp("04-10", "何キロメートル") - 0.2, "rise", 0.3)); L.append((wp("04-10", "富士山") - 0.1, "pi", 0.25))
    L.append((wp("04-12", "昔のスイッチ") - 0.1, "pop", 0.25)); L.append((wp("04-16", "熱く") - 0.1, "pop", 0.22))
    L.append((wp("05-06", "わけではありません") - 0.2, "x_mark", 0.25)); L.append((wp("05-07", "数だけ") - 0.1, "pop", 0.3))
    L.append((s("06-03") - 0.05, "pop", 0.25)); L.append((wp("06-08", "約190億個") - 0.1, "pi", 0.25))
    L.append((wp("07-06", "有名な") - 0.2, "pop", 0.25)); L.append((s("07-07") - 0.05, "pop", 0.22)); L.append((s("07-07") + 0.45, "tick", 0.16)); L.append((s("07-07") + 0.95, "tick", 0.13)); L.append((s("07-07") + 1.45, "tick", 0.16))   # 表：時計の「チクタク」（v1 の確認役：鳴っていなかった）
    L.append((wp("07-07", "30秒") - 0.1, "pi", 0.25))
    # 3章
    L.append((wp("08-03", "線のたば"), "pop", 0.22))   # 札と同じ時刻に
    for t_ in (wp("08-04", "広さ") - 0.1, wp("08-06", "重さ") - 0.1, wp("08-11", "電気") - 0.1): L.append((t_, "pop", 0.22))
    for t_ in PL.T_CLS: L.append((t_, "pop", 0.2))
    for k in range(5): L.append((PL.T_ELE0 + 0.25 * k, "pop", 0.16))
    L.append((PL.T_HOUSE0, "pop_many", 0.22)); L.append((PL.T_ONE, "pop", 0.25)); L.append((wp("09-01", "何台") - 0.1, "pop", 0.22))
    L.append((PL.T_190B, "pop", 0.22)); L.append((PL.T_17KB, "pop", 0.22)); L.append((PL.T_EQ, "pi", 0.25)); L.append((PL.T_109, "jaan", 0.15))   # 確認役：数の頭に「ジャン」が重なり聞き取りにくい → 小さく
    L.append((wp("09-09", "あと109万台") - 0.1, "pop", 0.22)); L.append((PL.T_RISE_CAM0 + 0.2, "zoom_in", 0.2))
    # 4章
    L.append((PL.T_GYM, "pop", 0.2)); L.append((wp("10-04", "2つ分") - 0.05, "pop", 0.2))
    for k in range(4): L.append((PL.T_DOME + 0.2 * k, "pop", 0.16))
    L.append((wp("10-09", "約1,000分の1") - 0.1, "pop", 0.22)); L.append((wp("11-03", "それでも") - 0.1, "pop", 0.2))
    L.append((PL.T_RISE_SKY + 0.1, "zoom_in", 0.2)); L.append((wp("11-04", "小さな点") - 0.1, "pop", 0.2));
    L.append((PL.T_109M, "jaan", 0.2))
    L.append((wp("12-03", "約13.5キロメートル") - 0.1, "pi", 0.22))
    t_ = s("12-04") + 0.4
    while t_ < e("12-04") - 0.3: L.append((t_, "tick", 0.12)); t_ += 0.5
    L.append((wp("12-05", "約180平方キロメートル") - 0.1, "pop", 0.22)); L.append((PL.T_YAMA + 0.2, "pop", 0.2)); L.append((wp("12-06", "約3倍") - 0.1, "pi", 0.22))
    L.append((wp("12-07", "約2,900万トン") - 0.1, "pop", 0.22)); L.append((wp("12-08", "スカイツリー") - 0.1, "pop", 0.2)); L.append((wp("12-08", "約800倍") - 0.05, "pi", 0.22))
    L.append((PL.T_DOWN0 + 0.1, "sink", 0.25))
    L.append((wp("13-04", "スマホ1台") - 0.1, "pop", 0.22)); L.append((wp("13-04", "同じ数") - 0.1, "pi", 0.22))
    # 5章
    for k in range(8): L.append((PL.T_DARK0 + 0.05 + k * 0.24, "putsu", 0.16 - 0.008 * k))      # 明かりが次々に消える（ぷつっ。だんだん小さく。2 秒で消え終わる）
    L.append((PL.T_UP5 + 0.1, "zoom_in", 0.2))                                               # 14-03：上へ上がる（すうっ。確認役：表にある音がなかった）
    L.append((wp("14-14", "スマホ1台") + 0.8, "pop", 0.18))
    L.append((wp("14-05", "何が") - 0.1, "pop", 0.16))
    L.append((s("14-06") + 0.05, "pop", 0.2)); L.append((wp("14-06", "家50軒分") - 0.1, "pop_many", 0.2))
    L.append((wp("14-07", "109万台") - 0.03, "jaan", 0.15))   # 声の波形：「ひゃく」は 627.78 秒から（3 回目の確認役の測りとそろえた）
    L.append((wp("14-08", "一度に使う電気") - 0.1, "pop", 0.2)); L.append((wp("14-08", "約1億6千万キロワット") - 0.1, "pi", 0.22))
    L.append((wp("14-09", "どれくらい") - 0.1, "pop", 0.16))
    L.append((wp("14-10", "2025年") - 0.1, "pop", 0.2)); L.append((wp("14-10", "8月5日") - 0.1, "pop", 0.2)); L.append((wp("14-10", "午後2時") - 0.1, "pi", 0.22))
    for w_ in ("家", "会社", "工場"): L.append((wp("14-11", w_) - 0.1, "pop_many", 0.18))
    L.append((s("14-12") + 0.05, "pop", 0.2)); L.append((wp("14-12", "日本中で") - 0.1, "pop", 0.2)); L.append((wp("14-12", "ほぼ同じ") - 0.1, "pi", 0.22))
    L.append((wp("14-13", "その量") - 0.1, "pop", 0.18))
    t_ = wp("14-13", "1日中") - 0.05
    while t_ < wp("14-13", "1日中") + 1.6: L.append((t_, "tick", 0.1)); t_ += 0.2     # 針がぐるぐる（チクタク、速く）
    for k in range(4): L.append((wp("14-13", "毎日") - 0.05 + 0.45 * k, "paper", 0.18))   # 日めくりがめくれる
    L.append((s("14-14") + 0.05, "pop", 0.2)); L.append((wp("14-14", "足りなく") - 0.1, "warn", 0.16))
    L.append((PL.T_BACK5, "twinkle", 0.2))
    # 6章
    L.append((wp("15-04", "3つ") - 0.1, "pop", 0.2))
    for i_, w_ in ((1, "2つ目"), (2, "3つ目")): L.append((wp(("16-01", "17-01", "18-01")[i_], w_) - 0.1, "pop", 0.2))   # 1 つ目は 15-04 の札のまま（音を重ねない）
    L.append((PL.T_FIELD6, "rise", 0.18))   # 15-01：四角がぱっと光る（ぶうん）
    L.append((s("16-02") + 0.05, "pop", 0.18)); L.append((wp("16-03", "1〜2日に1本") - 0.1, "pop", 0.2))
    import random as _r; _rr = _r.Random(6); t_ = PL.T_DOTS6
    while t_ < PL.T_DOTS6_END:                                   # 空から：切れるのは 1 秒に 9.5 か所（音は 1 秒に 3 つほどに減らして、小さく）
        L.append((t_, "putsu", 0.07 + 0.03 * _rr.random())); t_ += 0.28 + 0.12 * _rr.random()
    L.append((wp("16-06", "1秒に") - 0.1, "pop", 0.2)); L.append((s("16-07") + 0.05, "pop", 0.16)); L.append((PL.T_TICK6, "tick", 0.2))
    L.append((wp("17-01", "はしからはしまで") - 0.1, "pop", 0.18))
    L.append((wp("17-03", "合図") - 0.1, "pop", 0.16))
    L.append((PL.T_DIAG6, "pi", 0.2)); L.append((wp("17-06", "約19キロメートル") - 0.1, "pop", 0.2))
    L.append((PL.T_DOT7_0, "zoom", 0.16)); L.append((PL.T_DOT7_1, "pi", 0.2)); L.append((wp("17-08", "約0.00006秒") - 0.1, "pop", 0.2))
    L.append((s("17-10") + 0.05, "pop", 0.2)); L.append((wp("17-10", "何十万回") - 0.1, "pi", 0.22))
    L.append((s("18-02") + 0.05, "pop", 0.18)); L.append((PL.T_HEAT6, "swish", 0.15))
    L.append((wp("18-04", "使った電気") - 0.1, "pop", 0.2)); L.append((wp("18-04", "ストーブ") - 0.1, "pop", 0.2))
    for w_ in ("切れる", "遠い", "熱い"): L.append((wp("18-05", w_) - 0.05, "pop", 0.22))
    L.append((wp("18-05", "作れても") - 0.1, "pi", 0.2))
    # 7章・まとめ
    L.append((s("19-02") - 0.05, "pop", 0.18)); L.append((wp("19-04", "3つのわけ") - 0.1, "pop", 0.2))   # flash_check：小窓がカットの切りかえと 0.1 秒ずれて出入りした → 切りかえ（19-02・19-03 の頭）にそろえる
    for t_ in (wp("19-05", "合図は") - 0.1, wp("19-06", "熱も") - 0.1, wp("19-07", "切れる") - 0.1): L.append((t_ + 0.1, "paper", 0.16))   # 札が裏返る
    L.append((PL.T_HOT7 + 0.1, "start", 0.12)); L.append((PL.T_FAST7, "pop", 0.2))   # 確認役 v8 の 24：熱の「ごおお」がない → 低いうなり
    L.append((wp("19-09", "小さくする") - 0.1, "pop", 0.16)); L.append((PL.T_FASTW7, "pi", 0.2))   # 確認役 v8 の 8：ピッは「速く」の声の頭
    L.append((PL.T_SKY7 - 0.25, "zoom", 0.15))   # 通しの聞き取り（v8）：声の頭に重なって「早送りで」が聞き取りにくい → 前の無音（881.61〜882.51）の中で、空へ替わりはじめる時に
    for t_ in PL.T_SH + [PL.T_VIRUS7]: L.append((t_, "pop", 0.18))
    L.append((wp("21-01", "この先") - 0.1, "pop", 0.18)); L.append((PL.T_ATOM7, "pop_many", 0.2))
    L.append((PL.T_NARROW7, "pop", 0.16)); L.append((PL.T_OFF7, "pop", 0.16)); L.append((PL.T_X7, "x_mark", 0.22))
    L.append((PL.T_ARR7, "pop", 0.16))
    L.append((wp("22-02", "東京の真ん中") - 0.1, "pop", 0.18)); L.append((wp("22-02", "まともに") - 0.1, "pop", 0.18))   # 札の出る時刻の見直し（v8）：小窓が「東京の真ん中」の 0.9 秒前に出ていた → 声の頭
    L.append((wp("22-03", "持ち運ぶ") - 0.1, "pop", 0.18)); L.append((wp("22-03", "速くする") - 0.1, "pi", 0.2))
    return L


# ---------------------------------------------------------------- 絵の部品
def _pop(t, t0, t1):
    k = D.ease_out_back((t - t0) / 0.3) if t - t0 < 0.3 else 1.0
    a = 1.0 if t1 - t > 0.2 else max(0.0, (t1 - t) / 0.2)
    return max(0.05, k), a


def _paste(base, spr, cx, cy, k=1.0, a=1.0):
    if k != 1.0:
        spr = spr.resize((max(1, int(spr.width * k)), max(1, int(spr.height * k))), Image.LANCZOS)
    if a < 1.0:
        al = spr.getchannel("A").point(lambda v: int(v * a)); spr = spr.copy(); spr.putalpha(al)
    base.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))


def tag_sprite(text, size=48, bg=WHITE, fg=None):
    key = ("tag", text, size, bg, fg)
    if key not in _cache: _cache[key] = D.pill(text, size, fg=fg or NAVY, bg=bg)
    return _cache[key]


def bubble_sprite(kind):
    key = ("bub", kind)
    if key not in _cache:
        def dr(d, cx, cy, ss, img):
            f = D.font(80 * ss)
            if kind in ("?", "!"): D.ctext(d, (cx, cy), kind, f, NAVY if kind != "!" else D.ORANGE)
            elif kind == "…":                              # 6章：待っている（点 3 つ）
                for ox in (-26, 0, 26): d.ellipse((cx + (ox - 8) * ss, cy - 8 * ss, cx + (ox + 8) * ss, cy + 8 * ss), fill=NAVY)
            elif kind == "sweat":                          # 暑い（汗のしずく 2 つ）
                for ox, oy, r_ in ((-14, 4, 16), (20, -8, 11)):
                    x_, y_ = cx + ox * ss, cy + oy * ss
                    d.polygon([(x_, y_ - 2.2 * r_ * ss), (x_ - r_ * ss * 0.9, y_ - 0.2 * r_ * ss), (x_ + r_ * ss * 0.9, y_ - 0.2 * r_ * ss)], fill=(70, 150, 230))
                    d.ellipse((x_ - r_ * ss, y_ - r_ * ss, x_ + r_ * ss, y_ + r_ * ss), fill=(70, 150, 230))
            elif kind == "note":                           # うれしい（音符 2 つ）
                for ox, oy in ((-20, 6), (22, -6)):
                    d.ellipse((cx + (ox - 12) * ss, cy + (oy + 8) * ss, cx + (ox + 8) * ss, cy + (oy + 24) * ss), fill=D.ORANGE)
                    d.line((cx + (ox + 6) * ss, cy + (oy + 16) * ss, cx + (ox + 6) * ss, cy + (oy - 26) * ss), fill=D.ORANGE, width=5 * ss)
                    d.line((cx + (ox + 6) * ss, cy + (oy - 26) * ss, cx + (ox + 22) * ss, cy + (oy - 18) * ss), fill=D.ORANGE, width=5 * ss)
        _cache[key] = D.bubble(120, 110, (0, 0), draw=dr, notail=True)
    return _cache[key]


def title_sprite():
    key = ("title",)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(64 * ss)
            l1a, l1b = "80年前の部品", "で"; l2 = "スマホを作ったら？"
            wa, wb = d.textlength(l1a, font=f), d.textlength(l1b, font=f); x0 = W_ / 2 - (wa + wb) / 2
            D.ctext(d, (x0 + wa / 2, H_ * 0.33), l1a, f, (214, 150, 0)); D.ctext(d, (x0 + wa + wb / 2, H_ * 0.33), l1b, f, NAVY)
            D.ctext(d, (W_ / 2, H_ * 0.69), l2, f, NAVY)
        _cache[key] = D.card(820, 260, draw=dr)[0]
    return _cache[key]


def counter_sprite(n, small=False):
    """右上の札：「スイッチ ○個分」（紺の地・白い字・数は黄色）"""
    txt = n if isinstance(n, str) else "{:,}".format(n)
    key = ("cnt", txt)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(40 * ss); fn = D.font(58 * ss)
            a, b = "スイッチ ", " 個分"
            wa, wn, wb = d.textlength(a, font=f), d.textlength(txt, font=fn), d.textlength(b, font=f)
            x0 = W_ / 2 - (wa + wn + wb) / 2; cy = H_ / 2
            d.text((x0, cy), a, font=f, fill=WHITE, anchor="lm"); d.text((x0 + wa, cy + 2 * ss), txt, font=fn, fill=YEL, anchor="lm")
            d.text((x0 + wa + wn, cy), b, font=f, fill=WHITE, anchor="lm")
        _cache[key] = D.card(530, 84, bg=NAVY, draw=dr)[0]        # 試しの札：360 では「17,000」で右がはみ出した。v1 の幅 390px の点検：440 でも「17,000」で字が札と画面からはみ出した → 530（字の幅 約 510）
    return _cache[key]


def goal_sprite():
    key = ("goal",)
    if key not in _cache: _cache[key] = D.pill("目標 約 190 億個", 44, fg=NAVY, bg=WHITE)[0]
    return _cache[key]


def _img(name):
    if name not in _cache: _cache[name] = Image.open(os.path.join(TEX20, name)).convert("RGBA")
    return _cache[name]


def screen_pip(t, p):
    """01-11：スマホの画面の小窓（写真 → メッセージ）"""
    nm = "ph_msg.png" if t >= p["t_msg"] else "ph_photo.png"
    key = ("spip", nm)
    if key not in _cache:
        im = _img(nm).resize((150, 300), Image.LANCZOS)
        fr = Image.new("RGBA", (170, 320), (22, 25, 30, 255)); m = Image.new("L", fr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 169, 319), 24, fill=255)
        fr.paste(im, (10, 10)); fr.putalpha(m)
        _cache[key] = fr
    return _cache[key]


def people_sprite():
    """01-14：世界の人の数（人の印 1 列）と、スイッチ（青緑の点 2 列以上）をくらべる絵"""
    key = ("people",)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            for k in range(10):                                         # 人（1 列）
                x = (70 + k * 64) * ss; y = 70 * ss
                d.ellipse((x - 13 * ss, y - 40 * ss, x + 13 * ss, y - 14 * ss), fill=(90, 110, 150))
                d.pieslice((x - 24 * ss, y - 10 * ss, x + 24 * ss, y + 36 * ss), 180, 360, fill=(90, 110, 150))
            for r in range(2):                                          # スイッチ（2 列 ＋ 少し）
                n = 10 if r == 0 else 10
                for k in range(n):
                    x = (70 + k * 64) * ss; y = (128 + r * 46) * ss
                    d.ellipse((x - 14 * ss, y - 14 * ss, x + 14 * ss, y + 14 * ss), fill=TEAL)
            for k in range(3):
                x = (70 + k * 64) * ss; y = 220 * ss
                d.ellipse((x - 14 * ss, y - 14 * ss, x + 14 * ss, y + 14 * ss), fill=TEAL)
            f = D.font(44 * ss)
            d.text((W_ - 18 * ss, 70 * ss), "人", font=f, fill=NAVY, anchor="rm"); d.text((W_ - 18 * ss, 150 * ss), "スイッチ", font=f, fill=TEAL_D, anchor="rm")
        _cache[key] = D.card(900, 250, draw=dr)[0]
    return _cache[key]


TEAL_D = (18, 140, 130)


def patterns_sprite(n):
    """03-09：オン・オフの並べ方（3 つの丸）を 8 つ、1 つずつ足す（左・まん中・右。黄＝オン、灰＝オフ）"""
    key = ("pat", n)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            for k in range(n):
                # v1 の確認役：幅 390px で丸が 6px ほど。2 回目：13px でもまだ小さい → 4 つずつ 2 段にして半径 26
                # v1 のコメント（147.3 秒「8通りの並べ方の間隔少し広くして、近すぎて分かりにくい」）：組と組のすき間 16 → 92（丸 3 つの間 56 より広く）
                pat = PL.PATTERNS[k]; x0 = (56 + (k % 4) * 268) * ss; cy = (50 + (k // 4) * 74) * ss
                for j in range(3):
                    x = x0 + j * 58 * ss
                    d.ellipse((x - 25 * ss, cy - 25 * ss, x + 25 * ss, cy + 25 * ss), fill=(242, 169, 0) if pat[j] else LGREY, outline=GREY, width=3 * ss)   # 3 回目の確認役：ボタンの色（だいだいに近い黄）と合わせる
        _cache[key] = D.card(1110, 172, draw=dr)[0]
    return _cache[key]


def palm_sprite():
    """04-05：手のひらの形（白い線。字なし）"""
    key = ("palm",)
    if key not in _cache:
        S = 2; W_, H_ = 260 * S, 300 * S
        im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        wcol = (22, 38, 74, 255); lw = 7 * S       # 下書きの点検：白い線は白い床で見えなかった → 紺の線に白いふち
        d.rounded_rectangle((60 * S, 120 * S, 200 * S, 280 * S), 50 * S, outline=wcol, width=lw)
        for k, (x, h) in enumerate(((78, 90), (110, 110), (142, 105), (174, 85))):
            d.rounded_rectangle(((x - 14) * S, (130 - h) * S, (x + 14) * S, 150 * S), 14 * S, outline=wcol, width=lw)
        d.rounded_rectangle((18 * S, 160 * S, 70 * S, 210 * S), 24 * S, outline=wcol, width=lw)
        from PIL import ImageFilter
        al = im.getchannel("A").filter(ImageFilter.MaxFilter(9)); halo = Image.new("RGBA", im.size, (255, 255, 255, 0)); halo.putalpha(al.point(lambda v: int(v * 0.9)))
        halo.alpha_composite(im); im = halo
        _cache[key] = im.resize((W_ // S, H_ // S), Image.LANCZOS)
    return _cache[key]


def sizefig_sprite(t, p):
    """04-07〜04-10：左に昔のスイッチ（橙の筒）、右に今のスイッチ（青緑の輪）。小さくなる → ゴマ → 筒が富士山より高く伸びる"""
    W_, H_ = 1120, 430; S = 2
    im = Image.new("RGBA", (W_ * S, H_ * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, x0 in enumerate((0, W_ // 2 + 10)):
        d.rounded_rectangle((x0 * S, 0, (x0 + W_ // 2 - 10) * S, H_ * S), 28 * S, fill=(250, 251, 253, 245))
    f = D.font(40 * S); fs = D.font(34 * S)
    D.ctext(d, (W_ // 4 * S, 40 * S), "昔のスイッチ", f, ORANGE); D.ctext(d, ((W_ * 3 // 4 + 5) * S, 40 * S), "今のスイッチ", f, TEAL_D)
    # 左：筒（富士山の線と一緒に伸びる）
    gx = W_ // 4; gy = H_ - 30
    tall = 0.0 if t < p["t_tall"] else min(1.0, (t - p["t_tall"]) / 1.4)
    th = 130 + 220 * tall; tw = 46 - 16 * tall
    if t >= p["t_tall"]:                                                       # 富士山（v1 のコメント 214.4 秒「富士山の絵が分かりにくい」：線だけ → 青い山の形に白い雪と名前）
        fx = gx + 120; fh = 270; bw = 150; tw_ = 34
        d.polygon([((fx - bw) * S, gy * S), ((fx - tw_) * S, (gy - fh) * S), ((fx + tw_) * S, (gy - fh) * S), ((fx + bw) * S, gy * S)], fill=(84, 120, 178))
        sh = 80; sx = tw_ + (bw - tw_) * sh / fh                               # 雪：上から 80 のところまで、ぎざぎざに
        pts = [((fx - tw_) * S, (gy - fh) * S), ((fx + tw_) * S, (gy - fh) * S), ((fx + sx) * S, (gy - fh + sh) * S)]
        for k_ in range(5):
            xx = fx + sx - (2 * sx) * (k_ + 1) / 6; yy = gy - fh + (sh - 26 if k_ % 2 == 0 else sh + 4)
            pts.append((xx * S, yy * S))
        pts.append(((fx - sx) * S, (gy - fh + sh) * S))
        d.polygon(pts, fill=(255, 255, 255))

    d.rounded_rectangle(((gx - tw / 2) * S, (gy - th) * S, (gx + tw / 2) * S, gy * S), int(tw / 2 * S), fill=(255, 214, 170), outline=ORANGE, width=5 * S)
    d.rectangle(((gx - tw / 2 - 6) * S, (gy - 18) * S, (gx + tw / 2 + 6) * S, gy * S), fill=(40, 44, 52))
    # 右：今のスイッチ（輪と点）→ 小さくなる → ゴマ 1 つぶ
    rx, ry = W_ * 3 // 4 + 5, H_ // 2 + 30
    sh = 1.0 if t < p["t_small"] else max(0.12, 1.0 - (t - p["t_small"]) / 0.8 * 0.88)
    rr = 90 * sh
    d.ellipse(((rx - rr) * S, (ry - rr) * S, (rx + rr) * S, (ry + rr) * S), outline=TEAL, width=6 * S)
    if t < p["t_goma"]:
        dr_ = max(3, 18 * sh); d.ellipse(((rx - dr_) * S, (ry - dr_) * S, (rx + dr_) * S, (ry + dr_) * S), fill=TEAL)
    else:                                                                      # ゴマ 1 つぶ（しずくの形）
        g = 2.6                                                                # v1 の確認役：幅 390px で 3px ほどしかなかった → 2.6 倍
        d.ellipse(((rx - 12 * g) * S, (ry - 8 * g) * S, (rx + 12 * g) * S, (ry + 13 * g) * S), fill=(245, 236, 210), outline=(150, 130, 90), width=3 * S)
        d.polygon([((rx - 11 * g) * S, (ry - 3 * g) * S), (rx * S, (ry - 21 * g) * S), ((rx + 11 * g) * S, (ry - 3 * g) * S)], fill=(245, 236, 210))
    im = im.resize((W_, H_), Image.LANCZOS)
    return im


def ratio_sprite(t, rows):
    """05-03〜05-05：「今のスイッチ 1 個 → 昔のスイッチ 1 本」の表（言った所まで行を足す）"""
    n = sum(1 for r in rows if t >= r[0])
    key = ("ratio", n)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(36 * ss)
            for k in range(n):
                _, a, b = rows[k]; y = (40 + k * 52) * ss
                D.ctext(d, (W_ * 0.23, y), "今 " + a, f, TEAL_D); D.ctext(d, (W_ * 0.50, y), "→", f, NAVY); D.ctext(d, (W_ * 0.77, y), "昔 " + b, f, ORANGE)   # 下書きの点検：560 幅では「今 100 個→昔 100 本」の矢印がくっついた
        _cache[key] = D.card(440, 28 + 52 * max(1, n), draw=dr)[0]
    return _cache[key]


def neq_sprite(t, p):
    """05-06：昔のスイッチを並べても（左）、スマホ（右）と同じことはできない（≠）"""
    key = ("neq", t >= p["t_x"])
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            for k in range(5):                                          # 左：昔のスイッチの列（橙の筒）
                x = (60 + k * 46) * ss; y = 150 * ss
                d.rounded_rectangle((x - 14 * ss, y - 70 * ss, x + 14 * ss, y), 14 * ss, fill=(255, 214, 170), outline=ORANGE, width=3 * ss)
            px = W_ - 150 * ss                                           # 右：スマホ（角の丸い黒い板。字なし）
            d.rounded_rectangle((px - 50 * ss, 40 * ss, px + 50 * ss, 210 * ss), 18 * ss, fill=(30, 34, 40))
            d.rounded_rectangle((px - 42 * ss, 50 * ss, px + 42 * ss, 200 * ss), 12 * ss, fill=(120, 170, 230))
            f = D.font(110 * ss); D.ctext(d, (W_ / 2 + 10 * ss, 120 * ss), "≠" if key[1] else "？", f, RED if key[1] else NAVY)
        _cache[key] = D.card(640, 250, draw=dr)[0]
    return _cache[key]


def same_sprite(t, p):
    """03-13：80 年前のコンピューター（左：橙の筒の棚）＝ 今のスマホ（右）。言った所まで出す"""
    key = ("same", t >= p["t_now"], t >= p["t_eq"])
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(34 * ss)
            d.rounded_rectangle((40 * ss, 40 * ss, 250 * ss, 190 * ss), 10 * ss, fill=(40, 44, 52))
            for r in range(3):
                for k in range(6):
                    x = (62 + k * 32) * ss; y = (60 + r * 44) * ss
                    d.rounded_rectangle((x - 9 * ss, y, x + 9 * ss, y + 34 * ss), 9 * ss, fill=(255, 190, 120))
            D.ctext(d, (145 * ss, 222 * ss), "80 年前の機械", f, ORANGE)
            if key[1]:
                px = W_ - 140 * ss
                d.rounded_rectangle((px - 50 * ss, 36 * ss, px + 50 * ss, 196 * ss), 18 * ss, fill=(30, 34, 40))
                d.rounded_rectangle((px - 42 * ss, 46 * ss, px + 42 * ss, 186 * ss), 12 * ss, fill=(120, 170, 230))
                D.ctext(d, (px, 222 * ss), "今のスマホ", f, TEAL_D)
            if key[2]: D.ctext(d, (W_ / 2, 115 * ss), "＝", D.font(100 * ss), NAVY)
        _cache[key] = D.card(720, 250, draw=dr)[0]      # v1 のコメント（168 秒「イコールが重なってる」）：560 では「＝」が機械とスマホの絵に重なった → 720
    return _cache[key]


def clocks_sprite(t, p):
    """07-07：左「人の手 20 時間ほど」右「この機械 30 秒ほど」"""
    key = ("clk", t >= p["t2"])
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(44 * ss); fn = D.font(60 * ss)
            for k, (x, lab, val, col) in enumerate(((W_ * 0.25, "人の手", "20 時間ほど", NAVY), (W_ * 0.75, "この機械", "30 秒ほど", ORANGE))):
                if k == 1 and not key[1]: continue
                cx, cy = x, 95 * ss; r = 50 * ss
                d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=7 * ss)
                d.line((cx, cy, cx, cy - r * 0.7), fill=col, width=6 * ss); d.line((cx, cy, cx + r * 0.5, cy + r * 0.2), fill=col, width=6 * ss)
                D.ctext(d, (cx, 185 * ss), lab, f, NAVY); D.ctext(d, (cx, 245 * ss), val, fn, col)
        _cache[key] = D.card(820, 290, draw=dr)[0]
    return _cache[key]


def ff_sprite():
    key = ("ff",)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            cy = H_ / 2
            for k in range(2):
                x = (34 + k * 38) * ss
                d.polygon([(x, cy - 24 * ss), (x + 34 * ss, cy), (x, cy + 24 * ss)], fill=NAVY)
            d.text((120 * ss, cy), "早送り", font=D.font(44 * ss), fill=NAVY, anchor="lm")
        _cache[key] = D.card(270, 80, draw=dr)[0]
    return _cache[key]


def memo_sprite(t):
    """3章：左上の表「広さ／重さ／電気」。言う時に 1 行ずつ足し、08-13 では言う順に行を黄色にする"""
    rows = [("広さ", wp("08-04", "広さ") - 0.1, "教室 2 つ半", PL.T_CLS[1]),
            ("重さ", wp("08-06", "重さ") - 0.1, "約 30 トン", wp("08-07", "約30トン") - 0.1),
            ("電気", wp("08-11", "電気") - 0.1, "150 キロワット", PL.T_ELEC)]
    st = tuple((t >= a, t >= b, PL.T_BIG[k] <= t < (PL.T_BIG[k + 1] if k < 2 else PL.T_ONE)) for k, (_, a, _, b) in enumerate(rows))
    key = ("memo", st)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(44 * ss); fv = D.font(48 * ss)
            for k, (lab, _, val, _) in enumerate(rows):
                sh, sv, hi = st[k]
                if not sh: continue
                y = (52 + k * 74) * ss
                if hi: d.rounded_rectangle((10 * ss, y - 34 * ss, W_ - 10 * ss, y + 34 * ss), 18 * ss, fill=YEL)
                d.text((28 * ss, y), lab, font=f, fill=NAVY, anchor="lm")
                if sv: d.text((140 * ss, y), val, font=fv, fill=(200, 90, 0) if not hi else NAVY, anchor="lm")
        _cache[key] = D.card(560, 30 + 74 * sum(1 for x in st if x[0]), draw=dr)[0]   # 試しの絵：470 では「150 キロワット」がはみ出した・空の行が大きい
    return _cache[key]


def elephant(d, cx, cy, sc, col):
    """ゾウの形（横向き）：体・頭・耳・鼻・足 4 本"""
    E_ = lambda x0, y0, x1, y1: d.ellipse((cx + x0 * sc, cy + y0 * sc, cx + x1 * sc, cy + y1 * sc), fill=col)
    E_(-44, -30, 30, 22)                                         # 体
    for x in (-38, -20, 4, 20): d.rounded_rectangle((cx + x * sc, cy + 6 * sc, cx + (x + 13) * sc, cy + 44 * sc), 4 * sc, fill=col)   # 足
    E_(18, -40, 56, -2)                                          # 頭
    d.line((cx + 50 * sc, cy - 14 * sc, cx + 60 * sc, cy + 10 * sc, cx + 54 * sc, cy + 30 * sc), fill=col, width=int(9 * sc), joint="curve")   # 鼻
    E_(10, -36, 34, -2)                                          # 耳（体の色より少し明るく見えるよう、ふちだけ白い線）
    d.arc((cx + 10 * sc, cy - 36 * sc, cx + 34 * sc, cy - 2 * sc), 0, 360, fill=(255, 255, 255), width=max(1, int(2 * sc)))
    d.ellipse((cx + 40 * sc, cy - 28 * sc, cx + 45 * sc, cy - 23 * sc), fill=(255, 255, 255))   # 目
    d.line((cx - 44 * sc, cy - 8 * sc, cx - 54 * sc, cy + 8 * sc), fill=col, width=int(4 * sc))   # しっぽ


def elephants_sprite(t):
    """08-07：「約 30 トン」＝ ゾウ 5 頭（1 頭ずつ足す）"""
    n = sum(1 for k in range(5) if t >= PL.T_ELE0 + 0.25 * k)
    key = ("ele", n)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            D.ctext(d, (150 * ss, 80 * ss), "約 30 トン", D.font(50 * ss), (200, 90, 0))
            D.ctext(d, (150 * ss, 152 * ss), "この機械", D.font(46 * ss), NAVY)   # 0.8 倍にしたので、小さい字を大きく（720 の画面で 35 以上）
            D.ctext(d, (310 * ss, 100 * ss), "＝", D.font(64 * ss), NAVY)
            for k in range(n): elephant(d, (420 + k * 125) * ss, 92 * ss, 1.05 * ss, (120, 128, 140))
            if n == 5: D.ctext(d, (670 * ss, 180 * ss), "ゾウ 5 頭分", D.font(46 * ss), NAVY)
        _cache[key] = D.card(390 + 125 * max(n, 0) + (40 if n else 0), 215, draw=dr)[0]   # 試しの絵：930 では「約 30 トン」が左にはみ出した。確認役：空の右半分 → ゾウの数で幅をのばす
    return _cache[key]


def house(d, cx, cy, sc):
    d.polygon([(cx - 20 * sc, cy - 4 * sc), (cx, cy - 22 * sc), (cx + 20 * sc, cy - 4 * sc)], fill=(200, 70, 60))   # 屋根
    d.rectangle((cx - 15 * sc, cy - 4 * sc, cx + 15 * sc, cy + 18 * sc), fill=(235, 226, 210))
    d.rectangle((cx - 6 * sc, cy + 1 * sc, cx + 5 * sc, cy + 10 * sc), fill=YEL)                                     # 明かりのついた窓


def houses_sprite(t, n=None, big=False):
    """08-12：家 50 軒（10 × 5）。1.2 秒で左上から順に。5章 14-06 は n を渡す（同じ絵をもう一度）"""
    if n is None: n = min(50, int(max(0.0, t - PL.T_HOUSE0) / 1.2 * 50) + 1)
    key = ("house", n, big)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            for k in range(n):
                i, j = k % 10, k // 10
                house(d, (60 + i * 58) * ss, (52 + j * 48) * ss, 1.0 * ss)
            if n == 50: D.ctext(d, (330 * ss, 300 * ss), "家 約 50 軒分", D.font((64 if big else 58) * ss), NAVY)   # 0.62 倍にしたので大きく（720 の画面で 35 以上）
        _cache[key] = D.card(660, 350, draw=dr)[0]
    return _cache[key]


def divide_parts(t):
    """09-02〜09-06：わり算の図（約 190 億個 ÷ 約 1 万 7 千本 ＝ ？ → 約 109 万台）。答えは言う時まで出さない"""
    out = []
    if t >= PL.T_190B: out.append(tag_sprite("約 190 億個", 54, YEL))
    if t >= PL.T_17KB: out.append(("÷",)); out.append(tag_sprite("約 1 万 7 千本", 54, ORANGE, WHITE))
    if t >= PL.T_EQ:
        out.append(("＝",)); out.append(tag_sprite("約 109 万台", 60, RED, WHITE) if t >= PL.T_109 else tag_sprite("？", 60, WHITE))
    return out


def heat_layer(t, size, avoid):
    """08-08〜08-10：暑さのゆらゆら（橙のうすい波線が上へのぼる）。まるロボの体と、左上の表・右上の札にはかけない"""
    lay = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(7):
        x0 = 680 + k * 85; ph = (t * 0.6 + k * 0.37) % 1.0   # tag_overlap_check：左上の表にかかった → 620 から
        y0 = 520 - ph * 300; a = int(150 * math.sin(math.pi * ph))
        pts = [(x0 + 12 * math.sin((y0 - yy) / 18.0 + k), yy) for yy in range(int(y0), int(y0) - 120, -6)]
        if avoid and any(math.hypot(px - avoid[0], py - avoid[1]) < avoid[2] for px, py in pts): continue
        if any(py < 175 for px, py in pts): continue
        d.line(pts, fill=(255, 140, 40, a), width=7, joint="curve")
    return lay


def _dashed(d, pts, col, w_=5, dash=16, gap=10):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L / (dash + gap)))
        for k in range(n):
            a = k * (dash + gap) / L; b = min(1.0, (k * (dash + gap) + dash) / L)
            d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=col, width=w_)


# ---------------------------------------------------------------- 4章の部品
C4_LABEL = {10: ("10 台", "17 万"), 100: ("100 台", "170 万"), 1000: ("1,000 台", "1,700 万"), 10000: ("1 万台", "約 1.7 億"),
            100000: ("10 万台", "約 17 億"), 1090000: ("109 万台", "約 190 億")}


def dome(d, cx, cy, r, col=(255, 255, 255), half=False):
    """東京ドームの絵（白いふくらんだ屋根と、下の台）。half：左半分だけ"""
    box = (cx - r, cy - r * 0.55, cx + r, cy + r * 0.55)
    if half:                                   # 左半分（屋根の左 1/4 円と、台の左半分）
        d.pieslice(box, 180, 270, fill=col); d.rectangle((cx - r, cy, cx, cy + r * 0.28), fill=(170, 180, 192))
    else:
        d.pieslice(box, 180, 360, fill=col); d.rectangle((cx - r, cy, cx + r, cy + r * 0.28), fill=(170, 180, 192))
    for k in (-0.5, 0.0, 0.5):
        x_ = cx + k * r
        if half and x_ > cx: continue
        d.line((x_, cy - r * 0.52 * math.sqrt(max(0, 1 - k * k)), x_, cy), fill=(190, 200, 212), width=2)


def domes_sprite(t, p):
    """10-08：東京ドームの絵が 1 つずつ（3 つ半）。下に「東京ドーム 3 つ半」"""
    n = min(4, int(max(0.0, t - PL.T_DOME) / 0.2) + 1); full = t >= p["t_half"]
    key = ("dome", n, full)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            for k in range(n):
                dome(d, (60 + k * 100) * ss, 70 * ss, 44 * ss, col=(150, 170, 196), half=(k == 3))   # 白い札の上なので、屋根は青みの灰色
            if full: D.ctext(d, (W_ / 2, 150 * ss), "東京ドーム 3 つ半", D.font(46 * ss), NAVY)
        _cache[key] = D.card(420, 190, draw=dr)[0]
    return _cache[key]


def skytree(d, cx, by, h, col=(70, 90, 120)):
    """スカイツリーの形（細い塔。展望台 2 つ）。by：下のはし"""
    w0 = h * 0.12
    d.polygon([(cx - w0 / 2, by), (cx + w0 / 2, by), (cx + h * 0.012, by - h), (cx - h * 0.012, by - h)], fill=col)
    for z, w in ((0.55, 0.11), (0.72, 0.07)):
        y_ = by - h * z; d.rectangle((cx - h * w / 2, y_ - h * 0.025, cx + h * w / 2, y_ + h * 0.025), fill=col)


def skytree_sprite(t, p):
    """12-08：左にスカイツリーの絵、右に「スカイツリーの鉄」と「× 約 800」（確認役：字の並ぶ順が分かりにくく、塔の名前が小さかった → 1 行で読める順に）"""
    key = ("sky", t >= p["t_x"])
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            skytree(d, 60 * ss, 215 * ss, 190 * ss)
            d.text((120 * ss, 80 * ss), "スカイツリーの鉄", font=D.font(44 * ss), fill=NAVY, anchor="lm")
            if key[1]: d.text((120 * ss, 160 * ss), "× 約 800", font=D.font(64 * ss), fill=D.ORANGE, anchor="lm")
        _cache[key] = D.card(520, 240, draw=dr)[0]
    return _cache[key]


def walker_layer(t, p, size, where):
    """12-04：四角の下の辺を、歩く人の点が左から右へ。時計の札「歩いて 3 時間近く」"""
    lay = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    q0, q1 = where("sq0", t), where("sq1", t)
    if q0 is None or q1 is None: return lay
    u = min(1.0, max(0.0, (t - p["t0"]) / max(0.1, p["t1"] - p["t0"])))
    x, y = q0[0] + (q1[0] - q0[0]) * u, q0[1] + (q1[1] - q0[1]) * u
    d.line((q0[0], q0[1], x, y), fill=(255, 201, 40, 255), width=8)
    d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=(226, 58, 48, 255), outline=(255, 255, 255, 255), width=5)   # 確認役：390px で 4px → 大きく
    d.ellipse((x - 6, y - 15, x + 6, y - 3), fill=(255, 255, 255, 255)); d.line((x, y - 3, x, y + 9), fill=(255, 255, 255, 255), width=4)   # 人の形（頭と体）
    return lay


def clock_sprite(on):
    key = ("clk1", on)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            cx, cy, r = 70 * ss, H_ / 2, 40 * ss
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=NAVY, width=6 * ss)
            d.line((cx, cy, cx, cy - r * 0.7), fill=NAVY, width=5 * ss); d.line((cx, cy, cx + r * 0.55, cy + r * 0.25), fill=NAVY, width=5 * ss)
            d.text((130 * ss, cy), "歩いて" + (" 3 時間近く" if on else ""), font=D.font(46 * ss), fill=NAVY, anchor="lm")
        _cache[key] = D.card(560, 110, draw=dr)[0]   # 下書きの一覧：470 では「近く」が切れた
    return _cache[key]


def _arrow2(d, a, b, col, w_=6):
    """両はしに矢じりのある線（寸法）"""
    d.line((a[0], a[1], b[0], b[1]), fill=col, width=w_)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for (x, y), s_ in ((b, 1), (a, -1)):
        ux, uy = math.cos(ang) * s_, math.sin(ang) * s_
        d.polygon([(x, y), (x - 22 * ux + 11 * uy, y - 22 * uy - 11 * ux), (x - 22 * ux - 11 * uy, y - 22 * uy + 11 * ux)], fill=col)


# ---------------------------------------------------------------- 5章の部品（絵コンテ表 ../絵コンテ_5章.md）
import jp5 as J5
JP_CITY = None


def jp_city(nm):
    global JP_CITY
    if JP_CITY is None:
        import json as _js
        JP_CITY = _js.load(open(os.path.join(TEX20, "jp_lights.json")))["cities"]
    return JP_CITY[nm]


def building(d, cx, cy, sc):
    """会社（ビル）：灰色の四角に、明かりのついた窓"""
    d.rectangle((cx - 12 * sc, cy - 26 * sc, cx + 12 * sc, cy + 18 * sc), fill=(120, 140, 170))
    for i in range(3):
        for j in range(4):
            d.rectangle((cx + (-8 + i * 6) * sc, cy + (-21 + j * 9) * sc, cx + (-5 + i * 6) * sc, cy + (-16 + j * 9) * sc), fill=YEL)


def factory(d, cx, cy, sc):
    """工場：のこぎり屋根と、えんとつ"""
    d.rectangle((cx + 8 * sc, cy - 28 * sc, cx + 14 * sc, cy - 2 * sc), fill=(150, 150, 160))
    d.polygon([(cx - 22 * sc, cy - 2 * sc), (cx - 22 * sc, cy - 14 * sc), (cx - 8 * sc, cy - 2 * sc), (cx - 8 * sc, cy - 14 * sc), (cx + 6 * sc, cy - 2 * sc), (cx + 22 * sc, cy - 2 * sc)], fill=(170, 175, 185))
    d.rectangle((cx - 22 * sc, cy - 2 * sc, cx + 22 * sc, cy + 16 * sc), fill=(200, 205, 212))
    d.rectangle((cx - 4 * sc, cy + 4 * sc, cx + 4 * sc, cy + 16 * sc), fill=YEL)


def icon_sprite(kind):
    key = ("icon5", kind)
    if key not in _cache:
        im = Image.new("RGBA", (140, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((10, 10, 130, 130), fill=(255, 255, 255, 235))
        {"house": house, "bldg": building, "factory": factory}[kind](d, 70, 74, 2.0)
        _cache[key] = im
    return _cache[key]


def cal_sprite(year, day, sun):
    """日めくり：上の赤い帯に年、まん中に月と日。「暑かった」で右上に太陽"""
    key = ("cal", year, day, sun)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            d.rectangle((0, 0, W_, 80 * ss), fill=RED)
            if year: D.ctext(d, (W_ / 2, 40 * ss), "2025 年", D.font(48 * ss), WHITE)
            if day: D.ctext(d, (W_ / 2, 175 * ss), day, D.font((110 if day == "夏" else 70) * ss), NAVY)
            if sun:
                cx, cy, r = W_ - 44 * ss, 40 * ss, 30 * ss   # 確認役：太陽が小さい → 大きく
                for k in range(8):
                    a_ = k * math.pi / 4; d.line((cx + 1.3 * r * math.cos(a_), cy + 1.3 * r * math.sin(a_), cx + 1.8 * r * math.cos(a_), cy + 1.8 * r * math.sin(a_)), fill=YEL, width=5 * ss)
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YEL)
        _cache[key] = D.card(330, 270, draw=dr)[0]
    return _cache[key]


def clock5_sprite(h_ang, m_ang, sector):
    """時計：sector（2 時〜3 時の所を黄色く）。角度は 12 時から右回りの度"""
    key = ("clk5", round(h_ang), round(m_ang / 6), sector)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            cx, cy, r = W_ / 2, H_ / 2, 112 * ss
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 250, 252), outline=NAVY, width=8 * ss)
            if sector: d.pieslice((cx - r + 8 * ss, cy - r + 8 * ss, cx + r - 8 * ss, cy + r - 8 * ss), -90 + 60, -90 + 90, fill=YEL)
            for k in range(12):
                a_ = math.radians(k * 30 - 90); d.line((cx + 0.82 * r * math.cos(a_), cy + 0.82 * r * math.sin(a_), cx + 0.94 * r * math.cos(a_), cy + 0.94 * r * math.sin(a_)), fill=NAVY, width=5 * ss)
            for ang, L, wd in ((h_ang, 0.5, 10), (m_ang, 0.78, 6)):
                a_ = math.radians(ang - 90); d.line((cx, cy, cx + L * r * math.cos(a_), cy + L * r * math.sin(a_)), fill=NAVY, width=wd * ss)
            d.ellipse((cx - 9 * ss, cy - 9 * ss, cx + 9 * ss, cy + 9 * ss), fill=NAVY)
        _cache[key] = D.card(270, 270, draw=dr)[0]
    return _cache[key]


def compare_sprite(n_rows, eq):
    """14-12：2 本の帯でくらべる（上：昔の機械 109 万台・下：2025 年 8 月 5 日の日本中）。長さは 1.6 と 1.626。
    確認役：帯が両方とも札の幅いっぱいで「同じくらい」が図にならない・下半分が 1 秒空の札 → 帯は札の 7 割、終わりに点線。札は帯の数だけの高さ"""
    key = ("cmp5", n_rows, eq)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f1 = D.font(44 * ss); f2 = D.font(46 * ss); L = 600 * ss; x0 = 40 * ss
            rows = [("昔の機械 109 万台", "約 1 億 6 千万 キロワット", ORANGE, 1.60), ("2025 年 8 月 5 日 午後 2〜3 時の日本中", "1 億 6,260 万 キロワット", YEL, 1.626)]
            for i, (lab, val, col, v) in enumerate(rows[:n_rows]):
                y = (30 + i * 160) * ss
                d.text((x0, y), lab, font=f1, fill=NAVY)
                d.rounded_rectangle((x0, y + 60 * ss, x0 + L * v / 1.626, y + 124 * ss), 14 * ss, fill=col)
                d.text((x0 + 20 * ss, y + 92 * ss), val, font=f2, fill=NAVY, anchor="lm")
            if n_rows == 2:
                xe = x0 + L
                for i in range(2):                                   # 帯の終わりの所だけに点線（見出しの字にかけない）
                    yy = (30 + i * 160 + 52) * ss
                    while yy < (30 + i * 160 + 132) * ss: d.line((xe + 8 * ss, yy, xe + 8 * ss, yy + 12 * ss), fill=RED, width=5 * ss); yy += 22 * ss
        _cache[key] = D.card(880, 345 if n_rows == 2 else 185, draw=dr)[0]
    return _cache[key]


def phone5_sprite():
    key = ("phone5",)
    if key not in _cache:
        im = Image.new("RGBA", (150, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((10, 10, 140, 250), 22, fill=(30, 34, 42)); d.rounded_rectangle((20, 28, 130, 228), 10, fill=(47, 200, 186))
        for i in range(3):                                   # 2 回目の確認役：緑の四角だけではスマホに見えない → 画面にアイコン
            for j in range(4):
                x_, y_ = 32 + i * 33, 44 + j * 38; d.rounded_rectangle((x_, y_, x_ + 22, y_ + 22), 6, fill=(255, 255, 255) if (i + j) % 3 else YEL)
        d.ellipse((66, 232, 84, 248), outline=(120, 126, 136), width=3)
        _cache[key] = im
    return _cache[key]


# ---------------------------------------------------------------- 6章の部品（絵コンテ表 ../絵コンテ_6章.md）
BLUE6 = (60, 120, 230)                                           # 「遠い」（新しい色。熱い＝赤・切れる＝灰）
R6 = (("切れる", GREY), ("遠い", BLUE6), ("熱い", RED))
def reasons_sprite(n, hi):
    """左の「わけ」の札：見出しと ①②③。n 行まで言葉が入る（ほかは「？」）。hi＝いま言っている行（光らせる）"""
    key = ("reasons", n, hi)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            D.ctext(d, (W_ / 2, 46 * ss), "わけ", D.font(46 * ss), NAVY)
            for i in range(3):
                y = (118 + i * 84) * ss
                d.ellipse((26 * ss, y - 28 * ss, 82 * ss, y + 28 * ss), fill=NAVY); D.ctext(d, (54 * ss, y), str(i + 1), D.font(38 * ss), WHITE)
                if i < n:
                    tx, col = R6[i]
                    if hi == i: d.rounded_rectangle((96 * ss, y - 36 * ss, 300 * ss, y + 36 * ss), 18 * ss, fill=YEL)
                    d.rounded_rectangle((104 * ss, y - 30 * ss, 292 * ss, y + 30 * ss), 15 * ss, fill=col)
                    D.ctext(d, (198 * ss, y), tx, D.font(44 * ss), WHITE)
                else:
                    D.ctext(d, (198 * ss, y), "？", D.font(44 * ss), (150, 158, 170))
        _cache[key] = D.card(320, 350, draw=dr)[0]
    return _cache[key]


def _homog(src, dst):
    """4 点の対応から射影の行列（3×3）。src・dst は [(x, y)] × 4"""
    import numpy as np
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, Vt = np.linalg.svd(np.array(A, float)); H = Vt[-1].reshape(3, 3)
    return H / H[2, 2]


def _sq_map(where, t):
    """四角の (u, v)（0〜1。u＝左→右、v＝下→上）を画面の場所へ。四角の角 sq0（左下）・sq1（右下）・sq2（右上）・sq3（左上）"""
    qs = [where("sq%d" % i, t) for i in range(4)]
    if any(q is None for q in qs): return None
    H = _homog([(0, 0), (1, 0), (1, 1), (0, 1)], [(q[0], q[1]) for q in qs])
    def fn(u, v):
        x, y, w_ = H[0, 0] * u + H[0, 1] * v + H[0, 2], H[1, 0] * u + H[1, 1] * v + H[1, 2], H[2, 0] * u + H[2, 1] * v + H[2, 2]
        return x / w_, y / w_
    return fn


def sky_dots(t0, rate, seed=16):
    """16-06〜：切れる所の一覧 [(時刻, u, v)]（でたらめな場所・でたらめな間。平均 rate か所／秒）"""
    key = ("skydots", t0, rate)
    if key not in _cache:
        rr = random.Random(seed); L = []; t_ = t0
        while t_ < t0 + 20.0:
            L.append((t_, 0.04 + 0.92 * rr.random(), 0.04 + 0.92 * rr.random())); t_ += rr.expovariate(rate)
        _cache[key] = L
    return _cache[key]


def clock6_sprite(ang):
    """16-07：秒の針のある時計（目もり 60）"""
    key = ("clk6", round(ang, 1))
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            cx, cy, r = W_ / 2, H_ / 2, 88 * ss
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE, outline=NAVY, width=7 * ss)
            for k in range(60):
                a_ = math.radians(k * 6); r0 = r * (0.80 if k % 5 == 0 else 0.88)
                d.line((cx + r0 * math.sin(a_), cy - r0 * math.cos(a_), cx + r * 0.95 * math.sin(a_), cy - r * 0.95 * math.cos(a_)), fill=NAVY, width=(5 if k % 5 == 0 else 2) * ss)
            a_ = math.radians(ang)
            d.line((cx, cy, cx + r * 0.78 * math.sin(a_), cy - r * 0.78 * math.cos(a_)), fill=RED, width=6 * ss)
            d.ellipse((cx - 9 * ss, cy - 9 * ss, cx + 9 * ss, cy + 9 * ss), fill=RED)
        _cache[key] = D.card(220, 220, draw=dr)[0]
    return _cache[key]


def stove_sprite():
    """18-04：ストーブ（字なし）。赤く光る筒と、上の熱"""
    key = ("stove",)
    if key not in _cache:
        im = Image.new("RGBA", (200, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((40, 60, 160, 215), 16, fill=(70, 76, 88)); d.rectangle((30, 205, 170, 222), fill=(50, 54, 62))
        for k in range(3): d.rounded_rectangle((58, 82 + k * 40, 142, 110 + k * 40), 8, fill=(255, 90 - 20 * k, 40))
        for k in range(3):
            pts = [(70 + k * 30 + 8 * math.sin(yy / 9.0 + k), yy) for yy in range(52, 6, -4)]
            d.line(pts, fill=(255, 140, 40), width=6, joint="curve")
        _cache[key] = im
    return _cache[key]


def cmp17_sprite(t, p, t0):
    """17-10：左「大きなスマホ」（合図 1 回：角から角へ点が 1 回）・右「今のスマホ」（光の点がちかちか、数が上がる）"""
    W_, H_ = 1000, 330
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); f = D.font(42); f2 = D.font(52)
    for j in range(2):                                           # 試しの絵：D.card は影のふちの分だけ下にずれ、見出しが白い札の外に出た → じかに角の丸い四角
        cx = 250 + j * 500; d.rounded_rectangle((cx - 220, 0, cx + 220, 322), 26, fill=WHITE)
    D.ctext(d, (250, 44), "大きなスマホ", f, NAVY)
    x0, y0, x1, y1 = 165, 80, 335, 250
    d.rectangle((x0, y0, x1, y1), fill=(255, 154, 60), outline=NAVY, width=4)
    u = min(1.0, max(0.0, (t - t0) / 5.5)); _dashed(d, [(x0, y1), (x1, y0)], NAVY, 4, 12, 8)
    px, py = x0 + (x1 - x0) * u, y1 + (y0 - y1) * u; d.ellipse((px - 13, py - 13, px + 13, py + 13), fill=YEL, outline=NAVY, width=3)
    D.ctext(d, (250, 288), "合図 1 回", f2, NAVY)
    D.ctext(d, (750, 44), "今のスマホ", f, NAVY)
    ph = phone5_sprite().resize((96, 166)); im.alpha_composite(ph, (750 - 48, 78))
    rr = random.Random(int(t * 24))
    for k in range(9):
        qx, qy = 750 - 32 + rr.random() * 64, 100 + rr.random() * 110
        d.ellipse((qx - 6, qy - 6, qx + 6, qy + 6), fill=YEL)
    if t >= p["t_n"]: D.ctext(d, (750, 288), "何十万 回", f2, RED)
    elif t >= p["t_s"]: D.ctext(d, (750, 288), "{:,} 回".format(int(min(1.0, (t - p["t_s"]) / max(0.1, p["t_n"] - p["t_s"])) ** 2 * 280000)), f2, NAVY)   # 確認役：「何十万回」と言う前から大きな数が見えた → 「その間に」から数えはじめる
    else: D.ctext(d, (750, 288), "？ 回", f2, NAVY)
    return im


# ---------------------------------------------------------------- 7章の部品（絵コンテ表 ../絵コンテ_7章.md）
R7 = (("遠い", BLUE6, "近い"), ("熱い", RED, "熱も少ない"), ("切れる", NAVY, "ほとんど切れない"))   # 確認役 v8 の 18：言う順（遠い・熱い・切れる）に上から並べる。「切れる」の灰色は消えた札に見えた → 紺。裏返すと青緑（今のスイッチの色）
def flip7_row(i, flipped):
    """左の札 1 行。裏返すと「元の言葉（線で消す）→ 新しい言葉（青緑）」を 1 行で（確認役 v8 の 18：消した元の字が 390px で 5px → 同じ大きさの字で）"""
    key = ("flip7", i, flipped)
    if key not in _cache:
        old, col, new = R7[i]
        if not flipped:
            _cache[key] = tag_sprite(old, 64, col, WHITE)
        else:
            fs = 52
            def dr(d, W_, H_, ss, img):
                f1 = D.font(fs * ss); cy = H_ / 2
                bo = d.textbbox((0, 0), old, font=f1); wo = bo[2] - bo[0]
                bn = d.textbbox((0, 0), new, font=f1); wn = bn[2] - bn[0]
                x = 22 * ss
                d.text((x - bo[0], cy - (bo[3] + bo[1]) / 2), old, font=f1, fill=col)
                d.line((x - 4 * ss, cy + 2 * ss, x + wo + 4 * ss, cy + 2 * ss), fill=col, width=5 * ss)
                x += wo + 14 * ss
                d.polygon([(x, cy - 13 * ss), (x, cy + 13 * ss), (x + 22 * ss, cy)], fill=NAVY)
                x += 36 * ss
                d.rounded_rectangle((x, cy - 40 * ss, x + wn + 44 * ss, cy + 40 * ss), 40 * ss, fill=(18, 150, 140))
                d.text((x + 22 * ss - bn[0], cy - (bn[3] + bn[1]) / 2), new, font=f1, fill=WHITE)
            f_ = D.font(fs); wo_ = f_.getlength(old); wn_ = f_.getlength(new)
            _cache[key] = D.card(int(22 + wo_ + 14 + 36 + wn_ + 44 + 22), 104, draw=dr)
    return _cache[key]


ICON7 = ["tube", "bean", "ic", "sand", "none", "virus"]
NAMES7 = {"tube": "昔のスイッチ", "bean": "豆つぶほど", "ic": "小さな板に たくさん", "sand": "砂つぶより 小さく", "none": "目に見えない", "virus": "ウイルスより 小さい"}


def _draw7(d, kind, cx, cy, ss):
    """20：スイッチ 1 つの形（ss は大きさ。字は書かない＝確認役 v8 の 6：390px で 4px の字はやめ、名前は図の下の大きな札に）"""
    if kind == "tube":
        d.rounded_rectangle((cx - 34 * ss, cy - 95 * ss, cx + 34 * ss, cy + 50 * ss), 34 * ss, fill=(226, 232, 238), outline=(150, 158, 170), width=max(1, int(4 * ss)))
        d.line((cx - 12 * ss, cy + 30 * ss, cx - 12 * ss, cy - 40 * ss, cx + 12 * ss, cy - 40 * ss, cx + 12 * ss, cy + 30 * ss), fill=ORANGE, width=max(1, int(6 * ss)))
        d.rectangle((cx - 44 * ss, cy + 50 * ss, cx + 44 * ss, cy + 80 * ss), fill=(40, 44, 52))
    elif kind == "bean":
        d.rectangle((cx - 4 * ss, cy + 20 * ss, cx + 4 * ss, cy + 75 * ss), fill=(150, 158, 170))
        for ox in (-22, 22): d.line((cx + ox * ss * 0.4, cy + 20 * ss, cx + ox * ss, cy + 75 * ss), fill=(150, 158, 170), width=max(1, int(7 * ss)))
        d.chord((cx - 34 * ss, cy - 40 * ss, cx + 34 * ss, cy + 40 * ss), 180, 360, fill=(30, 33, 40)); d.rectangle((cx - 34 * ss, cy - 1 * ss, cx + 34 * ss, cy + 22 * ss), fill=(30, 33, 40))
    elif kind == "ic":
        for k_ in range(5):
            for sx in (-1, 1): d.rectangle((cx + sx * 62 * ss - 8 * ss, cy - 52 * ss + k_ * 26 * ss - 4 * ss, cx + sx * 62 * ss + 8 * ss, cy - 52 * ss + k_ * 26 * ss + 4 * ss), fill=(170, 176, 186))
        d.rounded_rectangle((cx - 56 * ss, cy - 66 * ss, cx + 56 * ss, cy + 66 * ss), 8 * ss, fill=(30, 33, 40))
        for i in range(6):
            for j in range(6): d.ellipse((cx + (-40 + 16 * i) * ss - 4 * ss, cy + (-40 + 16 * j) * ss - 4 * ss, cx + (-40 + 16 * i) * ss + 4 * ss, cy + (-40 + 16 * j) * ss + 4 * ss), fill=TEAL)
    elif kind == "sand":                          # 砂つぶ（大きな薄茶の形）の上に、1 つのスイッチの点（板の点と同じ大きさ）
        d.polygon([(cx + x * ss, cy + y * ss) for x, y in ((-70, -10), (-40, -55), (20, -60), (70, -20), (60, 45), (-10, 60), (-60, 40))], fill=(214, 190, 140))
    elif kind == "none":
        r_ = 60 * ss
        for a_ in range(0, 360, 20): d.arc((cx - r_, cy - r_, cx + r_, cy + r_), a_, a_ + 10, fill=(150, 158, 170), width=max(1, int(5 * ss)))
    elif kind == "virus":                         # ウイルス（とげのある丸）の上に、もっと小さな点（砂つぶの時より小さく）
        r_ = 56 * ss
        for a_ in range(0, 360, 30):
            aa = math.radians(a_); d.line((cx + r_ * math.cos(aa), cy + r_ * math.sin(aa), cx + (r_ + 18 * ss) * math.cos(aa), cy + (r_ + 18 * ss) * math.sin(aa)), fill=(90, 160, 70), width=max(1, int(6 * ss)))
            d.ellipse((cx + (r_ + 18 * ss) * math.cos(aa) - 7 * ss, cy + (r_ + 18 * ss) * math.sin(aa) - 7 * ss, cx + (r_ + 18 * ss) * math.cos(aa) + 7 * ss, cy + (r_ + 18 * ss) * math.sin(aa) + 7 * ss), fill=(90, 160, 70))
        d.ellipse((cx - r_, cy - r_, cx + r_, cy + r_), fill=(130, 196, 100))


def _icon7(kind):
    """20：右の図。前の形を左に薄く残し、右に今の形を小さく（確認役 v8 の 6：同じ大きさでは小さくなるのが見えない）。名前は別の札（図の下）"""
    key = ("sw7", kind)
    if key in _cache: return _cache[key]
    i = ICON7.index(kind); prev = ICON7[i - 1] if i > 0 and kind not in ("sand", "virus", "none") else None   # 確認役 v8 の 2 回目 B：「板 ▶ 砂つぶ」「見えない ▶ ウイルス」は、スイッチが砂・ウイルスになったと読めた → 比べる相手と今のスイッチを横に並べる。「砂つぶ ▶ 見えない」も砂が消えたと読めるので、点線の丸だけ
    def dr(d, W_, H_, ss, img):
        cy = H_ / 2 + 10 * ss
        if kind in ("sand", "virus"):                  # 比べる相手（大きく）と、その横の今のスイッチ（点と輪）
            _draw7(d, kind, 140 * ss, cy, ss)
            x2 = 290 * ss; y2 = cy - 40 * ss; rr = (9 if kind == "sand" else 3) * ss   # 3 回目：砂つぶの横とウイルスの横で点が同じ大きさに見えた → 差を大きく
            d.ellipse((x2 - rr, y2 - rr, x2 + rr, y2 + rr), fill=(18, 140, 130))
            ro = (26 if kind == "sand" else 14) * ss; d.ellipse((x2 - ro, y2 - ro, x2 + ro, y2 + ro), outline=(18, 140, 130), width=int(4 * ss))
            D.ctext(d, (x2, cy + 18 * ss), "今の", D.font(38 * ss), (18, 140, 130)); D.ctext(d, (x2, cy + 60 * ss), "スイッチ", D.font(38 * ss), (18, 140, 130))   # 390px で読める大きさ
            return
        if prev is None:
            _draw7(d, kind, W_ / 2, cy, ss); return
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); _draw7(ImageDraw.Draw(lay), prev, 95 * ss, cy, ss * 0.95)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * 0.33))); img.alpha_composite(lay)
        ax = 190 * ss
        d.polygon([(ax - 10 * ss, cy - 16 * ss), (ax - 10 * ss, cy + 16 * ss), (ax + 14 * ss, cy)], fill=NAVY)
        _draw7(d, kind, 280 * ss, cy, ss * (1.0 if kind in ("sand", "virus") else 0.62))   # 砂つぶ・ウイルスは比べる相手なので大きく（点が小さい）
    _cache[key] = D.card(380, 250, draw=dr)
    return _cache[key]


PIP7_CROP = (0.25, 0.0, 0.75, 1.0)   # 7章の小窓（P19m・P21m は顔の寄りで描く）の切り抜き


def tl7_u(t):
    """時の線の上の印の場所（0＝80年前・1＝今）。言った時に進む"""
    pts = [(s("20-01"), 0.0), (PL.T_SH[0], 0.0), (PL.T_SH[0] + 0.6, 0.15), (PL.T_SH[1], 0.15), (PL.T_SH[1] + 0.6, 0.35), (PL.T_SH[2], 0.35), (PL.T_SH[2] + 0.6, 0.6), (PL.T_SH[3], 0.6), (PL.T_SH[3] + 0.6, 0.85), (PL.T_VIRUS7, 0.85), (PL.T_VIRUS7 + 0.6, 1.0)]
    for (ta, ua), (tb, ub) in zip(pts, pts[1:]):
        if t <= tb: x = min(1.0, max(0.0, (t - ta) / max(1e-6, tb - ta))); x = x * x * (3 - 2 * x); return ua + (ub - ua) * x
    return 1.0


# ---------------------------------------------------------------- 描く
def draw(t, base, where, frame_of=None, fontdir=None):
    global EVENTS
    if fontdir and not D.FDIR[0]: D.FDIR[0] = fontdir
    if EVENTS is None: EVENTS = sorted(ev_list(), key=lambda e_: e_[2] not in ("domestrips", "sqedge", "gyms"))   # 4章：線の図（ドームの帯・四角のふち・体育館の点線）を先に、札をその上に描く（右上の数の札は 2章で足したので、並べ替えないと線が札の上に乗った）
    for t0, t1, kind, p in EVENTS:
        if not (t0 <= t < t1): continue
        k, a = _pop(t, t0, t1)
        if kind == "tag":
            if "pos" in p: cx, cy = p["pos"]
            else:
                q = where(p["obj"], t)
                if q is None or not (-20 <= q[0] <= 1300 and -20 <= q[1] <= 740): continue
                cx, cy = q[0] + p.get("dx", 0), min(max(70, q[1] + p.get("dy", -120)), SUB_TOP - 60)
            spr, off = tag_sprite(p["text"], p.get("size", 48), p.get("bg", WHITE), p.get("fg"))
            cx = min(max(cx, spr.width / 2 + 20), 1260 - spr.width / 2)
            if t >= s("06-03") - 0.05 and cy - spr.height / 2 < 165 and cx + spr.width / 2 > 720:    # 右上の札（数）に重ねない（札を 530 幅にしたので、左のはしは 730）
                cy = 165 + spr.height / 2 + 6
            _paste(base, spr, cx + (off[0] + spr.width / 2), cy + (off[1] + spr.height / 2), k, a)
        elif kind == "arrowtag":
            d = ImageDraw.Draw(base); (x0, y0), (x1, y1) = p["pos"], p["to"]
            d.line((x0, y0 + 40, x1, y1 - 20), fill=(255, 255, 255, int(255 * a)), width=8)
            d.polygon([(x1 - 22, y1 - 36), (x1 + 22, y1 - 36), (x1, y1)], fill=(255, 255, 255, int(255 * a)))
            spr, off = tag_sprite(p["text"], p.get("size", 48), YEL)
            _paste(base, spr, x0 + (off[0] + spr.width / 2), y0 + (off[1] + spr.height / 2), k, a)
        elif kind == "arrowtag2":                 # 札を決まった所に置き、矢印で物を指す
            q = where(p["obj"], t)
            (x0, y0) = p["pos"]
            if q is not None:
                d = ImageDraw.Draw(base); ang = math.atan2(q[1] - y0, q[0] - x0); x1, y1 = q[0] - 44 * math.cos(ang), q[1] - 44 * math.sin(ang)   # 3 回目の確認役：矢じりが光の点にかかり、点が欠けて見えた → 先を少し手前で止める
                d.line((x0, y0 + 30, x1, y1), fill=(22, 38, 74, int(255 * a)), width=8)
                d.polygon([(x1 + 30 * math.cos(ang), y1 + 30 * math.sin(ang)), (x1 + 16 * math.cos(ang + 1.9), y1 + 16 * math.sin(ang + 1.9)), (x1 + 16 * math.cos(ang - 1.9), y1 + 16 * math.sin(ang - 1.9))], fill=(22, 38, 74, int(255 * a)))
            spr, off = tag_sprite(p["text"], p.get("size", 48), p.get("bg", ORANGE), WHITE)
            _paste(base, spr, x0 + (off[0] + spr.width / 2), y0 + (off[1] + spr.height / 2), k, a)
        elif kind == "ring":
            q = where(p["obj"], t)
            if q is None: continue
            d = ImageDraw.Draw(base); r = p["r"]
            c_ = p.get("col", (255, 255, 255)); d.ellipse((q[0] - r, q[1] - r * 0.55, q[0] + r, q[1] + r * 0.55), outline=c_ + (int(235 * a),), width=p.get("w", 7))
            if p.get("dot"): d.ellipse((q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7), fill=(255, 255, 255, int(255 * a)), outline=(47, 200, 186, int(255 * a)), width=3)
        elif kind == "bubble":
            q = p["pos"] if "pos" in p else where(p["obj"], t)
            if q is None or not (-60 <= q[0] <= 1340): continue
            q = (q[0] + p.get("dx", 0), q[1])
            spr, off = bubble_sprite(p["icon"])
            cx = min(max(q[0], spr.width / 2 + 10), 1270 - spr.width / 2); cy = min(max(q[1] - 40 - spr.height / 2, spr.height / 2 + 10), SUB_TOP - spr.height / 2)
            if q[1] - 40 - spr.height / 2 < spr.height / 2 + 10:      # 下書きの点検：頭の上が画面の外のとき、上のはしに押しこまれて顔にかかった → 頭の横（右）へ
                cx = min(q[0] + 170, 1270 - spr.width / 2); cy = max(spr.height / 2 + 10, min(q[1] + 60, SUB_TOP - spr.height / 2))
            if t >= s("06-03") - 0.05 and cx + spr.width / 2 > 720 and cy - spr.height / 2 < 170: cx = 720 - spr.width / 2
            if p.get("side"):                     # 3章：頭の横（上は左上の表・右上の数の札があいていない所）
                cx = min(q[0], 1270 - spr.width / 2); cy = min(max(q[1] + p.get("dy", 30), 175 + spr.height / 2), SUB_TOP - spr.height / 2)
            _paste(base, spr, cx, cy, k, a)
        elif kind == "onoff":                     # 01-10：「オン」「オフ」の小さな札（左右）
            for j, (tx, bg) in enumerate((("オン", YEL), ("オフ", LGREY))):
                spr, off = tag_sprite(tx, 52, bg)
                _paste(base, spr, (360 if j == 0 else 920), 110, k, a)
        elif kind == "screenpip":
            _paste(base, screen_pip(t, p), 140, 220, k, a)   # 下書きの点検：右では、まるロボの頭に重なった → 左
        elif kind == "people":
            _paste(base, people_sprite(), p["pos"][0], p["pos"][1], k, a)
        elif kind == "title":
            base.alpha_composite(Image.new("RGBA", base.size, (8, 14, 26, int(110 * a))))
            _paste(base, title_sprite(), 640, 150, k, a)   # v1 の cover_check：大きく写るまるロボの頭にかかった → 上
        elif kind == "patterns":
            n = sum(1 for j in range(8) if t >= PL.pat_t(j) - 0.02)
            if n: _paste(base, patterns_sprite(n), 640, 96, 1.0, a)   # v1 のコメントで横に広げた → まん中。「◯つで◯通り」の札は図の下に並べる   # 下書きの点検：下（y 470）では、まるロボの目にかかった → 上
        elif kind == "palm":
            q = where(p["obj"], t)
            if q is None: continue
            _paste(base, palm_sprite(), q[0], q[1] - 60, k, a)
        elif kind == "sizefig":
            base.alpha_composite(Image.new("RGBA", base.size, (8, 14, 26, int(90 * a))))
            _paste(base, sizefig_sprite(t, p), 640, 290, k, a)
            if t >= p["t_small"]:
                spr, off = tag_sprite("100 万分の 1 より小さい", 44, YEL); _paste(base, spr, 925, 200, 1.0, a)   # 試しの札：見出しを隠した → 下へ
            if t >= p["t_goma"]:
                spr, off = tag_sprite("ゴマ 1 つぶ", 44, WHITE); _paste(base, spr, 925, 450, 1.0, a)
            if t >= p["t_fuji"]:
                spr, off = tag_sprite("富士山（3,776 m）より高い", 40, YEL); _paste(base, spr, 400, 520, 1.0, a)   # v1 のコメントで富士山を色の山にした → 山にかからないよう、図の下の外へ   # 試しの札：伸びた筒の先を隠した → 下へ
        elif kind == "ratio":
            spr = ratio_sprite(t, p["rows"]); q = where("maru_c", t); qt = where("maru_top", t)
            # v1 の 3 秒ごとの点検：左上に固定すると、カットによってまるロボの顔にかかった → まるロボのいない側。
            #   v1 の文ごとの点検：まるロボのまん中だけで決めると、体のはしに表がかかった → 体の半径（まん中〜頭のてっぺん）も見て、空きの広い側
            if q is None: cx = 20 + 220
            else:
                r = abs(q[1] - qt[1]) if qt is not None else 120
                cx = 20 + 220 if (q[0] - r) > (1280 - (q[0] + r)) else 1260 - 220   # 表の白い所は幅 440（spr.width は影のふちを含む）
            _paste(base, spr, cx, 40 + spr.height / 2, 1.0, a)   # 下書きの点検：まん中では、奥のまるロボと札に重なった → 左上
        elif kind == "same":
            _paste(base, same_sprite(t, p), 900, 170, k, a)
        elif kind == "neq":
            _paste(base, neq_sprite(t, p), 940, 165, k, a)   # v1 の cover_check：まん中では、まるロボを隠した → 右上
            if t >= p["t_x"]:
                spr, off = tag_sprite("できることは同じではない", 46, WHITE); _paste(base, spr, 940, 330, 1.0, a)
        elif kind == "counter":
            n = PL.count_at(t); m4 = PL.machines_at(t)
            if m4 is not None: n = C4_LABEL[m4][1]                    # 4章：言った台数の数（17 万 … 約 190 億）
            if n is not None: _paste(base, counter_sprite(n), CNT_POS[0], CNT_POS[1], 1.0, 1.0)
        elif kind == "goal":
            _paste(base, goal_sprite(), CNT_POS[0] + 60, CNT_POS[1] + 76, k, a)   # v1 の cover_check：跳ねたまるロボの頭が左のはしにかかった（382 秒）→ 右へ
        elif kind == "desk":                      # 06-04〜06-06：机 1 つ分の大きさ（点線の四角）
            qs = [where(nm, t) for nm in ("desk0", "desk1", "desk2", "desk3")]
            if any(q is None for q in qs): continue
            lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); _dashed(ImageDraw.Draw(lay), [(q[0], q[1]) for q in qs], (255, 140, 30, int(255 * a)), 6)
            ImageDraw.Draw(lay).rectangle((0, SUB_TOP + 30, base.size[0], base.size[1]), fill=(0, 0, 0, 0))   # v1 の確認役：点線が字幕の帯の中まで入った → 字幕の上で切る
            base.alpha_composite(lay)
            cxs = sum(q[0] for q in qs) / 4; cys = max(q[1] for q in qs) + 34   # v1 の文ごとの点検：四角の上に付けると、奥のまるロボの顔にかかった → 四角の下（手前）
            spr, off = tag_sprite("机 1 つ分", 44, WHITE); _paste(base, spr, cxs, min(SUB_TOP - 40, cys), k, a)
        elif kind == "ff":
            _paste(base, ff_sprite(), 170, 60, 1.0, a)   # v1 の cover_check：走るまるロボが右下の札の下を通った → 左上（右上は数の札）
        elif kind == "clocks":
            _paste(base, clocks_sprite(t, p), 640, 330, k, a)
        # ---- 3章
        elif kind == "memo":
            spm = memo_sprite(t); _paste(base, spm, 10 + spm.width / 2, 20 + spm.height / 2, k, a)   # 試しの絵：まん中を決めて置くと、左のはしが画面の外に出た
        elif kind == "classes":                   # 08-05：上から見た機械の床に、教室の点線（1 つ・2 つ・半分）
            lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            for i in range(3):
                if t < PL.T_CLS[i]: continue
                qs = [where("cls%d_%d" % (r, c), t) for r, c in ((i, 0), (i, 1), (i + 1, 1), (i + 1, 0))]
                if any(q is None for q in qs): continue
                col = (255, 255, 255, int(255 * a))
                _dashed(dd, [(q[0], q[1]) for q in qs], col, 7, 22, 12)
                cx_, cy_ = (qs[0][0] + qs[3][0]) * 0.3 + (qs[1][0] + qs[2][0]) * 0.2, (qs[0][1] + qs[3][1]) * 0.3 + (qs[1][1] + qs[2][1]) * 0.2   # cover_check：まん中では、通路を歩くまるロボに札がかかった → 片側の棚へ寄せる
                spr, off = tag_sprite("教室" if i < 2 else "半分", 46, WHITE); _paste(lay, spr, cx_, cy_, 1.0, a)
            base.alpha_composite(lay)
        elif kind == "elephants":
            spe = elephants_sprite(t); _paste(base, spe, 416 + spe.width * 0.4, 345, k * 0.8, a)   # cover_check：まん中では左のまるロボを隠した → 0.8 倍で右上。確認役：ゾウが出る前の右半分が空 → 札の幅をゾウの数でのばす（左はしは同じ）
        elif kind == "heat":
            q = where("maru_c", t); qt = where("maru_top", t)
            av = (q[0], q[1], abs(q[1] - qt[1]) + 30) if (q is not None and qt is not None) else None
            base.alpha_composite(heat_layer(t, base.size, av))
        elif kind == "pip":                       # 前の場面の小窓（その場面の 3D の絵）
            src_ = t if p.get("live") else (min(p["play_end"], p["play"] + (t - t0)) if "play" in p else p["src"])   # 6章：前の場面を小窓で動かす（play から）
            fr = frame_of(p["clip"], src_) if frame_of else None
            if fr is None and not frame_of: fr = Image.new("RGB", (480, 270), (90, 90, 90))   # 3 回目の確認役：点検の道具（絵なし）が小窓を数えず、札との重なりを見落とした → 灰色の板で数える
            if fr is None: continue
            if "crop" in p or "zoom" in p:
                W0, H0 = fr.size; c0 = p.get("crop") or p["zoom"]; fr = fr.crop((int(c0[0] * W0), int(c0[1] * H0), int(c0[2] * W0), int(c0[3] * H0)))
            sc_ = min(p.get("w", 384) / fr.size[0], p.get("w", 384) * 9 / 16 / fr.size[1]) if "crop" not in p else p.get("h", 300) / fr.size[1]
            im = fr.convert("RGBA").resize((int(fr.size[0] * sc_), int(fr.size[1] * sc_)), Image.LANCZOS)
            card = Image.new("RGBA", (im.width + 12, im.height + 12), (255, 255, 255, 255)); card.alpha_composite(im, (6, 6))
            _paste(base, card, p["pos"][0], p["pos"][1], k, a)
            if "tag" in p:
                spr, off = tag_sprite(p["tag"][0], p.get("tsize", 52), p["tag"][1], WHITE); _paste(base, spr, p["pos"][0], p["pos"][1] + card.height / 2 + 30, k, a)
        elif kind == "houses":
            _paste(base, houses_sprite(t), 230, 452, k * 0.62, a)   # 2 回目の確認役：右では 1 台の棚を隠した → 表の下（機械は右へ）   # 文ごとの絵：まん中では左上の表に重なった。cover_check：右では歩くまるロボを隠した → 0.8 倍で右、カメラを右へ向けてまるロボを左へ
        elif kind == "divide":
            base.alpha_composite(Image.new("RGBA", base.size, (8, 14, 26, int(90 * a))))
            parts = divide_parts(t); sprs = []
            for pt in parts:
                if isinstance(pt, tuple) and len(pt) == 1:
                    im = Image.new("RGBA", (70, 90), (0, 0, 0, 0)); D.ctext(ImageDraw.Draw(im), (35, 45), pt[0], D.font(64), WHITE); sprs.append(im)
                else: sprs.append(pt[0])
            # 試しの絵：1 行では画面の左右からはみ出した → 1 行目「約 190 億個 ÷ 約 1 万 7 千本」、2 行目「＝ ？（約 109 万台）」
            for row, yy in ((sprs[:3], 280), (sprs[3:], 410)):
                if not row: continue
                tot = sum(x.width for x in row) + 4 * (len(row) - 1); x = 450 - tot / 2   # 文ごとの絵：まん中では驚くまるロボの顔を隠した → 左（まるロボは右）
                for im in row:
                    _paste(base, im, x + im.width / 2, yy, 1.0, a); x += im.width + 4
        # ---- 4章
        elif kind == "machines":
            n = PL.machines_at(t)
            if n is None: continue
            spr, off = tag_sprite("昔の機械 " + C4_LABEL[n][0], 50, WHITE); _paste(base, spr, 20 + spr.width / 2, 56, 1.0, a)
        # ---- 5章
        elif kind == "houses5":
            n_ = min(50, int(max(0.0, t - p["t0"]) / 1.2 * 50) + 1)
            spr = houses_sprite(t, n_, big=True); _paste(base, spr, 615, 268, k * 0.7, a)   # 2 回目の確認役：東京の四角を隠した・右下の小窓に詰まった → 上へ小さく（字は大きくして 45px）   # 左の小窓（1 台）と右下の小窓（まるロボ）のあいだ。字は 45px   # 確認役：「家 約 50 軒分」の字が 25px ほどで小さい → 0.85 倍（字 49px）
        elif kind == "jparrow":                   # 地図の東京（寄っているので画面の場所は動く）を、札から矢印で指す
            q = J5.to_screen(t, J5._load()["tokyo"]); (x0, y0) = p["pos"]
            d = ImageDraw.Draw(base); ang = math.atan2(q[1] - y0, q[0] - x0); x1, y1 = q[0] - 34 * math.cos(ang), q[1] - 34 * math.sin(ang)
            d.line((x0, y0 + 30, x1, y1), fill=(255, 255, 255, int(255 * a)), width=8)
            d.polygon([(x1 + 30 * math.cos(ang), y1 + 30 * math.sin(ang)), (x1 + 16 * math.cos(ang + 1.9), y1 + 16 * math.sin(ang + 1.9)), (x1 + 16 * math.cos(ang - 1.9), y1 + 16 * math.sin(ang - 1.9))], fill=(255, 255, 255, int(255 * a)))
            spr, off = tag_sprite(p["text"], p.get("size", 48), p.get("bg", ORANGE), WHITE)
            _paste(base, spr, x0 + (off[0] + spr.width / 2), y0 + (off[1] + spr.height / 2), k, a)
            if "eq" in p:
                im_ = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); D.ctext(ImageDraw.Draw(im_), (45, 45), "＝", D.font(64), WHITE); _paste(base, im_, p["eq"][0], p["eq"][1], k, a)
        elif kind == "cal":
            day = "8 月 5 日" if t >= p["t_day"] else ("夏" if t >= p["t_natsu"] else None)   # 確認役：下が白いまま 3 秒 → 「夏」で夏
            _paste(base, cal_sprite(True, day, t >= p["t_sun"]), p["pos"][0], p["pos"][1], k, a)
        elif kind == "clock5":
            _paste(base, clock5_sprite(60.0 + 0.0, 0.0, p.get("sector")), p["pos"][0], p["pos"][1], k, a)
        elif kind == "icons5":
            for nm in p["cities"]:
                q = J5.to_screen(t, jp_city(nm)); _paste(base, icon_sprite(p["kind"]), q[0], q[1] - 26, k * 0.42, a)   # 確認役：東京の家の絵が橙の四角を隠した → 東京に置かず、小さく
        elif kind == "compare":
            n_ = 2 if t >= p["t2"] else 1; spr = compare_sprite(n_, t >= p["t_eq"]); _paste(base, spr, p["pos"][0], p["pos"][1] - (0 if n_ == 2 else 80), k, a)   # 1 本の間は上の半分の所
            if t >= p["t_eq"]:
                sp2, off = tag_sprite("ほぼ 同じ", 56, YEL); _paste(base, sp2, 1110, 290, _pop(t, p["t_eq"], t1)[0], a)   # 試しの絵：「≒」の字がフォントになく四角になった → 字だけ。帯の右
        elif kind == "spin":                      # 14-13：時計の針がぐるぐる（1 日中）・日めくりがめくれる（毎日）
            u = max(0.0, t - t0); hh = 60.0 + u * 360.0 / 1.2; mm_ = (u * 360.0 * 6.0) % 360.0
            _paste(base, clock5_sprite(hh % 360, mm_, False), 520, 420, k * 0.8, a)   # 上の数の札（右上の札をよけて y 250 まで下がる）の下。tag_overlap_check で重なった → 0.8 倍で下へ
            dd_ = 5 + max(0, int((t - p["t_cal"]) / 0.45) + 1) if t >= p["t_cal"] else 5
            _paste(base, cal_sprite(True, "8 月 %d 日" % min(dd_, 31), False), 770, 420, k * 0.8, a)   # 上の数の札（右上の札をよけて y 250 に下がる）にかけない
        elif kind == "phone5":
            _paste(base, phone5_sprite(), p["pos"][0], p["pos"][1], k, a)
            spr, off = tag_sprite("スマホ 1 台", 46, TEAL, WHITE); _paste(base, spr, p["pos"][0], p["pos"][1] + 175, k, a)
        elif kind == "jppip":                     # 14-16：日本の夜の地図の小窓（明かりがもどる）
            im = J5.pip(t).convert("RGBA"); sc_ = 300 / im.size[1]   # 確認役：390px で明かりの広がりがやっと → 大きく
            im = im.resize((int(im.size[0] * sc_), 300), Image.LANCZOS)
            card = Image.new("RGBA", (im.width + 12, im.height + 12), (255, 255, 255, 255)); card.alpha_composite(im, (6, 6))
            _paste(base, card, p["pos"][0], p["pos"][1], k, a)
            spr, off = tag_sprite("日本中の町", 44, NAVY, WHITE); _paste(base, spr, p["pos"][0], p["pos"][1] + card.height / 2 + 30, k, a)
        elif kind == "gyms":                      # 10-04：奥の 5 台・手前の 5 台に、体育館の点線（3D の角から）
            lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            for nm, t_ in (("gb", t0), ("gf", p["t2"])):
                if t < t_: continue
                qs = [where("%s%d" % (nm, i), t) for i in range(4)]
                if any(q is None for q in qs): continue
                _dashed(dd, [(q[0], q[1]) for q in qs], (255, 255, 255, int(255 * a)), 7, 22, 12)
                cx_, cy_ = sum(q[0] for q in qs) / 4, sum(q[1] for q in qs) / 4
                spr, off = tag_sprite("体育館", 46, YEL); _paste(lay, spr, cx_, min(cy_, SUB_TOP - 40), 1.0, a)
            ImageDraw.Draw(lay).rectangle((0, SUB_TOP + 30, base.size[0], base.size[1]), fill=(0, 0, 0, 0))
            base.alpha_composite(lay)
        elif kind == "domes":
            spr = domes_sprite(t, p); _paste(base, spr, 20 + spr.width / 2, 120 + spr.height / 2, k, a)
        elif kind == "domestrips":                # 10-08：1,000 台の四角を、東京ドーム 1 つ分ずつに分けた帯（3 つ半）
            lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            for kk in range(4):
                if t < t0 + 0.3 * kk: continue
                qs = [where("dm%d_0" % kk, t), where("dm%d_0" % (kk + 1), t), where("dm%d_1" % (kk + 1), t), where("dm%d_1" % kk, t)]
                if any(q is None for q in qs): continue
                pts = [(q[0], q[1]) for q in qs]
                dd.polygon(pts, fill=(255, 255, 255, int(70 * a))); _dashed(dd, pts, (255, 255, 255, int(255 * a)), 6, 20, 10)
                cx_, cy_ = sum(q[0] for q in pts) / 4, sum(q[1] for q in pts) / 4
                ic = Image.new("RGBA", (90, 60), (0, 0, 0, 0)); dome(ImageDraw.Draw(ic), 45, 34, 40 if kk < 3 else 40, col=(255, 255, 255), half=(kk == 3))
                _paste(lay, ic, cx_, cy_, 1.0, a)
            base.alpha_composite(lay)
            if t >= p["t_half"]:
                spr, off = tag_sprite("東京ドーム 3 つ半", 52, YEL); _paste(base, spr, 20 + spr.width / 2, 130, *_pop(t, p["t_half"], t1))
        elif kind == "sqedge":                    # 11-06〜12-08：機械でうまった四角のふち（地図と分ける）
            qs = [where("sq%d" % i, t) for i in range(4)]
            if any(q is None for q in qs): continue
            dd = ImageDraw.Draw(base); pts = [(q[0], q[1]) for q in qs]
            dd.line(pts + pts[:1], fill=(255, 201, 40, int(230 * a)), width=4)
        # ---- 6章
        elif kind == "reasons":
            n_ = sum(1 for x in p["fills"] if t >= x); spr = reasons_sprite(n_, p["hi"] if (p["hi"] is not None and p["hi"] < n_) else None)
            _paste(base, spr, p.get("pos", (190, 240))[0], p.get("pos", (190, 240))[1], k, a)
        elif kind == "skydots":
            fn = _sq_map(where, t)
            if fn is None: continue
            lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            for (tt, u, v) in sky_dots(p["t0"], p["rate"]):
                if tt > t: break
                x, y = fn(u, v)
                if y > SUB_TOP + 20: continue
                age = t - tt
                if age < 0.35:                    # 切れる瞬間：白い光がぱっと広がる
                    r_ = 8 + 30 * age / 0.35; al = int(255 * (1 - age / 0.35))
                    dd.ellipse((x - r_, y - r_, x + r_, y + r_), outline=(255, 255, 255, al), width=5)
                    dd.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 250, 230, al))
                dd.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(20, 22, 28, int(235 * a)))
            base.alpha_composite(lay)
        elif kind == "clock6":
            ang = 0.0 if t < p["t_tick"] else 6.0
            _paste(base, clock6_sprite(ang), p["pos"][0], p["pos"][1], k, a)
            spr, off = tag_sprite("1 秒", 46, WHITE); _paste(base, spr, p["pos"][0], p["pos"][1] + 140, k, a)
        elif kind == "diag":                      # 四角の角から角へ（左下 → 右上）の点線と、光の点
            fn = _sq_map(where, t)
            if fn is None: continue
            lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            A_, B_ = fn(0, 0), fn(1, 1)
            n_ = 40
            for i in range(0, n_, 2):
                pa, pb = fn(i / n_, i / n_), fn((i + 1) / n_, (i + 1) / n_)
                dd.line((pa[0], pa[1], pb[0], pb[1]), fill=(255, 255, 255, int(255 * a)), width=6)
            for q in (A_, B_): dd.ellipse((q[0] - 10, q[1] - 10, q[0] + 10, q[1] + 10), fill=(255, 255, 255, int(255 * a)))
            if p.get("dot") and t >= p["dot"][0]:
                u = min(1.0, (t - p["dot"][0]) / (p["dot"][1] - p["dot"][0])); u = u * u * (3 - 2 * u)
                x, y = fn(u, u)
                dd.ellipse((x - 26, y - 26, x + 26, y + 26), fill=(255, 220, 60, int(90 * a)))
                dd.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(255, 214, 40, int(255 * a)), outline=(22, 38, 74, int(255 * a)), width=3)
            dd.rectangle((0, SUB_TOP + 30, base.size[0], base.size[1]), fill=(0, 0, 0, 0))
            base.alpha_composite(lay)
        elif kind == "cmp17":                     # tag_overlap_check：画面全体を暗くすると、右下のまるロボの小窓まで暗くなった → 暗くしない（白い札だけ）
            _paste(base, cmp17_sprite(t, p, t0), 490, 360, k, a)   # tag_overlap_check：右の札が右下の小窓にかかった → 左へ
        elif kind == "heat6":                     # 18-03〜18-04：光る四角の上で空気がゆらぐ（橙のうすい波線が上へのぼる）
            fn = _sq_map(where, t)
            if fn is None: continue
            lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            for kk in range(26):                  # 組み立てた動画：うすくて数本しか見えなかった → 多く・濃く・太く
                u0, v0 = (kk * 0.37) % 1.0, (kk * 0.61) % 1.0
                x0, y0 = fn(0.1 + 0.8 * u0, 0.1 + 0.8 * v0)
                ph = (t * 0.55 + kk * 0.23) % 1.0; yb = y0 - ph * 160; al = int(235 * math.sin(math.pi * ph) * a)
                pts = [(x0 + 11 * math.sin((yb - yy) / 16.0 + kk), yy) for yy in range(int(yb), int(yb) - 110, -6)]
                if any(py < 175 or py > SUB_TOP for px, py in pts): continue
                dd.line(pts, fill=(255, 235, 200, al), width=10, joint="curve")
            base.alpha_composite(lay)
        elif kind == "stove":
            _paste(base, stove_sprite(), p["pos"][0], p["pos"][1], k, a)
            spr, off = tag_sprite("大きなストーブ", 46, RED, WHITE); _paste(base, spr, p["pos"][0], p["pos"][1] + 140, k, a)
        elif kind == "big3":                      # 18-05：「切れる」「遠い」「熱い」を 1 つずつ大きく → 「作れても 使えない」
            for i, tt in enumerate(p["ts"]):
                if t < tt: continue
                kk, _ = _pop(t, tt, t1)
                spr, off = tag_sprite(R6[i][0], 72, R6[i][1], WHITE); _paste(base, spr, 250 + i * 0, 150 + i * 120, kk, a)
            if t >= p["t_end"]:
                spr, off = tag_sprite("作れても 使えない", 54, YEL); _paste(base, spr, 240, 505,   # 組み立てた動画：まん中ではまるロボの足にかかった → 左の札の下
                                                                                  _pop(t, p["t_end"], t1)[0], a)
        # ---- 7章
        elif kind == "flip7":                     # 19-04〜19-08：左の 3 つの札（18-05 と同じ）。言った文で 1 つずつ裏返す。19-08 で「だから 速い」
            for i in range(3):                    # 上から 遠い・熱い・切れる（言う順。p["ts"] の順）
                fl = p["ts"][i]
                spr = flip7_row(i, t >= fl)[0]
                kk = _pop(t, fl, t1)[0] if t >= fl else k
                _paste(base, spr, 20 + spr.width * 0.35, 150 + i * 100, kk * 0.7, a)   # 目じるし：模型が大きく入るよう、札を 0.8 倍に。左はしをそろえる
            if t >= p["t_fast"]:
                spr, off = tag_sprite("だから 速い", 56, YEL); _paste(base, spr, 195, 495, _pop(t, p["t_fast"], t1)[0], a)
        elif kind == "heat7":                     # 19-06：昔のスイッチの上の熱のゆらぎ（橙の波線が上へ）
            q = where(p["obj"], t)
            if q is None: continue
            lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
            for kk in range(5):
                x0 = q[0] + (kk - 2) * 26; ph = (t * 0.7 + kk * 0.29) % 1.0; yb = q[1] - 10 - ph * 120; al = int(230 * math.sin(math.pi * ph) * a)
                pts = [(x0 + 9 * math.sin((yb - yy) / 14.0 + kk), yy) for yy in range(int(yb), int(yb) - 80, -5)]
                if any(py < 40 for px, py in pts): continue   # 4 回目：筒を上へ動かしたら、ゆらぎが全部この条件で消えていた
                dd.line(pts, fill=(255, 150, 50, al), width=8, joint="curve")
            base.alpha_composite(lay)
        elif kind == "tl7":                       # 20：時の線「80年前 → 今」と、進む印（▶▶）
            dd = ImageDraw.Draw(base); x0, x1, y = 175, 600, 88; al = int(255 * a)   # 一覧：「80年前」に印が重なった → 線を右から
            dd.rounded_rectangle((x0 - 150, y - 52, x1 + 90, y + 52), 26, fill=(255, 255, 255, int(235 * a)))
            dd.line((x0, y, x1, y), fill=(22, 38, 74, al), width=8)
            dd.polygon([(x1 + 4, y - 16), (x1 + 4, y + 16), (x1 + 26, y)], fill=(22, 38, 74, al))
            for tx, xx in (("80年前", x0 - 82), ("今", x1 + 56)):
                f_ = D.font(34); bb = dd.textbbox((0, 0), tx, font=f_); dd.text((xx - (bb[2] + bb[0]) / 2, y - 2 - (bb[3] + bb[1]) / 2), tx, font=f_, fill=(22, 38, 74, al))
            u = tl7_u(t); xm = x0 + (x1 - x0) * u
            dd.ellipse((xm - 18, y - 18, xm + 18, y + 18), fill=(255, 201, 40, al), outline=(22, 38, 74, al), width=4)
            for k2 in (0, 1): dd.polygon([(xm - 10 + 14 * k2, y - 40), (xm - 10 + 14 * k2, y - 24), (xm + 2 + 14 * k2, y - 32)], fill=(22, 38, 74, al))
        elif kind == "sw7":                       # 20：右の図（スイッチ 1 つの形が、言うたびに替わる）
            kd = "tube"
            for tt, kk2 in ((PL.T_SH[0], "bean"), (PL.T_SH[1], "ic"), (PL.T_SH[2], "sand"), (PL.T_SH[3], "none"), (PL.T_VIRUS7, "virus")):
                if t >= tt: kd = kk2; tch = tt
            kk = 1.0 if kd != "tube" else k   # flash_check・確認役 3 回目：替わるたびに小さく出た → そのまま入れかえる
            spr = _icon7(kd); _paste(base, spr[0], 1060, 330, kk, a)   # 確認役 v8 の 2 回目 C：替わるたびに 1 コマ、まん中寄りに小さく出た → 図の場所を中心に大きくする
            spl, off = tag_sprite(NAMES7[kd], 50, YEL); _paste(base, spl, min(1060, 1265 - spl.width / 2), 500, kk, a)   # 確認役 v8 の 6：名前は図の下の大きな札
        elif kind == "span7":                     # 21-04：光る 1 列の両はしに矢印と「粒 数十個ほど」
            qa, qb = where(p["a"], t), where(p["b"], t)
            if qa is None or qb is None: continue
            if t >= p["t_end"]:
                dd = ImageDraw.Draw(base); col = (255, 201, 40, int(255 * a))
                _arrow2(dd, (qa[0], qa[1] - 40), (qb[0], qb[1] - 40), col)
            spr, off = tag_sprite(p["text"], 52, YEL)
            _paste(base, spr, (qa[0] + qb[0]) / 2, min((qa[1] + qb[1]) / 2 - 100, SUB_TOP - 80), k, a)
        elif kind == "x7":                        # 21-06：粒の横に、粒より小さなスイッチの絵（青緑）と赤い ×
            q = where(p["obj"], t)
            if q is None: continue
            dd = ImageDraw.Draw(base); al = int(255 * a); x, y = q[0] + 190, q[1] - 10   # 一覧：× の下の絵が見えなかった → 絵を大きく、× を細く
            for ox in (-26, 26): dd.rectangle((x + ox - 16, y - 16, x + ox + 16, y + 16), fill=(47, 200, 186, al))
            dd.rectangle((x - 12, y - 6, x + 12, y + 6), fill=(47, 200, 186, al))
            r_ = 48 * k
            dd.line((x - r_, y - r_, x + r_, y + r_), fill=(226, 58, 48, al), width=7); dd.line((x - r_, y + r_, x + r_, y - r_), fill=(226, 58, 48, al), width=7)
            spl, off = tag_sprite("もっと小さな スイッチ", 40, TEAL, WHITE); _paste(base, spl, x + 120, y + 78, k, a)   # 5 回目：粒にかかった → × の右下（上では「粒（原子）」の札に重なった）   # 確認役 3 回目 17：× の付いた物に名前がない
        elif kind == "town7":                     # 22-04：スマホの画面に、空から見た町の橙の四角をうっすら（言い終わりにかけて）
            q = where(p["obj"], t)
            if q is None: continue
            u = min(1.0, max(0.0, (t - p["t0"]) / max(0.1, p["t1"] - p["t0"]))) * a
            lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay); hw, hh = p.get("hw", 30), p.get("hh", 30)   # 確認役 v8 の 2 回目 A：スマホより大きな四角が目と足にかかった → スマホの画面の中に入る小さな四角（空から見た町の形）
            dd.rounded_rectangle((q[0] - hw - 6, q[1] - hh - 26, q[0] + hw + 6, q[1] + hh + 26), 8, fill=(22, 38, 74, int(235 * u)))   # 4 回目：アイコンが橙っぽくなるだけで町に見えない → 画面を夜の空の色にして、まん中に光る町の四角
            dd.rectangle((q[0] - hw, q[1] - hw, q[0] + hw, q[1] + hw), fill=(255, 154, 60, int(255 * u)), outline=(255, 210, 150, int(255 * u)), width=3)
            base.alpha_composite(lay)
        elif kind == "fade7":                     # 動画の終わり：絵を暗く
            u = min(1.0, max(0.0, (t - p["t0"]) / max(0.1, p["t1"] - p["t0"])))
            base.alpha_composite(Image.new("RGBA", base.size, (0, 0, 0, int(255 * u))))
        elif kind == "livepip":                   # 右下の小窓：地上のまるロボ（そのときの絵）
            fr = frame_of(p["clip"], t) if frame_of else None
            if fr is None: continue
            W0, H0 = fr.size; fr = fr.crop((int(W0 * 0.2), 0, int(W0 * 0.8), H0))
            sc_ = 200 / fr.size[1]; im = fr.convert("RGBA").resize((int(fr.size[0] * sc_), int(fr.size[1] * sc_)), Image.LANCZOS)   # 確認役：小さい・札の字が 390px で読めない → 大きく
            card = Image.new("RGBA", (im.width + 10, im.height + 10), (255, 255, 255, 255)); card.alpha_composite(im, (5, 5))
            _paste(base, card, 1270 - card.width / 2, SUB_TOP - 12 - card.height / 2, k, a)
            spr, off = tag_sprite("もとの大きさ", 44, NAVY, WHITE); _paste(base, spr, min(1270 - card.width / 2, 1265 - spr.width / 2), SUB_TOP - 12 - card.height - 30, k, a)
        elif kind == "sqdims":                    # 12-03：四角の上の辺・左の辺に寸法の矢印と「約 13.5 km」
            qs = [where("sq%d" % i, t) for i in range(4)]
            if any(q is None for q in qs): continue
            dd = ImageDraw.Draw(base); col = (255, 201, 40, int(255 * a))
            o = 22
            _arrow2(dd, (qs[3][0], qs[3][1] + 8), (qs[2][0], qs[2][1] + 8), col); _arrow2(dd, (qs[0][0] - o, qs[0][1]), (qs[3][0] - o, qs[3][1]), col)
            spr, off = tag_sprite("約 13.5 km", 44, YEL)
            _paste(base, spr, (qs[3][0] + qs[2][0]) / 2, (qs[3][1] + qs[2][1]) / 2 + 40, k, a)   # 下書きの一覧：上の辺の外では右上の数の札に重なった → 辺の内側
            _paste(base, spr, max(spr.width / 2 + 10, (qs[0][0] + qs[3][0]) / 2 - o - spr.width / 2 - 6), (qs[0][1] + qs[3][1]) / 2, k, a)
        elif kind == "walker":
            base.alpha_composite(walker_layer(t, p, base.size, where))
            if t >= p["t_clock"]:                 # 確認役：はじめ「歩いて」だけの白い札だった → 言う時に全部の字で出す
                spc = clock_sprite(True); _paste(base, spc, 20 + spc.width / 2, 170, *_pop(t, p["t_clock"], t1))   # 下書きの一覧：左の「約 13.5 km」に重なった → 上
        elif kind == "skytree":
            spr = skytree_sprite(t, p); _paste(base, spr, 20 + spr.width / 2, 390, k, a)   # 下書きの一覧：字幕の帯にかかった → 上
    return base
