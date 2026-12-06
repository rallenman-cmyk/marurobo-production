# 11本目（飛行機のトイレ）：3D の上に重ねる 2D（札・題・もう一度の絵のふち・もしもの絵のふち・時計の帯・家のトイレの小窓・物さし）
#   20本目の overlays20.py の作りを写した。一覧 EVENTS：(始め, 終わり, 種類, 中身)。時刻は声の時刻（言葉に合わせる所は wp。plan20.py と同じ時刻）
#   決まり：札の答えは、その言葉を言う瞬間に出す。字幕の帯（y 560 より下）に置かない。下の字幕と同じことを上に書かない（単語・数字・ラベルだけ）
#   字の大きさ：数字は 56 以上、ほかは 44〜48（1280×720）。3D の中に字を書かないので、字は全部ここ
#   色（最後まで同じ）：空気の流れ＝白／コンピューターの合図＝青緑（5章から）／もしもの絵＝紫のふち／もう一度の絵＝白いふちと「さっき」
import os, sys, math, random
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep04_robot", "look"))
import design as D
import timing as T
import plan11 as PL
s, e, w, wp = T.s, T.e, T.w, T.wp
YEL = (255, 201, 40); NAVY = D.NAVY; WHITE = (255, 255, 255); RED = (226, 58, 48)
ORANGE = (255, 138, 31); TEAL = (47, 200, 186); GREY = (150, 158, 170); LGREY = (214, 219, 226)
SUB_TOP = 560
T_SENS = PL.T_SENS26
TEX11 = os.environ.get("TEX11") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex11")
_cache = {}
EVENTS = None
PURPLE = (150, 96, 210)



# ---------------------------------------------------------------- 一覧（絵コンテ表 ../絵コンテ_v1.md）
R_HOLD = []   # もう一度の絵（白いふち・「さっき」）の時刻の範囲


