# 21本目 7章の点検（2026-12-06）から作った：計画のファイル（plan21.py など）で、同じ名前を 2 回決めていないかを探す。
#   7章で T_RAIN0・T_RAIN1・T_SUCK0・T_SUCK1・SC_W を新しく決め直し、2章の雨・3章の画面の幅の値を上書きした（組み立ての道具が「絵の足りないクリップ」で止めて見つかった）。
#   python3 plan_dup_check.py <ファイル.py> …   → 2 回以上決めた名前と行。0 なら「重なり 0」
import re, sys, collections
bad = 0
for path in sys.argv[1:]:
    seen = collections.defaultdict(list)
    for i, l in enumerate(open(path, encoding="utf-8"), 1):
        if l.startswith((" ", "\t", "#")): continue                     # 関数の中・説明は見ない（いちばん外で決める名前だけ）
        for part in l.split("#")[0].split(";"):
            m = re.match(r"\s*([A-Za-z_]\w*(?:\s*,\s*[A-Za-z_]\w*)*)\s*=(?!=)", part)
            if m:
                for n in re.split(r"\s*,\s*", m.group(1)): seen[n].append(i)
        m = re.match(r"def ([A-Za-z_]\w*)", l)
        if m: seen[m.group(1)].append(i)
    for n, ls in seen.items():
        if len(ls) > 1: print("%s：%s を %d 回決めた（%s 行）" % (path, n, len(ls), "・".join(map(str, ls)))); bad += 1
print("重なり %d" % bad)
sys.exit(1 if bad else 0)
