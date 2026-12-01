# 19本目（メッセージの旅）の BGM を新しく作る（6・9・16・17本目と同じやり方。回ごとに新しい曲）。Gemini の作曲モデル Lyria（lyria-3.5、約 3 分の mp3）
# 使い方：MARU_WORK=<作業フォルダ> python3 make_bgm.py H,J,F   → <作業フォルダ>/stage/bgm/bgm_h.mp3 など
#   H（朝の部屋）：S01〜S03 友だちにスタンプを送る・一瞬で届く・時計が出る。ほのぼの、少し不思議
#   J（スマホの中）：S04〜S07 基板の町で、言葉が数字の粒になり、包みに入る。小さな冒険・好奇心、少しきらきら
#   F（空の旅）：S08 電波に乗って空へ → すぐ着く。わくわく、軽やか
#   U（地面の下へ）：S09 柱の中を下りて、土の中の管の束・ガラスの線。ふしぎ、すっきり
#   G（光の線の中・建物）：S10〜S11 光になって管の中をはね返りながら走る → 機械の棚の間を通りぬける。速い、きらきら
#   A（アプリの会社の建物）：S15〜S17 窓のない大きな建物で、包みが友だちあての箱に入り、札を付けかえて送り出される・中は見えない。落ち着いた、ていねい、少し秘密めいた（こわくない）
#   W（写真の包みの大行列）：S18〜S19 うしろから橙の包みの大群が追いぬいていく・もみくちゃ・分かれ道で 2 本の道に分かれ、行列と空いた道。にぎやか、少しあわただしい、楽しい
#   T（友だちの町・友だちのスマホ）：S20〜S23 友だちの町の携帯の会社の塔から電波で家へ → 友だちのスマホの中でスタンプが開く・写真の包みが番号の順にそろう。着いた、ほっとする、あたたかい、少しわくわく
#   Z（本当の速さ・道のりの地図・まとめ）：S24〜S25 朝の部屋でもう一度送ると一瞬で届く → カメラが高く上がり、日本の地図の上に長い道のりが光る → まとめ。あたたかい、ふり返る、少し感動、明るく終わる
#   R（分かれ道の機械）：S12〜S14 光の道の分かれ道で、箱の機械が札を読んで道を選ぶ・となりへ渡していく・行列で待つ。考える、とことこ、少しじれったい
import os, sys, json, base64, time, urllib.request

COMMON = ("Instrumental background music for a cute, gentle science explainer video for all ages, starring a small round robot. "
          "No vocals. Stays under a narrator: no busy lead melody, soft dynamics, steady groove, loopable, consistent energy from start to end. ")
PROMPTS = {
    "H": COMMON + "A calm sunny morning in a cozy room, a little robot hops on a big smartphone to send a cute sticker to a far-away friend; "
                  "soft electric piano, light glockenspiel, gentle plucked strings with a small curious motif, light brushed drums, warm round bass, "
                  "about 92 BPM, homey, warm and a little wondering, not scary.",
    "J": COMMON + "Tiny adventure inside a smartphone: a miniature robot walks through a circuit-board city of chips while words turn into glowing dots and get packed "
                  "into a little parcel; soft synth arpeggios, twinkling bells, gentle marimba, soft pulsing pad, clean light beat, major key, about 100 BPM, "
                  "curious, sparkly and friendly, a sense of small wonder, never scary.",
    "F": COMMON + "Flying over a town on a sunny day, riding a gentle radio wave: airy strings pad, light flute-like synth, soft whooshing texture, "
                  "bouncy pizzicato, light drums, major key, about 108 BPM, excited, light and adventurous, cartoon-like.",
    "U": COMMON + "Going down inside a tall antenna pole and underground to a bundle of thin glass cables: calm and mysterious but friendly; "
                  "soft mallets, deep warm pad, gentle plucked bass, light ticking percussion, a few soft glassy chimes, major-ish, about 90 BPM, "
                  "curious exploration, cool and clean, never dark or scary.",
    "G": COMMON + "Zooming inside a glowing glass fiber as a beam of light, bouncing off the walls, then gliding past rows of blinking machines in a big building; "
                  "bright synth arpeggios, shimmering pad, light pulsing electronic beat, soft bass, major key, about 112 BPM, "
                  "fast, sparkling and amazed, cartoon-like and friendly.",
    "R": COMMON + "A little robot rides a parcel along glowing roads at night, stopping at junctions where friendly box machines read its address tag and point the way, "
                  "passing it along like a bucket relay, then waiting in a queue; playful staccato marimba and pizzicato, soft synth plucks, gentle ticking clock-like percussion, "
                  "warm bass, major key, about 98 BPM, thinking and step-by-step, slightly impatient but cheerful, never tense or scary.",
    "A": COMMON + "Inside a big windowless building full of tall blinking server racks, a little robot's parcel is sorted into a friend's mailbox, gets a new address tag "
                  "and is sent on; calm and careful, a little mysterious but friendly and safe; soft warm pads, gentle music-box and celesta notes, light clicking percussion, "
                  "soft round bass, major key, about 90 BPM, tidy and reassuring, never dark or scary.",
    "W": COMMON + "A huge cheerful crowd of orange parcels rushes past a little robot on glowing night roads, jostling it around, then splits at a fork into a busy lane "
                  "and an empty lane; bustling and busy but playful; bouncy pizzicato strings, quick marimba, soft brass stabs kept quiet, light shuffling percussion, "
                  "warm bass, major key, about 116 BPM, lively and a little hurried, comic, never tense or scary.",
    "T": COMMON + "Arriving in a friend's town: a little robot's parcel climbs a tall antenna tower, flies on a radio wave into a cozy house, and opens inside the friend's "
                  "smartphone as a cute sticker; then photo pieces arrive one by one and click into place in numbered order; warm and relieved, gently happy; "
                  "soft electric piano, light glockenspiel, plucked strings, gentle claps and light drums, warm round bass, major key, about 100 BPM, "
                  "homecoming and satisfying, a little sparkly, never tense or scary.",
    "Z": COMMON + "Ending of the story: a little robot sends a sticker again and it arrives in a blink; then the camera rises high above a map of Japan where the "
                  "long glowing route of the message lights up; warm, reflective and gently moving, a sense of wonder at something invisible; "
                  "soft piano, warm strings pad, light glockenspiel, gentle pulsing synth, soft light drums, warm bass, major key, about 92 BPM, "
                  "uplifting and calm, bright ending, never sad or scary.",
}


def make(k, out):
    body = {"contents": [{"parts": [{"text": PROMPTS[k]}]}]}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/lyria-3.5:generateContent", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for t in range(4):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=600)); break
        except Exception as e:
            print("retry", k, repr(e)[:160], flush=True); time.sleep(30 * (t + 1))
    else:
        raise SystemExit("失敗 " + k)
    for p in r["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            open(out, "wb").write(base64.b64decode(p["inlineData"]["data"])); print(k, out, os.path.getsize(out), p["inlineData"].get("mimeType")); return
    raise SystemExit("音が返らない " + json.dumps(r)[:300])


if __name__ == "__main__":
    d = os.path.join(os.environ["MARU_WORK"], "stage", "bgm"); os.makedirs(d, exist_ok=True)
    for k in sys.argv[1].split(","):
        make(k, os.path.join(d, "bgm_%s.mp3" % k.lower()))