def ev_list():
    E = []
    add = lambda *a: E.append(a)
    # ---- 冒頭
    add(wp("01-01", "1万メートル") - 0.05, e("01-01") + 0.3, "tag", dict(text="高さ 1万m", pos=(1080, 70), size=48, bg=WHITE))
    add(wp("01-04", "流すボタン") - 0.05, e("01-04") + 0.3, "tag", dict(text="流すボタン", pos=(640, 70), size=48, bg=WHITE))   # 描いた絵：白い四角だけでは、何のボタンか分からない
    add(PL.T_CONF2, e("02-03") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    add(s("03-05") + 0.1, s("04-01") + 0.2, "bubble", dict(obj="maru_w_top", icon="drop", dx=-10))   # v4 のコメント「そらにで出てくる吹き出しもう少し長くうつして」：0.9 秒だけだった → 「……まさか」から次の文の頭まで（約 2.9 秒）     # 空から雲へ落ちていくウンチの絵（字なし）
    add(wp("03-04", "1万メートル") - 0.05, e("03-04") + 0.3, "tag", dict(text="高さ 1万m", pos=(1080, 70), size=48, bg=WHITE))
    add(s("04-02") - 0.1, e("04-04") + 0.45, "replay", {})                                        # もう一度の絵：白いふちと「さっき」
    add(s("04-03") - 0.05, e("04-03") + 0.3, "home", dict(pos=(1040, 300)))                       # 家のトイレの小窓（たっぷりの水）
    add(wp("04-04", "どうやって") - 0.1, e("04-04") + 0.3, "ring", dict(obj="hole", r=60))
    add(wp("04-04", "どうやって") - 0.1, e("04-04") + 0.3, "qmark", dict(pos=(1160, 110)))
    add(e("04-06") + 0.1, s("05-01") - 0.5, "title", {})   # 一瞬の絵の点検：題が消えきる前に「さっき」の時計の帯が重なった → 題を 0.35 秒早く消す
    # ---- 1章
    add(s("05-01") - 0.3, e("05-07") + 0.45, "replay", {})
    add(s("05-01") - 0.3, e("05-07") + 0.45, "clockbar", dict(t_push=PL.T_R_PUSH, t_water=PL.T_R_WATER, t_open=PL.T_R_OPEN))
    add(wp("05-05", "ふたが") - 0.1, e("05-05") + 0.4, "ring", dict(obj="hole", r=70))
    add(s("06-02") - 0.05, e("06-02") + 0.3, "ifframe", {})
    add(wp("06-04", "底の穴") - 0.1, e("06-04") + 0.3, "ring", dict(obj="hole", r=60))
    add(wp("06-05", "何が") - 0.1, e("06-05") + 0.3, "qmark", dict(pos=(1160, 110)))
    add(wp("06-06", "あの少しの") - 0.1, e("06-06") + 0.4, "clockbar", dict(t_push=None, hi=(0.0, 2.0)))
    add(PL.T_NEWPOO, e("06-07") + 0.3, "tag", dict(text="実験用のウンチ", pos=(880, 80), size=46, bg=WHITE))   # 確認役：流したはずのウンチがまた便器にあり「また？」と迷う → 札で
    # ---- 2章
    add(wp("08-04", "この白い線") - 0.1, e("08-04") + 0.3, "airarrow", dict(pos=(780, 120), **{"from": (240, 210)}))   # v5 のコメント：穴はふちの向こうに隠れ、矢印の先が便器に付いた → 白い線がいちばん通る所（ウンチの右上、ふちの内の暗い所。うずの点を 24 か所測ると、ふちの内の点はふちに隠れていたので、絵で決めた。F08b のカメラはほぼ止まっている）を指す。札は右下の便器の壁の上
    add(s("07-04") - 0.05, e("07-04") + 0.3, "tag", dict(text="流すボタン", pos=(640, 70), size=48, bg=WHITE))   # F07c：ボタンの寄り（まるロボがいないので、何のボタンかを札で）
    add(wp("09-02", "後ろの方") - 0.1, e("09-02") + 0.3, "tag", dict(text="前", obj="x_front", dx=-60, dy=-90, size=48, bg=WHITE))   # 確認役：透かした機体の前と後ろが分からない
    add(wp("09-02", "後ろの方") - 0.1, e("09-02") + 0.3, "tag", dict(text="後ろ", obj="x_back", dx=60, dy=-90, size=48, bg=YEL))
    add(PL.T_BIG - 0.05, PL.T_BIG + 0.9, "speed", {})                                              # 確認役：「ビュンッ」で止まった管が映るだけ → 速さの線
    add(wp("09-05", "ゆっくり") - 0.1, s("09-06") - 0.05, "tag", dict(text="ゆっくり", pos=(150, 70), size=48, bg=WHITE))
    add(s("09-06") - 0.05, e("09-07") + 0.3, "tag", dict(text="本当の速さ", pos=(170, 70), size=48, bg=YEL))
    add(wp("09-09", "長さ約60メートル") - 0.1, e("09-10") + 0.4, "ruler", dict(t_2s=wp("09-09", "約2秒") - 0.1, t_pool=wp("09-10", "25メートル") - 0.1))
    add(wp("10-04", "タンク") - 0.1, e("10-05") + 0.3, "tag", dict(text="タンク", pos=(330, 230), size=56, bg=YEL))   # 3 秒ごとの点検：上のまん中では入口の管の口に重なった → 左の壁
    add(PL.T_X_TANK, e("10-06") + 0.3, "ring", dict(obj="x_tank", r=150, col=YEL))
    add(s("11-04") + 0.3, e("11-04") + 0.3, "arrow", dict(a="x_exit_in", b="x_exit_out", label="機体の外へ", col=WHITE))   # v1 のコメント「外に出てるのが分かりにくい」
    add(wp("11-06", "ウンチは") - 0.1, e("11-06") + 0.3, "ring", dict(obj="poo", r=70))
    add(wp("11-06", "上の出口") - 0.1, e("11-06") + 0.3, "ring", dict(obj="outlet", r=90))
    # ---- 3章（絵コンテ ../絵コンテ_3to5.md）
    add(PL.T_CONF12, e("12-01") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    add(s("12-02") - 0.1, s("12-03") - 0.1, "pip", dict(clip="R04b", src=s("04-02") + 2.6, pos=(220, 150), w=384, tag=("さっき", WHITE)))
    add(s("12-03") - 0.1, e("12-03") + 0.4, "pip", dict(clip="F12w", src=s("12-03"), pos=(220, 150), w=384, tag=("窓の外", WHITE)))   # 確認役：F04c ではまるロボの後ろ姿が大きく映った → 雲だけの F12w
    add(s("13-01") + 0.2, e("13-01") + 0.3, "tag", dict(text="前", obj="x_front", dx=-60, dy=-90, size=48, bg=WHITE))   # 確認役：3章の透かした機体にも前と後ろの札がなかった
    add(s("13-01") + 0.2, e("13-01") + 0.3, "tag", dict(text="後ろ", obj="x_back", dx=60, dy=-90, size=48, bg=YEL))
    add(PL.T_DOTS + 0.3, e("13-02") + 0.3, "tag", dict(text="空気のつぶ", obj="x_cabin", dy=0, size=48, bg=WHITE))   # 確認役（2 回目）：dy −150 では外の空に出た → 機内のつぶの上
    add(wp("13-06", "4分の1") - 0.6, e("13-06") + 0.3, "countbox", dict(rows=[("地上", 4), ("高さ 1万m", 1)], note="約 1/4", t_note=wp("13-06", "4分の1") - 0.1))
    add(s("13-07") - 0.05, e("13-07") + 0.3, "livepip", dict(clip="F13m"))   # 右下（透かした絵を +y から撮るようにしたので、右は機首・左がしっぽとタンク。左下はタンクを隠した）
    add(wp("13-08", "空気を") - 0.2, e("13-08") + 0.3, "arrow", dict(a="x_intake", b="x_cabin8", label="送りこむ", col=WHITE, wide=True))   # 確認役：小さな矢印 1 本では見えなかった → 太く、つばさの付け根の下から（3D のつぶの流れと同じ道）
    add(wp("13-09", "4分の3") - 0.6, e("13-09") + 0.3, "countbox", dict(rows=[("地上", 4), ("機内", 3)], note="約 3/4 より濃く", t_note=wp("13-09", "4分の3") - 0.1))
    add(s("14-01") - 0.1, e("14-06") + 0.3, "ifframe", {})
    add(s("14-01") + 0.3, e("14-03") + 0.3, "tag", dict(text="機内", obj="cab14", size=46, bg=WHITE))   # 確認役：寄りの絵で、どこが機内でどこが外か分からなかった
    add(s("14-01") + 0.3, e("14-03") + 0.3, "tag", dict(text="外", obj="out14", size=46, bg=YEL))
    add(s("14-05") + 0.2, e("14-05") + 0.3, "arrow", dict(a="x_tube", b="x_tube_out", label=None, col=WHITE))
    # 確認役：「濃い」が機体の上の外の空に出て、中身と逆に読めた → 「濃い」は機内（客室）の上に重ね、「うすい」は機体の外（管の出口の下）
    add(s("14-05") + 0.2, e("14-05") + 0.3, "tag", dict(text="濃い", obj="x_cabin", dx=200, dy=0, size=48, bg=WHITE))
    add(s("14-05") + 0.2, e("14-05") + 0.3, "tag", dict(text="うすい", obj="x_tube_out", dx=0, dy=70, size=48, bg=YEL))
    add(wp("14-06", "風船の") - 0.1, e("14-06") + 0.3, "balloon", dict(t_open=wp("14-06", "勢いよく") - 0.3))
    add(PL.T_FLOW15 + 0.2, e("15-04") + 0.3, "tag", dict(text="濃い", obj="x_cab15", dy=0, size=48, bg=WHITE))   # 確認役：「うすい」がタンクの上（機体の中）に出た → 「濃い」は機内、「うすい」は出口の外
    add(PL.T_FLOW15 + 0.2, e("15-04") + 0.3, "tag", dict(text="うすい", obj="x_route_out", dx=60, dy=70, size=48, bg=YEL))
    # 確認役：便器がどこか・道の名前がなく、道をたどれなかった → 「トイレ」「タンク」「外」
    add(s("15-01") + 0.4, e("15-03") + 0.3, "tag", dict(text="トイレ", obj="x_route_in", dy=-90, size=46, bg=WHITE))
    add(s("15-01") + 0.4, e("15-03") + 0.3, "tag", dict(text="タンク", obj="x_tank15", dy=-100, size=46, bg=WHITE))
    add(PL.T_ROUTE15 + 0.6 * 6, e("15-03") + 0.3, "tag", dict(text="外", obj="x_route_out", dx=60, dy=60, size=46, bg=YEL))
    add(PL.T_POO15 + 0.1, e("15-05") + 0.3, "ring", dict(obj="x_poo_dot", r=40, col=YEL))   # 文ごとの点検：引きの絵ではウンチの印が小さい → 黄色い輪と札で追う
    add(PL.T_POO15 + 0.1, e("15-05") + 0.3, "tag", dict(text="ウンチ", obj="x_poo_dot", dy=-110, size=46, bg=WHITE))
    add(s("15-06") + 0.1, e("15-06") + 0.4, "tag", dict(text="空気が運ぶ", pos=(640, 90), size=56, bg=YEL))
    add(s("15-06") - 0.05, e("15-06") + 0.3, "livepip", dict(clip="T15m"))   # 確認役：台本 15-06 の「まるロボの小窓でうなずく」がなかった
    # ---- 4章
    add(PL.T_M4 + 0.2, PL.T_M4 + 2.6, "tag", dict(text="元の大きさに", pos=(640, 90), size=52, bg=YEL))   # v7 のコメント（7:02）「まるロボが光る意味わかんない」→ 光る玉をやめて大きくなる動きに。何が起きたかを札で
    add(s("16-02") + 0.2, e("16-02") + 0.3, "tag", dict(text="空気の音", pos=(640, 90), size=52, bg=WHITE))
    add(wp("16-04", "ストロー") - 0.3, e("16-04") + 0.3, "card", dict(fn="straw", pos=(230, 180)))
    add(s("17-01") + 0.3, e("17-01") + 0.3, "bubble", dict(obj="maru4_top", icon="?"))
    add(s("17-02") + 0.2, e("17-04") + 0.3, "card", dict(fn="home_big", pos=(960, 300), t_flow=wp("17-03", "たっぷり") - 0.2))
    add(s("17-02") + 0.2, e("17-04") + 0.3, "tag", dict(text="飛行機", pos=(300, 80), size=52, bg=WHITE))
    add(s("17-02") + 0.4, e("17-04") + 0.3, "tag", dict(text="家", pos=(960, 80), size=52, bg=WHITE))
    add(wp("17-05", "水は") - 0.2, e("17-05") + 0.3, "card", dict(fn="scale", pos=(1000, 220), t_drop=wp("17-05", "重い") - 0.2))
    add(s("17-06") - 0.1, e("17-06") + 0.3, "card", dict(fn="fuel", pos=(1000, 220), t0=s("17-06")))
    add(s("17-07") + 0.3, e("17-07") + 0.3, "tag", dict(text="空気で運ぶ", pos=(330, 90), size=50, bg=YEL))
    add(wp("17-07", "水は") - 0.1, e("17-07") + 0.3, "tag", dict(text="水は少し", pos=(950, 90), size=50, bg=WHITE))
    add(s("17-08") + 0.1, e("17-09") + 0.3, "card", dict(fn="old", pos=(970, 270), t_flow=s("17-09")))
    # ---- 5章
    add(s("18-01") - 0.1, e("18-02") + 0.3, "pip", dict(clip="R05a3", src=wp("05-03", "ちょろっ") + 0.4, pos=(180, 120), w=320, tag=("さっき", WHITE)))   # 確認役（2 回目）：小窓がまるロボの体に重なった → 小さく左上へ
    add(s("18-03") + 0.2, e("18-03") + 0.3, "bubble", dict(obj="maru4_top", icon="?"))
    add(s("18-06") + 0.1, e("18-06") + 0.4, "tag", dict(text="小さなコンピューター", obj="pcb", dx=-260, dy=-150, size=48, bg=YEL))
    add(s("19-01") + 0.3, e("19-01") + 0.3, "tag", dict(text="合図", obj="button", dx=0, dy=-75, size=50, bg=WHITE))   # ボタンのすぐ上（まるロボが一歩さがって見えるボタンを指す）
    add(PL.T_SIG19 + 0.1, e("19-02") + 0.3, "tag", dict(text="「流して」", obj="pcb", dx=-200, dy=-150, size=48, bg=WHITE))
    add(s("19-03") - 0.1, e("19-03") + 0.3, "card", dict(fn="remote", pos=(1010, 200), t_push=wp("19-03", "ボタンを") + 0.2))
    add(PL.T_LINES19, e("19-05") + 0.3, "link", dict(a="pcb", b="water_port"))   # 確認役（2 回目）：板からの 3D の線は便器と壁の中で切れて見え、丸まで届かなかった → 2D の光る線でつなぐ
    add(PL.T_LINES19 + 0.4, e("19-05") + 0.3, "link", dict(a="pcb", b="flap_port"))
    add(PL.T_LINES19 + 0.4, e("19-05") + 0.3, "ring", dict(obj="water_port", r=50, col=TEAL))
    add(PL.T_LINES19 + 0.8, e("19-05") + 0.3, "ring", dict(obj="flap_port", r=55, col=TEAL))
    add(PL.T_LINES19 + 0.4, e("19-05") + 0.3, "tag", dict(text="水を出す口", obj="water_port", dx=170, dy=-130, size=46, bg=WHITE))
    add(PL.T_LINES19 + 0.8, e("19-05") + 0.3, "tag", dict(text="底のふた", obj="flap_port", dx=-190, dy=-40, size=46, bg=WHITE))
    CK = dict(map=[(-1e9, 0.0), (PL.T_PUSH20, 0.0), (PL.T_W20 - 1.2, 0.0), (PL.T_W20, 1.8), (wp("20-13", "底のふたを") - 0.6, 1.8), (wp("20-13", "底のふたを"), 2.0),
                   (PL.T_RUN20, 2.0), (PL.T_CLOSE20, 6.0)],
              marks=[(1.8, "水", PL.T_W20), (2.0, "ふた", wp("20-13", "底のふたを")), (6.0, "閉じる", PL.T_CLOSE20)],
              bands=[(0.0, 2.0, wp("20-04", "約2秒") - 0.1, e("20-04") + 0.3), (2.0, 6.0, PL.T_RUN20, e("20-16") + 0.3), (0.0, 6.0, s("20-18") + 0.2, e("20-18") + 0.3)])
    add(s("20-01") + 0.1, s("20-07") - 0.05, "clockbar2", CK)
    add(s("20-10") - 0.1, e("20-19") + 0.4, "clockbar2", CK)
    add(s("20-04") - 0.35, e("20-04") + 0.3, "tag", dict(text="約 2 秒", pos=(1070, 300), size=56, bg=YEL))
    add(s("20-06") + 0.2, e("20-06") + 0.3, "bubble", dict(obj="maru4_top", icon="?", pos=(880, 420)))   # 札の重なりの点検：頭の上だと時計の帯に重なった → 頭の右・帯の下（頭のてっぺんが画面の外なので場所で決める）
    add(wp("20-07", "吸いこむ力") - 0.1, e("20-09") + 0.3, "tag", dict(text="吸いこむ力をためる", pos=(640, 90), size=52, bg=YEL))
    add(s("20-08") - 0.05, e("20-08") + 0.3, "livepip", dict(clip="F20m"))
    add(wp("20-15", "4秒") - 0.2, e("20-15") + 0.3, "tag", dict(text="約 4 秒", pos=(1000, 300), size=56, bg=YEL))
    add(s("20-18") + 0.2, e("20-18") + 0.4, "tag", dict(text="あるトイレの一例", pos=(640, 300), size=56, bg=WHITE))
    for i, (w_, lab) in enumerate((("力を", "ためる"), ("便器を", "洗う"), ("吸い出して", "吸い出す"))):
        add(wp("20-19", w_) - 0.1, e("20-19") + 0.4, "tag", dict(text="%d %s" % (i + 1, lab), pos=(330 + i * 310, 320), size=52, bg=YEL if i == 0 else WHITE))
    add(s("20-20") + 0.3, e("20-20") + 0.3, "tag", dict(text="順番と時間を守る", obj="pcb", dx=-280, dy=-150, size=48, bg=YEL))
    add(PL.T_SENSOR21 + 0.1, e("21-01") + 0.3, "tag", dict(text="センサー", obj="sensor", dx=-120, dy=-120, size=48, bg=WHITE))
    add(PL.T_WALK21 + 0.3, PL.T_FLUSH21 + 0.2, "fan", dict(obj="sensor"))
    add(s("21-05") - 0.1, e("21-06") + 0.3, "card", dict(fn="faucet", pos=(1010, 200), t_hand=wp("21-05", "手を") + 0.1))
    add(s("21-06") + 0.2, e("21-06") + 0.3, "tag", dict(text="新しい機体では選べる", pos=(640, 470), size=48, bg=YEL))
    # 文ごとの点検：2 枚とも、まるロボの顔の上に重なった → ボタン・板の右へ
    add(wp("21-07", "合図を") - 0.1, e("21-07") + 0.3, "tag", dict(text="合図", obj="button", dx=150, dy=-60, size=48, bg=WHITE))
    add(wp("21-07", "決まった順番") - 0.1, e("21-07") + 0.3, "tag", dict(text="決まった順番", obj="pcb", dx=260, dy=30, size=48, bg=YEL))

    # ---- 6章（絵コンテ ../絵コンテ_6toEnd.md）
    add(s("22-01") + 0.3, e("22-02") + 0.3, "tag", dict(text="地上", pos=(1130, 70), size=52, bg=YEL))
    add(wp("22-03", "機内も外も") - 0.1, e("22-03") + 0.3, "tag", dict(text="機内", obj="x_cabin", dy=0, size=48, bg=WHITE))
    add(wp("22-03", "機内も外も") - 0.1, e("22-03") + 0.3, "tag", dict(text="外", obj="x_out", dx=-260, dy=-40, size=48, bg=WHITE))   # 文ごとの一覧：「機内」と重なった → 左上の外の空へ
    add(wp("22-03", "空気の濃さは同じ") - 0.1, e("22-03") + 0.3, "tag", dict(text="同じ", pos=(640, 90), size=56, bg=YEL))
    add(s("22-04") + 0.05, s("22-05") - 0.1, "pip", dict(clip="E14a", src=wp("14-03", "一気に") + 0.8, pos=(270, 180), w=480, tag=("さっき", WHITE)))   # 確認役：小さくて中が読めなかった
    add(s("22-05") - 0.1, e("22-05") + 0.3, "pip", dict(clip="E14a", src=wp("14-03", "一気に") + 1.4, pos=(270, 180), w=480, tag=("濃い → うすい", WHITE)))
    add(s("22-05") + 0.3, e("22-05") + 0.3, "parrow", dict(a=(262, 150), b=(262, 290)))   # 確認役 2 回目：小窓の中に流れの向きがなかった → 管の口から外へ向く矢印
    add(s("22-06") - 0.05, e("22-06") + 0.3, "ifframe", {})
    add(s("22-06") + 0.3, e("22-06") + 0.3, "tag", dict(text="機内", obj="cab14", size=46, bg=WHITE))
    add(s("22-06") + 0.3, e("22-06") + 0.3, "tag", dict(text="外", obj="out14", size=46, bg=WHITE))
    add(s("22-06") + 0.3, e("22-06") + 0.3, "tag", dict(text="管", obj="x_tube", dx=110, dy=120, size=46, bg=YEL))   # 確認役：縦の青い棒が管だと分からなかった
    add(wp("22-06", "その流れは") - 0.1, e("22-06") + 0.3, "tag", dict(text="流れない？", pos=(640, 90), size=50, bg=YEL))   # 札の重なりの点検：右上では「機内」と重なった
    add(s("22-07") + 0.5, e("22-07") + 0.3, "bubble", dict(obj="maru4_top", icon="stay", pos=(170, 115)))   # 確認役 2 回目：(330,170) では体の左半分を隠した → 左上の鏡の所   # 確認役：頭の上ではレンズに重なった → 頭の左上の空いた所
    add(wp("23-01", "どうやって") - 0.1, e("23-01") + 0.3, "qmark", dict(pos=(1160, 110)))
    add(PL.T_BLOWER + 0.1, e("23-03") + 0.3, "ring", dict(obj="blower", r=110, col=YEL))
    add(PL.T_BLOWER + 0.1, e("23-04") + 0.3, "tag", dict(text="空気を抜く機械", obj="blower", dy=-160, size=48, bg=YEL))
    add(s("23-05") + 0.2, e("23-05") + 0.3, "tag", dict(text="うすい", obj="x_tank_c", dy=-120, size=50, bg=YEL))
    add(PL.T_FLOW23 + 0.2, e("23-06") + 0.3, "tag", dict(text="濃い", obj="x_cab15", dy=0, size=48, bg=WHITE))
    add(PL.T_FLOW23 + 0.2, e("23-06") + 0.3, "tag", dict(text="うすい", obj="x_tank15", dy=-100, size=48, bg=YEL))
    add(s("23-07") + 0.05, e("23-07") + 0.4, "pip", dict(clip="X20c2", src=s("20-09") + 2.0, pos=(220, 150), w=384, tag=("空の上", WHITE)))
    add(wp("23-07", "地上では") - 0.1, e("23-07") + 0.4, "tag", dict(text="地上", pos=(1110, 90), size=52, bg=YEL))
    add(s("24-01") + 0.2, e("24-01") + 0.3, "tag", dict(text="空の上", pos=(1100, 90), size=52, bg=WHITE))
    add(wp("24-02", "休んでいて") - 0.1, e("24-02") + 0.3, "tag", dict(text="休み", obj="blower", dy=-170, size=50, bg=WHITE))
    add(wp("24-03", "誰が") - 0.1, e("24-03") + 0.3, "qmark", dict(pos=(1160, 110)))
    add(PL.T_ALT + 0.1, e("24-04") + 0.4, "ring", dict(obj="alt_pcb", r=95, col=TEAL))
    add(PL.T_ALT + 0.1, e("24-04") + 0.4, "tag", dict(text="高さを見るコンピューター", obj="alt_pcb", dy=-150, size=46, bg=YEL))
    AB = dict(keys=[(s("24-05"), 0.5), (s("24-05") + 0.8, 0.78), (s("24-05") + 1.8, 0.3), (PL.T_SPIN2 - 0.5, 0.1), (wp("24-07", "高く上がって") + 0.3, 0.1), (wp("24-07", "高く上がって") + 1.6, 0.85)],
              zones=[(s("24-06") + 0.2, e("24-06") + 0.3, 0.0, 0.3, TEAL, "動かす"), (wp("24-07", "十分うすく") - 0.1, e("24-07") + 0.3, 0.55, 1.0, LGREY, "休む"),
                     (wp("24-08", "より下で") - 0.1, e("24-08") + 0.4, 0.0, 4.9 / 12.0, TEAL, "手伝う")],
              t_line=wp("24-08", "約4,900メートル") - 0.1)
    AB_KEEP = AB   # 本番の 3 秒ごとの見直し：24-08 と 24-09 の帯のあいだで 0.25 秒消えた → 24-09 の帯と 1 つにまとめる（下の AB2 のあと）
    add(wp("24-08", "ある機体の例") - 0.1, e("24-08") + 0.4, "tag", dict(text="ある機体の例", pos=(640, 90), size=48, bg=WHITE))
    add(s("24-05") + 0.05, e("24-07") + 0.3, "livepip", dict(clip="F24m", top=True))
    # 確認役：空を飛ぶ機体の引きに 2 枚の札では「地上」と合わなかった → 高さの帯の上（高い空）と下（地上）に分けて出す
    AB2 = dict(keys=[(s("24-09"), 0.85), (wp("24-09", "地上では機械が") - 0.1, 0.85), (wp("24-09", "地上では機械が") + 0.6, 0.1)],
               zones=[(wp("24-09", "空の上では") - 0.1, e("24-09") + 0.3, 0.55, 1.0, LGREY, "外の空気"), (wp("24-09", "地上では機械が") - 0.1, e("24-09") + 0.3, 0.0, 0.3, TEAL, "機械")], t_line=1e9)
    add(s("24-05") - 0.1, e("24-09") + 0.3, "altband", dict(keys=AB_KEEP["keys"] + AB2["keys"], zones=AB_KEEP["zones"] + AB2["zones"], t_line=AB_KEEP["t_line"]))
    add(wp("24-10", "この高さを見る") - 0.1, e("24-10") + 0.3, "ring", dict(obj="alt_pcb", r=95, col=TEAL))
    add(wp("24-10", "この高さを見る") - 0.1, e("24-10") + 0.3, "tag", dict(text="高さを見るコンピューター", obj="alt_pcb", dy=-150, size=46, bg=YEL))
    # ---- 7章
    add(s("25-01") + 0.2, e("25-01") + 0.3, "qmark", dict(pos=(1160, 110)))
    add(s("25-02") + 0.2, e("25-02") + 0.3, "wallclock", dict(pos=(1120, 150)))
    CNT = [(s("25-04") + 0.4, 0)] + [(t_, i + 1) for i, t_ in enumerate(PL.T_CNT)]
    add(s("25-04") + 0.4, e("25-04") + 0.4, "count", dict(obj="x_tank_c", dx=-330, dy=-20, keys=CNT))   # 確認役：「タンクの横」なのにタンクの上だった → 左の横（右は小窓）   # 文ごとの一覧：右では小窓の「さっき」と重なった → タンクの上
    add(s("25-04") + 0.05, PL.T_CNT[2] + 0.7, "livepip", dict(clip="F25m", tag="さっき"))   # 確認役 2 回目：終わりでこちらを向き、押す所でなくなった → 3 回目を押したあとで消す   # 25-03 で押した所の、もう一度の小窓（数字は 0 から）
    add(s("25-05") - 0.1, e("25-05") + 0.3, "count", dict(obj="button", dx=0, dy=-110, keys=[(s("25-05") - 0.1, 3)]))
    add(T_SENS - 0.0, e("26-02") + 0.3, "ring", dict(obj="x_sensor", r=60, col=YEL))
    add(T_SENS - 0.0, e("26-02") + 0.3, "tag", dict(text="音で測るセンサー", obj="x_sensor", dy=-130, size=48, bg=YEL))
    add(s("26-03") - 0.1, e("26-03") + 0.3, "card", dict(fn="waves", pos=(1010, 220), t_water=wp("26-03", "水の中") - 0.1))
    SON = dict(obj="sensor_gap", modes=[(s("26-04") + 0.3, "thin"), (PL.T_FULL, "thick"), (s("26-08"), "thin"), (PL.T_WRONG, "thick")])
    add(s("26-04") + 0.3, e("26-08") + 0.3, "sonar", SON)
    add(wp("26-04", "小さなすき間に") - 0.1, e("26-05") + 0.3, "tag", dict(text="すき間", obj="sensor_gap", dx=0, dy=-120, size=48, bg=WHITE))
    add(s("26-07") + 0.1, e("26-07") + 0.3, "tag", dict(text="いっぱい", pos=(640, 90), size=56, bg=YEL))
    add(PL.T_WRONG + 0.2, e("26-08") + 0.3, "tag", dict(text="まちがい", obj="sensor_gap", dx=0, dy=-120, size=50, bg=YEL))
    add(s("26-08") + 0.05, e("26-08") + 0.3, "livepip", dict(clip="F26m"))
    add(wp("26-09", "流した回数") - 0.1, e("26-10") + 0.3, "count", dict(obj="x_tank_c", dx=0, dy=-150, keys=[(wp("26-09", "流した回数") - 0.1, 3)], bg=YEL))
    add(wp("26-09", "タンクの重さ") - 0.1, e("26-09") + 0.3, "ring", dict(obj="x_scale", r=170, col=YEL))
    add(wp("26-09", "タンクの重さ") - 0.1, e("26-10") + 0.3, "tag", dict(text="重さ", obj="x_scale", dx=-300, dy=0, size=48, bg=WHITE))
    add(wp("26-10", "1つの見張りが") - 0.1, e("26-10") + 0.3, "ring", dict(obj="x_sensor", r=60, col=RED))
    add(wp("26-10", "1つの見張りが") - 0.1, e("26-10") + 0.3, "tag", dict(text="センサー", obj="x_sensor", dx=-170, dy=-70, size=46, bg=WHITE))   # 確認役：赤い輪だけでは何か分からなかった
    add(wp("26-10", "ほかの見張りで") - 0.1, e("26-10") + 0.3, "ring", dict(obj="x_scale", r=170, col=TEAL))
    add(s("26-10") + 0.05, e("26-10") + 0.3, "livepip", dict(clip="F26n", top=True))   # 確認役 2 回目：右下では高さの板を隠した → 右上
    add(s("27-01") + 0.2, e("27-01") + 0.3, "qmark", dict(pos=(1160, 110)))
    add(PL.T_PUSH27 + 0.6, PL.T_HALT27 + 1.2, "link", dict(a="pcb", b="flap_port", stop=0.45))   # 27-02：板から底のふたへの線が途中で止まる
    add(PL.T_PUSH27 + 0.6, PL.T_HALT27 + 1.2, "ring", dict(obj="flap_port", r=55, col=TEAL))
    add(PL.T_PUSH27 + 0.6, PL.T_HALT27 + 1.2, "tag", dict(text="底のふた", obj="flap_port", dx=-190, dy=-40, size=46, bg=WHITE))
    add(PL.T_HALT27, e("27-02") + 0.4, "tag", dict(text="止める", obj="pcb", dx=160, dy=-110, size=50, bg=YEL))   # 確認役：まるロボの頭に重なった → 板の右上   # 文ごとの一覧：線が途中で止まるだけでは分かりにくかった → 札
    add(s("27-03") + 0.1, s("27-04"), "card", dict(fn="crew", pos=(640, 290), t_alert=wp("27-03", "タンクがいっぱい") - 0.1))
    for ob_ in ("x_sensor", "x_lav_pcb", "alt_pcb"):
        add(wp("27-05", "センサーとコンピューターが") - 0.1, e("27-05") + 0.3, "ring", dict(obj=ob_, r=55 if ob_ != "alt_pcb" else 70, col=TEAL))
    # ---- 8章
    add(wp("28-02", "小さなふた") - 0.1, e("28-02") + 0.3, "ring", dict(obj="hatch", r=70, col=YEL))
    add(wp("28-02", "小さなふた") - 0.1, e("28-02") + 0.3, "tag", dict(text="ふた", obj="hatch", dy=-120, size=50, bg=WHITE))
    add(wp("28-03", "専用の車") - 0.1, e("28-03") + 0.3, "tag", dict(text="専用の車", obj="truck", dy=-150, size=50, bg=YEL))
    add(s("28-06") - 0.1, e("28-06") + 0.3, "count", dict(obj="x_tank_c", dx=0, dy=-150, keys=[(s("28-06") - 0.1, 48), (PL.T_ZERO, 0)]))
    add(s("28-07") + 0.05, e("28-07") + 0.3, "livepip", dict(clip="G28m"))
    # ---- 9章
    add(s("29-01") + 0.05, e("29-01") + 0.3, "pip", dict(clip="P09d", src=s("09-05") + 1.0, pos=(220, 150), w=384, tag=("さっき", WHITE)))
    add(PL.T_GHOST + 0.3, s("29-03") - 0.05, "tag", dict(text="細い", obj="x_pipe29", dy=-110, size=52, bg=YEL))   # 本番の見直し：29-03 の前の間をのばしたので、字幕より 0.65 秒早く消えた → 次の文まで
    add(PL.T_GHOST + 0.3, s("29-03") - 0.05, "tag", dict(text="まるロボの大きさ", obj="x_ghost", dx=230, dy=0, size=46, bg=WHITE))   # v7 のコメント（7:02 光るまるロボ）と同じ種類：白い影のまるロボも、何か分からない
    add(s("29-01") + 0.3, s("29-03") - 0.05, "tag", dict(text="トイレ", obj="x_route_in", dx=-150, dy=-60, size=48, bg=WHITE))   # 確認役 2 回目：灰色の箱がトイレに見えなかった
    add(s("29-05") + 0.2, e("29-05") + 0.3, "tag", dict(text="トイレ", obj="x_route_in", dx=-150, dy=-60, size=48, bg=WHITE))
    add(s("29-05") + 0.2, e("29-05") + 0.3, "tag", dict(text="細い", obj="x_pipe29", dy=-110, size=52, bg=YEL))
    add(PL.T_CLOG, e("29-06") + 0.3, "xmark", dict(obj="x_clog"))
    add(PL.T_DARK + 1.0, e("29-06") + 0.3, "tag", dict(text="一度に使えない", pos=(640, 90), size=52, bg=YEL))
    add(wp("29-07", "「トイレット") - 0.1, e("29-07") + 0.4, "bigcard", dict(text="トイレットペーパー以外は流さない", pos=(640, 110)))
    # ---- まとめ
    for i, ob_ in enumerate(("x_route_in", "x_pipe30", "x_tank")):
        add(PL.T_R30[i], PL.T_R30[i] + 2.0, "ring", dict(obj=ob_, r=80 if ob_ != "x_tank" else 130, col=YEL))
    add(s("30-03") + 0.05, e("30-03") + 0.3, "pip", dict(clip="G28d", src=wp("28-04", "タンクの中身が") + 1.2, pos=(1060, 150), w=384, tag=("専用の車", WHITE)))
    add(PL.T_FLOW30 + 0.2, e("30-05") + 0.3, "tag", dict(text="濃い", obj="x_cab15", dy=0, size=48, bg=WHITE))
    add(PL.T_FLOW30 + 0.2, e("30-05") + 0.3, "tag", dict(text="うすい", obj="x_route_out", dx=60, dy=70, size=48, bg=YEL))
    for i, ob_ in enumerate(("x_lav_pcb", "alt_pcb", "x_sensor")):
        add(PL.T_C30[i], e("30-06") + 0.3, "ring", dict(obj=ob_, r=40 if ob_ != "alt_pcb" else 48, col=TEAL))   # 直したあとの点検：輪どうしが重なった → 小さく
    return E


def sfx_list():
    """札・図に合わせて鳴らす音：(時刻, 種類, 大きさ)。3D の物が鳴らす音（ボタン・ゴォッ・ふた）は scenes11.py の記録から"""
    L = []
    L.append((e("04-06") + 0.1, "jaan", 0.3))                                       # 題の「ジャン」
    L.append((wp("04-03", "ザーッ") - 0.05, "flush_home", 0.18))   # 点検：文の頭では「ザーッ」より 2.6 秒早かった                               # 家のトイレのザーッ（小さく）
    L.append((wp("01-04", "流すボタン") - 0.05, "pop", 0.2)); L.append((s("07-04") - 0.05, "pop", 0.2))   # 「流すボタン」の札
    L.append((PL.T_NEWPOO, "pop", 0.2)); L.append((wp("09-02", "後ろの方") - 0.1, "pop", 0.2))   # 「実験用のウンチ」「前・後ろ」の札
    L.append((wp("09-05", "ゆっくり") - 0.1, "pop", 0.2)); L.append((s("09-06") - 0.05, "pop", 0.2))
    L.append((wp("09-09", "長さ約60メートル") - 0.1, "pop", 0.22)); L.append((wp("09-09", "約2秒") - 0.1, "pi", 0.22)); L.append((wp("09-10", "25メートル") - 0.1, "pop", 0.2))
    L.append((wp("10-04", "タンク") - 0.1, "pop", 0.25))
    L.append((s("11-04") + 0.3, "pop", 0.2)); L.append((s("11-04") + 0.3, "swish", 0.25))
    L.append((PL.T_DOTS, "twinkle", 0.25)); L.append((PL.T_DOTS + 0.3, "pop", 0.2))                       # 3章：空気のつぶが出る・札
    L.append((wp("13-06", "4分の1") - 0.6, "pop", 0.2)); L.append((wp("13-09", "4分の3") - 0.6, "pop", 0.2))
    L.append((wp("13-08", "空気を") - 0.2, "swish", 0.25))
    L.append((s("14-05") + 0.2, "pop", 0.2)); L.append((wp("14-06", "勢いよく") - 0.3, "pshu", 0.3))
    L.append((PL.T_FLOW15 + 0.2, "pop", 0.2)); L.append((PL.T_FLOW15, "gooo", 0.4)); L.append((s("15-06") + 0.1, "pop", 0.25))
    L.append((s("16-02") + 0.2, "pop", 0.2)); L.append((wp("16-04", "ズズッ") - 0.05, "zuzu", 0.3))                 # 4章
    L.append((wp("17-03", "たっぷり") - 0.2, "flush_home", 0.3)); L.append((wp("17-05", "重い") - 0.2, "thud", 0.3))
    L.append((s("17-06") + 0.6, "pop", 0.2)); L.append((s("17-06") + 1.6, "pop", 0.2)); L.append((s("17-06") + 2.6, "pop", 0.2))
    L.append((s("17-07") + 0.3, "pop", 0.2)); L.append((s("17-09") + 0.2, "rattle", 0.2))
    L.append((s("18-06") + 0.1, "pop", 0.2)); L.append((wp("19-03", "ボタンを") + 0.2, "pi", 0.2))                  # 5章
    L.append((s("20-04") - 0.35, "pop", 0.2)); L.append((wp("20-15", "4秒") - 0.2, "pop", 0.2)); L.append((s("20-18") + 0.2, "pop", 0.25))   # 20-04：声の頭「約」と重なり、聞き取りが「ぎゃく」と聞いた → 文の前の間で鳴らす
    for w_ in ("力を", "便器を", "吸い出して"): L.append((wp("20-19", w_) - 0.1, "pop", 0.2))
    L.append((PL.T_SENSOR21 + 0.1, "pop", 0.2)); L.append((s("21-06") + 0.2, "pop", 0.2))
    # 6章〜まとめ
    for t_ in (s("22-01") + 0.3, wp("22-03", "空気の濃さは同じ") - 0.1, s("22-04") - 0.1, wp("22-06", "その流れは") - 0.1, PL.T_BLOWER + 0.1, s("23-05") + 0.2, PL.T_FLOW23 + 0.2,
               s("23-07") - 0.1, s("24-01") + 0.2, wp("24-02", "休んでいて") - 0.1, PL.T_ALT + 0.1, wp("24-08", "ある機体の例") - 0.1, wp("24-09", "空の上では") - 0.1, wp("24-09", "地上では機械が") - 0.1,
               T_SENS, wp("26-04", "小さなすき間に") - 0.1, s("26-07") + 0.1, PL.T_WRONG + 0.2, wp("26-09", "タンクの重さ") - 0.1, wp("28-02", "小さなふた") - 0.1, wp("28-03", "専用の車") - 0.1,
               PL.T_GHOST + 0.3, PL.T_DARK + 1.0, wp("29-07", "「トイレット") - 0.1, s("30-03") - 0.05):
        L.append((t_, "pop", 0.2))
    for t_ in PL.T_CNT + [PL.T_ZERO]: L.append((t_, "pop_ui", 0.25))
    L.append((s("25-02") + 0.2, "tick", 0.2)); L.append((wp("27-03", "タンクがいっぱい") - 0.1, "chime", 0.25)); L.append((PL.T_CLOG, "x_mark", 0.3))
    L.append((PL.T_FULL, "pi", 0.2)); L.append((PL.T_WRONG, "pi", 0.2))
    for t_ in PL.T_R30 + PL.T_C30: L.append((t_, "pi", 0.18))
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




def _q(kind):
    """吹き出しの中の絵（字なし）：drop＝空から雲へ落ちるウンチ"""
    key = ("bubq", kind)
    if key not in _cache:
        def dr(d, cx, cy, ss, img):
            if kind == "drop":   # 試しの絵：小さくて何か分からなかった → 吹き出しいっぱいに
                d.ellipse((cx - 64 * ss, cy + 22 * ss, cx + 64 * ss, cy + 58 * ss), fill=(214, 226, 238))   # 雲
                d.ellipse((cx - 36 * ss, cy + 6 * ss, cx + 30 * ss, cy + 46 * ss), fill=(214, 226, 238))
                for k_, (r_, oy) in enumerate(((20, -4), (15, -20), (10, -33))):
                    d.ellipse((cx - r_ * ss, cy + (oy - r_ * 0.6) * ss, cx + r_ * ss, cy + (oy + r_ * 0.6) * ss), fill=(201, 133, 56))
                for ox in (-30, 30):   # 落ちる線
                    d.line((cx + ox * ss, cy - 50 * ss, cx + ox * ss, cy - 20 * ss), fill=NAVY, width=5 * ss)
            elif kind == "stay":   # 22-07：便器の中に、流れずに残ったウンチ（字なし）
                d.pieslice((cx - 70 * ss, cy - 40 * ss, cx + 70 * ss, cy + 70 * ss), 0, 180, fill=(236, 240, 244), outline=NAVY, width=4 * ss)   # 便器の口（半円）
                d.rectangle((cx - 74 * ss, cy + 8 * ss, cx + 74 * ss, cy + 18 * ss), fill=(250, 250, 250), outline=NAVY, width=3 * ss)          # ふち
                for k_, (r_, oy) in enumerate(((24, 40), (18, 22), (11, 8))):   # 試しの絵：ふちの上に浮いて見えた → 便器の中に
                    d.ellipse((cx - r_ * ss, cy + (oy - r_ * 0.6) * ss, cx + r_ * ss, cy + (oy + r_ * 0.6) * ss), fill=(201, 133, 56))
                d.ellipse((cx + 26 * ss, cy - 14 * ss, cx + 40 * ss, cy), fill=(255, 220, 90))   # きらきら
        _cache[key] = D.bubble(190, 170, (0, 0), draw=dr, notail=True)
    return _cache[key]


def title_sprite():
    key = ("title",)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(62 * ss)
            l1 = "飛行機のトイレは、"; a, b, c = "流すと", "どこへ", "行く？"
            D.ctext(d, (W_ / 2, H_ * 0.33), l1, f, NAVY)
            wa, wb, wc = d.textlength(a, font=f), d.textlength(b, font=f), d.textlength(c, font=f); x0 = W_ / 2 - (wa + wb + wc) / 2
            D.ctext(d, (x0 + wa / 2, H_ * 0.69), a, f, NAVY); D.ctext(d, (x0 + wa + wb / 2, H_ * 0.69), b, f, (214, 150, 0)); D.ctext(d, (x0 + wa + wb + wc / 2, H_ * 0.69), c, f, NAVY)
        _cache[key] = D.card(820, 260, draw=dr)[0]
    return _cache[key]


def home_sprite(t, t0):
    """家のトイレ（たっぷりの水がザーッ）。動く水の線"""
    W_, H_ = 300, 300; im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ss = 2
    d.rounded_rectangle((8 * ss, 8 * ss, (W_ - 8) * ss, (H_ - 8) * ss), radius=24 * ss, fill=(250, 251, 252), outline=NAVY, width=4 * ss)
    d.rounded_rectangle((95 * ss, 40 * ss, 205 * ss, 110 * ss), radius=10 * ss, fill=(226, 232, 238), outline=(160, 170, 182), width=3 * ss)   # タンク
    d.ellipse((60 * ss, 120 * ss, 240 * ss, 230 * ss), fill=(236, 240, 244), outline=(160, 170, 182), width=3 * ss)                          # 便器
    d.ellipse((85 * ss, 140 * ss, 215 * ss, 215 * ss), fill=(120, 190, 240))                                                                # たっぷりの水
    ph = (t - t0) * 6.0
    for k in range(7):
        a = ph + k * 0.9; r = 50 - 5 * k
        d.arc((150 * ss - r * ss, 177 * ss - r * 0.55 * ss, 150 * ss + r * ss, 177 * ss + r * 0.55 * ss), math.degrees(a), math.degrees(a) + 120, fill=(255, 255, 255), width=4 * ss)
    f = D.font(44 * ss); D.ctext(d, (W_ * ss / 2, 262 * ss), "家のトイレ", f, NAVY)   # 390px の点検：30 では読めなかった
    return im.resize((W_, H_), Image.LANCZOS)


def clockbar_sprite(t, p):
    """時計の帯（0〜6 秒）。もう一度の絵では、ボタンを押した時刻から帯の針がゆっくり進む（言葉の時刻に合わせて 1.8 秒・2 秒の印に着く）"""
    W_, H_ = 900, 186; im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ss = 2   # 試しの絵：字が小さかった（1080p で 50px 以上）→ 大きく
    d.rounded_rectangle((4 * ss, 4 * ss, (W_ - 4) * ss, (H_ - 4) * ss), radius=18 * ss, fill=(255, 255, 255, 236), outline=NAVY, width=3 * ss)
    x0, x1, yb = 60, W_ - 60, 92
    X = lambda sec: x0 + (x1 - x0) * sec / 6.0
    if p.get("hi"):
        a_, b_ = p["hi"]; d.rounded_rectangle((X(a_) * ss, (yb - 18) * ss, X(b_) * ss, (yb + 18) * ss), radius=8 * ss, fill=(255, 220, 90))
    d.line((x0 * ss, yb * ss, x1 * ss, yb * ss), fill=NAVY, width=5 * ss)
    f = D.font(30 * ss)
    for sec in range(7):
        d.line((X(sec) * ss, (yb - 12) * ss, X(sec) * ss, (yb + 12) * ss), fill=NAVY, width=3 * ss)
        D.ctext(d, (X(sec) * ss, (yb - 48) * ss), "%d秒" % sec, D.font(44 * ss), NAVY)   # 390px の点検：36 では小さかった
    sec = 0.0
    if p.get("t_push") is not None and t >= p["t_push"]:
        tp, tw, to = p["t_push"], p["t_water"], p["t_open"]
        if t < tw: sec = 1.8 * (t - tp) / max(0.1, tw - tp)
        elif t < to: sec = 1.8 + 0.2 * (t - tw) / max(0.1, to - tw)
        else: sec = min(6.0, 2.0 + 4.0 * (t - to) / 8.0)
        for mk, lab in ((1.8, "水"), (2.0, "ふた")):
            if sec >= mk - 1e-3:
                d.ellipse(((X(mk) - 10) * ss, (yb + 16) * ss, (X(mk) + 10) * ss, (yb + 36) * ss), fill=(47, 200, 186))
                D.ctext(d, ((X(mk) + (-34 if mk < 1.9 else 40)) * ss, (yb + 52) * ss), lab, D.font(44 * ss), (20, 120, 110))   # 390px の点検：34 では読めなかった
    xn = X(sec); d.polygon([((xn - 16) * ss, (yb + 46) * ss), ((xn + 16) * ss, (yb + 46) * ss), (xn * ss, (yb + 14) * ss)], fill=(226, 58, 48))
    return im.resize((W_, H_), Image.LANCZOS)


def countbox_sprite(t, p):
    """同じ大きさの箱を並べ、空気のつぶを数で（地上 4 つ → 1 万 m 1 つ など）。下に答えの札"""
    W_, H_ = 420, 300; im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ss = 2
    d.rounded_rectangle((4 * ss, 4 * ss, (W_ - 4) * ss, (H_ - 4) * ss), radius=18 * ss, fill=(255, 255, 255, 236), outline=NAVY, width=3 * ss)
    rows = p["rows"]
    for i, (lab, n) in enumerate(rows):
        x0 = 30 + i * 195; bx = (x0 * ss, 70 * ss, (x0 + 165) * ss, 220 * ss)
        d.rounded_rectangle(bx, radius=12 * ss, fill=(58, 96, 150), outline=NAVY, width=3 * ss)
        D.ctext(d, ((x0 + 82) * ss, 40 * ss), lab, D.font(36 * ss), NAVY)
        pts = [(0.3, 0.3), (0.7, 0.65), (0.7, 0.3), (0.3, 0.68)][:n] if n <= 4 else []
        for (u, v) in pts:
            cx_, cy_ = x0 + 12 + u * 141, 82 + v * 126; d.ellipse(((cx_ - 15) * ss, (cy_ - 15) * ss, (cx_ + 15) * ss, (cy_ + 15) * ss), fill=(255, 255, 255))
    if t >= p["t_note"]:
        D.ctext(d, (W_ * ss / 2, 262 * ss), p["note"], D.font(40 * ss), (200, 120, 10))
    return im.resize((W_, H_), Image.LANCZOS)


def balloon_sprite(t, t_open):
    """風船（赤）。口が開くと、白い線が勢いよく出て、風船が小さくなる"""
    W_, H_ = 360, 300; im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ss = 2
    d.rounded_rectangle((4 * ss, 4 * ss, (W_ - 4) * ss, (H_ - 4) * ss), radius=18 * ss, fill=(255, 255, 255, 236), outline=NAVY, width=3 * ss)
    u = max(0.0, min(1.0, (t - t_open) / 1.6)); r = 95 * (1 - 0.55 * u)
    cx_, cy_ = 150, 140
    d.ellipse(((cx_ - r) * ss, (cy_ - r * 1.12) * ss, (cx_ + r) * ss, (cy_ + r * 1.12) * ss), fill=(232, 72, 72), outline=NAVY, width=3 * ss)
    d.ellipse(((cx_ - r * 0.5) * ss, (cy_ - r * 0.8) * ss, (cx_ - r * 0.2) * ss, (cy_ - r * 0.45) * ss), fill=(255, 190, 190))
    mx_ = cx_ + r * 0.98; d.polygon([(mx_ * ss, (cy_ - 12) * ss), ((mx_ + 22) * ss, (cy_ - 6) * ss), ((mx_ + 22) * ss, (cy_ + 6) * ss), (mx_ * ss, (cy_ + 12) * ss)], fill=(200, 50, 50))
    if t >= t_open:
        for k in range(6):
            ph = ((t - t_open) * 3.0 + k / 6.0) % 1.0; x0 = mx_ + 28 + ph * 110; yy = cy_ + (k - 2.5) * 12 * (0.5 + ph)
            d.line((x0 * ss, yy * ss, (x0 + 26) * ss, yy * ss), fill=(90, 150, 210), width=5 * ss)
    return im.resize((W_, H_), Image.LANCZOS)


def _card(W_, H_):
    im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W_ * 2 - 8, H_ * 2 - 8), radius=36, fill=(255, 255, 255, 240), outline=NAVY, width=6)
    return im, d


