# 11本目（飛行機のトイレ）の効果音：20本目の sfx.py を写して、この回の音を足した（下の make11）。20本目の説明：19本目の sfx.py（17本目から）を写して、この回の音を足した（下の make20）。
# 17本目（カード）の効果音。16本目の sfx.py を写して、この回の音を足した（下の make17）。16本目の説明：9本目の sfx.py を写して、この回の音を足した（下の make16）。9本目の説明：7本目の sfx.py を写して、この回の音を足した。6本目の sfx.py（3〜6本目の step・jump・land・pi・pop・whoosh・click・snap・motor など）に、この回の音を足す
#   clank：くしに乗り上げる・ふたを外す（ガチッ）／snap：くしの歯の先が折れる（ポキッ）／roll：ボールが転がる（ころころ）／
#   stop：エスカレーターが止まる（うなりが下がって静かになる）／click：ボタン（カチッ）／thunk：ガクンと止まる（想像の場面）
#   決まり（SKILL §6）：絵の動き 1 つに音 1 つ。同じ動きに 3D の音と札の音を重ねない。足音は小さく（0.05）
import os, importlib.util
import numpy as np
_sp = importlib.util.spec_from_file_location("sfx_ep06", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ep06_haizen", "anim", "sfx.py"))
S6 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(S6)
S3 = S6.S3
_t, _n, _mx = S3._tone, S3._noise, S3._mx


def make16(kind, sr):
    """16本目で足した音。None ならほかへ"""
    if kind == "chime":     # メールの通知（ピロン）
        return S6.make("piron", sr)
    if kind == "tap":       # 頭でスマホをちょんと押す（ぽち）
        return 0.22 * _mx(_n(0.02, sr, 800, 4000, a=0.0003, d=0.008), 0.5 * _t(1300, 1250, 0.04, sr, a=0.0003, d=0.015))
    if kind == "thud":      # 箱が地面に置かれる（とすっ）
        return 0.34 * _mx(_n(0.08, sr, 80, 900, a=0.001, d=0.05), 0.6 * _t(120, 90, 0.12, sr, a=0.001, d=0.06))
    if kind == "creak":     # 木の扉がゆっくりきしむ（ギィィ…）。v1 のユーザー「ドアが開く SE おかしい・変えたい」→ 選んだのは「木の扉がゆっくりきしむ」
        #   計算で作った音は「蒸気」「光線銃」に聞こえたので、作曲の AI（Lyria）に効果音として作らせ、聞き取りで 5 点の所を切り出した
        #   （<作業>/stage/sfx/door_creak.wav。作り方は episodes/ep16_leak/README.md の「効果音」）
        import wave as _w
        p_ = os.path.join(os.environ.get("MARU_WORK", ""), "stage", "sfx", "door_creak.wav")
        with _w.open(p_) as f_: y = np.frombuffer(f_.readframes(f_.getnframes()), np.int16).astype(np.float32) / 32768; r_ = f_.getframerate()
        if r_ != sr: y = np.interp(np.arange(int(len(y) * sr / r_)) * r_ / sr, np.arange(len(y)), y).astype(np.float32)
        return (0.9 * y / (np.abs(y).max() + 1e-9)).astype(np.float32)
    if kind == "crackle":   # 錠にひびが入る（ピシッ、ピシッ）
        x = np.zeros(int(0.5 * sr))
        for i, d0 in enumerate((0.0, 0.18, 0.31)):
            c = _mx(_n(0.03, sr, 2500, 9000, a=0.0002, d=0.008), 0.4 * _t(3200 - 400 * i, 2800, 0.03, sr, a=0.0002, d=0.01))
            j = int(d0 * sr); x[j:j + len(c)] += c[:len(x) - j]
        return (0.3 * x).astype(np.float32)
    if kind == "door_shut": # 扉が閉まる（パタン）
        return 0.36 * _mx(_n(0.1, sr, 100, 1800, a=0.0005, d=0.06), 0.7 * _t(150, 110, 0.15, sr, a=0.0005, d=0.08))
    if kind == "push":      # 体で門を押す（ぐっ）：低くこもった短い音
        return 0.25 * _mx(_n(0.18, sr, 60, 500, a=0.03, d=0.1), 0.4 * _t(90, 80, 0.2, sr, a=0.03, d=0.1))
    if kind == "thump":     # 門に体当たり（ドン）
        return 0.45 * _mx(_n(0.15, sr, 50, 1200, a=0.0008, d=0.09), 0.9 * _t(75, 50, 0.3, sr, a=0.0008, d=0.16))
    if kind == "boing":     # はね返る（ぽよん）
        n = int(0.35 * sr); tt = np.arange(n) / sr; f = 300 + 250 * np.exp(-tt / 0.06) * np.cos(2 * np.pi * 9 * tt)
        return (0.2 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt / 0.15)).astype(np.float32)
    if kind == "swish":     # 影がすっと動く（息のような短い風の音）
        n = int(0.45 * sr); tt = np.arange(n) / sr
        return (0.2 * _n(0.45, sr, 500, 3500, a=0.15, d=0.25)[:n] * np.sin(np.pi * tt / 0.45)).astype(np.float32)
    if kind == "jingle":    # 鍵（ちゃり）：高い金属の音を 3 つ
        x = np.zeros(int(0.35 * sr))
        for i, f0 in enumerate((3300, 4100, 3700)):
            c = 0.5 * _t(f0, f0, 0.15, sr, a=0.0003, d=0.06); j = int(i * 0.07 * sr); x[j:j + len(c)] += c[:len(x) - j]
        return (0.22 * x).astype(np.float32)
    if kind == "typing":    # キーボードを速く打つ（カタカタ。2 秒）
        n = int(2.0 * sr); x = np.zeros(n); rng = np.random.default_rng(16)
        for i in range(22):
            c = _n(0.025, sr, 1200, 6000, a=0.0003, d=0.008) * rng.uniform(0.5, 1.0); j = int((i * 0.09 + rng.uniform(0, 0.03)) * sr)
            x[j:j + len(c)] += c[:n - j]
        return 0.25 * x
    if kind == "paper":     # 紙が重なる（ぱさ）
        return 0.16 * _n(0.18, sr, 1500, 8000, a=0.01, d=0.1)
    if kind == "rewind":    # 時間を巻きもどす（ひゅるるる、高さが下がる）
        n = int(1.0 * sr); tt = np.arange(n) / sr; f = 1600 * (1 - 0.7 * tt) + 120 * np.sin(2 * np.pi * 14 * tt)
        return (0.12 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * tt)).astype(np.float32)
    if kind == "crickets":  # 夜の虫の声（4 秒でつながる輪。ずっと小さく流す）
        n = 4 * sr; tt = np.arange(n) / sr
        g = (np.sin(2 * np.pi * 4.5 * tt) > 0.3) * (np.sin(2 * np.pi * 0.5 * tt) > -0.2)
        return (0.08 * np.sin(2 * np.pi * 4300 * tt) * g + 0.05 * np.sin(2 * np.pi * 3900 * tt) * (np.sin(2 * np.pi * 5.1 * tt + 1) > 0.4)).astype(np.float32)
    return None


