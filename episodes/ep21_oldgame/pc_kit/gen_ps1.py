# 21本目：PC の本番描画の手順（run_pc_render_ep21.ps1）を、20本目の手順と clips.json から作る（20本目の gen_ps1.py を写した）
#   使い方：python3 gen_ps1.py <版の名前 例 ep21_v1> [カットの名前をカンマで（一部だけのとき）] [--upto <カット>（そのカットまで。承認ずみの章だけ描くとき）]
#   21本目の場面の作りは scenes21.py。3D の中の絵（テレビの画面・例のゲームの画面の連番・タイル・はんこの絵・定規）は anim/tex21 の PNG を使う
import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
a_ = [x for x in sys.argv[1:]]
upto = None
if "--upto" in a_: i = a_.index("--upto"); upto = a_[i + 1]; del a_[i:i + 2]
ver = a_[0]; only = set(a_[1].split(",")) if len(a_) > 1 else None
TWO_D = set()                                                     # 21本目は 2D だけの場面なし（assemble.py の TWO_D）
C = json.load(open(os.path.join(EP, "anim", "clips.json"), encoding="utf-8"))
cuts = sorted([(v[0], k, round((v[1] - v[0]) * 24)) for k, v in C.items() if k not in TWO_D and (only is None or k in only)])
if upto:
    tu = C[upto][0]; cuts = [c for c in cuts if c[0] <= tu + 1e-6]
if only: assert len(cuts) == len(only), ("表にないカット", only - {k for _, k, _ in cuts})
src = open(os.path.join(EP, "..", "ep20_oldparts", "pc_kit", "run_pc_render_ep20.ps1"), encoding="utf-8-sig").read()
a = src.index("$JOBS = @("); b = src.index("\n)\n", a) + 3
jobs = "$JOBS = @(\n" + ",\n".join(('  ,' if len(cuts) == 1 else '  ') + '@("%s", %d, "scenes21.py")' % (k, n) for _, k, n in cuts) + "\n)\n"
src = src[:a] + jobs + src[b:]
head = ("# まるロボ 21本目「昔のゲームは、なぜ写真 1 枚より小さく作れた？」：PC の本番描画（3D の %d カット・合わせて %d コマ。%s）\n" % (len(cuts), sum(n for *_, n in cuts), ("冒頭〜" + upto + " まで") if upto else "全部"))
src = head + src[src.index("\n") + 1:]
src = src.replace("ep20_oldparts", "ep21_oldgame").replace("marurobo_ep20", "marurobo_ep21").replace("render_log_ep20", "render_log_ep21")
src = re.sub(r"render_ep20_v\d+", "render_" + ver, src); src = re.sub(r"ep20_v\d+", ver, src).replace("20本目", "21本目")
src = src.replace("scenes20.py", "scenes21.py")
src = re.sub(r'\$env:TEX20 = [^\n]*', '$env:TEX21 = Join-Path $anim "tex21"   # テレビの画面・例のゲームの画面の連番・タイル・はんこの絵・定規', src)
src = re.sub(r"21本目の 3D の中の絵（[^）]*）は anim/tex20 の PNG と json を", "21本目の 3D の中の絵（テレビの画面・例のゲームの画面の連番・タイル・はんこの絵・定規）は anim/tex21 の PNG を", src)
assert "ep20" not in src and "tex20" not in src and "TEX20" not in src, [src[m.start() - 30:m.start() + 10] for m in re.finditer("20", src)][:5]
assert "scenes20" not in src and '"scenes.py"' not in src
assert ver in src and "TEX21" in src
open(os.path.join(HERE, "run_pc_render_ep21.ps1"), "w", encoding="utf-8-sig").write(src)
print(len(cuts), "カット", sum(n for *_, n in cuts), "コマ", cuts[0][1], "〜", cuts[-1][1])