def straw_card(t, t0, p):
    """16-04：コップの底のジュースをストローで吸う（ジュースが減り、あわが上がる → ズズッ）"""
    im, d = _card(300, 300); ss = 2
    u = min(1.0, max(0.0, (t - t0 - 0.4) / 2.0)); lv = 200 - 150 * (1 - u) * 0 - 120 * (1 - u)   # 液の上の面
    lv = 230 - 120 * (1 - u)
    d.polygon([(90 * ss, 90 * ss), (210 * ss, 90 * ss), (195 * ss, 250 * ss), (105 * ss, 250 * ss)], outline=NAVY, fill=(240, 246, 250), width=4 * ss)
    top_ = max(lv, 110)
    d.polygon([(94 * ss + (top_ - 90) * 0.09 * ss, top_ * ss), (206 * ss - (top_ - 90) * 0.09 * ss, top_ * ss), (195 * ss, 248 * ss), (105 * ss, 248 * ss)], fill=(255, 160, 40))
    d.line((175 * ss, 30 * ss, 140 * ss, 240 * ss), fill=(230, 60, 80), width=12 * ss)
    if u > 0.85:
        for k in range(4):
            yy = 240 - ((t * 3 + k * 0.25) % 1.0) * 150; d.ellipse(((140 - 6 + (240 - yy) * 0.17) * ss, (yy - 6) * ss, (140 + 6 + (240 - yy) * 0.17) * ss, (yy + 6) * ss), outline=(255, 255, 255), width=3 * ss)
    return im.resize((300, 300), Image.LANCZOS)


