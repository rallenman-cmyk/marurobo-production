# 7章：カメラ（場所・見る点・レンズ）から、点の画面の場所（1280×720）を出す（Blender の 36 mm・横合わせと同じ）
import math
def proj(loc, tgt, lens, p):
    f = [tgt[i] - loc[i] for i in range(3)]; n = math.sqrt(sum(x * x for x in f)); f = [x / n for x in f]
    r = [f[1] * 1 - f[2] * 0, f[2] * 0 - f[0] * 1, 0.0]; n = math.sqrt(sum(x * x for x in r)); r = [x / n for x in r]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    d = [p[i] - loc[i] for i in range(3)]
    z = sum(d[i] * f[i] for i in range(3)); x = sum(d[i] * r[i] for i in range(3)); y = sum(d[i] * u[i] for i in range(3))
    k = lens / 18.0
    return (round(640 + x / z * k * 640), round(360 - y / z * k * 640))
