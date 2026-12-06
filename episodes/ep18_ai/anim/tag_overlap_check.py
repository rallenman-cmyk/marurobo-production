# 12本目 v6 の点検（25-03 で「着いた」と「画面の時刻」の札が重なった・25-02 でカードが重なり字が隠れた）：
#   ちがう札・図どうしが、同じ時刻に重なる所を数える（同じ種類の所を全体で探すため）
#   MARU_WORK=<作業> python3 tag_overlap_check.py <描いたフォルダ> <フォントのフォルダ> [始めの秒] [終わりの秒]
#   0.25 秒おきに、出ている札・図を 1 つずつ透明な絵に描き、濃い所（不透明度 100 より上）が 2 つの間で 300 点より多く重なれば
#   「OVERLAP 時刻 札1 札2 重なる点の数」を出す（重なりの高さが 10 点以下＝上下に並べた札のふちがふれるだけは数えない）。1 つの図の中の重なり（25-02 の 3 枚のカードなど）は数えないので、図は目で見る。まるロボを指す輪・画面全体の色（ring・vline・tint・dbl・title）は数えない。
#   札の入り・消え（出てから 0.3 秒・消える前 0.2 秒）は数えない。where（物の画面の位置）は cover_check.py と同じ作り
import os, sys, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import overlays18 as OV   # 20本目：12本目から写した

R3, FONTS = sys.argv[1], sys.argv[2]
T_A = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
T_B = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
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


SKIP = ("ring", "vline", "tint", "dbl", "title")
ALL_EV = OV.ev_list()
ALL = [ev for ev in ALL_EV if ev[2] not in SKIP]
OV.D.FDIR[0] = FONTS


def name(ev):
    p = ev[3]
    return "%s「%s」%.1f" % (ev[2], p.get("text", p.get("icon", "")), ev[0])


bad = set()
t = max(T_A, min(ev[0] for ev in ALL))
t_end = min(T_B, max(ev[1] for ev in ALL))
while t < t_end:
    on = [ev for ev in ALL if ev[0] + 0.3 <= t < ev[1] - 0.2]
    if len(on) >= 1:
        masks = []
        for ev in on:
            OV.ALL_EV[0] = ALL_EV; OV.EVENTS = [ev]; OV.MODE[0] = "events"            # 18本目：研究の速さの札は出来事の一覧の外で描くので、札 1 つずつの絵に毎回入っていた → 分けて描く
            im = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
            OV.draw(t, im, where)
            masks.append(np.asarray(im.getchannel("A")) > 100)
        OV.EVENTS = ALL_EV; OV.MODE[0] = "speed"
        im = Image.new("RGBA", (1280, 720), (0, 0, 0, 0)); OV.draw(t, im, where); masks.append(np.asarray(im.getchannel("A")) > 100)
        on = on + [(t, t, "speed", {"text": "研究の速さの札"})]; OV.MODE[0] = "all"
        for i in range(len(on)):
            for j in range(i + 1, len(on)):
                ov = masks[i] & masks[j]; n = int(ov.sum())
                ys, xs = np.nonzero(ov)
                hh = int(ys.max() - ys.min() + 1) if n else 0
                if n > 300 and hh > 10:          # ふちが少しふれるだけ（重なりの高さ 10 点以下。3章・5章の上下に並べた札は 6〜7 点）は数えない。直す前の 25-03 は 16 点
                    key = (name(on[i]), name(on[j]))
                    if key not in bad: print("OVERLAP %7.2f  %s × %s  %d 点（高さ %d）" % (t, key[0], key[1], n, hh))
                    bad.add(key)
    t += 0.25
OV.EVENTS = None
print("OVERLAP_DONE 重なる組 %d" % len(bad))
