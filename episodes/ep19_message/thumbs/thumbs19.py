# 19本目のサムネ（2026-12-04）：案 A「0.2秒の中で、何が起きた？」
#   絵は Lovart（GPT Image 2）に字なしで描かせた 3 枚（prompt_v1〜v3.txt）。帯・時刻の札・赤い矢印はこちらで重ねる。
#   左のスマホ＝送信を押した 0.000秒、右のスマホ＝届いた 0.200秒。間の拡大鏡の中に、包みに乗ったまるロボ（行き先はぼかして答えを見せない）。
#   矢印は拡大鏡の後ろを通す（拡大鏡の丸の中は矢印を消す）。
#   使い方: THUMB_WORK=<作業> THUMB_FONTDIR=<fonts> WEB=<絵のフォルダ（bg1〜3.png）> python3 thumbs19.py 1 2 3
import os, sys, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("t17", os.path.join(H_, "..", "..", "ep17_card", "thumbs", "thumbs17_web.py"))
M = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(M)
K, T, W, H = M.K, M.T, M.W, M.H
from PIL import Image, ImageDraw, ImageFilter
WEB = os.environ["WEB"]
BAND = [("0.2秒", "R"), ("の中で", "W"), ("、", "W"), ("何が起きた", "W"), ("？", "W")]
# 案ごとの値（1280 幅の見本で測った）：DY 下げる量・拡大鏡の丸（中心 x, y, 半径）・札の場所（中心 x, 上 y）・矢印（左 x, 右 x, 高さ y）
PLAN = {
 "1": dict(dy=15, lens=(643, 385, 252), tag0=(218, 192), tag1=(1075, 192), arr=(235, 1040, 430)),
 "2": dict(dy=20, lens=(632, 418, 292), tag0=(185, 160), tag1=(1090, 160), arr=(215, 1050, 450)),
 "3": dict(dy=60, lens=(637, 350, 270), tag0=(218, 168), tag1=(1075, 168), arr=(240, 1030, 430)),
}
TAG_PX = 58      # 札の字（1280 幅で 35px 以上の決まり）
K.BAND_GLYPH = 0.141   # 0.144 では「0.2秒・起」が高く、字の高さ 14.9%（決まり 14.4%）・上の余白 11px。0.141 で高さと幅（92〜97%）の両方に入れる


def base(k, dy):
    im = Image.open(os.path.join(WEB, "bg%s.png" % k)).convert("RGB"); s = W / im.width
    im = im.resize((W, round(im.height * s)), Image.LANCZOS)
    c = Image.new("RGB", (W, H)); c.paste(im, (0, dy * 2)); return c.convert("RGBA")


def tag(im, cx, top, txt):
    f = T.F(TAG_PX * 2); b = f.getbbox(txt); tw, th = b[2] - b[0], b[3] - b[1]; px, py = 34, 22
    box = (cx * 2 - tw / 2 - px, top * 2, cx * 2 + tw / 2 + px, top * 2 + th + py * 2)
    sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).rounded_rectangle([v + o for v, o in zip(box, (8, 12, 8, 12))], 26, fill=(0, 0, 0, 110))
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 26, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=8)
    d.text((cx * 2 - tw / 2 - b[0], top * 2 + py - b[1]), txt, font=f, fill=(10, 10, 10, 255), stroke_width=2, stroke_fill=(10, 10, 10, 255))
    return Image.alpha_composite(Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10))), lay)


def arrow_behind_lens(im, x0, x1, y, lens, dy):
    """左のスマホから右のスマホへの赤い矢印。拡大鏡の丸の中は消す（後ろを通る）"""
    lay = T.arrow(Image.new("RGBA", (W, H)), (x0 * 2, (y + dy) * 2), (x1 * 2, (y + dy) * 2), bend=0.0, w=44)
    cx, cy, r = lens; m = Image.new("L", (W, H), 255)
    ImageDraw.Draw(m).ellipse(((cx - r) * 2, (cy + dy - r) * 2, (cx + r) * 2, (cy + dy + r) * 2), fill=0)
    a = lay.getchannel("A"); from PIL import ImageChops; lay.putalpha(ImageChops.multiply(a, m))
    return Image.alpha_composite(im, lay)


def make(k):
    p = PLAN[k]; dy = p["dy"]; im = base(k, dy)
    im = K.grade(im)
    x0, x1, y = p["arr"]; im = arrow_behind_lens(im, x0, x1, y, p["lens"], dy)
    im = tag(im, p["tag0"][0], p["tag0"][1] + dy, "0.000秒")
    im = tag(im, p["tag1"][0], p["tag1"][1] + dy, "0.200秒")
    return M.band_text(im, BAND)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(T.save(make(k), "ep19_A" + k))
