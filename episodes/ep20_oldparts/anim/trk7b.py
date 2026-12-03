# 20本目 7章：描いた目じるしの記録（<カット>_log.json）から、画面に入る物の場所をカットの頭・中・終わりで並べる
#   python3 trk7b.py <記録のフォルダ> <目じるしの名前,…> [カット,…]
import json, sys, glob, os
D = sys.argv[1]; names = sys.argv[2].split(","); cuts = sys.argv[3].split(",") if len(sys.argv) > 3 else None
for lg in sorted(glob.glob(os.path.join(D, "*_log.json"))):
    nm = os.path.basename(lg)[:-9]
    if cuts and nm not in cuts: continue
    L = json.load(open(lg)); tr = L["track"]; t0 = L["t0"]
    out = []
    for k in names:
        rows = tr.get(k)
        if not rows: continue
        on = [r for r in rows if -50 <= r[1] <= 1330 and -50 <= r[2] <= 770 and r[3] > 0]
        if not on: continue
        sel = [rows[0], rows[len(rows) // 2], rows[-1]]
        out.append("  %-10s " % k + "  ".join("t%.1f:(%4d,%4d)" % (t0 + r[0] / L["fps"], r[1], r[2]) for r in sel))
    print("==", nm, round(t0, 2), round(L["t1"], 2)); print("\n".join(out))
