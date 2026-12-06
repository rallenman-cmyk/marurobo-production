# 20本目（80 年前の部品でスマホ）の効果音：19本目の sfx.py（17本目から）を写して、この回の音を足した（下の make20）。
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


def make21(kind, sr):
    """21本目で足した音（つぶ）。決まり：絵の動き 1 つに音 1 つ。声より小さく。長い雨の音は 3 秒の 1 つを、場面の側で続けて置く"""
    if kind == "potn":      # つぶが 1 つ落ちる（ぽとん）：小さく高い当たる音
        return 0.25 * _mx(_t(2100, 1500, 0.06, sr, a=0.0005, d=0.03), 0.4 * _n(0.02, sr, 3000, 9000, a=0.0003, d=0.01))
    if kind == "sand_soft": # さらさら（3 秒。頭と終わりはゆっくり）
        y = _n(3.0, sr, 2500, 11000, a=0.4, d=0.8)
        k = np.arange(len(y)) / sr; y = y * (0.75 + 0.25 * np.sin(k * 9.0) * np.sin(k * 2.3))
        return (0.10 * y).astype(np.float32)
    if kind == "sand_heavy": # ざあっ（3 秒。さらさらより低く厚い）
        y = _mx(_n(3.0, sr, 600, 7000, a=0.25, d=0.8), 0.6 * _n(3.0, sr, 2500, 11000, a=0.25, d=0.8))
        return (0.16 * y).astype(np.float32)
    if kind == "suck":      # つぶがゲーム機へ吸いこまれる（しゅううっ：高さが上がって細くなる）
        y = _mx(_n(1.3, sr, 1500, 9000, a=0.2, d=0.3), 0.5 * _t(300, 1400, 1.3, sr, a=0.15, d=0.3))
        return (0.18 * y).astype(np.float32)
    if kind == "stamp":     # 4章：はんこを押す（ぽん）：やわらかく低めの当たる音に、紙の「ぱふ」
        return 0.45 * _mx(_t(260, 170, 0.11, sr, a=0.002, d=0.07), 0.35 * _n(0.06, sr, 800, 4000, a=0.001, d=0.04))
    if kind in ("mel", "bass", "zaza", "tapedon", "band", "same3", "pu"):
        return make21_music(kind, sr)
    if kind == "dosun":     # 1m のサイコロが着く（ドスン）：低く重い当たる音に、つぶの「ざっ」
        return 0.5 * _mx(_t(70, 42, 0.42, sr, a=0.002, d=0.25), 0.5 * _n(0.25, sr, 60, 1200, a=0.002, d=0.15), 0.25 * _n(0.18, sr, 2000, 8000, a=0.004, d=0.1))
    return None


def make(kind, sr=48000):
    x = make21(kind, sr)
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


# ---------------------------------------------------------------- 21本目 7章：昔のゲーム機の 5 人のバンドの音（この回のために作った。本物の曲・音に似せない）
def _sq(freq, dur, sr, duty=0.5, a=0.004, d=0.06, sustain=0.7):
    """四角い波（笛の係）：短い立ち上がりと、終わりの減り"""
    n = int(dur * sr); tt = np.arange(n) / sr
    y = np.where((tt * freq) % 1.0 < duty, 1.0, -1.0)
    env = np.minimum(1.0, tt / max(a, 1e-4)) * np.where(tt < dur - d, sustain + (1 - sustain) * np.exp(-tt * 8), sustain * np.clip((dur - tt) / d, 0, 1))
    return (y * env).astype(np.float32)


def _tri(freq, dur, sr, d=0.05):
    """三角の波（低い音の係）"""
    n = int(dur * sr); tt = np.arange(n) / sr
    y = 2 * np.abs(2 * ((tt * freq) % 1.0) - 1) - 1
    env = np.minimum(1.0, tt / 0.004) * np.clip((dur - tt) / d, 0, 1)
    return (y * env).astype(np.float32)


