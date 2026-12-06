# 18本目 5章：ドミノの板の「もしも」の絵（字なし）。3D の板の面（make_tex で PNG にする）と、2D の丸い札（overlays18.py）で同じ絵を使う
#   up＝研究が速くなる（上向きの矢印と、のびる棒）／boxes＝機械が足りる（積んだ箱）／chair＝止める人がいない（空いたいす）
#   gear・battery・globe＝ほかの「もしも」（歯車・電池・地球）
# python3 dom_icons.py <出力フォルダ>   → dom_<名前>.png（3D の板の面に貼る。512×910）
import os, sys
from PIL import Image, ImageDraw

COL = {"up": (232, 120, 52), "boxes": (52, 130, 200), "chair": (120, 96, 186), "gear": (80, 150, 110), "battery": (214, 170, 40), "globe": (40, 160, 170)}
WHITE = (255, 255, 255, 255)


def draw_icon(d, kind, cx, cy, s, col=WHITE):
    """(cx, cy) を中心に、大きさ s（だいたいの幅）の白い絵を描く"""
    u = s / 100.0
    if kind == "up":
        for k, h in enumerate((22, 40, 60)):                                   # のびる棒 3 本
            x0 = cx - 42 * u + k * 30 * u
            d.rounded_rectangle((x0, cy + 40 * u - h * u, x0 + 20 * u, cy + 40 * u), radius=int(4 * u), fill=col)
        d.line((cx - 40 * u, cy + 6 * u, cx + 38 * u, cy - 44 * u), fill=col, width=int(10 * u))
        d.polygon([(cx + 48 * u, cy - 50 * u), (cx + 18 * u, cy - 46 * u), (cx + 40 * u, cy - 22 * u)], fill=col)
    elif kind == "boxes":
        for (ox, oy) in ((-26, 22), (26, 22), (0, -22)):
            d.rounded_rectangle((cx + (ox - 24) * u, cy + (oy - 20) * u, cx + (ox + 24) * u, cy + (oy + 20) * u), radius=int(5 * u), fill=col)
            d.line((cx + (ox - 16) * u, cy + (oy - 6) * u, cx + (ox + 16) * u, cy + (oy - 6) * u), fill=(0, 0, 0, 0) if col == WHITE else (255, 255, 255, 255), width=max(1, int(3 * u)))
    elif kind == "chair":
        d.rounded_rectangle((cx - 26 * u, cy - 50 * u, cx + 22 * u, cy - 2 * u), radius=int(6 * u), fill=col)     # せもたれ
        d.rounded_rectangle((cx - 34 * u, cy - 2 * u, cx + 34 * u, cy + 12 * u), radius=int(4 * u), fill=col)     # 座る所
        for x in (-28, 24):
            d.rectangle((cx + x * u, cy + 12 * u, cx + (x + 6) * u, cy + 50 * u), fill=col)
    elif kind == "gear":
        import math
        pts = []
        for k in range(16):
            a = math.pi * 2 * k / 16; r = (46 if k % 2 == 0 else 34) * u
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        d.polygon(pts, fill=col)
        d.ellipse((cx - 14 * u, cy - 14 * u, cx + 14 * u, cy + 14 * u), fill=(0, 0, 0, 0))
    elif kind == "battery":
        d.rounded_rectangle((cx - 24 * u, cy - 40 * u, cx + 24 * u, cy + 48 * u), radius=int(8 * u), outline=col, width=int(8 * u))
        d.rectangle((cx - 10 * u, cy - 50 * u, cx + 10 * u, cy - 40 * u), fill=col)
        for k in range(3): d.rectangle((cx - 14 * u, cy + (26 - 24 * k) * u, cx + 14 * u, cy + (38 - 24 * k) * u), fill=col)
    elif kind == "globe":
        d.ellipse((cx - 44 * u, cy - 44 * u, cx + 44 * u, cy + 44 * u), outline=col, width=int(8 * u))
        d.ellipse((cx - 18 * u, cy - 44 * u, cx + 18 * u, cy + 44 * u), outline=col, width=int(6 * u))
        d.line((cx - 44 * u, cy, cx + 44 * u, cy), fill=col, width=int(6 * u))


def face_png(kind, W=512, H=910):
    """3D の板の面：白い地に、色の角丸の四角と白い絵"""
    im = Image.new("RGBA", (W, H), (246, 244, 238, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 220, W - 40, 220 + (W - 80)), radius=60, fill=COL[kind] + (255,))
    # 抜いた穴（gear の中）は地の色で
    sub = Image.new("RGBA", (W, W), (0, 0, 0, 0)); sd = ImageDraw.Draw(sub)
    draw_icon(sd, kind, W / 2, W / 2, W * 0.62)
    im.alpha_composite(sub, (0, int(220 + (W - 80) / 2 - W / 2)))
    return im


def badge(kind, size=120, glow=0.0):
    """2D の丸い札（色の丸に白い絵・白いふち）。glow：まわりの光（0〜1）"""
    from PIL import ImageFilter
    S = size * 2; pad = 40
    im = Image.new("RGBA", (S + 2 * pad, S + 2 * pad), (0, 0, 0, 0))
    if glow > 0:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse((pad - 22, pad - 22, pad + S + 22, pad + S + 22), fill=(255, 226, 110, int(230 * glow)))
        im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.ellipse((pad, pad, pad + S, pad + S), fill=(255, 255, 255, 255))
    d.ellipse((pad + 10, pad + 10, pad + S - 10, pad + S - 10), fill=COL[kind] + (255,))
    sub = Image.new("RGBA", (S, S), (0, 0, 0, 0)); draw_icon(ImageDraw.Draw(sub), kind, S / 2, S / 2, S * 0.62)
    im.alpha_composite(sub, (pad, pad))
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k in COL: face_png(k).save(os.path.join(out, "dom_%s.png" % k))
    print("dom icons", len(COL))
