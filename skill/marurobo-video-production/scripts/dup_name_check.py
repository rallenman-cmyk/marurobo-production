# 同じ名前の時刻・定数を 2 回決めていないかを数える（2026-12-02、20本目 5章）
#   5章の時刻 T_JOY・T_OUT0 を plan20.py に足したら、2章・冒頭の同じ名前を上書きし、2章のまるロボの跳ねが 5章へ動いた（予定の点検の遅れで気づいた）
#   python3 dup_name_check.py <plan.py> [<plan.py> …]
#   いちばん外側（字下げなし）で「名前 = …」「名前, 名前 = …」「…; 名前 = …」と決めた名前を集め、2 回以上ある名前を出す。出力の最後に「DUPNAME <数>」
import re, sys
bad = 0
for path in sys.argv[1:]:
    seen = {}
    for no, line in enumerate(open(path, encoding="utf-8"), 1):
        if not line or line[0] in " \t#": continue
        code = line.split("#", 1)[0]
        for part in code.split(";"):
            m = re.match(r"\s*([A-Za-z_][\w, ]*?)\s*=(?!=)", part)
            if not m or "(" in m.group(1): continue
            for nm in [x.strip() for x in m.group(1).split(",") if x.strip()]:
                seen.setdefault(nm, []).append(no)
    for nm, nos in seen.items():
        if len(nos) > 1:
            bad += 1; print("%s：%s が %d 回（%s 行）" % (path, nm, len(nos), "・".join(map(str, nos))))
print("DUPNAME", bad)
