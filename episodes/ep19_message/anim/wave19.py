# 19本目 6章（S18〜S19）：写真の包み（橙）の大行列と、分かれ道・行列の動きの計画（3D の scenes19.py と 2D の overlays19.py で同じ物を使う）
#   plan(s, e, wp) → dict。時刻 0.05 秒ごとの (x, y) を、包みごとに持つ。青緑の包み（まるロボが乗る）は "teal"。
#   決まり：包みは 1 m の箱。左右の帯（y=±1.3・±2.6）は青緑（y=0）とぶつからない。分かれ道（x=XF）から先は、
#   +y の 2 本は横の道へ、−y の 2 本と青緑はまっすぐの道で 1 列になり、前の包みと GAP 以上あけて進む。機械（x=XR）の前で、DT ごとに 1 つずつ送り出す。
#   門（x=XM）は 2 本の道をまたぐ光る門。くぐるだけで、包みは消えない（青緑の包みもくぐって、7章の町へ進む）
import math, random, os

XF, XR, XM = 60.0, 70.0, 80.0          # 分かれ道・機械・門の x
LANES = (2.6, 1.3, -1.3, -2.6)         # 橙の包みの帯の y（まん中 0 は青緑）
BRANCH_Y = {2.6: 6.7, 1.3: 5.4}        # 横の道の y
VO, VT = 3.0, 1.2                      # 橙の速さ・青緑の速さ（分かれ道まで）
G = 3.2                                # 同じ帯の包みの間（段の間）
GAP = 1.35                             # 1 列のときの前の包みとの間（まん中どうし。箱は 1 m）
DT = float(os.environ.get("WV_DT", "1.0"))   # 19-02 のころから、機械が 1 つ送り出す間（混む）
DT_FAST = 0.40                         # それまで（混まない）                             # 機械が 1 つ送り出す間
STEP = 0.05
_P = {}


