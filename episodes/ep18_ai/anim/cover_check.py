# 9本目 v2（36 章で、上のものさしの図がまるロボを隠した）：札・図が、まるロボ（体の真ん中・頭）を隠す所を数える
#   MARU_WORK=<作業> python3 cover_check.py <描いたフォルダ> <フォントのフォルダ>
#   札・図ごとに、出ている間を 0.25 秒おきに、その札だけを透明な絵に描き、まるロボの体の真ん中（maru_c）が
#   札の四角の中に入る時間を出す（v2 の点検で、頭（maru_top）が隠れるのも数えるようにした）（COVER 札の種類 時刻 隠れる割合）。まるロボを指す札（ring・bubble）は数えない
import os, sys, json, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import overlays18 as OV

R3, FONTS = sys.argv[1], sys.argv[2]
CL = json.load(open(os.path.join(HERE, "clips.json")))
import plan18 as _PL
ORDER = sorted([k for k in CL if k not in _PL.PIP_ONLY], key=lambda k: CL[k][2])   # 5章：小窓だけのカット（P14m）を、映っているカットとして数えていた
LOG = {}
for nm in CL:
    p = os.path.join(R3, nm, nm + "_log.json")
    if os.path.exists(p): LOG[nm] = json.load(open(p))
FPS = 24


def clip_at(t):
    cur = None
    for nm in ORDER:
        if CL[nm][2] <= t: cur = nm
    return cur or ORDER[0]


def where(name, t, clip=None):
    nm = clip or clip_at(t)
    if nm not in LOG or name not in LOG[nm]["track"]: return None
    tr = LOG[nm]["track"][name]
    if not tr: return None
    k = (t - CL[nm][0]) * FPS
    b = min(tr, key=lambda r: abs(r[0] - k))
    return None if b[3] <= 0 else (b[1], b[2])


SKIP = ("ring", "bubble", "vline", "tint", "dbl")
ALL = OV.ev_list()
OV.D.FDIR[0] = FONTS
import numpy as np
from multiprocessing import Pool


T_LAST = max(v[1] for v in CL.values())


def one(ev):
    t0, t1, kind, p = ev
    t1 = min(t1, T_LAST)                            # 20本目：終わりが「ずっと」（1e9）の札（右上の数）で止まらなかった
    OV.ALL_EV[0] = ALL; OV.EVENTS = [ev]
    n = hit = 0; t = t0 + 0.3
    while t < t1 - 0.2:
        # 18本目：maru_top は吹き出し用で頭より約 0.5 m 上（絵で見て、上の札が当たっていないのに数えた）→ 頭のてっぺんの印 "maru" で見る
        pts = [q for q in (where("maru_c", t), where("maru", t)) if q is not None and 0 <= q[0] <= 1280 and 0 <= q[1] <= 720]
        if pts:
            im = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
            OV.draw(t, im, where)
            A = np.asarray(im.getchannel("A")) > 100      # 20本目：point(lambda) が遅く 20 分かかった → numpy で
            ys, xs = np.nonzero(A); bb = (xs.min(), ys.min(), xs.max(), ys.max()) if len(xs) else None
            n += 1
            # 18本目：1 つの札だけ描いても、ほかの物（塔の札など）も描かれて、四角が画面の半分になり、離れていても数えた → まるロボの点のまわり ±15 画素に、本当に描かれた所があるかで見る
            if bb and any(A[max(0, int(m[1]) - 15):int(m[1]) + 15, max(0, int(m[0]) - 15):int(m[0]) + 15].any() for m in pts): hit += 1
        t += 0.25
    return ("COVER %-9s %7.1f〜%7.1f  まるロボが隠れる %d/%d（%s）" % (kind, t0, t1, hit, n, clip_at(t0))) if hit else None


with Pool(4) as pl:
    res = [r for r in pl.map(one, [ev for ev in ALL if ev[2] not in SKIP]) if r]
for r in res: print(r, flush=True)
print("COVER_DONE 隠す札 %d" % len(res))