def home_big_card(t, t0, p):
    """17-02〜04：大きい家のトイレ（たっぷりの水が「たっぷり」の言葉から流れる）"""
    im = home_sprite(t if t >= p["t_flow"] else p["t_flow"] - 0.01, p["t_flow"])
    # 確認役（2 回目）：うずが回るだけで「たっぷりの水がザーッ」に見えなかった → タンクから太い水が落ち、便器のふちまで水があふれそうに上がる
    if t >= p["t_flow"]:
        im = im.resize((600, 600), Image.LANCZOS); d = ImageDraw.Draw(im); ss = 2
        u = min(1.0, (t - p["t_flow"]) / 0.8)
        for k in range(5):
            x_ = (128 + k * 11) * ss; y0_ = 112 * ss; y1_ = (112 + 60 * u) * ss
            d.line((x_, y0_, x_ + 4 * ss, y1_), fill=(90, 170, 240), width=7 * ss)
        lv = 0.2 + 0.8 * u
        d.ellipse(((150 - 85 * lv) * ss, (177 - 45 * lv) * ss, (150 + 85 * lv) * ss, (177 + 45 * lv) * ss), fill=(90, 170, 240))
        for k in range(8):
            a_ = (t * 5 + k * 0.8) % (2 * math.pi); r_ = 70 + 20 * math.sin(t * 7 + k)
            xx, yy = 150 + r_ * math.cos(a_), 150 + 30 * math.sin(a_) - 10 * abs(math.sin(t * 9 + k))
            d.ellipse(((xx - 5) * ss, (yy - 5) * ss, (xx + 5) * ss, (yy + 5) * ss), fill=(150, 205, 250))
        im = im.resize((300, 300), Image.LANCZOS)
    return im.resize((470, 470), Image.LANCZOS)


