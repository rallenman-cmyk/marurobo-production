# 19本目 7章（S20〜S23）の動きの計画（3D の scenes19.py と 2D の overlays19.py で同じ物を使う）
#   town(s, e, wp)：S20 の青緑の包みの道すじ（友だちの町：地面の光の線 → 携帯の会社の建物 → 塔の中を上る → 台 → 電波で友だちの家の窓へ）
#   phone(s, e, wp)：S22 の写真の包み 16 個（番号 1〜16）の動き（入口から降りて、ばらばらの所に着く → 番号の順に 4×4 のますへ → 11 番はおくれて着く）
#   check_phone(P)：包みどうしの重なり（箱 1 m）を数える
import math, random

# 舞台 J（友だちの町）
FT_B0, FT_B1 = -70.0, -50.0          # 携帯の会社の建物の x の範囲
FT_T = (40.0, 0.0)                   # 塔のまん中
FT_H = 30.0                          # 塔の上の台の上の面の高さ
FT_PAD = (44.0, 0.0)                 # 台の上の包みの置き場所
FT_HOUSE = (112.0, 34.0)             # 友だちの家のまん中（窓は −x の面）
FT_WIN = (107.6, 34.0, 1.6)          # 包みが窓に入る所（包みの下の面の高さ）
# 舞台 K（友だちのスマホの中）
ENT = (0.0, 6.0, 10.0)               # 上の光る入口（包みが降りてくる所）
TPK = (-4.0, 2.0, 0.0)               # 青緑の包みが着く所
PLATE2 = (-4.0, 2.0, 2.6)            # スタンプの板（包みの上）
GX0, GY0, GS = 1.0, 3.0, 1.25        # 4×4 のますの左上（1 番）のまん中・間
ORDER = [8, 6, 16, 4, 2, 14, 5, 3, 15, 7, 1, 13, 10, 9, 12]   # 着いた順（11 番はおくれる）。並べ直しで宙の包みが重ならない順を、check_phone で数えて選んだ（着く所を右へ移したので選び直した）
SPOTS = [(7.0 + 1.6 * i, 3.4 - 1.2 * j) for j in range(5) for i in range(3)]   # ばらばらに着く所（15 か所）。4×4 のますの右どなり（v9 の点検：ますの上に置くと、真上の絵に全部入れたとき番号の札どうしが重なった・札が時計にかぶった）
STEP = 0.05


def _ss(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def _interp(K, t):
    if t <= K[0][0]: return K[0][1:]
    for a, b in zip(K, K[1:]):
        if t <= b[0]:
            u = _ss((t - a[0]) / max(1e-6, b[0] - a[0])); return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return K[-1][1:]


def town(s, e, wp):
    """S20 の青緑の包みの (時刻, x, y, z)（包みの下の面の高さ）と、電波で飛ぶ所の時刻"""
    Z0 = 0.3
    K = [(s("20-02") - 0.9, -112.0, 0.0, Z0),
         (wp("20-02", "建物") - 0.3, FT_B0 - 2.0, 0.0, Z0),
         (wp("20-02", "通って") + 0.2, FT_B1 + 2.0, 0.0, Z0),
         (wp("20-02", "アンテナ") - 0.6, FT_T[0], 0.0, Z0),
         (e("20-02") - 0.2, FT_T[0], 0.0, FT_H),
         (e("20-02") + 0.6, FT_PAD[0], 0.0, FT_H)]
    tf0, tf1 = s("20-05") + 0.2, e("20-05") + 0.6
    return dict(K=K, tf0=tf0, tf1=tf1, t_in=tf1 + 0.4)


def town_pos(T, t):
    """包みの (x, y, z)。電波で飛ぶ所は、台から窓へ（家の屋根より上を通る弧）"""
    if t <= T["tf0"]: return _interp(T["K"], t)
    p0 = (FT_PAD[0], 0.0, FT_H); p1 = FT_WIN
    if t <= T["tf1"]:
        u = (t - T["tf0"]) / (T["tf1"] - T["tf0"]); us = _ss(u)
        return (p0[0] + (p1[0] - p0[0]) * us, p0[1] + (p1[1] - p0[1]) * us, p0[2] + (p1[2] - p0[2]) * us + 10.0 * math.sin(math.pi * us))
    u = min(1.0, (t - T["tf1"]) / 0.4)
    return (p1[0] + 2.0 * u, p1[1], p1[2])                      # 窓から中へ（2 m 入って、かくれる）


def phone(s, e, wp):
    """S22 の写真の包み 16 個。番号 n のますは、上から r 行・左から c 列（r, c = divmod(n−1, 4)）"""
    def slot(n):
        r, c = divmod(n - 1, 4); return (GX0 + c * GS, GY0 - r * GS)
    ta = [s("22-01") + 1.2 + k * 0.95 for k in range(len(ORDER))]          # 着く時刻（降りはじめは 1.2 秒前）
    tm = {1: wp("22-04", "1番") - 0.3, 2: wp("22-04", "2番") - 0.3, 3: wp("22-04", "3番") - 0.3}
    rest = [n for n in range(4, 17) if n != 11]
    t4 = wp("22-04", "3番") + 0.8
    for k, n in enumerate(rest): tm[n] = t4 + k * (e("22-05") - 1.4 - t4) / (len(rest) - 1)   # 「1番・2番・3番」は 22-04 の終わりなので、残りは 22-05 の終わりまで使う（1.6 秒に 12 個は速すぎた）
    seq = [1, 2, 3] + rest
    t11a, t11b = s("22-10") + 0.2, wp("22-10", "到着") + 0.1
    M = {}
    for k, n in enumerate(ORDER):
        sp = SPOTS[k]; t1 = ta[k]; t0 = t1 - 1.2
        zl = (1.5, 2.6, 3.7)[seq.index(n) % 3]                                  # 並べ直しで持ち上げる高さ（同時に宙にあるのは 3 つまでなので、3 段を順に使う）
        K = [(t0 - 0.01, ENT[0], ENT[1], ENT[2] - 0.5), (t0 + 0.5, sp[0], sp[1], 3.0), (t1, sp[0], sp[1], 0.0),
             (tm[n], sp[0], sp[1], 0.0), (tm[n] + 0.25, sp[0], sp[1], zl), (tm[n] + 0.85, slot(n)[0], slot(n)[1], zl), (tm[n] + 1.15, slot(n)[0], slot(n)[1], 0.0)]
        M[n] = dict(K=K, t_show=t0, slot=slot(n), arrive=t1, place=tm[n] + 1.15)
    sl = slot(11)
    M[11] = dict(K=[(t11a - 0.01, ENT[0], ENT[1], ENT[2] - 0.5), (t11a + 0.9, sl[0], sl[1], 3.0), (t11b, sl[0], sl[1], 0.0)],
                 t_show=t11a, slot=sl, arrive=t11b, place=t11b)
    return M


def phone_pos(m, t):
    return _interp(m["K"], t)


def check_phone(M, s, e):
    """包みどうしの重なり（x・y・z とも 1.02 m より近い）を、出ている間だけ数える"""
    bad = []
    t = s("22-01"); t1 = e("22-13")
    ns = sorted(M)
    while t < t1:
        pts = [(n, phone_pos(M[n], t)) for n in ns if t >= M[n]["t_show"]]
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                a, b = pts[i][1], pts[j][1]
                if abs(a[0] - b[0]) < 1.02 and abs(a[1] - b[1]) < 1.02 and abs(a[2] - b[2]) < 1.02: bad.append((round(t, 2), pts[i][0], pts[j][0]))
        t += STEP
    return bad
