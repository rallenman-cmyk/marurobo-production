# 18本目 6章：試しの絵（stills_all.sh の出力）に 2D の札・板を重ねて、一覧にする（全部描く前に、札とまるロボ・字幕の帯の重なりを見る）
#   python3 still_ov.py <試しの絵のフォルダ> <出力.png> <フォント>
import os, sys, glob, json
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import overlays18 as OV
src, out, fd = sys.argv[1], sys.argv[2], sys.argv[3]
rows = []
for d_ in sorted(glob.glob(os.path.join(src, "*", "*_log.json")), key=lambda p: json.load(open(p))["t0"]):
    lg = json.load(open(d_)); nm = os.path.basename(d_)[:-9]
    for png in sorted(glob.glob(os.path.join(os.path.dirname(d_), nm + "_*.png"))):
        fr = int(png[-9:-4]); t = lg["t0"] + fr / lg["fps"]
        def where(name, t_, clip=None):
            tr = lg["track"].get(name)
            if not tr: return None
            b = min(tr, key=lambda r: abs(r[0] - fr))
            return None if b[3] <= 0 else (b[1], b[2])
        base = Image.open(png).convert("RGBA").resize((1280, 720))
        OV.draw(t, base, where, fontdir=fd)
        dd = ImageDraw.Draw(base); dd.line((0, 560, 1280, 560), fill=(255, 0, 0, 255), width=3); dd.text((8, 8), "%s %.2f" % (nm, t), fill=(255, 0, 0, 255))
        rows.append(base.convert("RGB").resize((640, 360)))
cols = 3; n = len(rows); S = Image.new("RGB", (cols * 640, ((n + cols - 1) // cols) * 360), "white")
for i, im in enumerate(rows): S.paste(im, ((i % cols) * 640, (i // cols) * 360))
S.save(out); print(n)
