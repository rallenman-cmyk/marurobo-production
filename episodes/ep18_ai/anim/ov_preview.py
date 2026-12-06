# 18本目 v2：描いたコマに札を重ねた絵を、組み立てずに時刻を選んで作る（札の置き場を直すたびに、通しを組み直さずに見るため）
#   MARU_WORK=<作業> python3 ov_preview.py <描いたフォルダ> <フォントのフォルダ> <出力.jpg> 秒 秒 …（横 2 枚ずつ、1 枚 640×360）
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
import overlays18 as OV
R3, FONTS, OUT = sys.argv[1:4]; TS = [float(x) for x in sys.argv[4:]]
OV.D.FDIR[0] = FONTS
CL = json.load(open(os.path.join(HERE, "clips.json")))
LOG = {nm: json.load(open(os.path.join(R3, nm, nm + "_log.json"))) for nm in CL if os.path.exists(os.path.join(R3, nm, nm + "_log.json"))}
def where(name, t, clip=None):
    nm = clip or OV._cut_at(t)[0]
    if nm not in LOG or name not in LOG[nm]["track"]: return None
    tr = LOG[nm]["track"][name]
    if not tr: return None
    k = (t - CL[nm][0]) * 24; b = min(tr, key=lambda r: abs(r[0] - k))
    return None if b[3] <= 0 else (b[1], b[2])
def frame(nm, t):
    fs = sorted(glob.glob(os.path.join(R3, nm, nm + "_*.png"))); k = int(round((t - CL[nm][0]) * 24))
    best = max([f for f in fs if int(f[-9:-4]) <= k] or fs[:1])
    return Image.open(best).convert("RGB").resize((1280, 720))
ims = []
for t in TS:
    cut = OV._cut_at(t)[0]; b = frame(cut, t).convert("RGBA"); OV.draw(t, b, where, frame_of=None)
    d = ImageDraw.Draw(b); d.text((10, 690), "%.2f %s" % (t, cut), fill=(255, 0, 0))
    ims.append(b.convert("RGB").resize((640, 360)))
n = len(ims); sh = Image.new("RGB", (1280, 360 * ((n + 1) // 2)))
for i, im in enumerate(ims): sh.paste(im, ((i % 2) * 640, (i // 2) * 360))
sh.save(OUT, quality=85)