def scale_card(t, t0, p):
    """17-05：天びん。右の皿に水の箱をのせると、右へ大きく傾く"""
    im, d = _card(380, 300); ss = 2
    u = min(1.0, max(0.0, (t - p["t_drop"]) / 0.5)); ang = math.radians(-16 * u)
    cx_, cy_ = 190, 120
    d.polygon([(cx_ * ss, cy_ * ss), ((cx_ - 30) * ss, 250 * ss), ((cx_ + 30) * ss, 250 * ss)], fill=(150, 160, 175))
    for sg in (-1, 1):
        x_ = cx_ + sg * 130 * math.cos(ang); y_ = cy_ - sg * 130 * math.sin(ang)
        d.line((x_ * ss, y_ * ss, x_ * ss, (y_ + 50) * ss), fill=NAVY, width=3 * ss)
        d.arc(((x_ - 50) * ss, (y_ + 20) * ss, (x_ + 50) * ss, (y_ + 80) * ss), 0, 180, fill=NAVY, width=5 * ss)
        if sg == 1:
            yt = (y_ + 22) if u > 0 else (y_ - 40 + 60 * min(1.0, max(0.0, (t - p["t_drop"] + 0.4) / 0.4)))   # 上から皿へ下りて、のる
            d.rounded_rectangle(((x_ - 30) * ss, yt * ss, (x_ + 30) * ss, (yt + 52) * ss), radius=8 * ss, fill=(70, 150, 230), outline=NAVY, width=3 * ss)
            D.ctext(d, (x_ * ss, (yt + 26) * ss), "水", D.font(34 * ss), WHITE)
    d.line(((cx_ - 130 * math.cos(ang)) * ss, (cy_ + 130 * math.sin(ang)) * ss, (cx_ + 130 * math.cos(ang)) * ss, (cy_ - 130 * math.sin(ang)) * ss), fill=NAVY, width=8 * ss)
    return im.resize((380, 300), Image.LANCZOS)


def fuel_card(t, t0, p):
    """17-06：飛行機の絵に水の箱が 1 → 3 つと増え、燃料のメーターの針が下がる"""
    im, d = _card(420, 300); ss = 2
    n = min(3, max(0, int((t - t0 - 0.6) / 1.0) + 1))
    d.rounded_rectangle((40 * ss, 80 * ss, 300 * ss, 130 * ss), radius=25 * ss, fill=(235, 240, 246), outline=NAVY, width=4 * ss)
    d.polygon([(140 * ss, 105 * ss), (220 * ss, 105 * ss), (170 * ss, 175 * ss), (130 * ss, 175 * ss)], fill=(215, 222, 232), outline=NAVY)
    d.polygon([(280 * ss, 85 * ss), (310 * ss, 40 * ss), (320 * ss, 40 * ss), (305 * ss, 90 * ss)], fill=(215, 222, 232), outline=NAVY)
    for i in range(n):
        d.rounded_rectangle(((70 + i * 55) * ss, 40 * ss, (110 + i * 55) * ss, 75 * ss), radius=5 * ss, fill=(70, 150, 230), outline=NAVY, width=2 * ss)
    D.ctext(d, (120 * ss, 225 * ss), "水", D.font(36 * ss), (40, 110, 200))
    mx, my = 330, 230
    d.arc(((mx - 60) * ss, (my - 60) * ss, (mx + 60) * ss, (my + 60) * ss), 180, 360, fill=NAVY, width=6 * ss)
    ang = math.radians(180 + 150 - 40 * n)
    d.line((mx * ss, my * ss, (mx + 52 * math.cos(ang)) * ss, (my + 52 * math.sin(ang)) * ss), fill=(226, 58, 48), width=6 * ss)
    D.ctext(d, (mx * ss, (my + 35) * ss), "燃料", D.font(34 * ss), NAVY)
    return im.resize((420, 300), Image.LANCZOS)