def make17(kind, sr):
    """17本目で足した音。None ならほかへ"""
    if kind == "buzz":      # スマホが震える（ブルッ、ブルッ）：低いうなりを 2 回
        n = int(0.7 * sr); tt = np.arange(n) / sr
        g = ((tt % 0.35) < 0.22).astype(np.float32)
        return (0.22 * np.sign(np.sin(2 * np.pi * 150 * tt)) * g * np.exp(-((tt % 0.35)) * 3)).astype(np.float32) * 0.6
    if kind == "slide":     # カードが棚へすべり入る（すっ）
        return 0.14 * _n(0.3, sr, 2000, 7000, a=0.05, d=0.2)
    if kind == "dial":      # ダイヤルを回す（カチカチカチ）
        n = int(1.2 * sr); x = np.zeros(n)
        for i in range(11):
            c = _mx(_n(0.012, sr, 2500, 8000, a=0.0002, d=0.004), 0.4 * _t(3000, 2900, 0.012, sr, a=0.0002, d=0.004)); j = int(i * 0.1 * sr); x[j:j + len(c)] += c[:n - j]
        return 0.22 * x
    if kind == "creak_s":   # 金庫のとびらの小さなきしみ（金属の短い高い音が下がる）
        n = int(0.4 * sr); tt = np.arange(n) / sr; f = 900 - 300 * tt / 0.4
        return (0.06 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * tt / 0.4)).astype(np.float32)
    if kind == "puff":      # 帽子が頭に載る（ぽふ）
        return 0.2 * _mx(_n(0.09, sr, 200, 1500, a=0.002, d=0.05), 0.4 * _t(220, 180, 0.08, sr, a=0.002, d=0.04))
    if kind == "rustle":    # ゴミ箱が倒れて、紙くずが広がる（ガサッ）
        return 0.3 * _mx(_n(0.35, sr, 800, 7000, a=0.005, d=0.25), 0.5 * _n(0.1, sr, 100, 800, a=0.001, d=0.05))
    if kind == "float":     # タイルが浮かぶ（ふわっ）：上がる柔らかい音
        n = int(1.0 * sr); tt = np.arange(n) / sr; f = 400 + 500 * tt
        return (0.1 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * tt)).astype(np.float32)
    if kind == "shimmer":   # 光が集まる（しゅわっ）
        n = int(1.2 * sr); tt = np.arange(n) / sr
        x = sum(np.sin(2 * np.pi * f0 * tt + k) for k, f0 in enumerate((2100, 2650, 3150, 3700)))
        return (0.035 * x * np.sin(np.pi * tt / 1.2) ** 2).astype(np.float32)
    if kind == "buzz_ng":   # まちがい（ブー）
        n = int(0.6 * sr); tt = np.arange(n) / sr
        return (0.16 * np.sign(np.sin(2 * np.pi * 140 * tt)) * np.minimum(1, (0.6 - tt) * 20) * np.minimum(1, tt * 60)).astype(np.float32)
    if kind == "chime_ok":  # 通った（ピンポン）
        return 0.3 * _mx(_t(1320, 1320, 0.25, sr, a=0.002, d=0.2), np.concatenate([np.zeros(int(0.22 * sr)), _t(1050, 1050, 0.4, sr, a=0.002, d=0.3)]))
    if kind == "low_wind":  # 影が出る（ひゅう、低い風）
        n = int(1.6 * sr); tt = np.arange(n) / sr
        return (0.16 * _n(1.6, sr, 150, 900, a=0.5, d=0.8)[:n] * np.sin(np.pi * tt / 1.6)).astype(np.float32)
    if kind == "street":    # 町の小さなざわめき（4 秒の輪。ずっと小さく流す）
        n = 4 * sr; tt = np.arange(n) / sr
        return (_n(4.0, sr, 300, 2000, a=0.0001, d=1e9) * (0.8 + 0.2 * np.sin(2 * np.pi * tt / 4.0))).astype(np.float32)
    if kind == "x_mark":    # × が付く（ペケ：短い下がる 2 音）
        return 0.18 * _mx(_t(700, 680, 0.1, sr, a=0.002, d=0.05), np.concatenate([np.zeros(int(0.11 * sr)), _t(520, 500, 0.14, sr, a=0.002, d=0.08)]))
    if kind == "beep_hmph": # まるロボの「むっ」（低い短い 2 音。maru_sfx にないので足した）
        return 0.16 * _mx(_t(330, 320, 0.09, sr, a=0.003, d=0.03), np.concatenate([np.zeros(int(0.12 * sr)), _t(260, 240, 0.16, sr, a=0.003, d=0.06)]))
    if kind == "rattle":    # 3章：箱の機械が動く（カタカタ）：こもった短い音を 6 つ
        n = int(0.7 * sr); x = np.zeros(n)
        for i in range(6):
            c = _mx(_n(0.04, sr, 250, 2200, a=0.0005, d=0.015), 0.3 * _n(0.015, sr, 2500, 6000, a=0.0003, d=0.006)); j = int(i * 0.11 * sr); x[j:j + len(c)] += c[:n - j]
        return 0.26 * x
    if kind == "slip":      # 3章：札が機械の口から出る・レジに入る（シュッ）
        return 0.12 * _n(0.18, sr, 2500, 8000, a=0.01, d=0.12)
    if kind == "bubu":      # 3章：ブッブー（短いブーを 2 回。長く鳴らさない）
        n = int(0.62 * sr); tt = np.arange(n) / sr
        g = ((tt < 0.16) | ((tt > 0.24) & (tt < 0.58))).astype(np.float32)
        return (0.14 * np.sign(np.sin(2 * np.pi * 150 * tt)) * g).astype(np.float32)
    if kind == "drop":      # 3章：はじかれた札が門の前に落ちる（ぱさ）
        return 0.12 * _n(0.12, sr, 900, 5000, a=0.003, d=0.08)
    if kind == "zoom":      # 3章：光の玉が飛ぶ（ひゅっ）
        n = int(0.5 * sr); tt = np.arange(n) / sr; f = 700 + 1400 * tt / 0.5
        return (0.06 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * tt / 0.5)).astype(np.float32)
    if kind == "thump":     # 3章：金庫のカードが赤く光る（低いドン）
        return 0.3 * _mx(_t(90, 60, 0.4, sr, a=0.003, d=0.3), 0.3 * _n(0.15, sr, 60, 400, a=0.002, d=0.1))
    if kind == "gashan":    # 5章：門の格子が落ちて閉まる（ガシャン）：金属の打つ音に、短い響きと小さなはね返り
        n = int(0.7 * sr); x = np.zeros(n)
        hit = _mx(_n(0.25, sr, 300, 6000, a=0.001, d=0.18), 0.5 * _t(220, 180, 0.4, sr, a=0.001, d=0.3), 0.35 * _t(530, 500, 0.3, sr, a=0.001, d=0.2))
        x[:len(hit)] += hit[:n]
        j = int(0.14 * sr); c = 0.35 * _n(0.08, sr, 800, 5000, a=0.001, d=0.05); x[j:j + len(c)] += c[:n - j]
        return 0.32 * x
    if kind == "pachin":    # 5章：札がはじかれる（パチン）：短く高い打つ音
        return 0.3 * _mx(_n(0.05, sr, 1500, 9000, a=0.0005, d=0.03), 0.4 * _t(1800, 1500, 0.06, sr, a=0.0005, d=0.04))
    if kind == "pipo":      # 5章：設定のスイッチが入る（ピポ）：上がる 2 音
        a_ = _t(880, 880, 0.09, sr, a=0.003, d=0.05); b_ = _t(1320, 1320, 0.12, sr, a=0.003, d=0.08)
        x = np.zeros(int(0.24 * sr)); x[:len(a_)] += a_; j = int(0.1 * sr); x[j:j + len(b_)] += b_[:len(x) - j]
        return 0.12 * x
    if kind == "warn":      # 5章：門の上のランプが赤くなる（ピッ、ピッ：低めの短い 2 音）
        a_ = _t(660, 660, 0.1, sr, a=0.002, d=0.06)
        x = np.zeros(int(0.32 * sr)); x[:len(a_)] += a_; j = int(0.18 * sr); x[j:j + len(a_)] += a_[:len(x) - j]
        return 0.12 * x
    return None


