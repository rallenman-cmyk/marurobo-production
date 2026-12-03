# 11本目（20本目から写した）：声を 1 文ずつ、ひらがなで書き起こさせ、台本の読み（エンジンのかな）と比べる（SKILL §2.5 I・§3「全部の声をひらがなで聞き取り、頭と終わりの言葉を比べる」）
#   漢字で書き起こすと聞きちがいを直してしまうので、ひらがなだけで書かせる（5本目 v2）
#   使い方：python3 kana_hear.py <声のフォルダ> <台本 json> <エンジンのかな kana.json> [--only=1,2] [出力 json]
#   聞き取りは gemini-3.5-flash-lite（SKILL §11）。使うたびに gemini_log に書く
import os, sys, json, base64, re, urllib.request, difflib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../skill/marurobo-video-production/scripts"))
from gemini_log import log

D, SJ, KJ = sys.argv[1:4]
only = [int(x) for x in next((s.split("=")[1] for s in sys.argv if s.startswith("--only=")), "").split(",") if x]
rest = [a for a in sys.argv[4:] if not a.startswith("--")]
OUT = rest[0] if rest else os.path.join(D, "hear.json")
MODEL = os.environ.get("LISTEN_MODEL", "gemini-3.5-flash-lite")
L = json.load(open(SJ, encoding="utf-8")); K = json.load(open(KJ, encoding="utf-8"))
ASK = ("この音声を、聞こえた音のとおりに、ひらがなだけで書き起こしてください。漢字・カタカナ・算用数字・記号は一つも使わない"
       "（数字も「ひゃくきゅうじゅうおく」のように音をひらがなで）。意味を考えて直さず、聞こえた音だけを書く。"
       "次の JSON だけを出力：{\"kana\": \"ひらがなの書き起こし\"}")


import pykakasi
_k = pykakasi.kakasi()


def KK(s):
    """漢字が混ざって返ってきたときは、ひらがなに直す（数字は残る）"""
    return "".join(x["hira"] for x in _k.convert(s))


def kata2hira(s):
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)


def norm(s):
    s = kata2hira(s)
    s = s.replace("ー", "").replace("う", "").replace("お", "").replace("ゔ", "ぶ")
    s = s.replace("は", "わ").replace("を", "").replace("へ", "え").replace("づ", "ず").replace("ぢ", "じ")
    return re.sub(r"[^ぁ-ゖ]", "", s)


def ask(e):
    p = os.path.join(D, "line_%03d.wav" % e["no"])
    b = base64.b64encode(open(p, "rb").read()).decode()
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": b}}, {"text": ASK}]}],
            "generationConfig": {"responseMimeType": "application/json"}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODEL,
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for k in range(4):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=120)); break
        except Exception as ex:
            err = str(ex)
    else:
        return e, "ERR " + err
    log(MODEL, "listen", r, ep="ep20", what="kana_hear", no=e["no"])
    t = r["candidates"][0]["content"]["parts"][0]["text"].strip()
    try: t = json.loads(t)["kana"]
    except Exception: pass
    return e, KK(t)


sel = [e for e in L if not only or e["no"] in only]
res = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
with ThreadPoolExecutor(8) as ex:
    for e, h in ex.map(ask, sel):
        a, b = norm(K[e["id"]]), norm(h)
        r = difflib.SequenceMatcher(None, a, b).ratio()
        head = a[:3] == b[:3]; tail = a[-3:] == b[-3:]
        res[str(e["no"])] = dict(no=e["no"], id=e["id"], text=e["text"], want=kata2hira(K[e["id"]]), heard=h, ratio=round(r, 3), head=head, tail=tail)
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
bad = [v for v in res.values() if v["ratio"] < 0.9 or not v["head"] or not v["tail"]]
print("聞いた", len(sel), "本／合わない", len(bad), "本")
for v in sorted(bad, key=lambda v: v["no"]):
    print(v["id"], v["ratio"], "頭" if not v["head"] else "", "終" if not v["tail"] else "", "｜", v["want"].replace("'", "").replace("_", "").replace("/", ""), "｜", v["heard"])
