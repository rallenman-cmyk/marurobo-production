# 20本目：声の長さ（tobari/lines.json）から、台本 json の start/end を作り、narration.py で placement.json を作る
#   17本目の make_timing.py から写した。間：同じ場面の中 0.6 秒／場面（S01…）が変わる所 0.9 秒／動きを見せる所は EXTRA（長い方）
#   MARU_WORK=<作業フォルダ> python3 make_timing.py   → stage/script/script_v2_timed.json と、このフォルダの placement.json
import os, sys, json, shutil
W = os.environ["MARU_WORK"]; HERE = os.path.dirname(os.path.abspath(__file__))
VD = W + "/stage/voice/tobari"
P = W + "/stage/script/script_v2_timed.json"
L = json.load(open(os.path.join(HERE, "script_v1_0.json"), encoding="utf-8"))
V = json.load(open(VD + "/lines.json", encoding="utf-8"))
# 動きを見せる所（絵コンテ v1 の表）。値＝前の文との間（秒）。言い終えてから動き、結果を少し止めて見せる（SKILL §3）
EXTRA = {
    "01-02": 0.8,   # 画面の絵が写真 → メッセージ
    "01-05": 1.6,   # 01-04 のあと：まるロボが跳んで小さくなり、スマホの中へ（切らずに入る）
    "01-07": 0.8,   # 頭脳へ寄る
    "01-09": 0.9,   # ぼやけた所に光の点が浮かぶ
    "02-01": 1.4,   # スマホの外へ抜け出て、もとの大きさにもどる
    "02-02": 0.9,   # 下書きの字幕の数：02-01「では、もしも。」が 1.91 秒（2 秒に足りない）→ 間をのばす
    "02-04": 2.6,   # 題を見せたあと、頭脳の寄りへ（v1 の確認役：題が声の途中で出ていた。表は「声のあと 2 秒以上」→ 声のあとに 2.35 秒出す間）
    "02-08": 0.8,
    "03-01": 1.6,   # 暗がりが明けて白い床、まるロボが歩いてくる
    "03-04": 0.8,   # ボタンの前へ
    "03-05": 0.9,   # カチッ → 光る → 驚く を見せる
    "03-07": 0.9,   # もう一度乗って消える
    "03-09": 1.3,   # ボタンが 2 つせり上がる
    "03-10": 2.0,   # 8 通りを 1 つずつ見せる
    "03-11": 1.0,   # ボタンが奥へ増える
    "04-01": 1.0,   # ボタンが沈んで 1 つ残る
    "04-03": 1.0,   # 昔のスイッチがせり上がる
    "04-14": 0.8,   # 04-13：そっとふれる
    "04-15": 1.75,  # あちっ → 跳びのく（下書きの字幕の数：「あちっ！」が 1.26 秒 → 2 秒以上に。跳びのく動きも見せる）
    "04-18": 0.8,   # 切れる「ぷつっ」
    "05-01": 1.0,
    "05-04": 1.0,   # 1 本「ぽこっ」（下書きの字幕の数：「並べていきます。」が 1.98 秒）
    "05-05": 1.0,   # 10 本・100 本
    "06-01": 1.2,   # 100 本が沈み、まるロボの前に 1 本
    "06-03": 0.8,   # ぴょん、コトッ のあと
    "06-04": 0.8,
    "06-05": 1.2,   # 10 本の列
    "06-06": 1.4,   # 50 本
    "06-07": 1.2,   # 100 本
    "06-08": 1.0,   # へたりこむ
    "07-01": 1.0,
    "07-02": 1.4,   # 早送り
    "07-03": 1.4,
    "07-04": 1.2,
    "07-05": 1.2,   # 棚に組み上がる「ガシャン」
    "07-06": 1.0,   # 機械が光る「ジャーン」
    "07-08": 0.8,
    "08-01": 1.2,   # 大喜び（ぴょんぴょん）を見せる
}
t, prev = 0.5, None
for e in L:
    d = V[str(e["no"])]["dur"]
    if prev is None:
        g = 0.0
    else:
        g = 0.9 if e["scene"] != prev["scene"] else 0.6
        if e["id"] in EXTRA: g = max(g, EXTRA[e["id"]])
    t += g
    e["start"], e["end"] = round(t, 3), round(t + d, 3)
    e.pop("gap_before", None)
    if g >= 0.6: e["gap_before"] = g
    t += d
    prev = e
json.dump(L, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("声の合計 %.0f 秒・間を入れて %.0f 秒（%d 分 %02d 秒）" % (sum(V[k]["dur"] for k in V), t, t // 60, t % 60))
os.environ["MARU_VOICE"] = VD
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "skill", "marurobo-video-production", "scripts"))
import narration
out, problems = narration.place()
print("置けない文", problems)
shutil.copy(VD + "/placement.json", os.path.join(HERE, "placement.json"))
shutil.copy(VD + "/lines.json", os.path.join(HERE, "lines.json"))
ch2 = [p for p in out if p["no"] <= 78]
print("冒頭〜2章（01-01〜07-08）：%.1f 秒（%d 分 %02d 秒）" % (ch2[-1]["end"], ch2[-1]["end"] // 60, ch2[-1]["end"] % 60))