def old_card(t, t0, p):
    """17-08〜09：昔のトイレ（セピアのふち）。便器 → 下の青い液のタンク → ポンプ → こす網 → 便器のふちへ、回る液のつぶ。
    確認役（2 回目）：だ円と棒と箱だけでは、何の絵か分からなかった → 便器の形・青い液の入ったタンク・ポンプ・網・回る矢印"""
    W_, H_ = 500, 440; im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ss = 2
    d.rounded_rectangle((8, 8, W_ * 2 - 8, H_ * 2 - 8), radius=36, fill=(250, 244, 230, 245), outline=(150, 110, 60), width=10)
    D.ctext(d, (W_ * ss / 2, 38 * ss), "昔のトイレ", D.font(36 * ss), (150, 110, 60))
    BLUE = (60, 110, 230)
    # 便器（横から）：わんの形と台
    d.pieslice((110 * ss, 40 * ss, 290 * ss, 200 * ss), 0, 180, fill=(236, 240, 244), outline=NAVY, width=4 * ss)
    d.line((110 * ss, 120 * ss, 290 * ss, 120 * ss), fill=NAVY, width=4 * ss)
    d.rectangle((180 * ss, 198 * ss, 220 * ss, 240 * ss), fill=(236, 240, 244), outline=NAVY, width=3 * ss)
    d.chord((135 * ss, 70 * ss, 265 * ss, 170 * ss), 0, 180, fill=BLUE)   # 便器の中の青い液
    # タンク（青い液）
    d.rounded_rectangle((90 * ss, 250 * ss, 310 * ss, 360 * ss), radius=14 * ss, fill=(230, 236, 246), outline=NAVY, width=4 * ss)
    d.rounded_rectangle((96 * ss, 280 * ss, 304 * ss, 354 * ss), radius=10 * ss, fill=BLUE)
    D.ctext(d, (200 * ss, 316 * ss), "洗う液", D.font(32 * ss), WHITE)
    # ポンプ（丸）と こす網（あみ）
    d.ellipse((350 * ss, 280 * ss, 410 * ss, 340 * ss), fill=(190, 196, 206), outline=NAVY, width=4 * ss)
    D.ctext(d, (380 * ss, 368 * ss), "ポンプ", D.font(34 * ss), NAVY)   # 390px の点検：24 では読めなかった
    d.rectangle((355 * ss, 150 * ss, 405 * ss, 200 * ss), fill=(250, 250, 250), outline=NAVY, width=3 * ss)
    for k in range(1, 5):
        d.line(((355 + k * 10) * ss, 150 * ss, (355 + k * 10) * ss, 200 * ss), fill=(120, 130, 145), width=2 * ss)
        d.line((355 * ss, (150 + k * 10) * ss, 405 * ss, (150 + k * 10) * ss), fill=(120, 130, 145), width=2 * ss)
    D.ctext(d, (450 * ss, 175 * ss), "ろ過", D.font(34 * ss), NAVY)   # 17-09 を「ろ過して」にした（ユーザーの選択）
    # 管：便器 → タンク（下）、タンク → ポンプ → 網 → 便器のふち（上）
    path = [(200, 240), (200, 252), (310, 310), (350, 310), (380, 280), (380, 200), (380, 150), (380, 90), (290, 90)]
    d.line([(x * ss, y * ss) for x, y in path[2:]], fill=BLUE, width=8 * ss)
    if t >= p["t_flow"]:
        ph = (t - p["t_flow"]) * 0.45
        L_ = [0.0]
        for i in range(len(path) - 1): L_.append(L_[-1] + math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]))
        for k in range(6):
            dd_ = ((ph + k / 6.0) % 1.0) * L_[-1]
            i = max(j for j in range(len(path) - 1) if L_[j] <= dd_); w_ = (dd_ - L_[i]) / max(1e-6, L_[i + 1] - L_[i])
            x = path[i][0] + (path[i + 1][0] - path[i][0]) * w_; y = path[i][1] + (path[i + 1][1] - path[i][1]) * w_
            d.ellipse(((x - 10) * ss, (y - 10) * ss, (x + 10) * ss, (y + 10) * ss), fill=(130, 175, 255), outline=NAVY, width=2 * ss)
        d.arc((430 * ss, 260 * ss, 490 * ss, 320 * ss), 200, 520 + (t * 200) % 1, fill=(150, 110, 60), width=5 * ss)   # 回る矢印
        d.polygon([(484 * ss, 300 * ss), (496 * ss, 282 * ss), (474 * ss, 284 * ss)], fill=(150, 110, 60))
    return im.resize((W_, H_), Image.LANCZOS)


def remote_card(t, t0, p):
    """19-03：リモコンのボタンを押すと、波がテレビへ飛び、テレビがつく"""
    im, d = _card(420, 280); ss = 2
    d.rounded_rectangle((40 * ss, 90 * ss, 100 * ss, 230 * ss), radius=12 * ss, fill=(60, 66, 76), outline=NAVY, width=3 * ss)
    on = t >= p["t_push"]
    d.ellipse((58 * ss, 110 * ss, 82 * ss, 134 * ss), fill=(226, 58, 48) if on else (150, 60, 60))
    if on:
        for k in range(3):
            r = 30 + ((t - p["t_push"]) * 120 + k * 40) % 120
            d.arc(((100 - r) * ss, (120 - r) * ss, (100 + r) * ss, (120 + r) * ss), -25, 25, fill=(47, 200, 186), width=5 * ss)
    tv_on = t >= p["t_push"] + 0.6
    d.rounded_rectangle((230 * ss, 60 * ss, 390 * ss, 180 * ss), radius=10 * ss, fill=(120, 190, 240) if tv_on else (40, 44, 52), outline=NAVY, width=5 * ss)
    d.rectangle((300 * ss, 180 * ss, 320 * ss, 205 * ss), fill=NAVY)
    return im.resize((420, 280), Image.LANCZOS)


def faucet_card(t, t0, p):
    """21-05：手をかざすと、蛇口から水"""
    im, d = _card(380, 300); ss = 2
    d.rounded_rectangle((120 * ss, 50 * ss, 260 * ss, 80 * ss), radius=10 * ss, fill=(190, 198, 208), outline=NAVY, width=3 * ss)
    d.rounded_rectangle((220 * ss, 70 * ss, 250 * ss, 130 * ss), radius=8 * ss, fill=(190, 198, 208), outline=NAVY, width=3 * ss)
    d.ellipse((150 * ss, 60 * ss, 166 * ss, 76 * ss), fill=(30, 34, 40))
    u = min(1.0, max(0.0, (t - p["t_hand"]) / 0.6))
    hx = 340 - 120 * u
    d.rounded_rectangle(((hx - 40) * ss, 150 * ss, (hx + 40) * ss, 200 * ss), radius=20 * ss, fill=(250, 214, 180), outline=NAVY, width=3 * ss)
    if u >= 1.0:
        d.rectangle((228 * ss, 130 * ss, 242 * ss, 250 * ss), fill=(110, 180, 240))
    return im.resize((380, 300), Image.LANCZOS)


def count_sprite(n, bg=WHITE):
    """流した回数の数字（白い札・数字だけ）"""
    return tag_sprite(str(n), 64, bg)[0]


def altband_sprite(t, p):
    """24-05〜24-08：高さの帯（左に縦の目盛り。機体の印が上下する。下の方・上の方を光らせる。4,900m の線）"""
    W_, H_ = 330, 470; ss = 2; im = Image.new("RGBA", (W_ * ss, H_ * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4 * ss, 4 * ss, (W_ - 4) * ss, (H_ - 4) * ss), radius=18 * ss, fill=(255, 255, 255, 236), outline=NAVY, width=3 * ss)
    x0, x1, y0, y1 = 40, 110, 50, 420                  # 帯（上が高い空・下が地上）
    fy = lambda u: y1 - (y1 - y0) * u
    d.rounded_rectangle((x0 * ss, y0 * ss, x1 * ss, y1 * ss), radius=10 * ss, fill=(120, 170, 220), outline=NAVY, width=3 * ss)
    for a, b, lo, hi, col, lab in p["zones"]:
        if a <= t < b:
            d.rectangle(((x0 + 3) * ss, fy(hi) * ss, (x1 - 3) * ss, fy(lo) * ss), fill=col + (230,))
            D.ctext(d, ((x1 + 95) * ss, (fy(lo) + fy(hi)) / 2 * ss), lab, D.font(36 * ss), NAVY)
    for k in range(0, 13, 2):   # 目盛り（2,000 m ごと）
        d.line(((x0 - 14) * ss, fy(k / 12.0) * ss, x0 * ss, fy(k / 12.0) * ss), fill=NAVY, width=3 * ss)
    D.ctext(d, ((x0 + x1) / 2 * ss + 20 * ss, (y1 + 26) * ss), "地上", D.font(38 * ss), NAVY)   # 幅 390 の点検：28 では小さかった
    D.ctext(d, ((x0 + x1) / 2 * ss + 30 * ss, (y0 - 26) * ss), "高い空", D.font(38 * ss), NAVY)
    if t >= p["t_line"]:
        yl = fy(4.9 / 12.0)
        d.line(((x0 - 6) * ss, yl * ss, (x1 + 30) * ss, yl * ss), fill=(226, 58, 48), width=5 * ss)
        D.ctext(d, ((x1 + 100) * ss, (yl - 4) * ss), "約 4,900m", D.font(38 * ss), (200, 40, 30))
    ks = p["keys"]; u = ks[0][1]
    for (ta, ua), (tb, ub) in zip(ks, ks[1:]):
        if t >= tb: u = ub
        elif t > ta: w_ = (t - ta) / (tb - ta); w_ = w_ * w_ * (3 - 2 * w_); u = ua + (ub - ua) * w_; break
    yp = fy(u); xc = (x0 + x1) / 2; q_ = 1.5   # 確認役：機体の印が小さかった → 1.5 倍
    P_ = lambda pts: [((xc + q_ * x_) * ss, (yp + q_ * y_) * ss) for x_, y_ in pts]
    d.polygon(P_([(-30, 6), (34, -2), (30, 10), (-26, 14)]), fill=WHITE, outline=NAVY)   # 機体の印（横向きの飛行機）
    d.polygon(P_([(-4, 6), (10, -14), (16, -14), (8, 6)]), fill=WHITE, outline=NAVY)
    d.polygon(P_([(-28, 6), (-34, -8), (-26, -8), (-18, 4)]), fill=WHITE, outline=NAVY)
    return im.resize((W_, H_), Image.LANCZOS)