def _ss(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


def plan(s, e, wp):
    if "P" in _P: return _P["P"]
    T0 = e("17-07") + 0.75                         # 6章の 1 つ目のカットの始まり
    global T_SLOW
    T_SLOW = float(os.environ.get("WV_TSLOW", "846.0")) - 838.23 + s("19-01")
    T1 = e("19-06") + 4.0
    TM = e("18-02") + 0.5                          # 橙の先頭が青緑に並ぶ時刻
    N = int((T1 - T0) / STEP) + 1
    ts = [T0 + i * STEP for i in range(N)]
    rnd = random.Random(19)
    xT0 = VT * (TM - T0)                           # 並ぶときの青緑の x
    # 段の数：先頭が並んでから、最後の段が青緑を追いぬくのが 19-02 の終わりごろ
    # 段の数：いちばんうしろの段が分かれ道に着くのが 19-04 の 1 秒前ごろ（19-04 で、横の道を行く包みと、行列の包みを比べるため）
    R = int((XF - (xT0 - 0.8) + VO * (s("19-04") - 1.0 - TM)) / G) + 1
    mem = []
    for r in range(R):
        for j, y in enumerate(LANES):
            jit = rnd.uniform(-0.3, 0.3) if y > 0 else rnd.uniform(-0.1, 0.1)
            ph = G / 2 if y == -2.6 else 0.0            # −y の 2 列は半段ずらす：分かれ道で 1 列になるとき、交互に入る（同時に着くと詰まった）
            mem.append(dict(id="o%d_%d" % (r, j), kind="orange", lane=y, x0=xT0 - 0.8 - r * G - ph + jit, jit=jit, row=r))
    # 18-10「包みの波にのまれて」：内側の 2 本（±1.3）に、段と段の間にもう 1 つ（そのころ青緑の横を通る段）
    for r in range(R):
        tp = TM + r * G / (VO - VT)                # その段が青緑の横を通る時刻
        if s("18-10") - 1.0 <= tp <= e("18-10") + 0.5:
            for y in (2.6, 1.3):                   # 横の道へ行く側だけ（まっすぐの側に足すと、分かれ道で 1 列になるとき詰まった）
                mem.append(dict(id="m%d_%d" % (r, int(y > 2)), kind="orange", lane=y, x0=xT0 - 0.8 - r * G - G / 2, jit=0.0, row=r + 0.5))
    teal = dict(id="teal", kind="teal", lane=0.0, x0=0.0, row=-1)
    # 分かれ道までの x（自由に進む）
    def xfree(m, t):
        if m["kind"] == "teal": return VT * (t - T0)
        return m["x0"] + VO * (t - TM)
    # まっすぐの道の列は、分かれ道に T_CUT までに着く段で終わる（行列が分かれ道まで伸びないように）。横の道の列は 19-04 の前まで続く
    T_CUT = float(os.environ.get("WV_TCUT", "853.0")) - 838.23 + s("19-01")
    mem = [m for m in mem if m["lane"] > 0 or m["x0"] + VO * (T_CUT - TM) >= XF - 1.0]
    straight = [teal] + [m for m in mem if m["lane"] < 0]
    branch = [m for m in mem if m["lane"] > 0]
    # 横の道：自由に進み、門で消える
    for m in branch:
        xs, ys = [], []; hide = None
        for t in ts:
            x = xfree(m, t); y = m["lane"]
            xr = x - m["jit"]
            if xr >= XF: y = m["lane"] + (BRANCH_Y[m["lane"]] - m["lane"]) * _ss((xr - XF) / 6.0)
            xs.append(x); ys.append(y)
        m.update(xs=xs, ys=ys, hide=hide, road="branch")
    # まっすぐの道：はじめから全部を少しずつ動かす。分かれ道（x=XF-1）までは同じ帯の前の包みと、そこから先は 1 列の前の包みと GAP あける。
    #   機械の前（x=XR）で、送り出す間ごとに 1 つずつ
    for m in straight: m.update(xs=[], ys=[], hide=None, road="straight")
    st = {m["id"]: dict(x=xfree(m, T0), v=(VT if m["kind"] == "teal" else VO), rel=False, inf=False) for m in straight}
    lanes = {}
    for m in sorted(straight, key=lambda m: -st[m["id"]]["x"]): lanes.setdefault(m["lane"], []).append(m)
    file_ = []; last_rel = -1e9
    for t in ts:
        for m in sorted(straight, key=lambda m: -st[m["id"]]["x"]):          # 前から順に
            S_ = st[m["id"]]
            if m["kind"] == "teal" and not S_["inf"]: v = VT                   # 青緑は分かれ道まで 1.2 m/s
            else: v = min(VO, S_["v"] + (4.0 if m["kind"] == "teal" else 8.0) * STEP)
            xn = S_["x"] + v * STEP
            if not S_["inf"]:
                L_ = lanes[m["lane"]]; i_ = L_.index(m)
                if i_ > 0: xn = min(xn, st[L_[i_ - 1]["id"]]["x"] - GAP)
                if file_: xn = min(xn, max(st[file_[-1]["id"]]["x"] - GAP, XF - 1.0 - 0.001) if xn >= XF - 1.0 else xn)
                if xn >= XF - 1.0 and (not file_ or st[file_[-1]["id"]]["x"] - GAP >= XF - 1.0):
                    S_["inf"] = True; file_.append(m)
                elif xn >= XF - 1.0: xn = XF - 1.0 - 0.001
            else:
                k_ = file_.index(m)
                if k_ > 0: xn = min(xn, st[file_[k_ - 1]["id"]]["x"] - GAP)
                if not S_["rel"] and xn >= XR:
                    dt_ = DT_FAST if t < T_SLOW else DT
                    if t >= last_rel + dt_ and S_["x"] >= XR - 0.02:
                        S_["rel"] = True; last_rel = t; m["t_rel"] = t
                    else: xn = min(xn, XR)
            xn = max(xn, S_["x"])                                              # うしろへは動かない
            S_["v"] = (xn - S_["x"]) / STEP; S_["x"] = xn
        for m in straight:
            x = st[m["id"]]["x"]; y = m["lane"]
            x_b = XF - 1.0 if m["lane"] > -2.0 else XF + 0.6          # 外側（−2.6）の列は、内側の列の待つ所（XF−1）を過ぎてから寄せる（角をかすめた）
            if x >= x_b: y = m["lane"] * (1 - _ss((x - x_b) / 5.0))
            m["xs"].append(x); m["ys"].append(y)
    order = file_
    P = dict(ts=ts, T0=T0, T1=T1, TM=TM, members=[teal] + mem, teal=teal, order=[m["id"] for m in order])
    # 19-04 で白く光らせる 2 つ：分かれ道を同じころ（19-04 の 4 秒前）に通った、横の道の 1 つと、まっすぐの道の 1 つ
    th = s("19-04") - 4.0
    def tcross(m):
        for t, x in zip(ts, m["xs"]):
            if x >= XF: return t
        return None
    bs = [m for m in branch if tcross(m) is not None]; ss_ = [m for m in straight if m["kind"] == "orange" and tcross(m) is not None]
    P["hiB"] = min(bs, key=lambda m: abs(tcross(m) - th))["id"]
    P["hiS"] = min(ss_, key=lambda m: abs(tcross(m) - th))["id"]
    _P["P"] = P
    return P


def pos(P, m, t):
    """包み m の (x, y)（時刻のあいだは直線でつなぐ）"""
    ts = P["ts"]; i = (t - ts[0]) / STEP
    if i <= 0: return m["xs"][0], m["ys"][0]
    if i >= len(ts) - 1: return m["xs"][-1], m["ys"][-1]
    k = int(i); u = i - k
    return m["xs"][k] + (m["xs"][k + 1] - m["xs"][k]) * u, m["ys"][k] + (m["ys"][k + 1] - m["ys"][k]) * u


def arrive(P, m):
    """門に着いた時刻（門の口を通る時刻 x=XM）"""
    for t, x in zip(P["ts"], m["xs"]):
        if x >= XM: return t
    return None


def check(P):
    """包みどうしの重なり（箱 1 m。x・y のどちらも 1.05 m より近いと重なる）を数える。消えた包みは数えない"""
    bad = []
    ms = P["members"]
    for k, t in enumerate(P["ts"]):
        pts = [(m["xs"][k], m["ys"][k], m["id"]) for m in ms if m["hide"] is None or t < m["hide"]]
        pts.sort()
        for a in range(len(pts)):
            for b in range(a + 1, len(pts)):
                if pts[b][0] - pts[a][0] >= 1.05: break
                if abs(pts[b][1] - pts[a][1]) < 1.05: bad.append((round(t, 2), pts[a][2], pts[b][2]))
    return bad
