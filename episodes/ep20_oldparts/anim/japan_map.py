# 20本目 5章：日本の夜の地図（想像の場面 E。14-04〜14-14・14-16 の小窓）
#   地図のもと：国土地理院ベクトルタイル（experimental_bvmap、z7）。海岸線（coastline）と、市の場所（symbol の 51301〜51303）・大きな道（road）。
#   概要欄に「出典：国土地理院ベクトルタイル」と書く（4章と同じ）。字（地名）は描かない
# python3 japan_map.py <出力フォルダ（tex20）> [<タイルを置くフォルダ>]
#   → jp_base.png（2560×1440。海・陸・海岸線・沖縄の枠）・jp_land.png（陸の形の白黒。14-11 で陸を黄色く光らせる）
#      jp_lights.json（町の明かりの点：1280×720 の画面の場所・明るさ・消える順。東京の場所・沖縄の枠）
import os, sys, math, json, glob, random, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
OUT = sys.argv[1]; CACHE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, "..", "jp_cache")
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
Z = 7; S = 2; WD, HD = 1280 * S, 720 * S
LAT1, LAT0 = 45.7, 30.8                  # 本州〜九州・北海道が画面の上下（字幕の帯の上、y 24〜585）に入る
Y0, Y1 = 24, 585
K = (Y1 - Y0) / (LAT1 - LAT0)            # 緯度 1 度の画素（1280×720 で）
LONC = 137.6; CS = math.cos(math.radians(38))
OKI = dict(lat=(24.0, 29.0), lon=(122.9, 130.4), box=(250, 44))   # 2 回目の確認役：画面の左のはしにくっついた → 右へ。沖縄・奄美：左上の小さな枠（日本海の空いた所）。box は枠の左上（1280×720）
COL_SEA = (8, 14, 34); COL_LAND = (30, 40, 66); COL_COAST = (70, 92, 136)
TOKYO = (139.7564, 35.6827)


def in_oki(lon, lat): return lat < OKI["lat"][1] and lon < OKI["lon"][1]


def P(lon, lat):
    """経度・緯度 → 1280×720 の画面の場所。沖縄は枠の中へ動かす"""
    if in_oki(lon, lat):
        bx, by = OKI["box"]
        return (bx + 10 + (lon - OKI["lon"][0]) * K * CS, by + 10 + (OKI["lat"][1] - lat) * K)
    return (640 + (lon - LONC) * K * CS, Y0 + (LAT1 - lat) * K)


def tiles():
    def txy(lat, lon):
        n = 2 ** Z; return int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    x0, y0 = txy(46.0, 122.5); x1, y1 = txy(23.8, 146.5)
    T = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    def get(t):
        p = os.path.join(CACHE, "%d_%d_%d.pbf" % (Z, t[0], t[1]))
        if os.path.exists(p): return
        try: urllib.request.urlretrieve("https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/%d/%d/%d.pbf" % (Z, t[0], t[1]), p)
        except Exception: open(p, "wb").close()      # 海だけのタイルはない（404）
    list(ThreadPoolExecutor(8).map(get, T))
    return T


def load(T):
    import mapbox_vector_tile as M
    coast, roads, syms = [], [], []
    for (tx, ty) in T:
        b = open(os.path.join(CACHE, "%d_%d_%d.pbf" % (Z, tx, ty)), "rb").read()
        if not b: continue
        d = M.decode(b)
        def ll(px, py, ext):
            n = 2 ** Z; X = (tx + px / ext) / n; Y = (ty + 1 - py / ext) / n
            return X * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y))))
        for L, dst in (("coastline", coast), ("road", roads)):
            if L not in d: continue
            ext = d[L].get("extent", 4096)
            for ft in d[L]["features"]:
                g = ft["geometry"]; c = g["coordinates"]
                for r in ([c] if g["type"] == "LineString" else c if g["type"] == "MultiLineString" else []):
                    seg = []                                  # 試しの絵：沖縄の枠と本当の場所をまたぐ線が、画面を横切った → 枠の内と外で線を切る
                    for q in r:
                        u = ll(q[0], q[1], ext)
                        if seg and in_oki(*seg[-1]) != in_oki(*u):
                            dst.append(seg); seg = []
                        seg.append(u)
                    if len(seg) > 1: dst.append(seg)
        if "symbol" in d:
            ext = d["symbol"].get("extent", 4096)
            for ft in d["symbol"]["features"]:
                c = ft["properties"].get("ftCode")
                if c in (51301, 51302, 51303) and ft["geometry"]["type"] == "Point":
                    q = ft["geometry"]["coordinates"]; syms.append((ft["properties"].get("knj", ""), c) + ll(q[0], q[1], ext))
    return coast, roads, syms


# 大きな町ほど明かりを多く（人の数のおおよその重み。地図に名前は書かない）
BIG = {"東京": 40, "横浜": 12, "大阪": 18, "名古屋": 12, "札幌": 9, "福岡": 8, "神戸": 7, "川崎": 6, "京都": 6, "さいたま": 6,
       "広島": 5, "仙台": 5, "千葉": 5, "北九州": 4, "堺": 3, "新潟": 3, "浜松": 3, "熊本": 3, "岡山": 3, "静岡": 3, "船橋": 3, "八王子": 3,
       "鹿児島": 3, "姫路": 2.5, "宇都宮": 2.5, "松山": 2.5, "那覇": 2.5}
