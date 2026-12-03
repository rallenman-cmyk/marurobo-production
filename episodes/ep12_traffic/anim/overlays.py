# 12本目（渋滞）：3D の上に重ねる 2D（17本目の overlays.py から、使う物だけを写した）（札・吹き出し・題名・輪・小窓・左右の比べ）
#   一覧 EVENTS：(始め, 終わり, 種類, 中身)。時刻は声の時刻（timing.py）。絵コンテ表：../絵コンテ_v1.md
#   決まり：札の答えは、その言葉を言う瞬間に出す（SKILL §3）。字幕の帯（y 560 より下）に置かない。下の字幕と同じことを上に書かない（単語・数字・ラベルだけ）
#   字の大きさ：数字は 56 以上、ほかは 44〜52（1280×720。スマホで読める大きさ）。3D の中に字を書かないので、字は全部ここ
#   色：すいている＝緑・少しこむ＝黄・こんでいる＝赤。感知器＝水色。注目の輪＝黄
import os, sys, math
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep04_robot", "look"))
import design as D
import timing as T
s, e, w, wp = T.s, T.e, T.w, T.wp
YEL = (255, 201, 40); NAVY = D.NAVY; WHITE = (255, 255, 255); RED = (226, 58, 48)
ORANGE = (255, 138, 31); TEAL = D.TEAL; WAVE = (111, 208, 240); GREEN = (52, 178, 102)
SUB_TOP = 560
_cache = {}
EVENTS = None


