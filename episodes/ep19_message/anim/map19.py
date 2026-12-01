# 19本目 8章・まとめ（S24〜S25）：日本の地図の上の道のりの計画（3D の scenes19.py と 2D の overlays19.py・make_tex19.py で同じ物を使う）
#   地図の 1 度：経度 6.39 m・緯度 8 m（緯度 37.6 度で、縦と横の長さをそろえた）。地図の板は経度 128〜147・緯度 30〜47
#   まるロボの町＝仙台・友だちの町＝大阪（台本に町の名前は出ない。地図の上で遠いことが分かる 2 つ）
LON0, LAT0, KX, KY = 137.0, 37.6, 6.39, 8.0
LON_A, LON_B, LAT_A, LAT_B = 128.0, 147.0, 30.0, 47.0      # 地図の板の範囲


def xy(lon, lat):
    return ((lon - LON0) * KX, (lat - LAT0) * KY)


# 道のりの所（経度・緯度）。kind：home 家・ant アンテナ・tel 携帯の会社の建物・rt 道案内の機械・app アプリの会社の建物
PTS = [("home_a", "home", 140.80, 37.95), ("ant_a", "ant", 140.50, 38.42), ("tel_a", "tel", 140.30, 38.15),
       ("rt1", "rt", 140.30, 37.45), ("rt2", "rt", 139.95, 36.60), ("rt3", "rt", 139.62, 36.00), ("app", "app", 139.70, 35.55),
       ("rt4", "rt", 137.60, 35.10), ("tel_b", "tel", 136.10, 34.98), ("ant_b", "ant", 135.80, 35.02), ("home_b", "home", 135.45, 34.70)]   # 家とアンテナは 3〜4 m はなす（電波の弧が見えるように。試しの絵：1.4 m では短くて見えなかった）
P = {n: (k, xy(lo, la)) for (n, k, lo, la) in PTS}
# 線（つなぐ 2 つの所・種類）。sky＝電波（水色・短い）・ground＝地面の下の光の線（白）
SEGS = [("home_a", "ant_a", "sky"), ("ant_a", "tel_a", "ground"), ("tel_a", "rt1", "ground"), ("rt1", "rt2", "ground"), ("rt2", "rt3", "ground"),
        ("rt3", "app", "ground"), ("app", "rt4", "ground"), ("rt4", "tel_b", "ground"), ("tel_b", "ant_b", "ground"), ("ant_b", "home_b", "sky")]
ROBOT = xy(138.15, 35.80)       # まるロボが立つ所（東京と名古屋の間の線の北の陸。25-07 で線を見下ろす。試しの絵：線の上に立つと、道案内の機械と重なった）


def seg_len(a, b):
    (xa, ya), (xb, yb) = P[a][1], P[b][1]
    return ((xb - xa) ** 2 + (yb - ya) ** 2) ** 0.5


def reveal(s, e, wp):
    """線ごとに、描き始め・描き終わりの時刻。24-05 は「まるロボの町」→「アプリの会社の建物」、24-06 は「友だちの町」まで"""
    a0, a1 = wp("24-05", "まるロボの町") - 0.1, wp("24-05", "アプリの会社") + 0.3
    b0, b1 = wp("24-06", "また光の線") - 0.1, wp("24-06", "友だちの町") + 0.4
    first = SEGS[:6]; second = SEGS[6:]
    R = {}
    for grp, t0, t1 in ((first, a0, a1), (second, b0, b1)):
        L = sum(seg_len(a, b) for a, b, _ in grp); t = t0
        for a, b, kd in grp:
            d = (t1 - t0) * seg_len(a, b) / L
            R[(a, b)] = (t, t + d); t += d
    return R


def route_pts():
    """道のり全体の点の並び（25-02 の走る包み・24-07 の光が走る所）"""
    out = [P[SEGS[0][0]][1]]
    for a, b, _ in SEGS: out.append(P[b][1])
    return out


def along(pts, u):
    """点の並びの上の、全体の長さの u（0〜1）の所"""
    Ls = [((pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][1] - pts[i][1]) ** 2) ** 0.5 for i in range(len(pts) - 1)]
    tgt = max(0.0, min(1.0, u)) * sum(Ls)
    for i, L in enumerate(Ls):
        if tgt <= L or i == len(Ls) - 1:
            f = 0.0 if L == 0 else min(1.0, tgt / L)
            return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
        tgt -= L
