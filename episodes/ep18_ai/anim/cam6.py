# 18本目 6章：カメラを描く前に数で決める（カメラの位置・見る所・レンズ → まるロボ・旗・帯の画面の場所。1280×720）
#   python3 cam6.py  … 6章のカメラ案を全部並べる。まるロボの体（高さ 1.5 m・半径 0.5 m）の箱の上・下・左・右と、旗の先、帯の両はし
#   2D の板を出すカット（P）は、まるロボの頭が y 385 より下・体が画面の中、を見る（板は y 20〜360）
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan18 as PL


def proj(cam, tgt, lens, P):
    cx, cy, cz = cam; f = [tgt[i] - cam[i] for i in range(3)]; n = math.sqrt(sum(v * v for v in f)); f = [v / n for v in f]
    r = [f[1], -f[0], 0.0]; rn = math.hypot(r[0], r[1]); r = [r[0] / rn, r[1] / rn, 0.0]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = [P[i] - cam[i] for i in range(3)]
    z = sum(d[i] * f[i] for i in range(3)); x = sum(d[i] * r[i] for i in range(3)); y = sum(d[i] * u[i] for i in range(3))
    if z <= 0.01: return None
    k = lens / 36.0 * 1280
    return (640 + x / z * k, 360 - y / z * k, z)


def maru_box(cam, tgt, lens, M, h=1.5, rr=0.5):
    pts = [proj(cam, tgt, lens, (M[0] + dx, M[1] + dy, z)) for dx in (-rr, rr) for dy in (-rr, rr) for z in (0.0, h)]
    pts = [p for p in pts if p]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))), min(p[2] for p in pts)


def report(name, cam, tgt, lens, M, panel=False, pins=()):
    b, dist = maru_box(cam, tgt, lens, M)
    out = "%-6s maru x%4d..%4d y%4d..%4d 高さ%3dpx 距離%.1f" % (name, b[0], b[2], b[1], b[3], b[3] - b[1], dist)
    for yr in pins:
        p = proj(cam, tgt, lens, (PL.ryx(yr), PL.R_PIN_Y, PL.PIN_H + 0.12))
        out += "  旗%d(%s)" % (yr, "%d,%d" % (p[0], p[1]) if p else "うしろ")
    bad = []
    if panel and b[1] < 385: bad.append("板にかかる")
    if b[0] < 20 or b[2] > 1260: bad.append("はみ出る")
    if b[3] > 600: bad.append("字幕の帯")
    print(out, " ".join(bad))