def wallclock_sprite(t, t0):
    """25-02：時計（針が速く回る。長い旅の時間が進む）"""
    R_ = 80; ss = 2; im = Image.new("RGBA", ((2 * R_ + 16) * ss, (2 * R_ + 16) * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (R_ + 8) * ss
    d.ellipse((8 * ss, 8 * ss, (2 * R_ + 8) * ss, (2 * R_ + 8) * ss), fill=WHITE, outline=NAVY, width=6 * ss)
    for k in range(12):
        a = 2 * math.pi * k / 12; d.line((c + 0.78 * R_ * ss * math.sin(a), c - 0.78 * R_ * ss * math.cos(a), c + 0.9 * R_ * ss * math.sin(a), c - 0.9 * R_ * ss * math.cos(a)), fill=NAVY, width=4 * ss)
    am = 2 * math.pi * (t - t0) * 1.2; ah = am / 12.0 + 1.0
    d.line((c, c, c + 0.72 * R_ * ss * math.sin(am), c - 0.72 * R_ * ss * math.cos(am)), fill=NAVY, width=5 * ss)
    d.line((c, c, c + 0.45 * R_ * ss * math.sin(ah), c - 0.45 * R_ * ss * math.cos(ah)), fill=NAVY, width=8 * ss)
    d.ellipse((c - 8 * ss, c - 8 * ss, c + 8 * ss, c + 8 * ss), fill=(255, 138, 31))
    return im.resize((2 * R_ + 16, 2 * R_ + 16), Image.LANCZOS)


def waves_card(t, t0, p):
    """26-03：音の伝わり方（上の段「空気」は細くて弱い波、下の段「水」は太くて強い波）"""
    im, d = _card(420, 300); ss = 2
    for row, (lab, amp, wd, col, y) in enumerate((("空気", 10, 3, (150, 170, 190), 85), ("水", 26, 8, (40, 120, 220), 215))):
        if row == 0: d.rectangle((26 * ss, 40 * ss, 394 * ss, 130 * ss), fill=(236, 244, 250))
        else:
            if t < p["t_water"]: continue
            d.rectangle((26 * ss, 168 * ss, 394 * ss, 262 * ss), fill=(196, 226, 248))
        D.ctext(d, (70 * ss, y * ss), lab, D.font(38 * ss), NAVY)
        d.ellipse((118 * ss, (y - 14) * ss, 146 * ss, (y + 14) * ss), fill=NAVY)   # 音を出す所
        ph = (t - t0) * 6.0
        pts = [((150 + x) * ss, (y + amp * (1 - x / 300.0 * (0.8 if row == 0 else 0.15)) * math.sin(x / 18.0 - ph)) * ss) for x in range(0, 236, 3)]
        d.line(pts, fill=col, width=wd * ss)
    return im.resize((420, 300), Image.LANCZOS)


def crew_card(t, t0, p):
    """27-03：乗務員さんの後ろ姿と、壁の画面（いっぱいのタンクの印・トイレの印。字なし）"""
    im, d = _card(560, 330); ss = 2
    d.rounded_rectangle((250 * ss, 40 * ss, 520 * ss, 220 * ss), radius=14 * ss, fill=(30, 44, 64), outline=(120, 132, 150), width=4 * ss)   # 壁の画面
    al = t >= p["t_alert"]; blink = al and int((t - p["t_alert"]) * 2.5) % 2 == 0
    # タンクの印（いっぱい）
    d.rounded_rectangle((280 * ss, 80 * ss, 370 * ss, 190 * ss), radius=16 * ss, outline=WHITE, width=5 * ss)
    if al: d.rounded_rectangle((286 * ss, 92 * ss, 364 * ss, 184 * ss), radius=12 * ss, fill=(255, 150, 40) if blink else (210, 110, 30))
    # トイレの印（便器の横から見た形）
    d.rectangle((410 * ss, 90 * ss, 430 * ss, 140 * ss), fill=WHITE); d.pieslice((400 * ss, 110 * ss, 490 * ss, 180 * ss), 0, 180, fill=WHITE)
    d.rectangle((400 * ss, 140 * ss, 490 * ss, 146 * ss), fill=WHITE)
    if al:
        d.ellipse((455 * ss, 60 * ss, 505 * ss, 110 * ss), fill=(226, 58, 48) if blink else (170, 40, 34)); d.line((468 * ss, 72 * ss, 492 * ss, 98 * ss), fill=WHITE, width=6 * ss); d.line((492 * ss, 72 * ss, 468 * ss, 98 * ss), fill=WHITE, width=6 * ss)
    # 乗務員さんの後ろ姿（紺の上着・まとめた髪）
    d.rounded_rectangle((60 * ss, 170 * ss, 230 * ss, 330 * ss), radius=50 * ss, fill=(34, 52, 92))
    d.ellipse((100 * ss, 70 * ss, 190 * ss, 170 * ss), fill=(58, 40, 30))
    d.ellipse((126 * ss, 52 * ss, 164 * ss, 90 * ss), fill=(58, 40, 30))
    d.rectangle((60 * ss, 300 * ss, 230 * ss, 330 * ss), fill=(34, 52, 92))
    return im.resize((560, 330), Image.LANCZOS)


def sonar_rings(base, q, t, mode, a):
    """26-04〜26-08：センサーのすき間の音（細いうすい水色の輪 → 中身が来ると太いだいだい色の輪）"""
    ov = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
    thick = mode == "thick"
    for j in range(3):
        ph = (t * 1.6 + j / 3.0) % 1.0; r_ = 14 + ph * 70
        col = (255, 140, 30) if thick else (40, 120, 210)   # 文ごとの一覧：うすい水色の細い輪は、白いタンクの中で見えなかった → 青く・少し太く
        dd.ellipse((q[0] - r_ * 0.55, q[1] - r_, q[0] + r_ * 0.55, q[1] + r_), outline=col + (int(255 * a * (1 - 0.7 * ph)),), width=11 if thick else 5)
    base.alpha_composite(ov)


CARDS = {"straw": straw_card, "home_big": home_big_card, "scale": scale_card, "fuel": fuel_card, "old": old_card, "remote": remote_card, "faucet": faucet_card,
         "waves": waves_card, "crew": crew_card}


def clockbar2_sprite(t, p):
    """5章 20：時計の帯（0〜6 秒）。針は map（時刻 → 秒）で、言葉の時刻に合わせる。光らせる帯・印（水・ふた・閉じる）"""
    W_, H_ = 900, 186; im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ss = 2
    d.rounded_rectangle((4 * ss, 4 * ss, (W_ - 4) * ss, (H_ - 4) * ss), radius=18 * ss, fill=(255, 255, 255, 236), outline=NAVY, width=3 * ss)
    x0, x1, yb = 60, W_ - 60, 92
    X = lambda sec: x0 + (x1 - x0) * sec / 6.0
    for a_, b_, ta, tb in p["bands"]:
        if ta <= t <= tb: d.rounded_rectangle((X(a_) * ss, (yb - 18) * ss, X(b_) * ss, (yb + 18) * ss), radius=8 * ss, fill=(255, 220, 90))
    d.line((x0 * ss, yb * ss, x1 * ss, yb * ss), fill=NAVY, width=5 * ss)
    for sec in range(7):
        d.line((X(sec) * ss, (yb - 12) * ss, X(sec) * ss, (yb + 12) * ss), fill=NAVY, width=3 * ss)
        D.ctext(d, (X(sec) * ss, (yb - 48) * ss), "%d秒" % sec, D.font(44 * ss), NAVY)
    M_ = p["map"]; sec = M_[-1][1]
    for (ta, sa), (tb, sb) in zip(M_, M_[1:]):
        if ta <= t < tb: sec = sa + (sb - sa) * (t - ta) / max(1e-6, tb - ta); break
    for mk, lab, tm in p["marks"]:
        if t >= tm:
            d.ellipse(((X(mk) - 10) * ss, (yb + 16) * ss, (X(mk) + 10) * ss, (yb + 36) * ss), fill=(47, 200, 186))
            D.ctext(d, ((X(mk) + (-34 if mk < 1.9 else (40 if mk < 5 else 0))) * ss, (yb + 56) * ss), lab, D.font(40 * ss), (20, 120, 110))
    xn = X(sec); d.polygon([((xn - 16) * ss, (yb + 46) * ss), ((xn + 16) * ss, (yb + 46) * ss), (xn * ss, (yb + 14) * ss)], fill=(226, 58, 48))
    return im.resize((W_, H_), Image.LANCZOS)


def ruler_sprite(t, p, where):
    """09-09〜09-10：透かした機体の長さの物さし（機体の前と後ろの画面の場所から）と、25m のプール 2 つ"""
    return None


# ---------------------------------------------------------------- 描く
def draw(t, base, where, frame_of=None, fontdir=None):
    global EVENTS
    if fontdir and not D.FDIR[0]: D.FDIR[0] = fontdir
    if EVENTS is None: EVENTS = sorted(ev_list(), key=lambda e_: e_[2] not in ("replay", "ifframe"))   # ふちを先に、札をその上に
    for t0, t1, kind, p in EVENTS:
        if not (t0 <= t < t1): continue
        k, a = _pop(t, t0, t1)
        d = ImageDraw.Draw(base)
        if kind == "tag":
            if "pos" in p: cx, cy = p["pos"]
            else:
                q = where(p["obj"], t)
                if q is None or not (-20 <= q[0] <= 1300 and -20 <= q[1] <= 740): continue
                cx, cy = q[0] + p.get("dx", 0), min(max(70, q[1] + p.get("dy", -120)), SUB_TOP - 60)
            spr, off = tag_sprite(p["text"], p.get("size", 48), p.get("bg", WHITE), p.get("fg"))
            cx = min(max(cx, spr.width / 2 + 20), 1260 - spr.width / 2)
            _paste(base, spr, cx + (off[0] + spr.width / 2), cy + (off[1] + spr.height / 2), k, a)
        elif kind == "bubble":
            q = p["pos"] if "pos" in p else where(p["obj"], t)
            if q is None or not (-60 <= q[0] <= 1340): continue
            q = (q[0] + p.get("dx", 0), q[1])
            spr, off = (bubble_sprite(p["icon"]) if p["icon"] in ("?", "!") else _q(p["icon"]))
            cx = min(max(q[0], spr.width / 2 + 10), 1270 - spr.width / 2); cy = min(max(q[1] - 40 - spr.height / 2, spr.height / 2 + 10), SUB_TOP - spr.height / 2)
            if q[1] - 40 - spr.height / 2 < spr.height / 2 + 10 or p.get("side"):      # 頭の上が画面の外（または side）：頭の横（右）へ
                cx = min(q[0] + 170, 1270 - spr.width / 2); cy = max(spr.height / 2 + 10, min(q[1] + 60, SUB_TOP - spr.height / 2))
            _paste(base, spr, cx, cy, k, a)
        elif kind == "qmark":                     # 語り手の問いの「？」は画面のすみ（人物の頭に付けない）
            spr, off = bubble_sprite("?"); _paste(base, spr, p["pos"][0], p["pos"][1], k, a)
        elif kind == "speed":                     # ビュンッ：まん中から外へ走る白い線（コマごとに場所を変える）
            rnd = random.Random(int(t * 24))
            for _ in range(34):
                ang = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(150, 330); r1 = r0 + rnd.uniform(180, 420)
                x0_, y0_ = 640 + r0 * math.cos(ang), 330 + r0 * math.sin(ang) * 0.7; x1_, y1_ = 640 + r1 * math.cos(ang), 330 + r1 * math.sin(ang) * 0.7
                d.line((x0_, y0_, x1_, y1_), fill=(255, 255, 255, int(220 * a)), width=rnd.choice((3, 4, 6)))
        elif kind == "pip":                       # 前の場面の小窓（その場面の 3D の絵を止めて）。20本目から写した
            fr = frame_of(p["clip"], p["src"]) if frame_of else Image.new("RGB", (480, 270), (90, 90, 90))
            if fr is None: continue
            sc_ = p.get("w", 384) / fr.size[0]
            im = fr.convert("RGBA").resize((int(fr.size[0] * sc_), int(fr.size[1] * sc_)), Image.LANCZOS)
            card = Image.new("RGBA", (im.width + 12, im.height + 12), (255, 255, 255, 255)); card.alpha_composite(im, (6, 6))
            _paste(base, card, p["pos"][0], p["pos"][1], k, a)
            if "tag" in p:
                spr, off = tag_sprite(p["tag"][0], 44, p["tag"][1]); _paste(base, spr, p["pos"][0], p["pos"][1] + card.height / 2 + 28, k, a)
        elif kind == "livepip":                   # 右下の小窓：別に描いたカット（そのときの絵）
            fr = frame_of(p["clip"], t) if frame_of else Image.new("RGB", (480, 270), (90, 90, 90))
            if fr is None: continue
            sc_ = 220 / fr.size[1]; im = fr.convert("RGBA").resize((int(fr.size[0] * sc_), int(fr.size[1] * sc_)), Image.LANCZOS)
            card = Image.new("RGBA", (im.width + 12, im.height + 12), (255, 255, 255, 255)); card.alpha_composite(im, (6, 6))
            cx_ = 10 + card.width / 2 if p.get("side") == "left" else 1270 - card.width / 2
            cy_ = (16 + card.height / 2) if p.get("top") else (SUB_TOP - 16 - card.height / 2)   # top：右上（24-05〜07：右下は高さの板を隠した）
            _paste(base, card, cx_, cy_, k, a)
            if p.get("tag"):   # 小窓の上の札（25-04「さっき」）
                spr, off = tag_sprite(p["tag"], 40, WHITE); _paste(base, spr, cx_, (cy_ + card.height / 2 + 26) if p.get("top") else (cy_ - card.height / 2 - 26), k, a)
        elif kind == "countbox":                  # 13-06・13-09：数える箱（同じ大きさの箱に、空気のつぶを数で）
            _paste(base, countbox_sprite(t, p), 1020, 190, k, a)
        elif kind == "arrow":                     # 物から物への矢印（白・紺のふち）と札
            qa, qb = where(p["a"], t), where(p["b"], t)
            if qa is None or qb is None: continue
            u = min(1.0, (t - t0) / 0.6); x1, y1 = qa[0] + (qb[0] - qa[0]) * u, qa[1] + (qb[1] - qa[1]) * u
            ww_ = 1.8 if p.get("wide") else 1.0
            for wdt, col in ((int(18 * ww_), (22, 38, 74, int(255 * a))), (int(10 * ww_), p.get("col", WHITE) + (int(255 * a),))):
                d.line((qa[0], qa[1], x1, y1), fill=col, width=wdt)
            ang = math.atan2(y1 - qa[1], x1 - qa[0])
            d.polygon([(x1 + 22 * math.cos(ang), y1 + 22 * math.sin(ang)), (x1 + 26 * math.cos(ang + 2.4), y1 + 26 * math.sin(ang + 2.4)), (x1 + 26 * math.cos(ang - 2.4), y1 + 26 * math.sin(ang - 2.4))],
                      fill=p.get("col", WHITE) + (int(255 * a),), outline=(22, 38, 74, int(255 * a)))
            if p.get("label"):
                spr, off = tag_sprite(p["label"], 48, WHITE); _paste(base, spr, (qa[0] + qb[0]) / 2, min(qa[1], qb[1]) - 60, k, a)
        elif kind == "balloon":                   # 14-06：風船の口を開けると空気が出てしぼむ
            _paste(base, balloon_sprite(t, p["t_open"]), 1070, 190, k, a)
        elif kind == "card":                      # 4〜5章の 2D の絵（ストロー・家のトイレ・天びん・燃料・昔のトイレ・リモコン・蛇口）
            _paste(base, CARDS[p["fn"]](t, t0, p), p["pos"][0], p["pos"][1], k, a)
        elif kind == "clockbar2":                 # 5章 20：時計の帯（針は言葉の時刻に合わせる。説明の間は止める）
            _paste(base, clockbar2_sprite(t, p), 640, 110, 1.0, a)
        elif kind == "link":                      # 19-05・20-11・20-13：板から水の口・底のふたへ光る線（3D の線は便器と壁の中で見えなかった。確認役 2 回目）
            qa, qb = where(p["a"], t), where(p["b"], t)
            if qa is None or qb is None: continue
            u = min(p.get("stop", 1.0), max(0.0, (t - t0) / 0.6)); x1, y1 = qa[0] + (qb[0] - qa[0]) * u, qa[1] + (qb[1] - qa[1]) * u
            for wdt, col in ((14, (22, 38, 74, int(200 * a))), (7, (47, 217, 200, int(255 * a)))):
                d.line((qa[0], qa[1], x1, y1), fill=col, width=wdt)
            if u >= 1.0:
                w_ = ((t - t0 - 0.6) * 1.5) % 1.0; xp, yp = qa[0] + (qb[0] - qa[0]) * w_, qa[1] + (qb[1] - qa[1]) * w_
                d.ellipse((xp - 9, yp - 9, xp + 9, yp + 9), fill=(255, 255, 255, int(255 * a)), outline=(47, 217, 200, int(255 * a)), width=3)
        elif kind == "fan":                       # 21-02：センサーから出る見えない光（うすい赤い扇形）
            q = where(p["obj"], t)
            if q is None: continue
            ov = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
            ph = (t - t0) * 2.0 % 1.0
            for j in range(3):
                rr = 60 + ((ph + j / 3.0) % 1.0) * 260
                dd.pieslice((q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr), 145, 215, fill=(240, 70, 70, int(140 * a * (1 - rr / 330))))   # 確認役（2 回目）：70 ではとてもうすかった
            base.alpha_composite(ov)
        elif kind == "ring":
            q = where(p["obj"], t)
            if q is None: continue
            r = p["r"]; c_ = p.get("col", (255, 255, 255))
            d.ellipse((q[0] - r, q[1] - r * 0.62, q[0] + r, q[1] + r * 0.62), outline=c_ + (int(235 * a),), width=7)
        elif kind == "replay":                    # もう一度の絵：白いふち・左上に「さっき」
            fa = min(1.0, (t - t0) / 0.3, (t1 - t) / 0.3)
            ov = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
            dd.rectangle((0, 0, 1279, 719), outline=(255, 255, 255, int(230 * fa)), width=18)
            base.alpha_composite(ov)
            spr, off = tag_sprite("さっき", 44, WHITE); _paste(base, spr, 110, 64, 1.0, fa)
        elif kind == "ifframe":                   # もしもの絵：紫のふち
            fa = min(1.0, (t - t0) / 0.3, (t1 - t) / 0.3)
            ov = Image.new("RGBA", base.size, (PURPLE[0], PURPLE[1], PURPLE[2], int(40 * fa))); dd = ImageDraw.Draw(ov)
            dd.rectangle((0, 0, 1279, 719), outline=PURPLE + (int(235 * fa),), width=18)
            base.alpha_composite(ov)
            spr, off = tag_sprite("もしも", 44, PURPLE, WHITE); _paste(base, spr, 110, 64, 1.0, fa)
        elif kind == "home":
            _paste(base, home_sprite(t, t0), p["pos"][0], p["pos"][1], k, a)
        elif kind == "clockbar":
            _paste(base, clockbar_sprite(t, p), 715, 115, 1.0 if p.get("t_push") is not None else k, a)   # 左上の「さっき」の札に重ねない
        elif kind == "airarrow":                  # 白い線（空気）を指す矢印（紺のふち）
            q = p["pos"] if "pos" in p else where(p["obj"], t)
            if q is None: continue
            ox, oy = p.get("from", (-260, -170))   # 札（矢印のもと）の、指す所からのずれ
            x0, y0 = q[0] + ox, q[1] + oy
            L_ = math.hypot(ox, oy); ux, uy = -ox / L_, -oy / L_      # 札 → 指す所の向き
            for wdt, col in ((16, (22, 38, 74, int(255 * a))), (8, (255, 255, 255, int(255 * a)))):
                d.line((x0, y0, q[0] - ux * 45, q[1] - uy * 45), fill=col, width=wdt)
            ang = math.atan2(uy, ux); x1, y1 = q[0] - ux * 22, q[1] - uy * 22
            d.polygon([(x1, y1), (x1 - 30 * math.cos(ang - 0.5), y1 - 30 * math.sin(ang - 0.5)), (x1 - 30 * math.cos(ang + 0.5), y1 - 30 * math.sin(ang + 0.5))], fill=(255, 255, 255, int(255 * a)), outline=(22, 38, 74, int(255 * a)))
            spr, off = tag_sprite("空気の流れ", 46, WHITE); _paste(base, spr, x0, y0 - 36, k, a)
        elif kind == "ruler":
            qa, qb = where("x_nose", t), where("x_tail", t)
            if qa is None or qb is None: continue
            y = min(qa[1], qb[1]) - 150; y = max(120, y)
            for wdt, col in ((12, (22, 38, 74, int(255 * a))), (6, (255, 201, 40, int(255 * a)))):
                d.line((qa[0], y, qb[0], y), fill=col, width=wdt)
                d.line((qa[0], y - 20, qa[0], y + 20), fill=col, width=wdt); d.line((qb[0], y - 20, qb[0], y + 20), fill=col, width=wdt)
            spr, off = tag_sprite("約 60m", 56, YEL); _paste(base, spr, (qa[0] + qb[0]) / 2, y - 50, k, a)
            if t >= p["t_2s"]:
                spr, off = tag_sprite("約 2 秒", 56, WHITE); _paste(base, spr, (qa[0] + qb[0]) / 2, y + 60, 1.0, a)
            if t >= p["t_pool"]:
                x_l = min(qa[0], qb[0]); L_ = abs(qb[0] - qa[0]); pw = L_ * 25.0 / 60.0; yy = min(SUB_TOP - 70, max(qa[1], qb[1]) + 80)   # 機体の向きが左右どちらでも（左はしから並べる）
                for j in range(2):
                    xa = x_l + j * pw
                    d.rectangle((xa + 3, yy - 26, xa + pw - 3, yy + 26), fill=(90, 170, 230, int(230 * a)), outline=(22, 38, 74, int(255 * a)), width=4)
                    for ln in range(1, 4): d.line((xa + 6, yy - 26 + 13 * ln, xa + pw - 6, yy - 26 + 13 * ln), fill=(255, 255, 255, int(200 * a)), width=2)
                spr, off = tag_sprite("25m × 2", 48, WHITE); _paste(base, spr, x_l + pw, yy - 60, 1.0, a)
        elif kind == "count":                     # 7章：流した回数の数字（変わるたびに、ぽんと大きく）
            if "pos" in p: q = p["pos"]
            else:
                q = where(p["obj"], t)
                if q is None: continue
                q = (q[0] + p.get("dx", 0), min(max(70, q[1] + p.get("dy", -110)), SUB_TOP - 60))
            n_, tk = None, t0
            for tk_, nk in p["keys"]:
                if t >= tk_: n_, tk = nk, tk_
            if n_ is None: continue
            kk = D.ease_out_back((t - tk) / 0.3) if t - tk < 0.3 else 1.0
            _paste(base, count_sprite(n_, p.get("bg", WHITE)), q[0], q[1], max(0.05, kk), a)
        elif kind == "altband":                   # 24-05〜24-08：高さの帯（左）
            _paste(base, altband_sprite(t, p), 190, 300, k, a)
        elif kind == "wallclock":                 # 25-02：時計
            _paste(base, wallclock_sprite(t, t0), p["pos"][0], p["pos"][1], k, a)
        elif kind == "sonar":                     # 26：センサーのすき間の音
            q = where(p["obj"], t)
            if q is None: continue
            mode = None
            for tm_, md in p["modes"]:
                if t >= tm_: mode = md
            if mode: sonar_rings(base, q, t, mode, a)
        elif kind == "bigcard":                   # 29-07：大きな白い札
            spr, off = tag_sprite(p["text"], p.get("size", 58), WHITE)
            _paste(base, spr, p["pos"][0], p["pos"][1], k, a)
        elif kind == "parrow":                    # 小窓の中の矢印（決まった場所。白・紺のふち）
            (ax, ay), (bx_, by_) = p["a"], p["b"]; u = min(1.0, (t - t0) / 0.5); x1, y1 = ax + (bx_ - ax) * u, ay + (by_ - ay) * u
            for wdt, col in ((16, (22, 38, 74, int(255 * a))), (8, (255, 255, 255, int(255 * a)))):
                d.line((ax, ay, x1, y1), fill=col, width=wdt)
            ang = math.atan2(y1 - ay, x1 - ax)
            d.polygon([(x1 + 20 * math.cos(ang), y1 + 20 * math.sin(ang)), (x1 + 22 * math.cos(ang + 2.4), y1 + 22 * math.sin(ang + 2.4)), (x1 + 22 * math.cos(ang - 2.4), y1 + 22 * math.sin(ang - 2.4))], fill=(255, 255, 255, int(255 * a)), outline=(22, 38, 74, int(255 * a)))
        elif kind == "xmark":                     # 29-06：詰まる所の ×
            q = where(p["obj"], t)
            if q is None: continue
            r_ = 34 * k
            for wdt, col in ((20, (22, 38, 74, int(255 * a))), (11, (226, 58, 48, int(255 * a)))):
                d.line((q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_), fill=col, width=wdt); d.line((q[0] + r_, q[1] - r_, q[0] - r_, q[1] + r_), fill=col, width=wdt)
        elif kind == "title":
            base.alpha_composite(Image.new("RGBA", base.size, (8, 14, 26, int(110 * a))))
            _paste(base, title_sprite(), 640, 150, k, a)
