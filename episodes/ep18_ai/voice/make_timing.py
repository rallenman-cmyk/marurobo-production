# 18本目（21本目から写した）：声の長さ（tobari/lines.json）から、台本 json の start/end を作り、narration.py で placement.json を作る
#   17本目の make_timing.py から写した。間：同じ場面の中 0.6 秒／場面（S01…）が変わる所 0.9 秒／動きを見せる所は EXTRA（長い方）
#   MARU_WORK=<作業フォルダ> python3 make_timing.py   → stage/script/script_v2_timed.json と、このフォルダの placement.json
import os, sys, json, shutil
W = os.environ["MARU_WORK"]; HERE = os.path.dirname(os.path.abspath(__file__))
VD = W + "/stage/voice/tobari"
P = W + "/stage/script/script_v2_timed.json"
L = json.load(open(os.path.join(HERE, "script_v1_0.json"), encoding="utf-8"))
V = json.load(open(VD + "/lines.json", encoding="utf-8"))
# 動きを見せる所（絵コンテ v1 の表）。値＝前の文との間（秒）。言い終えてから動き、結果を少し止めて見せる（SKILL §3）
# 絵コンテ_v1.md の表の「前の間」から作った（0.6・0.9 のいつもの間は書かない）
EXTRA = {
    "01-07": 0.8,
    "02-02": 0.8,
    "03-04": 0.8,
    "04-01": 1.2,
    "05-01": 0.8,
    "05-05": 1.0,
    "06-05": 1.0,
    "06-06": 0.8,
    "07-03": 1.2,
    "07-07": 0.8,
    "08-02": 0.8,
    "08-03": 0.8,
    "08-07": 0.9,
    "08-08": 1.0,
    "08-10": 0.8,
    "08-14": 0.9,
    "08-15": 0.8,
    "09-03": 1.2,
    "09-04": 0.8,
    "09-06": 0.8,
    "09-11": 0.9,
}
t, prev = 0.5, None
for e in L:
    d = V[str(e["no"])]["dur"]
    if prev is None:
        g = 0.0
    else:
        g = 0.9 if e["scene"] != prev["scene"] else 0.6
        if e["id"] in EXTRA: g = EXTRA[e["id"]]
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
N2 = next(e["no"] for e in L if e["id"] == "09-11")
ch2 = [p for p in out if p["no"] <= N2]
print("冒頭〜2章（01-01〜09-11）：%.1f 秒（%d 分 %02d 秒）" % (ch2[-1]["end"], ch2[-1]["end"] // 60, ch2[-1]["end"] % 60))
