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
BANDS = {   # 2026-12-04 ユーザー「メッセージが届くってことを指してるのがわかんない」：帯に「メッセージ」「届く」を入れる。物の名前は黄・時間は赤
 "A": [("0.2秒", "R"), ("の中で", "W"), ("、", "W"), ("何が起きた", "W"), ("？", "W")],
 "B1": [("メッセージ", "Y"), ("が", "W"), ("届く", "W"), ("まで", "W"), ("、", "W"), ("何が起きた", "W"), ("？", "W")],
 "B2": [("メッセージ", "Y"), ("は", "W"), ("0.2秒", "R"), ("で", "W"), ("、", "W"), ("どう届く", "W"), ("？", "W")],
 "B3": [("送って", "W"), ("から", "W"), ("届く", "Y"), ("まで", "W"), ("、", "W"), ("何が起きた", "W"), ("？", "W")],
}
BAND = BANDS[os.environ.get("BANDK", "A")]
# かなのふちの太さ：字の濃さ 0.45〜0.54 に入れる（thumb_measure.py ink で数えた。B1 は 0.022 で 0.44・0.03 で 0.46〜0.47、B2 は 0.032 でも 0.44・0.04 で 0.46、B3 は 0.022 で 0.46）
K.BAND_BOLD = {"A": 0.022, "B1": 0.03, "B2": 0.04, "B3": 0.022}[os.environ.get("BANDK", "A")]
TAGS = ("送信", "受信 0.2秒後")   # 2026-12-04 ユーザー「帯以外は送信と受信で0.2秒後ってだけでいい」   # 札に「送信」「届いた」を足す（時刻だけでは何の時刻か分からない）。2 行にすると高くなり、右のスマホの吹き出しを隠したので 1 行
# 案ごとの値（1280 幅の見本で測った）：DY 下げる量・拡大鏡の丸（中心 x, y, 半径）・札の場所（中心 x, 上 y）・矢印（左 x, 右 x, 高さ y）
PLAN = {
 "1": dict(dy=15, lens=(643, 385, 252), tag0=(218, 192), tag1=(1075, 192), arr=(235, 1040, 430)),
 "2": dict(dy=20, lens=(632, 418, 292), tag0=(190, 150), tag1=(1060, 150), arr=(215, 1050, 450)),
 "3": dict(dy=60, lens=(637, 350, 270), tag0=(218, 168), tag1=(1075, 168), arr=(240, 1030, 430)),
}
TAG_PX = 54      # 札の字（1280 幅で 35px 以上の決まり）
K.BAND_GLYPH = 0.141   # 0.144 では「0.2秒・起」が高く、字の高さ 14.9%（決まり 14.4%）・上の余白 11px。0.141 で高さと幅（92〜97%）の両方に入れる


def base(k, dy):
    im = Image.open(os.path.join(WEB, "bg%s.png" % k)).convert("RGB"); s = W / im.width
    im = im.resize((W, round(im.height * s)), Image.LANCZOS)
    c = Image.new("RGB", (W, H)); c.paste(im, (0, dy * 2)); return c.convert("RGBA")


def tag(im, cx, top, lines):
    if isinstance(lines, str): lines = [lines]
    f = T.F(TAG_PX * 2); bb = [f.getbbox(t) for t in lines]; lh = TAG_PX * 2 * 1.18
    tw = max(b[2] - b[0] for b in bb); th = lh * (len(lines) - 1) + (bb[-1][3] - bb[0][1]); px, py = 34, 22
    box = (cx * 2 - tw / 2 - px, top * 2, cx * 2 + tw / 2 + px, top * 2 + th + py * 2)
    sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).rounded_rectangle([v + o for v, o in zip(box, (8, 12, 8, 12))], 26, fill=(0, 0, 0, 110))
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 26, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=8)
    y = top * 2 + py - bb[0][1]
    for t, b in zip(lines, bb):
        d.text((cx * 2 - (b[0] + b[2]) / 2, y), t, font=f, fill=(10, 10, 10, 255), stroke_width=2, stroke_fill=(10, 10, 10, 255)); y += lh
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
    im = tag(im, p["tag0"][0], p["tag0"][1] + dy, TAGS[0])
    im = tag(im, p["tag1"][0], p["tag1"][1] + dy, TAGS[1])
    return M.band_text(im, BAND)


if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(T.save(make(k), "ep19_%s_%s" % (os.environ.get("BANDK", "A"), k)))
