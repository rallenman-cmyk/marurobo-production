# 18本目 v2（v1 のコメント 3 件「札の位置が変わるのやめて」）：研究の速さの札・吹き出しが、1 つのカットの中で跳んでいないか、まるロボを隠していないかを数える
#   MARU_WORK=<作業> python3 spd_jump_check.py <描いたフォルダ> <フォントのフォルダ>
#   1/24 秒ごとに、札の中心と、札を付けた物（塔のふもと・まるロボの頭）の画面の場所の差を出し、同じカットの中で前のコマから 6 点より動いたら JUMP を出す
#   （物にくっついて動くだけなら差は変わらない。画面のはしで止める所は、物が動けば差も変わるので、その所は CLAMP として別に出す）
#   札がまるロボの体（まん中・頭のてっぺん）の ±15 点にかかれば COVER を出す
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import overlays18 as OV, plan18 as PL
from timing import e
R3, FONTS = sys.argv[1], sys.argv[2]
OV.D.FDIR[0] = FONTS
CL = json.load(open(os.path.join(HERE, "clips.json")))
LOG = {nm: json.load(open(os.path.join(R3, nm, nm + "_log.json"))) for nm in CL if os.path.exists(os.path.join(R3, nm, nm + "_log.json"))}
def where(name, t, clip=None):
    nm = clip or OV._cut_at(t)[0]
    if nm not in LOG or name not in LOG[nm]["track"]: return None
    tr = LOG[nm]["track"][name]
    if not tr: return None
    k = (t - CL[nm][0]) * 24; b = min(tr, key=lambda r: abs(r[0] - k))
    return None if b[3] <= 0 else (b[1], b[2])
OV.EVENTS = OV.ev_list()
jump = cover = clamp = 0; prev = {}
t = PL.T_TAG_X; T1 = OV.B_END
while t < T1:
    cut, c0, c1 = OV._cut_at(t)
    busy = any(a <= t < b and k in ("pic", "cal", "window", "timeline", "cycle", "compare") and "obj" not in p for a, b, k, p in OV.EVENTS)
    row = OV.PL.T_GLOW4[0] - 0.3 <= t < OV.ROW_END
    cur = {}
    if not busy and not row:
        plan = OV._spd_plan(where, cut, c0, c1)
        for k_, ob_, _x in OV.SPD_TAGS:
            if plan.get(k_) is None: continue
            ts_, _xo = OV._spd_show(k_, t)
            if t < ts_ - 0.05: continue
            q = where(ob_, t, cut)
            if q is None or not (40 <= q[0] <= 1240 and 40 <= q[1] <= OV.SUB_TOP - 30): continue
            sp = OV.speed_tag(k_, 0.0); cx, cy = OV._spd_xy(q, sp, plan[k_])
            cl = (cx != q[0] + plan[k_][0]) or (cy != q[1] + plan[k_][1])
            cur[k_] = (cut, cx - q[0], cy - q[1], cl)
            for m in (where("maru_c", t, cut), where("maru", t, cut)):
                if m and cx - sp.width / 2 - 15 < m[0] < cx + sp.width / 2 + 15 and cy - sp.height / 2 - 15 < m[1] < cy + sp.height / 2 + 15:
                    print("COVER %.2f %s ×%s" % (t, cut, k_)); cover += 1; break
    for k_, v in cur.items():
        if k_ in prev and prev[k_][0] == v[0] and (abs(prev[k_][1] - v[1]) > 6 or abs(prev[k_][2] - v[2]) > 6):
            if v[3] or prev[k_][3]: clamp += 1; print("CLAMP %.2f %s 札%d" % (t, v[0], k_))
            else: jump += 1; print("JUMP %.2f %s 札%d" % (t, v[0], k_))
    prev = cur; t += 1 / 24
print("SPD_CHECK JUMP %d CLAMP %d COVER %d" % (jump, clamp, cover))
