# 20本目 4章：東京の地図（名前の字のない形だけ）と、山手線の輪・機械を上から見た模様・機械の棚の面の絵を作る
#   地図のもと：国土地理院ベクトルタイル（experimental_bvmap、z13）。概要欄に「出典：国土地理院ベクトルタイル」と書く
#   字（駅・川・道の名前）は描かない。描くのは 水（海・川・池）・大きな道・線路 だけ（台本 S12「本物の地図の形を使う」）
# python3 tokyo_map.py <出力フォルダ（tex20）> [<タイルを置くフォルダ>]
#   → tokyo_map.png（MAP_KM 四方・MAP_PX 画素。まん中＝機械の四角のまん中）・yamanote.json（輪の点。四角のまん中からのメートル）
#      machines_top.png（機械 1 台分の区画 9.5 m × 17.6 m を上から）・rack.png（棚の面：昔のスイッチが 7 段）
import os, sys, math, json, glob, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
OUT = sys.argv[1]; CACHE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, "..", "map_cache")
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
LAT0, LON0 = 35.6812, 139.7671           # 東京駅
CEN = (-1500.0, -300.0)                  # 機械の四角のまん中（東京駅からのメートル。東 +x・北 +y）。皇居のあたり（絵コンテ_4章.md）
MAP_KM = 44.0; MAP_PX = 8192; Z = 13
YAMANOTE_W = "40201000187"; TOHOKU = "40201000126"   # 地理院の線路の番号（山手線＝品川〜新宿〜田端、東の半分は東北線・東海道線と同じ線路）
COL_LAND = (238, 233, 220); COL_WATER = (104, 160, 214); COL_ROAD = (255, 255, 255); COL_RAIL = (176, 170, 164)   # 2 回目の確認役：水の色がうすく東京と分かりにくい → 濃く


def tile_xy(lat, lon):
    n = 2 ** Z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def fetch():
    half = MAP_KM / 2 * 1000 + 2000
    cy = LAT0 + CEN[1] / 111320; cx = LON0 + CEN[0] / (111320 * math.cos(math.radians(LAT0)))
    dlat = half / 111320; dlon = half / (111320 * math.cos(math.radians(LAT0)))
    x0, y0 = tile_xy(cy + dlat, cx - dlon); x1, y1 = tile_xy(cy - dlat, cx + dlon)
    T = [(x, y) for x in range(int(x0), int(x1) + 1) for y in range(int(y0), int(y1) + 1)]
    def get(t):
        p = os.path.join(CACHE, "%d_%d.pbf" % t)
        if not os.path.exists(p):
            urllib.request.urlretrieve("https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/%d/%d/%d.pbf" % (Z, t[0], t[1]), p)
    list(ThreadPoolExecutor(8).map(get, T))
    return T


def load(T):
    import mapbox_vector_tile as M
    def xy(tx, ty, px, py, ext):
        n = 2 ** Z; X = (tx + px / ext) / n; Y = (ty + 1 - py / ext) / n
        lon = X * 360 - 180; lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y))))
        return ((lon - LON0) * 111320 * math.cos(math.radians(LAT0)) - CEN[0], (lat - LAT0) * 111320 - CEN[1])
    out = {}
    for (tx, ty) in T:
        d = M.decode(open(os.path.join(CACHE, "%d_%d.pbf" % (tx, ty)), "rb").read())
        for L in ("waterarea", "road", "railway", "river"):
            if L not in d: continue
            ext = d[L].get("extent", 4096)
            for ft in d[L]["features"]:
                g = ft["geometry"]; t = g["type"]; c = g["coordinates"]
                cv = lambda r: [xy(tx, ty, p[0], p[1], ext) for p in r]
                if t == "LineString": parts = [("L", [cv(c)])]
                elif t == "MultiLineString": parts = [("L", [cv(r)]) for r in c]
                elif t == "Polygon": parts = [("P", [cv(r) for r in c])]
                elif t == "MultiPolygon": parts = [("P", [cv(r) for r in p]) for p in c]
                else: parts = []
                for k, rings in parts: out.setdefault(L, []).append((k, rings, ft["properties"]))
    return out


def draw_map(F):
    half = MAP_KM / 2 * 1000; S = MAP_PX / (2 * half)
    P = lambda p: ((p[0] + half) * S, (half - p[1]) * S)
    im = Image.new("RGB", (MAP_PX, MAP_PX), COL_LAND); g = ImageDraw.Draw(im)
    for k, r, p in F.get("waterarea", []):
        if k != "P": continue
        g.polygon([P(q) for q in r[0]], fill=COL_WATER)
        for h in r[1:]: g.polygon([P(q) for q in h], fill=COL_LAND)
    for k, r, p in F.get("river", []):
        for ring in r: g.line([P(q) for q in ring], fill=COL_WATER, width=3)
    for k, r, p in F.get("road", []):
        w = p.get("rnkWidth", 0) or 0
        if p.get("motorway") == 1: wd = 7
        elif w >= 4: wd = 5
        elif w >= 3: wd = 3
        else: continue
        for ring in r: g.line([P(q) for q in ring], fill=COL_ROAD, width=wd)
    for k, r, p in F.get("railway", []):
        for ring in r: g.line([P(q) for q in ring], fill=COL_RAIL, width=3)
    im.save(os.path.join(OUT, "tokyo_map.png"))