DEF = {51301: 4.0, 51302: 2.5, 51303: 1.2}


def main():
    T = tiles(); coast, roads, syms = load(T)
    # ---- 陸の形：海岸線を描いて、海（左上のすみ）からぬる → ぬれなかった所が陸
    m = Image.new("L", (WD, HD), 0); g = ImageDraw.Draw(m)
    for r in coast: g.line([(x * S, y * S) for x, y in (P(*q) for q in r)], fill=255, width=3)
    bx, by = OKI["box"]; bw = (OKI["lon"][1] - OKI["lon"][0]) * K * CS + 20; bh = (OKI["lat"][1] - OKI["lat"][0]) * K + 20
    g.rectangle((bx * S, by * S, (bx + bw) * S, (by + bh) * S), outline=255, width=2)
    ImageDraw.floodfill(m, (2, 2), 128)
    ImageDraw.floodfill(m, (int((bx + 3) * S), int((by + 3) * S)), 128)      # 沖縄の枠の中の海
    land = m.point(lambda v: 255 if v != 128 else 0)
    land.save(os.path.join(OUT, "jp_land.png"))
    base = Image.new("RGB", (WD, HD), COL_SEA)
    base.paste(Image.new("RGB", (WD, HD), COL_LAND), (0, 0), land)
    g2 = ImageDraw.Draw(base)
    for r in coast: g2.line([(x * S, y * S) for x, y in (P(*q) for q in r)], fill=COL_COAST, width=2)
    g2.rectangle((bx * S, by * S, (bx + bw) * S, (by + bh) * S), outline=(90, 110, 150), width=3)   # 沖縄の枠
    base.save(os.path.join(OUT, "jp_base.png"))
    # ---- 町の明かりの点
    rnd = random.Random(20); lm = land.load()
    def on_land(x, y):
        X, Y = int(x * S), int(y * S)
        return 0 <= X < WD and 0 <= Y < HD and lm[X, Y] > 0
    tx_, ty_ = P(*TOKYO)
    pts = []
    seen = set()
    for nm, c, lon, lat in syms:
        if (nm, round(lon, 2)) in seen: continue
        seen.add((nm, round(lon, 2)))
        wgt = BIG.get(nm, DEF[c]); cx, cy = P(lon, lat)
        n = int(wgt * 40); sig = 1.4 + math.sqrt(wgt) * 1.7      # 試しの絵：道の光にうもれて大きな町が目立たなかった → 町の点を多く
        for _ in range(n):
            x, y = rnd.gauss(cx, sig), rnd.gauss(cy, sig)
            if on_land(x, y): pts.append([x, y, min(1.0, 0.55 + rnd.random() * 0.45 * (1 if wgt > 2 else 0.7))])
    for r in roads:                                     # 大きな道に沿った、うすい明かり
        xy = [P(*q) for q in r]
        for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
            L = math.hypot(x1 - x0, y1 - y0); k = 0.0
            while k < L:
                if rnd.random() < 0.12:                   # 試しの絵：道が網の目のように強く見えた → 少なく、うすく
                    x, y = x0 + (x1 - x0) * k / L, y0 + (y1 - y0) * k / L
                    if on_land(x, y): pts.append([x, y, 0.10 + rnd.random() * 0.15])
                k += 5.0
    # 消える順：東京から遠い所ほど先（0〜1。少しばらつかせる）。沖縄の枠の中は、本当の場所で測る
    dmax = 0.0
    inb = lambda p: bx - 5 < p[0] < bx + bw + 5 and p[1] < by + bh + 5
    for p in pts:
        d = math.hypot(p[0] - tx_, p[1] - ty_)
        p.append(d)
        if not inb(p): dmax = max(dmax, d)
    for p in pts:
        if inb(p): p[3] = dmax * 1.02                  # 沖縄の枠の中は、いちばん遠い所と同じころに消える（試しの絵：枠の場所で測ると北海道・九州が遅れた）
    for p in pts: p[3] = round(max(0.0, min(1.0, 1.0 - p[3] / dmax + rnd.uniform(-0.06, 0.06))), 3)
    pts = [[round(p[0], 1), round(p[1], 1), round(p[2], 2), p[3]] for p in pts]
    cities = {}
    for nm, c, lon, lat in syms:
        if nm in BIG and nm not in cities: cities[nm] = [round(v, 1) for v in P(lon, lat)]   # 14-11 の家・ビル・工場の絵を置く所（名前は画面に書かない）
    json.dump(dict(pts=pts, tokyo=[round(tx_, 1), round(ty_, 1)], oki_box=[bx, by, round(bw, 1), round(bh, 1)], cities=cities,
                   note="pts=[x, y, 明るさ, 消える順（0＝はしで先、1＝東京で後）]。1280×720 の画面の場所"),
              open(os.path.join(OUT, "jp_lights.json"), "w"), ensure_ascii=False)
    print("日本の夜の地図：明かり %d 点・東京 (%.1f, %.1f)・市 %d" % (len(pts), tx_, ty_, len(seen)))


if __name__ == "__main__":
    main()
