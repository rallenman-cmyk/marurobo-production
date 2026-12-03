# 11本目：PC の本番描画の手順（run_pc_render_ep11.ps1）を、9本目の手順と clips.json から作る（17本目の gen_ps1.py を写した）
#   使い方：python3 gen_ps1.py <この範囲の終わりの秒（その前に始まるカットだけ描く）> <版の名前 例 ep11_v2> [始まりの秒（それより前のカットは描かない。既定 0）]
#   11本目は場面の道具が scenes11.py（17本目は scenes.py）。小窓だけに使うカット（PIP_ONLY）も clips.json にあれば描く
import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
t_end, ver = float(sys.argv[1]), sys.argv[2]; t_beg = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
C = json.load(open(os.path.join(EP, "anim", "clips.json"), encoding="utf-8"))
cuts = sorted([(v[2], k, round((v[1] - v[0]) * 24)) for k, v in C.items() if t_beg <= v[2] < t_end])
src = open(os.path.join(EP, "..", "ep09_escalator", "pc_kit", "run_pc_render_ep09.ps1"), encoding="utf-8-sig").read()
a = src.index("$JOBS = @("); b = src.index("\n)\n", a) + 3
jobs = "$JOBS = @(\n" + ",\n".join('  @("%s", %d, "scenes11.py")' % (k, n) for _, k, n in cuts) + "\n)\n"
src = src[:a] + jobs + src[b:]
head = ("# まるロボ 11本目「飛行機のトイレは、流すとどこへ行く？」：PC の本番描画（3D の %d カット・合わせて %d コマ。承認ずみの範囲：本編 %.2f〜%.2f 秒）\n" % (len(cuts), sum(n for *_, n in cuts), t_beg, t_end))
src = head + src[src.index("\n") + 1:]
src = src.replace('(Join-Path $anim "scenes.py")', '(Join-Path $anim "scenes11.py")').replace("$anim\\scenes.py", "$anim\\scenes11.py")
src = src.replace("ep09_escalator", "ep11_airtoilet").replace("marurobo_ep09", "marurobo_ep11").replace("render_log_ep09", "render_log_ep11")
src = src.replace("render_ep09_v3", "render_" + ver).replace("ep09_v3", ver).replace("9本目", "11本目")
src = src.replace("（7本目の手順と同じ作り。出力・記録のフォルダは 11本目だけのもの。11本目は 3D の中に字がないのでフォントは要らない）",
                  "（9本目の手順と同じ作り。出力・記録のフォルダは 11本目だけのもの。11本目は 3D の中に字も絵（PNG）もないので、フォント・絵は要らない）")
assert "ep09" not in src, [m.start() for m in re.finditer("ep09", src)]
assert 'Join-Path $anim "scenes.py"' not in src and "\\scenes.py" not in src, "scenes.py の名前が残っている"
open(os.path.join(HERE, "run_pc_render_ep11.ps1"), "w", encoding="utf-8-sig").write(src)
print(len(cuts), "カット", sum(n for *_, n in cuts), "コマ", cuts[0][1], "〜", cuts[-1][1])