def yamanote(F):
    """山手線の輪：西の半分（山手線の番号）と、東の半分（東北線・東海道線の田端〜品川）の点を、輪のまん中からの角度 1° ごとにならべる"""
    pts = []
    for k, r, p in F.get("railway", []):
        c = p.get("rtCode1")
        for ring in r:
            for x, y in ring:
                xs, ys = x + CEN[0], y + CEN[1]          # 東京駅からのメートル
                if c == YAMANOTE_W: pts.append((xs, ys))
                elif c == TOHOKU and -5950 < ys < 6500 and xs > -2600: pts.append((xs, ys))
    cx, cy = -2700.0, 300.0; B = {}
    for x, y in pts:
        a = round(math.degrees(math.atan2(y - cy, x - cx))) % 360
        B.setdefault(a, []).append(math.hypot(x - cx, y - cy))
    ring = []
    for a in range(360):
        if a in B:
            r = sorted(B[a])[len(B[a]) // 2]
            ring.append((cx + r * math.cos(math.radians(a)) - CEN[0], cy + r * math.sin(math.radians(a)) - CEN[1]))
    A = sum(ring[i][0] * ring[(i + 1) % len(ring)][1] - ring[(i + 1) % len(ring)][0] * ring[i][1] for i in range(len(ring))) / 2
    Lk = sum(math.dist(ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))) / 1000
    json.dump(dict(pts=ring, area_km2=abs(A) / 1e6, length_km=Lk), open(os.path.join(OUT, "yamanote.json"), "w"))
    print("山手線の輪：%d 点・面積 %.1f 平方 km・長さ %.1f km" % (len(ring), abs(A) / 1e6, Lk))


CELL = (9.5, 17.6)      # 機械 1 台の区画（9 m × 17.5 m ＋ すき間）。scenes20.py の C4_DX・C4_DY と同じ


def roof(d, x0, y0, x1, y1, k):
    """機械のふた（上から見た形）：濃い金属の板に、昔のスイッチの頭（すりガラスの丸）が 0.5 m おきに並ぶ。ふちは少し明るい"""
    d.rectangle((x0, y0, x1, y1), fill=(58, 62, 70)); d.rectangle((x0, y0, x1, y1), outline=(96, 102, 112), width=max(2, int(0.15 * k)))
    r = 0.09 * k; step = 0.5 * k
    y = y0 + step / 2
    while y < y1 - step / 3:
        x = x0 + step / 2
        while x < x1 - step / 3:
            d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 158, 168)); x += step
        y += step


def machines_top():
    """機械を上から見た模様（1 枚＝区画 1 つ。くり返して貼る）：ふた（scenes20.py の機械のふたと同じ絵）と、まわりのすき間の白い床。
    確認役（v4 の前）：空の四角が、上から見た 1,000 台（ふたなしの枠）と色も形もちがい、まん中が穴に見えた → 機械にふたを付け、模様も同じふたに"""
    k = 24; W_, H_ = int(CELL[0] * k), int(CELL[1] * k)
    im = Image.new("RGB", (W_, H_), (214, 218, 224)); d = ImageDraw.Draw(im)
    roof(d, 0.25 * k, H_ - (0.05 + 17.5) * k, (0.25 + 9.0) * k, H_ - 0.05 * k, k)
    im.save(os.path.join(OUT, "machines_top.png"))
    import numpy as np
    m = np.asarray(im).reshape(-1, 3).mean(0)
    json.dump(dict(mean=[int(x) for x in m]), open(os.path.join(OUT, "machines_top.json"), "w"))
    im2 = Image.new("RGB", (int(9.0 * 40), int(17.5 * 40))); roof(ImageDraw.Draw(im2), 0, 0, im2.width - 1, im2.height - 1, 40)
    im2.save(os.path.join(OUT, "roof.png"))


def rack():
    """棚の面（1 枚＝横 1.1 m × 高さ 2.4 m）：黒い金属の地に、棚板 7 段と、すりガラスの昔のスイッチ 10 本ずつ（光らない）"""
    W_, H_ = 220, 480; im = Image.new("RGB", (W_, H_), (42, 46, 53)); d = ImageDraw.Draw(im)
    for zk in range(7):
        z = 0.25 + zk * 0.3; y = H_ - z / 2.4 * H_
        d.rectangle((0, y, W_, y + 3), fill=(74, 80, 90))
        for i in range(10):
            cx = (i + 0.5) * W_ / 10
            d.rectangle((cx - 4, y - 30, cx + 4, y - 3), fill=(190, 200, 210)); d.ellipse((cx - 4, y - 34, cx + 4, y - 26), fill=(205, 214, 222))
    im.save(os.path.join(OUT, "rack.png"))


if __name__ == "__main__":
    T = fetch(); F = load(T)
    draw_map(F); yamanote(F); machines_top(); rack()
    print("ok", MAP_KM, "km 四方", MAP_PX, "px")