def make20(kind, sr):
    """20本目で足した音（決まり：絵の動き 1 つに音 1 つ。声より小さく）"""
    if kind == "pop_ui":    # 画面の絵が替わる（ポン）
        return S6.make("pop", sr)
    if kind == "twinkle":   # 光の点が浮かぶ（ぽつぽつ）：高く小さな鈴を 5 つ
        out = np.zeros(int(0.9 * sr))
        for k, f0 in enumerate((2093, 2637, 2349, 3136, 2794)):
            y = 0.18 * _t(f0, f0, 0.25, sr, a=0.002, d=0.2); i = int(k * 0.14 * sr); out[i:i + len(y)] += y[:len(out) - i]
        return out
    if kind == "chichi":    # 点がちかちか（チチチ）：とても小さな速いクリック
        out = np.zeros(int(0.9 * sr))
        for k in range(14):
            y = 0.12 * _n(0.012, sr, 3000, 9000, a=0.0002, d=0.006); i = int(k * 0.06 * sr); out[i:i + len(y)] += y[:len(out) - i]
        return out
    if kind == "zoom_in":   # 寄る（すうっ）
        return 0.25 * _mx(_n(0.7, sr, 600, 2500, a=0.25, d=0.35), 0.4 * _t(500, 900, 0.7, sr, a=0.25, d=0.35))
    if kind == "pop_many":  # ぽこぽこ（いくつも出る）
        out = np.zeros(int(0.8 * sr)); y = S6.make("pop", sr)
        for k in range(5):
            i = int(k * 0.13 * sr); g = 0.6 if k else 1.0; out[i:i + len(y)] += g * y[:len(out) - i]
        return out
    if kind == "sink":      # 床に沈む（すうっ、低く下がる）
        return 0.3 * _mx(_t(320, 120, 0.7, sr, a=0.05, d=0.4), 0.4 * _n(0.6, sr, 200, 900, a=0.1, d=0.4))
    if kind == "achi":      # まるロボの「あちっ」（ピピッ！ 高い短い 2 音）
        return 0.3 * np.concatenate([_t(1800, 2200, 0.07, sr, a=0.002, d=0.03), np.zeros(int(0.04 * sr)), _t(2300, 2700, 0.09, sr, a=0.002, d=0.04)])
    if kind == "putsu":     # 線が切れる（ぷつっ）
        return 0.3 * _mx(_n(0.03, sr, 800, 4000, a=0.0003, d=0.015), 0.5 * _t(900, 300, 0.08, sr, a=0.0005, d=0.05))
    if kind == "koto":      # 昔のスイッチを床に置く（コトッ）：ガラスと台の短い当たる音
        return 0.32 * _mx(_n(0.04, sr, 400, 3000, a=0.0004, d=0.02), 0.6 * _t(620, 560, 0.06, sr, a=0.0004, d=0.04), 0.3 * _t(2400, 2300, 0.05, sr, a=0.0003, d=0.03))
    if kind == "koto_many": # コトコト（続けて置く）
        out = np.zeros(int(0.7 * sr)); y = make20("koto", sr)
        for k in range(4):
            i = int(k * 0.15 * sr); out[i:i + len(y)] += 0.7 * y[:len(out) - i]
        return out
    if kind == "ff_koto":   # 早送りのコトコトコト（速く、たくさん）
        out = np.zeros(int(1.2 * sr)); y = make20("koto", sr)
        for k in range(16):
            i = int(k * 0.07 * sr); out[i:i + len(y)] += 0.45 * y[:len(out) - i]
        return out
    if kind == "jaan":      # できあがり（ジャーン）：明るい和音を短く
        return 0.16 * sum(_t(f0, f0, 1.2, sr, a=0.01, d=0.9) for f0 in (523, 659, 784, 1047))
    if kind == "tired":     # へとへと（まるロボのため息の電子音）
        return make("sigh", sr)
    return None




