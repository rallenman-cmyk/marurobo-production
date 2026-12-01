# 19本目：PC の本番描画の手順（run_pc_render_ep19.ps1）を、17本目の手順と clips.json から作る（17本目の gen_ps1.py を写した）
#   使い方：python3 gen_ps1.py <この章の終わりの秒（その前に始まるカットだけ描く）> <版の名前 例 ep19_v1> [始まりの秒（それより前のカットは描かない。既定 0）]
#   19本目の場面の作りは scenes19.py。3D の中の絵（スマホの画面・基板・札・スタンプ・機械の上の地図）は anim/tex19 の PNG を使う
import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
t_end, ver = float(sys.argv[1]), sys.argv[2]; t_beg = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
C = json.load(open(os.path.join(EP, "anim", "clips.json"), encoding="utf-8"))
cuts = sorted([(v[0], k, round((v[1] - v[0]) * 24)) for k, v in C.items() if t_beg <= v[2] < t_end])
src = open(os.path.join(EP, "..", "ep17_card", "pc_kit", "run_pc_render_ep17.ps1"), encoding="utf-8-sig").read()
a = src.index("$JOBS = @("); b = src.index("\n)\n", a) + 3
jobs = "$JOBS = @(\n" + ",\n".join('  @("%s", %d, "scenes19.py")' % (k, n) for _, k, n in cuts) + "\n)\n"
src = src[:a] + jobs + src[b:]
head = ("# まるロボ 19本目「送ったメッセージに乗れたら」：PC の本番描画（3D の %d カット・合わせて %d コマ。承認ずみの章：本編 %.2f〜%.2f 秒）\n" % (len(cuts), sum(n for *_, n in cuts), t_beg, t_end))
src = head + src[src.index("\n") + 1:]
src = src.replace("ep17_card", "ep19_message").replace("marurobo_ep17", "marurobo_ep19").replace("render_log_ep17", "render_log_ep19")
src = re.sub(r"render_ep17_v\d+", "render_" + ver, src); src = re.sub(r"ep17_v\d+", ver, src).replace("17本目", "19本目")   # 写し元の版の番号が変わっても置きかえる（17本目が v2 になり、ep17_v2 が残った）
src = src.replace('Join-Path $anim "scenes.py"', 'Join-Path $anim "scenes19.py"').replace("$anim\\scenes.py", "$anim\\scenes19.py")
src = re.sub(r'\$env:MARU_REQUIRE_REAL = "1"\n\$env:TEX17 = [^\n]*', '$env:MARU_REQUIRE_REAL = "1"   # 本物のまるロボ（story.blend）がないときは止める（代わりの体で本番を描かない）\n$env:TEX19 = Join-Path $anim "tex19"   # スマホの画面・基板・札・スタンプ・機械の上の地図の絵', src)
src = re.sub(r"19本目の 3D の中の絵（[^）]*）は anim/tex17 の PNG を", "19本目の 3D の中の絵（スマホの画面・基板・札・スタンプ・機械の上の地図）は anim/tex19 の PNG を", src)
assert "ep17" not in src and "tex17" not in src and "TEX17" not in src, [m.start() for m in re.finditer("17", src)][:5]
assert "ep09" not in src and "ep16" not in src
assert '"scenes.py"' not in src
open(os.path.join(HERE, "run_pc_render_ep19.ps1"), "w", encoding="utf-8-sig").write(src)
print(len(cuts), "カット", sum(n for *_, n in cuts), "コマ", cuts[0][1], "〜", cuts[-1][1])
