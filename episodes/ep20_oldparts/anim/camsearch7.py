# 20本目 7章：札・小窓をよけて物がいちばん大きく映るカメラを、proj7 の計算で探す（search(点の一覧, 見る点の基準, box=…)）。箱の外・小窓の所に点が入るカメラは外す
import sys, math, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from proj7 import proj
def ok(P, box):
    x0, x1, y0, y1, xp, yp = box
    for x, y in P:
        if x < x0 or x > x1 or y < y0 or y > y1: return False
        if x > xp and y > yp: return False
    return True
def search(pts3, base, box=(490, 1180, 190, 530, 1000, 310), els=range(10, 34, 3), azs=range(-40, 41, 5), lens=30):
    best = None; bx, by = base
    for dist in [x * 0.1 for x in range(6, 60)]:
        for az in azs:
            for el in els:
                for dx in [x * 0.05 for x in range(-12, 13)]:
                    for dz in [x * 0.05 for x in range(-6, 7)]:
                        tg = (bx + dx, by, dz); a = math.radians(az); e = math.radians(el)
                        loc = (tg[0] + dist * math.cos(e) * math.sin(a), tg[1] - dist * math.cos(e) * math.cos(a), tg[2] + dist * math.sin(e))
                        if loc[2] < 0.15: continue
                        P = [proj(loc, tg, lens, p) for p in pts3]
                        if ok(P, box) and (best is None or dist < best[0]): best = (dist, loc, tg, P, az, el)
        if best: break
    return best