def make11(kind, sr):
    """11本目で足した音。None ならほかへ（決まり：絵の動き 1 つに音 1 つ。声より小さく）"""
    if kind in ("gooo", "gooo_slow"):     # ゴォッ：空気が一気に吸いこまれる太い風の音（0.9 秒。ゆっくりの絵は 2.4 秒で低く）
        dur = 0.9 if kind == "gooo" else 2.4
        n = int(dur * sr); tt = np.arange(n) / sr
        env = np.minimum(1.0, tt / 0.04) * np.exp(-np.maximum(0, tt - 0.12) / (0.35 if kind == "gooo" else 1.0))
        lo, hi = (180, 2400) if kind == "gooo" else (90, 1200)
        x = _n(dur, sr, lo, hi, a=0.005, d=dur * 0.8)[:n] * env + 0.5 * _n(dur, sr, 60, 300, a=0.01, d=dur * 0.7)[:n] * env
        return 0.5 * x / (np.abs(x).max() + 1e-9)
    if kind == "kakon":                   # 底のふたのカコッ（金属の短い音）
        return 0.3 * _mx(_n(0.05, sr, 700, 5000, a=0.0004, d=0.02), 0.6 * _t(820, 760, 0.12, sr, a=0.0004, d=0.06))
    if kind == "choro":                   # 水のちょろっ（小さな泡の音の集まり）
        n = int(0.7 * sr); x = np.zeros(n); rnd = np.random.default_rng(11)
        for i in range(10):
            f0 = rnd.uniform(900, 1800); c = _t(f0, f0 * 1.4, 0.04, sr, a=0.002, d=0.02); j = int(rnd.uniform(0, 0.6) * sr); x[j:j + len(c)] += c[:n - j] * rnd.uniform(0.4, 1.0)
        return 0.18 * x / (np.abs(x).max() + 1e-9) + 0.04 * _n(0.7, sr, 2000, 6000, a=0.05, d=0.4)[:n]
    if kind == "bonk":                    # 天井に頭をこつん
        return 0.3 * _mx(_n(0.04, sr, 500, 3000, a=0.0003, d=0.015), 0.6 * _t(520, 440, 0.12, sr, a=0.0003, d=0.06))
    if kind == "flush_home":              # 家のトイレのザーッ（水の流れ。長め・やわらかく）
        n = int(1.6 * sr); tt = np.arange(n) / sr; env = np.minimum(1, tt / 0.15) * np.minimum(1, (1.6 - tt) / 0.6)
        return 0.3 * _n(1.6, sr, 300, 4500, a=0.05, d=1.4)[:n] * env
    if kind == "byun":                    # ビュンッ（速く通りすぎる）
        n = int(0.5 * sr); tt = np.arange(n) / sr; f = 2200 * np.exp(-tt * 5) + 300
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 6) * 0.4 + _n(0.5, sr, 1500, 8000, a=0.01, d=0.25)[:n] * np.exp(-tt * 5)
        return 0.45 * x / (np.abs(x).max() + 1e-9)
    if kind == "pshu":                    # 3章 14-06：風船の口から空気が出る（プシュー。高さが下がる息の音 1.3 秒）
        n = int(1.3 * sr); tt = np.arange(n) / sr; env = np.minimum(1, tt / 0.05) * np.exp(-tt / 0.7)
        x = _n(1.3, sr, 1500, 7000, a=0.02, d=1.1)[:n] * env + 0.3 * np.sin(2 * np.pi * np.cumsum(500 * np.exp(-tt * 1.2) + 150) / sr) * env
        return 0.35 * x / (np.abs(x).max() + 1e-9)
    if kind == "koron":                   # タンクの底に着く「ころん」（やわらかく低め）
        return 0.3 * _mx(_n(0.06, sr, 200, 1500, a=0.001, d=0.03), 0.6 * _t(380, 300, 0.16, sr, a=0.001, d=0.08))
    return None