def ev_list():
    """絵コンテ_v1.md と見比べて作る（冒頭・1章・2章）"""
    E = []
    add = lambda *a: E.append(a)
    # 冒頭
    add(s("02-01") + 0.1, e("02-01") + 0.3, "ring", dict(obj="ph_red", r=50, col=YEL))
    add(s("03-01") + 0.1, s("03-01") + 2.2, "ring", dict(obj="owncar", r=42, col=YEL))   # 12本目 v1 の確認役（2 回目）：上からの引きで、自分たちの車がほかの車にまぎれた → 曲がる前に、短い間だけ輪
    add(wp("02-02", "渋滞") - 0.1, e("02-02") + 0.3, "tag", dict(text="この先 渋滞", obj="phone", dy=-150, size=52, bg=RED, fg=WHITE))
    add(wp("02-04", "首を") - 0.2, e("02-04") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    add(s("03-04") + 0.05, s("04-01") - 0.05, "pair", dict(left=("TEX:ph_map_alert", 0), right=("A03b", e("03-02") - 0.3),
        cap=("地図の赤い線", "本当の車の列")))   # 消すのは次のカットに替わる所（e+0.4 で消すと、後ろの似た列の絵が 0.5 秒だけ見えてから替わった。v1 点検）
    add(wp("04-03", "測って") - 0.2, e("04-03") + 0.3, "bubble", dict(obj="maru_top", icon="?"))   # v1 の確認役：「？」が首をかしげる音より 2.6 秒早かった → かしげる時刻に
    add(wp("04-06", "細い道") - 0.1, e("04-06") + 0.3, "ring", dict(obj="ph_far", r=50, col=YEL))
    add(wp("04-07", "120万") - 0.1, e("04-07") + 0.4, "tag", dict(text="120万km以上", pos=(640, 92), size=64, bg=WHITE))
    add(wp("04-07", "地球") - 0.1, e("04-07") + 0.4, "tag", dict(text="地球 約30周", pos=(640, 196), size=64, bg=YEL))
    add(wp("04-08", "着く時刻") - 0.1, e("04-08") + 0.4, "tag", dict(text="着く時刻 17:40", obj="ph_eta", dy=0, size=48, bg=WHITE))
    add(wp("04-10", "誰が") - 0.1, e("04-10") + 0.5, "tag", dict(text="誰が測っている？", pos=(340, 110), size=56, bg=WHITE))
    add(wp("04-10", "どうして") - 0.1, e("04-10") + 0.5, "tag", dict(text="なぜ先まで分かる？", pos=(940, 110), size=56, bg=YEL))
    add(wp("04-10", "先のこと") - 0.1, s("04-11") - 0.1, "title", {})   # v1 のコメント：題の間（2.5 秒）に声がない → 間をやめ、題は「先のことまで分かるのか」の言葉の上から出す（約 2.6 秒）   # 次の文（04-11）の字幕に残っていた（v1 点検）。次の声の前に消す
    # 1章
    add(wp("06-04", "何が") - 0.2, e("06-04") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    # 2章
    add(s("07-02") + 0.1, e("07-02") + 0.3, "ring", dict(obj="sensor", r=60, col=YEL))
    add(wp("07-03", "感知器") - 0.1, e("07-03") + 0.4, "tag", dict(text="感知器", obj="sensor", dy=-120, size=56, bg=WAVE))
    add(wp("07-04", "何を") - 0.2, e("07-04") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    add(s("08-01") + 0.1, e("08-02") + 0.3, "tag", dict(text="感知器", obj="sensor", dx=230, dy=-40, size=52, bg=WAVE))   # 横から見た図：どれが感知器か（試しの絵の点検）
    add(wp("08-04", "車の数") - 0.1, e("08-04") + 0.4, "tag", dict(text="台数", obj="sensor", dx=-150, dy=-130, size=56, bg=WHITE))
    add(wp("08-04", "こみ具合") - 0.1, e("08-04") + 0.4, "tag", dict(text="こみ具合", obj="sensor", dx=170, dy=-130, size=56, bg=WHITE))
    add(wp("09-02", "警察") - 0.1, e("09-02") + 0.3, "tag", dict(text="警察", obj="police", dy=-90, size=52, bg=WHITE))
    add(wp("09-02", "道路") - 0.1, e("09-02") + 0.3, "tag", dict(text="道路を管理する会社", obj="roadco", dy=-90, size=48, bg=WHITE))
    add(wp("09-03", "まとめる") - 0.1, e("09-03") + 0.3, "tag", dict(text="まとめる所", obj="hub", dy=-90, size=52, bg=WHITE))
    add(wp("09-03", "電波") - 0.1, e("09-03") + 0.3, "tag", dict(text="電波", obj="tower", dy=-110, size=52, bg=YEL))
    add(wp("10-05", "橋") - 0.1, e("10-05") + 0.3, "ring", dict(obj="bridge", r=70, col=YEL))
    add(wp("10-05", "トンネル") - 0.1, e("10-05") + 0.3, "ring", dict(obj="tunnel", r=70, col=YEL))
    # 遠くから見た町で、輪の中の物が小さく、何を指しているか分からなかった（v1 点検、390px）→ 輪の上に名前の札
    add(wp("10-05", "橋") - 0.1, e("10-05") + 0.3, "tag", dict(text="橋", obj="bridge", dy=-105, size=48, bg=WHITE))
    add(wp("10-05", "トンネル") - 0.1, e("10-05") + 0.3, "tag", dict(text="トンネル", obj="tunnel", dy=-105, size=48, bg=WHITE))
    add(s("10-06") + 0.1, e("10-06") + 0.3, "ring", dict(obj="phone", r=80, col=YEL))
    add(s("10-07") + 0.05, e("10-07") + 0.4, "pip_clip", dict(clip="TEX:ph_map_z2", src_t=0, hold=True))
    add(wp("10-08", "なぜ") - 0.2, e("10-08") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    # 3章
    add(wp("11-01", "ここに") - 0.1, e("11-01") + 0.3, "ring", dict(obj="owncar", r=46, col=YEL))
    add(wp("11-03", "スマホ") - 0.1, e("11-03") + 0.3, "tag", dict(text="スマホ", obj="phone", dy=-150, size=56, bg=WHITE))
    add(wp("11-05", "いまどこ") - 0.1, e("11-05") + 0.3, "tag", dict(text="いまどこにいるか の手がかり", obj="ownpt", dy=-90, size=48, bg=WHITE))
    add(wp("12-01", "みると") - 0.0, e("12-01") + 0.5, "bubble", dict(obj="maru_top", icon="!"))
    add(wp("12-04", "自分が") - 0.1, e("12-04") + 0.3, "ring", dict(obj="ph_tri", r=40, col=YEL))
    add(wp("13-04", "100") - 0.1, e("13-04") + 0.3, "tag", dict(text="100m", obj="br_a", dy=-90, size=52, bg=WHITE))
    add(wp("13-04", "10秒") - 0.1, e("13-04") + 0.3, "tag", dict(text="10秒", obj="br_a", dy=-170, size=56, bg=YEL))
    add(wp("13-05", "1分") - 0.6, e("13-05") + 0.3, "tag", dict(text="100m", obj="br_b", dy=-90, size=52, bg=WHITE))
    add(wp("13-05", "まだ半分") - 0.1, e("13-05") + 0.3, "tag", dict(text="1分 → まだ半分", obj="br_b", dy=-170, size=56, bg=YEL))
    add(s("14-04") + 0.05, e("14-04") + 0.4, "pip_clip", dict(clip="TEX:ph_map_alert", src_t=0, hold=True))
    add(wp("15-01", "まるロボの車") - 0.1, e("15-01") + 0.3, "ring", dict(obj="ownpt", r=46, col=YEL))
    add(wp("15-02", "あの点") - 0.1, e("15-02") - 0.35, "ring", dict(obj="owncar", r=70, col=YEL))   # v3 の点検：次のカット（A35）へ溶ける間まで残り、溶ける先の絵の上の場所へ飛んだ → 切りかえの前に消す
    add(e("15-02") + 0.5, wp("15-03", "ぴょんぴょん") + 0.2, "bubble", dict(obj="maru_top", icon="!"))
    add(s("15-05") + 0.2, e("15-05") + 0.3, "ring", dict(obj="ownpt", r=40, col=YEL))
    # 4章（S17〜S18）
    add(wp("17-02", "自分のいる") - 0.1, e("17-02") + 0.3, "ring", dict(obj="ownpt", r=46, col=YEL))
    add(wp("18-02", "誰の物") - 0.1, e("18-02") + 0.3, "tag", dict(text="名前のない点", obj="ownpt", dy=-90, size=48, bg=WHITE))
    add(wp("18-02", "誰の物") - 0.1, e("18-02") + 0.3, "ring", dict(obj="ownpt", r=40, col=YEL))   # v4 の確認役 2 回目：札が何も指していなかった → 札の下の点に輪   # v4 の確認役：絵が言葉とつながらなかった
    add(s("18-03") + 0.1, wp("18-03", "たくさん") - 0.2, "ring", dict(obj="ownpt", r=40, col=YEL))
    # 5章（S19〜S21）
    add(wp("19-01", "なぞ") - 0.0, e("19-01") + 0.5, "bubble", dict(obj="maru_top", icon="?"))
    add(wp("19-02", "着く時刻") - 0.1, e("19-02") + 0.4, "tag", dict(text="着く時刻 17:40", obj="ph_eta", dy=0, size=48, bg=WHITE))
    add(wp("19-03", "今") - 0.1, e("19-03") + 0.4, "tag", dict(text="今：すいている", obj="now_av", dx=90, dy=-80, size=48, bg=GREEN, fg=WHITE))
    add(wp("19-03", "30分後") - 0.1, e("19-03") + 0.4, "tag", dict(text="30分後は？", obj="now_av", dx=90, dy=-170, size=52, bg=WHITE))
    add(wp("19-04", "どうして") + 0.1, e("19-04") + 0.5, "bubble", dict(obj="maru_top", icon="?"))
    add(wp("20-02", "先週") - 0.1, wp("20-03", "その前") - 0.1, "tag", dict(text="先週（同じ曜日・同じ時間）", obj="ghost1", dx=-360, dy=0, size=44, bg=WHITE))   # v5 の確認役 3 回目：20-03 の「先週」が出るまで 1 秒消えた → 短い「先週」に替わるまで残す
    add(wp("20-03", "その前") - 0.1, e("20-03") + 0.3, "tag", dict(text="先週", obj="ghost1", dx=-330, dy=15, size=46, bg=WHITE))   # v5 の確認役 2 回目：2週前が出ると先週の名前が消えた → 20-03 の間も短い名前で残す
    add(wp("20-03", "その前") - 0.1, e("20-03") + 0.3, "tag", dict(text="2週前", obj="ghost2", dx=-240, dy=0, size=46, bg=WHITE))
    add(wp("20-03", "そのまた") - 0.1, e("20-03") + 0.3, "tag", dict(text="3週前", obj="ghost3", dx=-150, dy=-15, size=46, bg=WHITE))
    add(wp("20-04", "夕方") - 0.1, e("20-04") + 0.3, "tag", dict(text="夕方5時ごろ", obj="g_mid", dy=-125, size=52, bg=YEL))
    add(wp("20-04", "毎週") - 0.2, e("20-04") + 0.3, "ring", dict(obj="g_mid", r=75, col=YEL))   # v5 の確認役 2 回目：輪が赤い帯のふちを囲んだ → 重なった層のまん中の赤へ
    add(wp("20-05", "これまで") - 0.1, wp("20-05", "合わせ") + 0.2, "tag", dict(text="これまで", obj="g_top", dy=-50, size=48, bg=WHITE))   # v5 の確認役 2 回目：層の外・言葉より先に出た → いちばん上の層のふち、言葉の時刻に
    add(wp("20-05", "今の") - 0.1, wp("20-05", "合わせ") + 0.2, "tag", dict(text="今", obj="ownpt", dy=-60, size=52, bg=WHITE))   # v5 の確認役 2 回目：層の上に浮いた → 下の地図の自分の点に
    add(wp("20-06", "この先") + 0.4, e("20-06") + 0.3, "tag", dict(text="この先を予測", obj="pred_end", dy=-90, size=48, bg=WHITE))
    add(wp("21-01", "これまで") - 0.1, e("21-01") + 0.3, "tag", dict(text="これまで だけ？", obj="ghost3", dx=150, dy=-80, size=48, bg=WHITE))
    add(s("21-03") + 0.42, e("21-03") + 0.4, "jamtimes", dict())   # v5 の点検：カメラの替わり目（0.35 秒）の間に、前の場面（まるロボ）の上へ小さな図が出ていた → 替わり終わってから
    add(wp("21-04", "両方") - 0.1, s("21-05") - 0.3, "tag", dict(text="今 ＋ これまで → 予測", pos=(640, 110), size=52, bg=WHITE))
    add(wp("21-05", "着く時刻") - 0.1, e("21-05") + 0.4, "tag", dict(text="着く時刻 17:40", obj="ph_eta", dy=0, size=48, bg=WHITE))
    add(wp("21-05", "97") - 0.1, e("21-05") + 0.4, "tag", dict(text="97%以上の移動で正確", pos=(640, 150), size=60, bg=YEL))
    add(wp("21-05", "2020") - 0.1, e("21-05") + 0.4, "tag", dict(text="2020年の発表", pos=(330, 230), size=46, bg=WHITE))   # v5 の点検：着く時刻の札と重なった → 左へ
    # 6章（S22〜S25）
    add(wp("22-01", "見つけ") - 0.1, e("22-01") + 0.5, "bubble", dict(obj="maru_top", icon="!", dx=230, dy=60))   # 寄り：頭の上だと目を隠した → 頭の右よこ
    add(wp("22-02", "緑") - 0.1, e("22-02") + 0.3, "ring", dict(obj="ph_side", r=50, col=YEL))
    add(wp("22-02", "抜け道") - 0.1, e("22-02") + 0.3, "tag", dict(text="抜け道", obj="ph_side", dy=-95, size=52, bg=GREEN, fg=WHITE))
    add(s("23-01") + 0.1, e("23-03") + 0.3, "ring", dict(obj="ownpt", r=40, col=YEL))   # v6 の確認役 2 回目：23-01 の終わりで輪が消え、自分の点を見失った → 23-03 の終わりまで
    add(wp("24-02", "網") - 0.1, e("24-02") + 0.3, "tag", dict(text="道の網", obj="net_mid", dy=-110, size=56, bg=WHITE))
    add(wp("24-03", "となり") - 0.1, e("24-03") + 0.3, "tag", dict(text="となりの道へ", obj="jam_side", dy=-110, size=52, bg=WHITE, tail=(0, 98)))   # v6 の確認役 2 回目：板のまん中に浮いた → あふれる先の道を指す
    add(wp("24-04", "細い") - 0.1, e("24-04") + 0.3, "tag", dict(text="細いわき道", obj="gx60", dy=-110, size=50, bg=WHITE, tail=(0, 98)))   # v6 の確認役 2 回目：どれが細い道で、どれが大きな道か分からなかった → それぞれの道を指す
    add(wp("24-04", "大きな道") - 0.1, e("24-04") + 0.3, "tag", dict(text="→ 大きな道", obj="av_r", dy=-110, size=50, bg=WHITE, tail=(0, 98)))
    add(wp("24-05", "つながった") - 0.1, e("24-05") + 0.3, "tag", dict(text="つながった網として見る", pos=(640, 110), size=56, bg=WHITE))
    # v6 の確認役：札が交差点の近くに浮き、どの線を指すか分からなかった → しっぽで光る道を指す。言う道（抜け道）にも札
    add(s("24-06") + 0.2, s("24-07") - 0.05, "tag", dict(text="抜け道", obj="hl_side", dy=-100, size=46, bg=GREEN, fg=WHITE, tail=(0, 88)))
    add(wp("24-06", "となり") - 0.1, s("24-07") - 0.05, "tag", dict(text="となりの道", obj="hl_next", dy=-100, size=50, bg=WHITE, tail=(0, 88)))
    add(wp("24-06", "交わる") - 0.1, s("24-07") - 0.05, "tag", dict(text="交わる道", obj="hl_cross", dy=-100, size=50, bg=WHITE, tail=(0, 88)))
    add(max(wp("24-07", "2020") - 0.1, s("24-07") + 0.4), s("25-01") - 0.15, "card50", dict())   # v6 の確認役：前のカットで出て、替わり目で大きさ・位置が跳んだ → 替わり終わってから   # v6 の点検：e+0.4 で消すと、次のカットまで 0.5 秒、何もない空の地図だけになった
    add(wp("25-01", "今の点") - 0.1, e("25-02") + 0.4, "three", dict())
    add(wp("25-03", "着いた") - 0.1, e("25-03") + 0.4, "tag", dict(text="着いた 17:41", obj="owncar", dy=-90, size=52, bg=WHITE))   # v6 の確認役：遠くの小さな車から離れて空に浮いた → 車の近くへ
    add(wp("25-03", "画面の時刻") - 0.1, e("25-03") + 0.4, "tag", dict(text="画面の時刻 17:40", obj="owncar", dy=-175, size=52, bg=YEL))   # 自分の点検：(640,110) だと「着いた」の札と重なった → 車の上で「着いた」の上に重ねて並べる
    # 7章（S26〜S28）
    add(wp("26-02", "苦手") - 0.1, e("26-02") + 0.5, "bubble", dict(obj="maru_top", icon="?", dx=230, dy=60))
    add(wp("26-05", "点は") - 0.1, e("26-05") + 0.3, "ring", dict(obj="ownpt", r=46, col=YEL))
    add(wp("26-06", "こんで") - 0.1, s("26-07") - 0.1, "tag", dict(text="こんでいる？", pos=(450, 330), size=52, bg=WHITE))
    add(wp("26-06", "のんびり") - 0.1, s("26-07") - 0.1, "tag", dict(text="のんびり？", pos=(830, 330), size=52, bg=WHITE))   # v7 の確認役 2 回目：道の真横のカメラで点が画面の上にあり、上に出すと 2 枚が押し下げられて重なった → 点の下（車との間）。点が左のはしへ動いて 2 枚が押し寄せられたので、止めたカメラの画面の決まった所に並べる
    add(wp("27-01", "たった今") - 0.1, e("27-01") + 0.3, "tag", dict(text="たった今 起きたこと", pos=(640, 110), size=56, bg=WHITE))
    add(wp("27-02", "どう"), e("27-02") + 0.5, "bubble", dict(obj="maru_top", icon="!", dx=230, dy=60))
    add(wp("27-03", "少し") - 0.4, e("27-03") - 0.2, "icon7", dict(obj="ownpt", icon="clock", dx=130, dy=-70))
    add(wp("27-04", "知らせ") + 0.25, e("27-04") + 0.3, "tag", dict(text="知らせ", obj="notice", dy=-80, size=52, bg=YEL))   # v7 の確認役：カットの替わり目で札が跳んだ → 上からのカット（「知らせ」-0.2 から）に替わり終わってから
    add(wp("27-05", "ここで") - 0.1, wp("27-05", "出る") - 0.3, "icon7", dict(obj="nsky_work", icon="work", dy=0, keep=True))
    add(wp("27-05", "ここで") - 0.1, wp("27-05", "出る") - 0.3, "tag", dict(text="ここで工事", obj="nsky_work", keep=True, dy=-120, size=50, bg=WHITE, tail=(0, 70)))
    add(wp("27-05", "この先") - 0.1, wp("27-05", "出る") - 0.3, "icon7", dict(obj="nsky_noentry", icon="noentry", dy=0, keep=True))
    add(wp("27-05", "この先") - 0.1, wp("27-05", "出る") - 0.3, "tag", dict(text="この先、通れない", obj="nsky_noentry", keep=True, dy=-120, size=50, bg=WHITE, tail=(0, 70)))   # v7 の点検：「そんな」+1.2 で消え、「地図に印で出る」と言っている間に印がなかった → まるロボの寄りに替わる直前まで残す（物に付く札は次のカットで急に消えるので、替わり目の前に消し終える）
    add(wp("27-05", "出る") + 0.4, wp("27-05", "出る") + 2.1, "puff", dict(obj="maru_top", dx=230, dy=130))   # v7 の確認役 2 回目：アンテナの先にくっつき、煙に見えた → 顔（レンズ）の前へ
    add(wp("28-01", "ナビ") - 0.1, e("28-01") + 0.3, "tag", dict(text="車のナビ", obj="phone", dy=-150, size=56, bg=WHITE))
    add(wp("28-02", "感知器") - 0.1, wp("28-02", "苦手") - 0.4, "tag", dict(text="感知器", obj="sensor", dy=-120, size=56, bg=WHITE))
    add(wp("28-02", "機械") - 0.1, e("28-02") + 0.3, "tag", dict(text="機械のない道", obj="edge_road", dy=-110, size=52, bg=WHITE, tail=(0, 98)))
    add(wp("28-03", "データ") - 0.1, e("28-03") + 0.3, "tag", dict(text="走る車のデータ", obj="pt8", dx=-110, dy=-90, size=50, bg=WHITE))
    add(wp("28-03", "感知器") - 0.1, e("28-03") + 0.3, "tag", dict(text="感知器の情報", obj="sens8", dy=-100, size=46, bg=(111, 208, 240), tail=(0, 88)))   # v7 の確認役 2 回目：左のはしに浮いて、感知器を指していなかった → 感知器を指す   # v7 の点検：(330,600) だと 2 行の字幕にくっついた → 上へ、感知器の輪の左
    add(wp("28-04", "誰の物") - 0.1, e("28-04") + 0.3, "tag", dict(text="誰の物か分からない形に", obj="hub8", dy=-150, size=50, bg=WHITE))
    add(wp("28-05", "2025") - 0.1, e("28-05") + 0.4, "card25", dict())
    add(wp("28-06", "高速") - 0.1, s("28-07") - 0.15, "card20", dict())
    # 8章：まとめのカード（左を暗くして、問いと答え 3 つを言葉の時刻に）。30-01 のカットの替わり目で消す
    add(wp("29-01", "まとめ") - 0.1, s("30-01"), "sum8", dict())   # 下書きの点検：つなぎの途中で消えて 1 コマ残った → K85 はすぱっと切りかえ、その時刻に消す
    add(wp("30-01", "1台") + 0.1, e("30-01") + 0.3, "ring", dict(obj="k_pt1", r=40, col=YEL))   # 30-01：1 台の点（上がっていく点についていく）
    add(s("28-07") + 0.05, wp("28-07", "色が") + 0.35, "pip_clip", dict(clip="TEX:nav_grey", src_t=0, hold=True))   # 替わる所で小窓が消えないよう、次の小窓が出きるまで残す（4章と同じ）
    add(wp("28-07", "色が") - 0.07, e("28-07") + 0.4, "pip_clip", dict(clip="TEX:nav_field_col", src_t=0, hold=True))
    add(s("18-05") + 0.55, s("18-05") + 2.3, "puff", dict(obj="maru_top", dx=110, dy=10))   # v4 の確認役 3・4 回目：ほっとしたのが動きだけでは弱い → 息をつく小さな雲（吐く所から）
    add(s("18-04") + 0.2, wp("18-04", "オフに", end=True) + 1.3, "ring", dict(obj="ownpt", r=46, col=YEL))   # v4 の確認役：切ったあとも点が残った → 輪の中の点が「切る」で消える
    add(wp("18-03", "まとめて") - 0.1, e("18-03") + 0.3, "tag", dict(text="まとめて見る", obj="jam_mid", dy=-110, size=52, bg=WHITE))
    add(s("18-04") + 0.05, wp("18-04", "オフに", end=True) + 0.45, "pip_clip", dict(clip="TEX:set_on", src_t=0, hold=True))   # v4 の点検：替わる所で小窓が一瞬消えた → 次の小窓が出きるまで残す
    add(wp("18-04", "オフに", end=True) + 0.03, e("18-04") + 0.4, "pip_clip", dict(clip="TEX:set_off", src_t=0, hold=True))
    # 物について動く札（吹き出し・札・輪）は、カメラの替わり目（重なるつなぎ 0.35 秒）が終わってから出す（17本目 v1 のコメント）
    import json as _js
    _CL = _js.load(open(os.path.join(HERE, "clips.json"), encoding="utf-8"))
    _cuts = sorted(v[2] for k_, v in _CL.items())
    out = []
    for a_, b_, kd, p_ in E:
        a0_ = a_
        if "obj" in p_ or kd == "tag":   # 12本目 v1 の点検：位置を決めた札も、替わる途中の前の場面（霧）の上に出ていた
            for c_ in _cuts:
                if a_ - 0.42 <= c_ < b_ - 0.5 and c_ < a_ + 0.42: a_ = c_ + 0.42
        if a_ != a0_: MOVED[round(a0_, 2)] = a_
        out.append((a_, b_, kd, p_))
    return out


MOVED = {}   # 場面の替わり終わりまで遅らせた札：元の時刻 → 出す時刻（札の音も一緒に遅らせる）


def sfx_list():
    """札・図に合わせて鳴らす音：(時刻, 種類, 大きさ)"""
    L = []
    L.append((s("02-01") + 0.1, "pi", 0.3))
    L.append((s("03-04") + 0.05, "swish", 0.25))
    L.append((wp("04-07", "120万") - 0.1, "pop", 0.3)); L.append((wp("04-07", "地球") - 0.1, "pop", 0.3))
    L.append((wp("04-08", "着く時刻") - 0.1, "pop", 0.3))
    L.append((wp("04-10", "誰が") - 0.1, "pop", 0.3)); L.append((wp("04-10", "どうして") - 0.1, "pop", 0.3))
    L.append((wp("04-10", "先のこと") - 0.1, "title", 0.35))
    L.append((wp("07-03", "感知器") - 0.1, "pop", 0.3))
    L.append((wp("08-04", "車の数") - 0.1, "pop", 0.3)); L.append((wp("08-04", "こみ具合") - 0.1, "pop", 0.3))
    L.append((wp("10-05", "橋") - 0.1, "pi", 0.3)); L.append((wp("10-05", "トンネル") - 0.1, "pi", 0.3))
    L.append((s("10-07") + 0.05, "swish", 0.25))
    L.append((wp("11-01", "ここに") - 0.1, "pi", 0.3)); L.append((wp("11-03", "スマホ") - 0.1, "pop", 0.3)); L.append((wp("11-05", "いまどこ") - 0.1, "pop", 0.3))
    L.append((wp("12-04", "自分が") - 0.1, "pi", 0.3))
    L.append((wp("13-04", "10秒") - 0.1, "pop", 0.3)); L.append((wp("13-05", "まだ半分") - 0.1, "pop", 0.3))
    L.append((s("14-04") + 0.05, "swish", 0.25))
    L.append((wp("17-02", "自分のいる") - 0.1, "pi", 0.3)); L.append((wp("18-04", "オフに", end=True) + 0.03, "click", 0.25)); L.append((wp("18-05", "ほっと") - 0.05, "beep_happy", 0.3))   # v4 の点検：カチッは「切る」の言葉の上で鳴らすと、通しの聞き取りで 2 回とも「できる」と聞こえた → 言い終わりのあとで
    L.append((wp("19-02", "着く時刻") - 0.1, "pop", 0.3)); L.append((wp("19-03", "30分後") - 0.1, "pop", 0.3)); L.append((wp("20-02", "先週") - 0.1, "pop", 0.25))
    L.append((wp("20-04", "夕方") - 0.1, "pop", 0.3)); L.append((wp("20-06", "この先") + 0.4, "pop", 0.25)); L.append((wp("21-01", "これまで") - 0.1, "pop", 0.25))
    for i_ in range(3): L.append((s("21-03") + 0.05 + 0.5 + 1.1 * i_, "pop_s", 0.22))
    L.append((wp("21-04", "両方") - 0.1, "pop", 0.3)); L.append((wp("21-05", "97") - 0.1, "pop", 0.3))
    L.append((wp("22-02", "緑") - 0.1, "pi", 0.3)); L.append((wp("22-02", "抜け道") - 0.1, "pop", 0.3)); L.append((s("23-01") + 0.1, "pi", 0.25))
    L.append((wp("24-02", "網") - 0.1, "pop", 0.3)); L.append((wp("24-03", "となり") - 0.1, "pop", 0.25)); L.append((wp("24-04", "細い") - 0.1, "pop", 0.25))
    L.append((wp("24-05", "つながった") - 0.1, "pop", 0.3)); L.append((wp("24-07", "2020") - 0.1, "pop", 0.3)); L.append((wp("24-07", "新しい") - 0.1, "pop_s", 0.22))
    L.append((wp("24-08", "東京") - 0.1, "pop_s", 0.22)); L.append((wp("24-08", "最大") - 0.1, "chime", 0.25))
    for w_ in ("今の点", "これまで", "道のつながり"): L.append((wp("25-01", w_) - 0.1, "pop", 0.28))
    L.append((wp("25-02", "これから") - 0.1, "swish", 0.25))
    L.append((wp("25-03", "着いた") - 0.1, "pop", 0.3)); L.append((wp("25-03", "画面の時刻") - 0.1, "pop", 0.3))
    L.append((wp("13-02", "すいすい") - 0.05, "swish", 0.2)); L.append((wp("13-02", "すいすい") + 0.55, "swish", 0.2))   # v3 の点検：表の「すっ（点が通る）」が鳴っていなかった
    L.append((wp("15-01", "まるロボの車") - 0.1, "pi", 0.3)); L.append((wp("15-02", "あの点") - 0.1, "pi", 0.3))
    # 7章（v7 の確認役：表の音のうち、札・カードの音が抜けていた）
    L.append((wp("26-06", "こんで") - 0.1, "pop", 0.28)); L.append((wp("26-06", "のんびり") - 0.1, "pop", 0.28))
    L.append((wp("27-01", "たった今") - 0.1, "pop", 0.28))
    L.append((wp("27-05", "ここで") - 0.1, "pop", 0.3)); L.append((wp("27-05", "この先") - 0.1, "pop", 0.3))
    L.append((wp("28-01", "ナビ") - 0.1, "pop", 0.28))
    L.append((wp("28-02", "感知器") - 0.1, "pi", 0.3)); L.append((wp("28-02", "機械") - 0.1, "pop", 0.28))
    L.append((wp("28-05", "2025") - 0.1, "pop", 0.3))
    L.append((wp("28-06", "20万") - 0.1, "chime", 0.25))
    L.append((wp("28-07", "色が") - 0.07, "swish", 0.25))
    # 8章：まとめの札 4 枚・30-01 の点
    L.append((wp("29-01", "なぜ") - 0.1, "pop", 0.3)); L.append((wp("29-02", "スマホ") - 0.1, "pop", 0.28))
    L.append((wp("29-03", "誰の物か") - 0.1, "pop", 0.28)); L.append((wp("29-04", "これまで") - 0.1, "pop", 0.28))
    L.append((wp("30-01", "1台") + 0.1, "pi", 0.3))
    # 夜の虫の声（crickets）は鳴らさない（v7 のコメント「キラキラみたいな流れ続けてる SE いらない」）
    ev_list()
    return [(MOVED.get(round(t_, 2), t_), k_, g_) for t_, k_, g_ in L]   # 12本目 v1 の点検：札を遅らせたのに音だけ先に鳴っていた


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


def tag_sprite(text, size=48, bg=WHITE, fg=None, tail=None):
    key = ("tag", text, size, bg, fg, tail)
    if key not in _cache:
        _cache[key] = D.pill(text, size, fg=fg or NAVY, bg=bg, tail=tail)
    return _cache[key]


def icon_draw(kind):
    def dr(d, cx, cy, ss, img):
        f = D.font(80 * ss)
        D.ctext(d, (cx, cy), kind, f, NAVY if kind != "!" else D.ORANGE)
    return dr


def bubble_sprite(kind):
    key = ("bub", kind)
    if key not in _cache:
        _cache[key] = D.bubble(120, 110, (0, 0), draw=icon_draw(kind))
    return _cache[key]


def title_sprite():
    """題：「地図アプリは、なぜ渋滞が分かる？」（「渋滞」を赤）"""
    key = ("title",)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(60 * ss); a_, b_, c_ = "地図アプリは、なぜ", "渋滞", "が分かる？"
            wa, wb, wc = (d.textlength(x, font=f) for x in (a_, b_, c_)); x0 = W_ / 2 - (wa + wb + wc) / 2
            D.ctext(d, (x0 + wa / 2, H_ / 2), a_, f, NAVY); D.ctext(d, (x0 + wa + wb / 2, H_ / 2), b_, f, RED); D.ctext(d, (x0 + wa + wb + wc / 2, H_ / 2), c_, f, NAVY)
        spr, off = D.card(1080, 230, draw=dr)
        _cache[key] = spr
    return _cache[key]


def tex_frame(name):
    """v1 の点検：小窓・左右の絵に 3D の画面を写すと、小さく斜めで地図の色が見えなかった。画面の絵そのもの（横向きに戻す）を使う"""
    pth = os.path.join(os.environ.get("TEX12") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex12"), name + ".png")
    return Image.open(pth).convert("RGB").rotate(-90, expand=True) if os.path.exists(pth) else None


def imag_pip(im, w_, h_):
    """小窓（前の場面の切り抜き）：色はそのまま"""
    return im.convert("RGB").resize((w_, h_), Image.LANCZOS)


def _layer():
    return Image.new("RGBA", (1280 * 2, 720 * 2), (0, 0, 0, 0))


def _down(im):
    return im.resize((1280, 720), Image.LANCZOS)


def ring_img(q, r, col, a):
    im = _layer(); d = ImageDraw.Draw(im); S2 = 2
    d.ellipse([(q[0] - r) * S2, (q[1] - r) * S2, (q[0] + r) * S2, (q[1] + r) * S2], outline=(24, 38, 74, int(200 * a)), width=11 * S2)
    d.ellipse([(q[0] - r) * S2, (q[1] - r) * S2, (q[0] + r) * S2, (q[1] + r) * S2], outline=col + (int(255 * a),), width=7 * S2)
    return _down(im)


_LASTQ = {}


def _where_keep(where, p, t):
    """p["keep"] のとき、物が次のカットで画面の外へ出ても、前のカットの最後の位置に札を残す（替わり目で急に消えないように。v7 の点検）"""
    q = where(p["obj"], t)
    k_ = (p["obj"], p.get("text") or p.get("icon"))
    if q is not None and (-20 <= q[0] <= 1300 and -20 <= q[1] <= 740):
        _LASTQ[k_] = q; return q
    return _LASTQ.get(k_) if p.get("keep") else q


def draw(t, base, where, frame_of=None, fontdir=None):
    global EVENTS
    if fontdir and not D.FDIR[0]: D.FDIR[0] = fontdir
    if EVENTS is None: EVENTS = ev_list()
    for t0, t1, kind, p in EVENTS:
        if not (t0 <= t < t1): continue
        k, a = _pop(t, t0, t1)
        if kind == "tag":
            if "pos" in p: cx, cy = p["pos"]
            else:
                q = _where_keep(where, p, t)
                if q is None or not (-20 <= q[0] <= 1300 and -20 <= q[1] <= 740): continue   # 物が画面の外なら出さない
                cx, cy = q[0] + p.get("dx", 0), min(max(70, q[1] + p.get("dy", -120)), SUB_TOP - 60)
            spr, off = tag_sprite(p["text"], p.get("size", 48), p.get("bg", WHITE), p.get("fg"), tuple(p["tail"]) if "tail" in p else None)   # v6：しっぽで指す道を示す
            cx = min(max(cx, spr.width / 2 + 20), 1260 - spr.width / 2)
            _paste(base, spr, cx + (off[0] + spr.width / 2), cy + (off[1] + spr.height / 2), k, a)
        elif kind == "bubble":
            q = p["pos"] if "pos" in p else where(p["obj"], t)
            if q is None or not (-60 <= q[0] <= 1340): continue
            spr, off = bubble_sprite(p["icon"])
            q = (q[0] + p.get("dx", 0), q[1] + p.get("dy", 0))   # 6章 v6 の点検：寄りでは頭の上の吹き出しが目を隠した → dx・dy で横へずらせるように
            cx = min(max(q[0], spr.width / 2 + 10), 1270 - spr.width / 2); cy = min(max(q[1] - 40 - spr.height / 2, spr.height / 2 + 10), SUB_TOP - spr.height / 2)
            _paste(base, spr, cx, cy, k, a)
        elif kind == "jamtimes":                              # 12本目 21-03：渋滞の始まる時刻が日によってずれる図（月・火・水 × 16〜18時）
            W_, H_ = 960, 380; im_ = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); dd_ = ImageDraw.Draw(im_)
            dd_.rounded_rectangle([0, 0, W_ - 1, H_ - 1], radius=28, fill=(255, 255, 255, 245))
            f_ = D.font(42); fs_ = D.font(40)   # v5 の確認役 2 回目：18時が板のはしにつき、390px で小さい
            x0_, x1_ = 170, 860;   # 板 960 の右に 100 の余白
            tx_ = lambda hh: x0_ + (x1_ - x0_) * (hh - 16.0) / 2.0
            for hh in (16, 17, 18):
                D.ctext(dd_, (tx_(hh), 50), "%d時" % hh, fs_, NAVY); dd_.line([tx_(hh), 78, tx_(hh), H_ - 30], fill=(214, 219, 226), width=3)
            for i_, (dname, st_) in enumerate((("月", 16.83), ("火", 17.33), ("水", 17.08))):
                y_ = 125 + 85 * i_
                D.ctext(dd_, (90, y_), dname, f_, NAVY)
                dd_.rounded_rectangle([x0_, y_ - 20, x1_, y_ + 20], radius=20, fill=(52, 178, 102, 255))
                u_ = min(1.0, max(0.0, (t - (t0 + 0.5 + 1.1 * i_)) / 0.5))
                if u_ > 0:
                    xa_ = tx_(st_); dd_.rounded_rectangle([xa_, y_ - 20, xa_ + (x1_ - xa_) * u_, y_ + 20], radius=20, fill=(226, 58, 48, 255))
            _paste(base, im_, 640, 290, k, a)
        elif kind == "card50":                                # 12本目 24-07・24-08：2020年の発表のカード（字は 2D）。横の棒がのびて「最大50%」
            W_, H_ = 900, 400; im_ = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); dd_ = ImageDraw.Draw(im_)
            def _gh(t0_, h0_, h1_):                      # v6 の点検：はじめから 400 の高さだと、題だけの白い大きな板が 2 秒あいた → 中身に合わせてのばす
                u0_ = min(1.0, max(0.0, (t - t0_) / 0.3)); u0_ = u0_ * u0_ * (3 - 2 * u0_); return h0_ + (h1_ - h0_) * u0_
            hc_ = _gh(wp("24-08", "東京") - 0.4, _gh(wp("24-07", "新しい") - 0.4, 104, 168), 400)   # 字が出る前にのび終わる
            dd_.rounded_rectangle([0, 0, W_ - 1, int(hc_) - 1], radius=28, fill=(255, 255, 255, 245))
            D.ctext(dd_, (W_ / 2, 52), "2020年の発表", D.font(44), NAVY)
            if t >= wp("24-07", "新しい") - 0.1: D.ctext(dd_, (W_ / 2, 118), "新しい計算（道のつながり）", D.font(44), (47, 160, 150))
            if t >= wp("24-08", "東京") - 0.1:
                D.ctext(dd_, (W_ / 2, 190), "東京などの町で　着く時刻の当たり方", D.font(42), NAVY)
                u_ = min(1.0, max(0.0, (t - (wp("24-08", "最大") - 0.6)) / 0.8)); u_ = 1 - (1 - u_) ** 2
                dd_.rounded_rectangle([90, 250, 810, 300], radius=25, fill=(226, 230, 236, 255))
                if u_ > 0: dd_.rounded_rectangle([90, 250, 90 + 720 * u_, 300], radius=25, fill=(242, 194, 48, 255))
                if t >= wp("24-08", "最大") - 0.1: D.ctext(dd_, (W_ / 2, 350), "最大50% 良く", D.font(56), (226, 58, 48))
            _paste(base, im_, 640, 285, k, a)
        elif kind == "icon7":                                 # 7章：字のない印（時計・工事・通れない）。物の画面の位置に
            q = _where_keep(where, p, t)
            if q is None: continue
            S_ = 120; im_ = Image.new("RGBA", (S_, S_), (0, 0, 0, 0)); dd_ = ImageDraw.Draw(im_); c_ = S_ / 2
            if p["icon"] == "clock":
                dd_.ellipse([6, 6, S_ - 6, S_ - 6], fill=(255, 255, 255, 250), outline=NAVY, width=7)
                ang_ = (t - t0) * 2.4 * math.pi; dd_.line([c_, c_, c_ + 36 * math.sin(ang_), c_ - 36 * math.cos(ang_)], fill=NAVY, width=7)
                dd_.line([c_, c_, c_, c_ - 24], fill=(226, 58, 48), width=6); dd_.ellipse([c_ - 7, c_ - 7, c_ + 7, c_ + 7], fill=NAVY)
            elif p["icon"] == "work":
                dd_.rounded_rectangle([4, 4, S_ - 4, S_ - 4], radius=22, fill=(255, 201, 40, 250), outline=NAVY, width=5)
                dd_.polygon([(c_, 18), (c_ - 30, S_ - 26), (c_ + 30, S_ - 26)], fill=(240, 122, 34))
                dd_.polygon([(c_ - 12, 52), (c_ + 12, 52), (c_ + 16, 64), (c_ - 16, 64)], fill=(255, 255, 255))
                dd_.rectangle([c_ - 40, S_ - 28, c_ + 40, S_ - 18], fill=NAVY)
            else:
                dd_.ellipse([6, 6, S_ - 6, S_ - 6], fill=(226, 58, 48, 250), outline=(255, 255, 255), width=6)
                dd_.rounded_rectangle([24, c_ - 11, S_ - 24, c_ + 11], radius=5, fill=(255, 255, 255))
            _paste(base, im_, q[0] + p.get("dx", 0), q[1] + p.get("dy", 0), k, a)
        elif kind == "card25":                                # 7章 28-05：合わせ技のカード（字は 2D）
            W_, H_ = 820, 210; im_ = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); dd_ = ImageDraw.Draw(im_)
            dd_.rounded_rectangle([0, 0, W_ - 1, H_ - 1], radius=28, fill=(255, 255, 255, 245))
            D.ctext(dd_, (W_ / 2, 60), "2025年4月から　本格的に", D.font(50), NAVY)
            D.ctext(dd_, (W_ / 2, 150), "感知器 ＋ 走る車のデータ", D.font(48), (47, 160, 150))
            _paste(base, im_, 640, 170, k, a)
        elif kind == "sum8":                                  # 8章 29-01〜29-04：まとめ。左を暗くし（右のまるロボは暗くしない）、問いの札と答えの札 3 枚
            a = 1.0                                           # 下書きの点検：消える前の 0.2 秒でうすくなり、前のカット（K84）の上でカードが透けた → 替わり目まで濃いまま、すぱっと消す
            ua_ = min(1.0, max(0.0, (t - t0) / 0.5))
            grad_ = Image.linear_gradient("L").rotate(90, expand=True).resize((1280, 720))   # 左が白（255）→ 右が黒（0）
            grad_ = grad_.point(lambda v: int(max(0, (v - 70)) / 185 * 175 * ua_))           # 左 175 → x≒900 で 0
            dk_ = Image.composite(Image.new("RGBA", (1280, 720), (8, 14, 30, 255)), Image.new("RGBA", (1280, 720), (0, 0, 0, 0)), grad_)
            base.alpha_composite(dk_)
            rows_ = ((wp("29-01", "なぜ") - 0.1, "なぜ渋滞が分かる？", 56, YEL, 118, None),
                     (wp("29-02", "スマホ") - 0.1, "走るスマホの点の速さ", 46, WHITE, 238, "dots"),
                     (wp("29-03", "誰の物か") - 0.1, "誰の物か分からない形", 46, WHITE, 340, "anon"),
                     (wp("29-04", "これまで") - 0.1, "これまでの流れ＋道のつながり", 42, WHITE, 442, "net"))
            for (ta_, txt_, sz_, bg_, cy_, ic_) in rows_:
                if t < ta_: continue
                kr_ = D.ease_out_back((t - ta_) / 0.3) if t - ta_ < 0.3 else 1.0
                f_ = D.font(sz_); tw_ = int(ImageDraw.Draw(Image.new("RGBA", (4, 4))).textlength(txt_, font=f_))
                iw_ = 78 if ic_ else 0; W_ = tw_ + iw_ + 56; H_ = sz_ + 40
                im_ = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); dd_ = ImageDraw.Draw(im_)
                dd_.rounded_rectangle([0, 0, W_ - 1, H_ - 1], radius=H_ // 2, fill=bg_ + (250,))
                if ic_:
                    cx_, cy2_ = 28 + 32, H_ / 2
                    if ic_ == "dots":                          # 道の上の点（灰色）と、自分の点（青緑）
                        for (ox_, oy_) in ((-22, -10), (-4, 12), (16, -12), (26, 10)): dd_.ellipse([cx_ + ox_ - 8, cy2_ + oy_ - 8, cx_ + ox_ + 8, cy2_ + oy_ + 8], fill=(154, 164, 178, 255))
                        dd_.ellipse([cx_ - 11, cy2_ - 11, cx_ + 11, cy2_ + 11], fill=(47, 217, 200, 255))
                    elif ic_ == "anon":                        # 字のない人の印（丸い頭と低い肩の半円・SKILL ⑱）を灰色に、点の上で
                        dd_.ellipse([cx_ - 11, cy2_ - 24, cx_ + 11, cy2_ - 2], fill=(170, 178, 190, 255))
                        dd_.pieslice([cx_ - 24, cy2_ - 2, cx_ + 24, cy2_ + 42], 180, 360, fill=(170, 178, 190, 255))
                        dd_.line([cx_ - 26, cy2_ + 18, cx_ + 26, cy2_ - 26], fill=(226, 58, 48, 255), width=6)
                    else:                                      # 重なる線（これまで）と、つながった網
                        for j_ in range(3): dd_.rounded_rectangle([cx_ - 30 + 6 * j_, cy2_ - 20 + 9 * j_, cx_ + 10 + 6 * j_, cy2_ - 13 + 9 * j_], radius=3, fill=(226, 58, 48, 255))
                        dd_.rectangle([cx_ - 6, cy2_ + 4, cx_ + 26, cy2_ + 24], outline=(47, 160, 150, 255), width=4)
                        dd_.line([cx_ + 10, cy2_ + 4, cx_ + 10, cy2_ + 24], fill=(47, 160, 150, 255), width=4)
                D.ctext(dd_, (iw_ + 28 + tw_ / 2, H_ / 2), txt_, f_, NAVY)
                _paste(base, im_, 40 + W_ / 2, cy_, max(0.05, kr_), a)
        elif kind == "card20":                                # 7章 28-06：分かる道のカード
            W_, H_ = 820, 210; im_ = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); dd_ = ImageDraw.Draw(im_)
            hc_ = H_ if t >= wp("28-06", "20万") - 0.5 else 112
            dd_.rounded_rectangle([0, 0, W_ - 1, hc_ - 1], radius=28, fill=(255, 255, 255, 245))
            D.ctext(dd_, (W_ / 2, 58), "高速道路・国道・県道", D.font(48), NAVY)
            if t >= wp("28-06", "20万") - 0.1: D.ctext(dd_, (W_ / 2, 152), "約20万km", D.font(64), (52, 150, 90))
            _paste(base, im_, 640, 130 + (H_ - 112) / 2 * (1 if hc_ == H_ else 0), k, a)
        elif kind == "three":                                 # 12本目 25-01・25-02：3 つを合わせる（点・これまでの流れ・道のつながり）。字と絵は 2D
            items = (("今の点", "今の点"), ("これまでの流れ", "これまで"), ("道のつながり", "道のつながり"))
            t_m = wp("25-02", "この3つ") - 0.1; t_r = wp("25-02", "これから") - 0.1
            um_ = min(1.0, max(0.0, (t - t_m) / 0.7)); um_ = um_ * um_ * (3 - 2 * um_)
            # v6 の確認役 2 回目：描かれていく線（画面の y 225〜530）がカードと札の下に隠れた → 「これから」で、まとめた板を小さくして左上へ、札は右上へ（上の 170 点の空に収める）
            vr_ = min(1.0, max(0.0, (t - t_r) / 0.5)); vr_ = vr_ * vr_ * (3 - 2 * vr_)
            g_ = 1.0 - 0.38 * vr_; gx_ = 640 + (430 - 640) * vr_; gy_ = 220 + (92 - 220) * vr_
            for i_, (txt_, w_) in enumerate(items):
                ta_ = wp("25-01", w_) - 0.1
                if t < ta_: continue
                im_ = Image.new("RGBA", (360, 230), (0, 0, 0, 0)); dd_ = ImageDraw.Draw(im_)
                dd_.rounded_rectangle([0, 0, 359, 229], radius=26, fill=(255, 255, 255, 245))
                cxi, cyi = 180, 80
                if i_ == 0:
                    for (ox, oy) in ((-60, -18), (-20, 22), (30, -26), (64, 16)): dd_.ellipse([cxi + ox - 12, cyi + oy - 12, cxi + ox + 12, cyi + oy + 12], fill=(154, 164, 178, 255))
                    dd_.ellipse([cxi - 18, cyi - 18 + 4, cxi + 18, cyi + 18 + 4], fill=(47, 217, 200, 255))
                elif i_ == 1:
                    for j_ in range(3): dd_.rounded_rectangle([cxi - 90 + 14 * j_, cyi - 34 + 22 * j_, cxi + 60 + 14 * j_, cyi - 18 + 22 * j_], radius=8, fill=(159, 220, 255, 255), outline=(226, 58, 48, 255), width=4)
                else:
                    P_ = [(-80, -30), (0, -30), (80, -30), (-80, 30), (0, 30), (80, 30)]
                    for (a1, b1) in ((0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)): dd_.line([cxi + P_[a1][0], cyi + P_[a1][1], cxi + P_[b1][0], cyi + P_[b1][1]], fill=(52, 178, 102, 255), width=8)
                    for (ox, oy) in P_: dd_.ellipse([cxi + ox - 12, cyi + oy - 12, cxi + ox + 12, cyi + oy + 12], fill=(255, 255, 255, 255), outline=NAVY, width=4)
                D.ctext(dd_, (180, 180), txt_, D.font(40), NAVY)
                if i_ == 0 and um_ > 0:            # v6 の確認役：3 つが 1 つにまとまって見えなかった → 寄るにつれて、3 枚を包む黄色の 1 枚の板を出す
                    sk_ = 1.0 - 0.15 * um_; wE_ = int((390 * 0.8 * 2 + 360) * sk_ + 60); hE_ = int(230 * sk_ + 40)
                    en_ = Image.new("RGBA", (wE_, hE_), (0, 0, 0, 0)); de_ = ImageDraw.Draw(en_)
                    de_.rounded_rectangle([0, 0, wE_ - 1, hE_ - 1], radius=32, fill=(255, 201, 40, int(255 * um_)))
                    _paste(base, en_, gx_, gy_, g_, _pop(t, t_m, t1)[1])
                x_ = 250 + 390 * i_; x_ = x_ + (640 - x_) * um_ * 0.2   # v6 の点検：0.35 だとカードが重なり「これまでの流れ」の字が次のカードに隠れた → 0.2（間 312 ≧ 幅 306）でぴったり並ぶ
                k_, a_ = _pop(t, ta_, t1)
                _paste(base, im_, gx_ + (x_ - 640) * g_, gy_, k_ * (1.0 - 0.15 * um_) * g_, a_)
            if t >= t_r + 0.4:                  # 自分の点検：まとめた板が小さくなり終わる前に出すと、板の右上に重なった → 小さくなってから
                k_, a_ = _pop(t, t_r + 0.4, t1); spr, off = tag_sprite("→ これからの赤い線", 56, YEL, None)
                _paste(base, spr, 1000, 92, k_ * 0.85, a_)
        elif kind == "puff":                                  # 12本目 v4：ほっと息をつく小さな雲（字なし）。物の横から、ゆっくり上へ流れて消える
            q = where(p["obj"], t)
            if q is None: continue
            u_ = (t - t0) / max(0.01, t1 - t0)
            cx_, cy_ = q[0] + p.get("dx", 90) + 40 * u_, q[1] + p.get("dy", -20) - 70 * u_
            im_ = Image.new("RGBA", (240, 160), (0, 0, 0, 0)); dd_ = ImageDraw.Draw(im_)
            for (ox_, oy_, r_) in ((70, 95, 38), (115, 75, 46), (165, 98, 36), (120, 110, 34)):
                dd_.ellipse([ox_ - r_ - 4, oy_ - r_ - 4, ox_ + r_ + 4, oy_ + r_ + 4], fill=(190, 205, 222, 255))
            for (ox_, oy_, r_) in ((70, 95, 38), (115, 75, 46), (165, 98, 36), (120, 110, 34)):
                dd_.ellipse([ox_ - r_, oy_ - r_, ox_ + r_, oy_ + r_], fill=(255, 255, 255, 255))
            _paste(base, im_, cx_, cy_, k * (0.7 + 0.4 * u_), a * (1.0 if u_ < 0.6 else max(0.0, (1 - u_) / 0.4)))
        elif kind == "title":
            base.alpha_composite(Image.new("RGBA", base.size, (8, 14, 26, int(120 * a))))
            _paste(base, title_sprite(), 640, 290, k, a)
        elif kind == "ring":
            q = where(p["obj"], t)
            if q is None or not (0 <= q[0] <= 1280 and 0 <= q[1] <= 720): continue
            base.alpha_composite(ring_img((q[0] + p.get("dx", 0), q[1] + p.get("dy", 0)), p.get("r", 40) * k, p.get("col", WHITE), a))
        elif kind == "pair" and frame_of:
            for i_, ((cl_, st_), cap) in enumerate(zip((p["left"], p["right"]), p["cap"])):
                im = tex_frame(cl_[4:]) if cl_.startswith("TEX:") else frame_of(cl_, st_)
                if im is None: continue
                im = im.convert("RGB").resize((560, 315), Image.LANCZOS)
                fr = Image.new("RGBA", (572, 387), (255, 255, 255, 255)); fr.paste(im, (6, 6))
                dd = ImageDraw.Draw(fr); D.ctext(dd, (286, 352), cap, D.font(44), NAVY)
                _paste(base, fr, 340 + i_ * 600, 260, k, a)
        elif kind == "pip_clip" and frame_of:
            im = tex_frame(p["clip"][4:]) if p["clip"].startswith("TEX:") else frame_of(p["clip"], p["src_t"] + (0 if p.get("hold") else (t - t0)))
            if im is None: continue
            im = imag_pip(im, 544, 306)
            fr = Image.new("RGBA", (556, 318), (255, 255, 255, 255)); fr.paste(im, (6, 6))
            _paste(base, fr, 30 + 278, 25 + 159, k, a)
    return base