def _nz(dur, sr, hi=True, seed=0):
    """ザッという雑音（太鼓のような係）。hi：細かい・高い"""
    n = int(dur * sr); rng = np.random.default_rng(seed)
    step = 1 if hi else 8
    y = np.repeat(rng.choice([-1.0, 1.0], size=n // step + 1), step)[:n]
    tt = np.arange(n) / sr
    return (y * np.exp(-tt * (40 if hi else 14))).astype(np.float32)


def _don(sr, f0=150, f1=55, dur=0.22):
    """短い録音の係：低い「ドン」（高さが下がる）"""
    n = int(dur * sr); tt = np.arange(n) / sr; f = f0 + (f1 - f0) * np.minimum(1, tt / 0.12)
    return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 14)).astype(np.float32)


def _hz(m): return 440.0 * 2 ** ((m - 69) / 12.0)


def _put(y, x, t, sr, g=1.0):
    i = int(t * sr); y[i:i + len(x)] += g * x[:max(0, len(y) - i)]


def make21_music(kind, sr):
    if kind == "mel":       # 21-06：メロディの係 2 人（笛 2 本：上の音と、3 度下の音が続けて）
        y = np.zeros(int(0.9 * sr), np.float32)
        _put(y, _sq(_hz(76), 0.32, sr), 0.0, sr, 0.5); _put(y, _sq(_hz(79), 0.4, sr), 0.36, sr, 0.5)
        _put(y, _sq(_hz(72), 0.32, sr, duty=0.25), 0.0, sr, 0.35); _put(y, _sq(_hz(76), 0.4, sr, duty=0.25), 0.36, sr, 0.35)
        return 0.5 * y
    if kind == "bass":      # 21-08：低い音の係（三角の波で 2 音）
        y = np.zeros(int(0.9 * sr), np.float32)
        _put(y, _tri(_hz(43), 0.36, sr), 0.0, sr); _put(y, _tri(_hz(36), 0.45, sr), 0.4, sr)
        return 0.7 * y
    if kind == "zaza":      # 21-09：ザッザッ（雑音を 2 回）
        y = np.zeros(int(0.6 * sr), np.float32)
        _put(y, _nz(0.18, sr, False, 1), 0.0, sr); _put(y, _nz(0.18, sr, False, 2), 0.25, sr)
        return 0.35 * y
    if kind == "tapedon":   # 21-10：短い録音（ドン）
        return 0.8 * _don(sr)
    if kind == "pu":        # 22-08：40 つぶの録音（0.0002 秒）：ごく短い「プッ」
        n = int(0.03 * sr); tt = np.arange(n) / sr
        return (0.6 * np.sin(2 * np.pi * 420 * tt) * np.exp(-tt * 160)).astype(np.float32)
    if kind == "same3":     # 23-04・23-05：クイズの同じ音（上がる 3 つの音「ポ・ピ・パ」。短い四角い波）
        y = np.zeros(int(0.45 * sr), np.float32)
        for j, m in enumerate((67, 74, 79)): _put(y, _sq(_hz(m), 0.11, sr, duty=0.25, d=0.03), 0.1 * j, sr, 0.5)
        return y
    if kind == "band":      # 21-14：5 人の演奏（4 小節・BPM 140。この回のために作った曲）
        beat = 60.0 / 140.0; L = 8 * beat; y = np.zeros(int((L + 0.6) * sr), np.float32)
        mel = [(76, 1), (79, 1), (81, 0.5), (79, 0.5), (76, 1), (74, 1), (72, 0.5), (74, 0.5), (76, 2)]   # (音, 拍)
        t = 0.0
        for m, b in mel:
            _put(y, _sq(_hz(m), b * beat * 0.92, sr), t, sr, 0.30); _put(y, _sq(_hz(m - 4 if m != 74 else m - 3), b * beat * 0.92, sr, duty=0.25), t, sr, 0.18)
            t += b * beat
        for k, m in enumerate((48, 48, 43, 43, 45, 45, 43, 48)):         # 低い音：1 拍ごと
            _put(y, _tri(_hz(m), beat * 0.85, sr), k * beat, sr, 0.55)
        for k in range(16):                                              # ザッ：半拍ごと（裏を強く）
            _put(y, _nz(0.06, sr, True, k), k * beat / 2, sr, 0.10 if k % 2 == 0 else 0.18)
        for k in (0, 4):                                                 # 短い録音：小節の頭にドン
            _put(y, _don(sr), k * beat, sr, 0.55)
        tt = np.arange(len(y)) / sr; y *= np.clip((L + 0.6 - tt) / 0.4, 0, 1)
        return 0.6 * y
    return None