def make(kind, sr=48000):
    x = make11(kind, sr)
    if x is not None: return x
    x = make20(kind, sr)
    if x is not None: return x
    x = make17(kind, sr)
    if x is not None: return x
    x = make16(kind, sr)
    if x is not None: return x
    if kind.startswith("beep_") or kind in ("sigh", "ding"):      # まるロボの電子音（全部の回で共通の maru_sfx）
        import maru_sfx
        y = maru_sfx.make(kind, 1.0, sr)
        if y is not None: return y
    if kind == "key":       # カタッ（低めのこもった音と、短い高い音）
        return 0.32 * _mx(_n(0.05, sr, 300, 2500, a=0.0005, d=0.02), 0.5 * _n(0.02, sr, 3000, 9000, a=0.0003, d=0.008))
    if kind == "tick":      # 受信機のカチッ（金属の短い音）
        return 0.28 * _mx(_n(0.03, sr, 1800, 7000, a=0.0003, d=0.01), 0.4 * _t(2600, 2500, 0.03, sr, a=0.0003, d=0.015))
    if kind == "clack":     # 棒が紙を打つ（パチッ）
        return 0.3 * _mx(_n(0.04, sr, 900, 6000, a=0.0003, d=0.012), 0.4 * _t(1400, 1200, 0.05, sr, a=0.0005, d=0.02))
    if kind == "clank":     # 棒どうしがぶつかる（ガチッ）
        return 0.34 * _mx(_n(0.08, sr, 500, 5000, a=0.0005, d=0.04), 0.6 * _t(900, 820, 0.18, sr, a=0.0005, d=0.1))
    if kind == "snap":      # ポキッ（短く高い）
        return 0.3 * _mx(_n(0.03, sr, 2500, 9000, a=0.0002, d=0.008), 0.5 * _t(2200, 1800, 0.04, sr, a=0.0002, d=0.015))
    if kind == "roll":      # ころころ（小さな音が続く）
        n = int(1.0 * sr); x = np.zeros(n)
        for i in range(9):
            c = _n(0.03, sr, 400, 2200, a=0.001, d=0.012) * (0.6 + 0.4 * (i % 2)); j = int(i * 0.11 * sr); x[j:j + len(c)] += c[:n - j]
        return 0.22 * x * np.linspace(1, 0.6, n)
    if kind == "stop":      # 低いうなりが下がって消える
        n = int(0.9 * sr); tt = np.arange(n) / sr; f = 95 - 40 * tt / 0.9
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.linspace(1, 0, n) ** 1.5
        return 0.25 * (x + 0.3 * _n(0.9, sr, 60, 400, a=0.01, d=0.8)[:n])
    if kind == "start":     # 動き出す（静かな所から低いうなりが上がる。stop の逆）
        n = int(0.9 * sr); tt = np.arange(n) / sr; f = 55 + 40 * tt / 0.9
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.linspace(0, 1, n) ** 1.5
        return 0.25 * (x + 0.3 * _n(0.9, sr, 60, 400, a=0.8, d=1e9)[:n] * np.linspace(0, 1, n))
    if kind == "hum":       # エスカレーターの低いうなり（2 秒でつながる輪。ずっと流す床の音）
        n = 2 * sr; tt = np.arange(n) / sr
        x = np.sin(2 * np.pi * 95 * tt) + 0.5 * np.sin(2 * np.pi * 190 * tt) + 0.25 * np.sin(2 * np.pi * 285 * tt)
        return (x / 1.75 + 0.35 * _n(2.0, sr, 80, 600, a=0.0001, d=1e9)).astype(np.float32)
    if kind == "murmur":    # 駅のざわめき（人の声のような帯の雑音。ゆっくり大きさが揺れる。4 秒でつながる輪）
        n = 4 * sr; tt = np.arange(n) / sr
        x = _n(4.0, sr, 250, 1800, a=0.0001, d=1e9) * (0.75 + 0.25 * np.sin(2 * np.pi * tt / 4.0)) * (0.85 + 0.15 * np.sin(2 * np.pi * 3 * tt / 4.0))
        return x.astype(np.float32)
    if kind == "katan":     # 段がくしの下へ入る小さな「カタン」（軽い金属の当たる音）
        return 0.26 * _mx(_n(0.05, sr, 400, 3500, a=0.0004, d=0.018), 0.5 * _t(520, 470, 0.08, sr, a=0.0004, d=0.03))
    if kind == "gotton":    # 段が歯車で回る「ゴトン」（低く、ゆっくり）
        return 0.34 * _mx(_n(0.18, sr, 60, 700, a=0.003, d=0.07), 0.8 * _t(85, 60, 0.3, sr, a=0.003, d=0.12))
    if kind == "chain":     # 鎖の音（小さなカチャカチャが続く。1.2 秒）
        n = int(1.2 * sr); x = np.zeros(n)
        for i in range(12):
            c = _n(0.025, sr, 1500, 6000, a=0.0003, d=0.008) * (0.5 + 0.5 * ((i * 7) % 3) / 2); j = int(i * 0.095 * sr); x[j:j + len(c)] += c[:n - j]
        return 0.2 * x * np.sin(np.linspace(0, np.pi, n)) ** 0.5
    if kind == "click":     # ボタン（カチッ）
        return 0.3 * _mx(_n(0.02, sr, 1500, 6000, a=0.0002, d=0.006), 0.4 * _t(1800, 1700, 0.03, sr, a=0.0002, d=0.01))
    if kind == "thunk":     # ガクン（低くて重い）
        return 0.4 * _mx(_n(0.12, sr, 60, 900, a=0.001, d=0.08), 0.7 * _t(70, 45, 0.25, sr, a=0.001, d=0.15))
    return S6.make(kind, sr)
