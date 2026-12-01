# 17本目「使っていないクレジットカードが、なぜ不正利用される？」のサムネ（2026-12-01）
#   作り：7本目の thumbs07.py と同じ（references/thumbnail_rules.md の数で、帯・字・絵の色を合わせる）
#   いまは「構成案のたたき台」：本編のコマ（字幕なしの PC の本番 final_fr2）を切り貼りして、配置だけを見せる。
#   決まったら、絵は本編の 3D を Blender で描き直す（2560×1440）か Lovart で描き、帯・字・札・印はこちらで重ねる。
#   使い方: THUMB_WORK=<作業> THUMB_FONTDIR=<fonts> FR=<final_fr2> python3 thumbs17.py A B C
import os, sys, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("t07", os.path.join(H_, "..", "..", "ep07_keyboard", "thumbs", "thumbs07.py"))
K = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(K)
T = K.T; W, H = K.W, K.H
from PIL import Image, ImageDraw, ImageFilter
FR = os.environ["FR"]


def src(name, box):
    """本編のコマ（1920×1080）から箱を切り、2560×1440 にする"""
    return Image.open(os.path.join(FR, name)).convert("RGB").crop(box).resize((W, H), Image.LANCZOS).convert("RGBA")


def glow_card(im, box, col=(255, 40, 40)):
    """金庫のとびらの上に、中のカードが赤く透けて光る形（本編 18-04 の絵）"""
    x0, y0, x1, y1 = box; lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0 - 40, y0 - 40, x1 + 40, y1 + 40), 60, fill=col + (110,))
    lay = lay.filter(ImageFilter.GaussianBlur(45)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 26, fill=(255, 120, 120, 150), outline=(255, 230, 230, 230), width=10)
    d.rectangle((x0, y0 + (y1 - y0) * 0.18, x1, y0 + (y1 - y0) * 0.34), fill=(120, 0, 0, 120))
    return Image.alpha_composite(im, lay)


def notice(im, c, px=92):
    """スマホの知らせの札（白い地・黒いふち・2 行）"""
    lines = ["カードの", "ご利用がありました"]; f = T.F(px); x, y = c
    ws = [f.getbbox(s)[2] for s in lines]; tw = max(ws); lh = int(px * 1.25)
    x0, y0, x1, y1 = x - tw / 2 - 50, y - lh - 40, x + tw / 2 + 50, y + lh + 30
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); sh = Image.new("RGBA", (W, H)); ds = ImageDraw.Draw(sh)
    ds.rounded_rectangle((x0 + 8, y0 + 14, x1 + 8, y1 + 14), 40, fill=(0, 0, 0, 110))
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=8)
    for i, s in enumerate(lines):
        d.text((x - ws[i] / 2, y0 + 30 + i * lh), s, font=f, fill=(20, 20, 20, 255))
    return Image.alpha_composite(Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10))), lay)


def number(im, c, px=150, txt="3528 0471 ···"):
    f = T.F(px); b = f.getbbox(txt); d = ImageDraw.Draw(im)
    d.text((c[0] - (b[0] + b[2]) / 2, c[1] - (b[1] + b[3]) / 2), txt, font=f, fill=(30, 40, 70, 255))
    return im


def flat_arrow(im, x0, x1, y, w=110, col=None):
    """まっすぐ右向きの太い矢印（白いふち・影）。線の太さが大きいと PIL の線がギザギザになるので、多角形で描く"""
    col = col or K.RED2; hl = w * 1.6; hw = w * 1.15
    P = [(x0, y - w / 2), (x1 - hl, y - w / 2), (x1 - hl, y - hw), (x1, y), (x1 - hl, y + hw), (x1 - hl, y + w / 2), (x0, y + w / 2)]
    sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).polygon([(x + 10, y_ + 14) for x, y_ in P], fill=(0, 0, 0, 120))
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    d.polygon(P, fill=(255, 255, 255, 255), outline=(255, 255, 255, 255), width=18); d.polygon(P, fill=col + (255,))
    return Image.alpha_composite(Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8))), lay)


def red_circle(im, c, rx, ry):
    cx, cy = c; lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
    d.ellipse((cx - rx - 8, cy - ry - 8, cx + rx + 8, cy + ry + 8), outline=(255, 255, 255, 255), width=40)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=K.RED2 + (255,), width=26)
    return Image.alpha_composite(im, lay)


BAND = {
 "A": [("金庫のカード", "Y"), ("が", "W"), ("なぜ", "W"), ("使われた", "R"), ("？", "W")],
 "B": [("使ってないのに", "W"), ("なぜ", "W"), ("使われた", "R"), ("？", "W")],
 "C": [("この", "W"), ("番号", "Y"), ("、", "W"), ("なぜ", "W"), ("バレた", "R"), ("？", "W")],
}


def make(k):
    if k == "A":   # アップ：探偵のまるロボ（左）と、とびらを閉めた金庫（右・大きく正面）。中のカードが赤く透けて光る
        base = Image.open(os.path.join(FR, "A10_0000.jpg")).convert("RGB")
        im = base.crop((240, 0, 1760, 855)).resize((W, H), Image.LANCZOS).convert("RGBA")   # 床のカード（1章で落とした物）が入らない高さで切る
        im = glow_card(im, (1500, 900, 2000, 1190))
    elif k == "B":  # 前→後：左＝金庫にしまったカード、赤い矢印、右＝スマホに「ご利用がありました」
        L = Image.open(os.path.join(FR, "A02g_0100.jpg")).convert("RGB").crop((640, 150, 1570, 1080)).resize((1280, 1280))
        R = Image.open(os.path.join(FR, "A02h_0083.jpg")).convert("RGB").crop((520, 60, 1440, 980)).resize((1280, 1280))
        im = Image.new("RGBA", (W, H)); im.paste(L, (0, H - 1280)); im.paste(R, (1280, H - 1280))
        im = K.grade(im)
        im = flat_arrow(im, 1060, 1500, 1000)
        im = notice(im, (1940, 560))
        return K.band_text(im, BAND[k])
    else:          # アップ：カードを大きく正面。番号の列に赤い丸。後ろに探偵のまるロボ
        im = src("A19_0153.jpg", (360, 0, 1860, 845))
        d = ImageDraw.Draw(im); cb = im.getpixel((500, 1100)); d.rectangle((430, 760, 1630, 970), fill=cb)   # 本編の札の白い欄を消す
        im = number(im, (1030, 865), px=130)
        im = red_circle(im, (1030, 865), 560, 125)
    im = K.grade(im)
    return K.band_text(im, BAND[k])


if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(T.save(make(k), "ep17_" + k))
