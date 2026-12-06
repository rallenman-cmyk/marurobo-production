# 18本目：PC の本番描画の手順（run_pc_render_ep18.ps1）を、20本目の手順と clips.json から作る（20本目の gen_ps1.py を写した）
#   使い方：python3 gen_ps1.py <版の名前 例 ep18_v1> [カットの名前をカンマで（一部だけのとき）]
#   18本目の場面の作りは scenes18.py。3D の中の絵（ドミノの板の絵）は anim/tex18 の PNG を使う
#   描くのは本編 END_T（scenes18.py。いまは 6章の終わり 961.85 秒）までのカット。小窓だけのクリップ（*_pip）も入れる（組み立てが使う）
import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
ver = sys.argv[1]; only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
C = json.load(open(os.path.join(EP, "anim", "clips.json"), encoding="utf-8"))
cuts = sorted([(v[0], k, round((v[1] - v[0]) * 24)) for k, v in C.items() if (only is None or k in only)])
if only: assert len(cuts) == len(only), ("表にないカット", only - {k for _, k, _ in cuts})
src = open(os.path.join(EP, "..", "ep20_oldparts", "pc_kit", "run_pc_render_ep20.ps1"), encoding="utf-8-sig").read()
a = src.index("$JOBS = @("); b = src.index("\n)\n", a) + 3
# 1 カットだけのときは内側の前にカンマを付ける（SKILL 16本目：付けないと配列がほどけて絵 0 本で止まる）
jobs = "$JOBS = @(\n" + ",\n".join(('  ,' if len(cuts) == 1 else '  ') + '@("%s", %d, "scenes18.py")' % (k, n) for _, k, n in cuts) + "\n)\n"
src = src[:a] + jobs + src[b:]
head = ("# まるロボ 18本目「もしも、AI が人間より賢くなったら？」：PC の本番描画（3D の %d カット・合わせて %d コマ。冒頭〜6章）\n" % (len(cuts), sum(n for *_, n in cuts)))
src = head + src[src.index("\n") + 1:]
src = src.replace("ep20_oldparts", "ep18_ai").replace("marurobo_ep20", "marurobo_ep18").replace("render_log_ep20", "render_log_ep18")
src = re.sub(r"render_ep20_v\d+", "render_" + ver, src); src = re.sub(r"ep20_v\d+", ver, src).replace("20本目", "18本目")
src = src.replace("scenes20.py", "scenes18.py")
src = re.sub(r'\$env:TEX20 = [^\n]*', '$env:TEX18 = Join-Path $anim "tex18"   # ドミノの板の絵（5章）', src)
src = re.sub(r"18本目の 3D の中の絵（[^）]*）は anim/tex20 の PNG と json を使う", "18本目の 3D の中の絵（ドミノの板の絵）は anim/tex18 の PNG を使う", src)
assert "ep20" not in src and "tex20" not in src and "TEX20" not in src, [src[m.start() - 30:m.start() + 10] for m in re.finditer("20", src)][:5]
assert "scenes20" not in src and '"scenes.py"' not in src
assert ver in src and "TEX18" in src
open(os.path.join(HERE, "run_pc_render_ep18.ps1"), "w", encoding="utf-8-sig").write(src)
print(len(cuts), "カット", sum(n for *_, n in cuts), "コマ", cuts[0][1], "〜", cuts[-1][1])
