# 20本目：PC の本番描画の手順（run_pc_render_ep20.ps1）を、19本目の手順と clips.json から作る（19本目の gen_ps1.py を写した）
#   使い方：python3 gen_ps1.py <版の名前 例 ep20_v1> [カットの名前をカンマで（一部だけのとき）]
#   20本目の場面の作りは scenes20.py。3D の中の絵（スマホの画面・基板・床の目盛り・東京の地図・機械を上から見た模様）は anim/tex20 の PNG と json を使う
#   2D だけの場面（assemble.py の TWO_D＝E14。日本の夜の地図）は 3D を描かないので入れない
import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
ver = sys.argv[1]; only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
TWO_D = {"E14"}
C = json.load(open(os.path.join(EP, "anim", "clips.json"), encoding="utf-8"))
cuts = sorted([(v[0], k, round((v[1] - v[0]) * 24)) for k, v in C.items() if k not in TWO_D and (only is None or k in only)])
if only: assert len(cuts) == len(only), ("表にないカット", only - {k for _, k, _ in cuts})
src = open(os.path.join(EP, "..", "ep19_message", "pc_kit", "run_pc_render_ep19.ps1"), encoding="utf-8-sig").read()
a = src.index("$JOBS = @("); b = src.index("\n)\n", a) + 3
# 1 カットだけのときは内側の前にカンマを付ける（SKILL 16本目：付けないと配列がほどけて絵 0 本で止まる）
jobs = "$JOBS = @(\n" + ",\n".join(('  ,' if len(cuts) == 1 else '  ') + '@("%s", %d, "scenes20.py")' % (k, n) for _, k, n in cuts) + "\n)\n"
src = src[:a] + jobs + src[b:]
head = ("# まるロボ 20本目「もしも、80 年前の部品で、スマホを作ったら？」：PC の本番描画（3D の %d カット・合わせて %d コマ。冒頭〜7章・まとめ）\n" % (len(cuts), sum(n for *_, n in cuts)))
src = head + src[src.index("\n") + 1:]
src = src.replace("ep19_message", "ep20_oldparts").replace("marurobo_ep19", "marurobo_ep20").replace("render_log_ep19", "render_log_ep20")
src = re.sub(r"render_ep19_v\d+", "render_" + ver, src); src = re.sub(r"ep19_v\d+", ver, src).replace("19本目", "20本目")
src = src.replace("scenes19.py", "scenes20.py")
src = re.sub(r'\$env:TEX19 = [^\n]*', '$env:TEX20 = Join-Path $anim "tex20"   # スマホの画面・基板・床の目盛り・東京の地図・機械を上から見た模様の絵', src)
src = re.sub(r"20本目の 3D の中の絵（[^）]*）は anim/tex19 の PNG を", "20本目の 3D の中の絵（スマホの画面・基板・床の目盛り・東京の地図・機械を上から見た模様）は anim/tex20 の PNG と json を", src)
assert "ep19" not in src and "tex19" not in src and "TEX19" not in src, [src[m.start() - 30:m.start() + 10] for m in re.finditer("19", src)][:5]
assert "ep17" not in src and "scenes19" not in src and '"scenes.py"' not in src
assert ver in src and "TEX20" in src
open(os.path.join(HERE, "run_pc_render_ep20.ps1"), "w", encoding="utf-8-sig").write(src)
print(len(cuts), "カット", sum(n for *_, n in cuts), "コマ", cuts[0][1], "〜", cuts[-1][1])
