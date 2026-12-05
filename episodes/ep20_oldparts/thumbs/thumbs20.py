# 20本目のサムネ 3 案（2026-12-05）：Lovart の絵に、帯・赤い矢印を重ねる
#   絵は Lovart（GPT Image 2）に字なしで描かせた 3 枚（gen20_ai.py の頼む文。見本は本番の 3D のコマ H22a・C09a・B04b）
#   A「アップ」：光る真空管の棚が奥まで続く部屋で、大きなスマホを見上げるまるロボ（部屋の大きさ＝答えは見せず「たくさん」だけ）
#   B「比べ」：手前に大きな真空管 1 本とスマホを並べ、まるロボが見くらべる
#   C「前→後」：左にスマホとまるロボ、まん中に赤い太い矢印、右に光る真空管の棚がそびえる壁
#   帯：「昔の部品でスマホを作ると？」（13 字。スマホ＝物の名前は黄、ほかは白。答え（町をおおう）は書かない）
#   使い方: THUMB_WORK=<作業> THUMB_FONTDIR=<fonts> SRC=<絵のフォルダ（bg_A.png・bg_B.png・bg_C.png）> python3 thumbs20.py A B C
import os, sys, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("t17", os.path.join(H_, "..", "..", "ep17_card", "thumbs", "thumbs17_web.py"))
os.environ.setdefault("WEB", os.environ.get("SRC", "."))
M = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(M)
K, T, W, H = M.K, M.T, M.W, M.H
from PIL import Image, ImageDraw, ImageFilter
SRC = os.environ["SRC"]
BAND = [("昔の部品で", "W"), ("スマホ", "Y"), ("を作ると", "W"), ("？", "W")]
K.BAND_BOLD = float(os.environ.get("BOLD", "0.022"))


def base(k, dy):
    """Lovart の絵（2048×1152）を 2560 幅にして、帯に物がかからないよう dy だけ下げる"""
    im = Image.open(os.path.join(SRC, "bg_%s.png" % k)).convert("RGB"); im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    c = Image.new("RGB", (W, H)); c.paste(im.crop((0, 0, W, H - dy)), (0, dy))
    if dy: c.paste(im.crop((0, 0, W, 1)).resize((W, dy)), (0, 0))   # 上の空いた所は、絵のいちばん上の色でのばす
    return c.convert("RGBA")


DY = {"A": 90, "B": 0, "C": 0}
ARROW = {"C": ((900, 1060), (1480, 1060))}     # C：まるロボの横から、光る筒の壁の前まで（床の上の空いた所）


def arrow(im, x0, x1, y, w=70):
    """まっすぐな赤い太い矢印（白いふち・影）。T.arrow は短い線をつないで描くので、まっすぐだと白いふちが中に筋で見えた → 1 つの形で描く"""
    hl, hw = w * 2.4, w * 1.5
    poly = [(x0, y - w / 2), (x1 - hl, y - w / 2), (x1 - hl, y - hw), (x1, y), (x1 - hl, y + hw), (x1 - hl, y + w / 2), (x0, y + w / 2)]
    sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).polygon([(a + 10, b + 14) for a, b in poly], fill=(0, 0, 0, 110))
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    d.polygon(poly, fill=(226, 24, 24, 255), outline=(255, 255, 255, 255), width=10)
    return Image.alpha_composite(Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8))), lay)


def make(k):
    im = K.grade(base(k, DY[k]))
    if k in ARROW: im = arrow(im, ARROW[k][0][0], ARROW[k][1][0], ARROW[k][0][1])
    return M.band_text(im, BAND)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(T.save(make(k), "ep20_%s" % k))
