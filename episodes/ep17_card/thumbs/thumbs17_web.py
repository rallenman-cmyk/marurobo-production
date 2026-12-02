# 17本目のサムネ 2 案（2026-12-02）：ユーザーが Lovart の画面で描いた絵（GPT Image 2.6 Flare）に、帯・番号・知らせの字・赤い枠を重ねる
#   N「このカード番号、なぜバレる？」＝ card.png（探偵のまるロボ＋大きなカード。カードの白い欄に番号）
#   P「使ってないのに、なぜ届いた？」＝ phone.png（金庫・おどろくまるロボ・スマホ。白い知らせに「カードのご利用がありました」）
#   使い方: THUMB_WORK=<作業> THUMB_FONTDIR=<fonts> WEB=<絵のフォルダ> python3 thumbs17_web.py N P
#   絵（1920×1088）は 2560 幅にして、アンテナが帯にかからないよう DY だけ下げる。白い欄・知らせの枠の位置は絵から測った値。
import os, sys, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("t07", os.path.join(H_, "..", "..", "ep07_keyboard", "thumbs", "thumbs07.py"))
K = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(K)
T = K.T; W, H = K.W, K.H
from PIL import Image, ImageDraw, ImageFilter
WEB = os.environ["WEB"]; DY = 80
K.BAND_BOLD = float(os.environ.get("BOLD", "0.022"))   # 0.010 では字の濃さ 0.40〜0.42（決まり 0.45〜0.54）。この 13 字は画数が少ないので太くする


def base(name):
    im = Image.open(os.path.join(WEB, name)).convert("RGB"); s = W / im.width
    im = im.resize((W, round(im.height * s)), Image.LANCZOS)
    c = Image.new("RGB", (W, H)); c.paste(im, (0, DY)); return c.convert("RGBA"), s


def P_(s, x, y): return (x * s, y * s + DY)


def shadow_card(im, box, r=40, edge=8):
    x0, y0, x1, y1 = box; sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 16, x1 + 10, y1 + 16), r, fill=(0, 0, 0, 110))
    lay = Image.new("RGBA", (W, H)); ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=edge)
    return Image.alpha_composite(Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12))), lay)


def center_text(im, lines, box, px, col=(15, 15, 15)):
    f = T.F(px); d = ImageDraw.Draw(im); x0, y0, x1, y1 = box
    bb = [f.getbbox(t) for t in lines]; lh = px * 1.22; tot = lh * (len(lines) - 1) + (bb[-1][3] - bb[0][1])
    y = (y0 + y1) / 2 - tot / 2 - bb[0][1]
    for t, b in zip(lines, bb):
        d.text(((x0 + x1) / 2 - (b[0] + b[2]) / 2, y), t, font=f, fill=col + (255,), stroke_width=max(1, px // 60), stroke_fill=col + (255,)); y += lh
    return im


def red_frame(im, box, r=40):
    lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay); x0, y0, x1, y1 = box
    d.rounded_rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 10), r + 10, outline=(255, 255, 255, 255), width=40)
    d.rounded_rectangle(box, r, outline=K.RED2 + (255,), width=24)
    return Image.alpha_composite(im, lay)


BAND = {
 "N": [("この", "W"), ("カード番号", "Y"), ("、", "W"), ("なぜ", "W"), ("バレる", "R"), ("？", "W")],
 "P": [("使ってないのに", "W"), ("、", "W"), ("なぜ", "W"), ("届いた", "R"), ("？", "W")],   # 11 字では帯の字の幅が 82% で足りず（決まり 92〜97%）、13 字にした
}


def make(k):
    if k == "N":
        im, s = base("card.png")
        x0, y0 = P_(s, 787, 634); x1, y1 = P_(s, 1602, 716)      # カードの白い欄（絵から測った）
        f = T.F(100); txt = "3528 0471 ・・・・"; b = f.getbbox(txt)
        ImageDraw.Draw(im).text((x0 + 60 - b[0], (y0 + y1) / 2 - (b[1] + b[3]) / 2), txt, font=f, fill=(20, 32, 70, 255), stroke_width=2, stroke_fill=(20, 32, 70, 255))
        im = red_frame(im, (x0 - 26, y0 - 26, x1 + 26, y1 + 26))
    else:
        im, s = base("phone.png")
        box = (1420, 372, 2180, 652)                               # 知らせの枠（スマホの白い枠より大きく、まるロボにかけない：レンズの右はし x≒1373）
        im = shadow_card(im, box)
        im = center_text(im, ["カードのご利用が", "ありました"], box, 88)
    K.GRADE["sat"] = {"N": 0.25, "P": 0.30}[k]   # N の絵は鮮やかで、0.32 に当てると 0.38（決まり 0.27〜0.31）になった
    im = K.grade(im)
    if k == "N":   # grade は鮮やかさを 0.7 倍までしか下げないので、もう一段下げる
        from PIL import ImageEnhance
        a = im.getchannel("A"); im = ImageEnhance.Color(im.convert("RGB")).enhance(0.72).convert("RGBA"); im.putalpha(a)
    return K.band_text(im, BAND[k])


if __name__ == "__main__":
    for k in sys.argv[1:]:
        print(T.save(make(k), "ep17_web_" + k))
