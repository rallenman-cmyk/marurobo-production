# 声の聞き取り（書き起こし）を Whisper でする（2026-12-05 ユーザー「聞き取りは今後ウィスパーでやって」。Gemini の前払いが 402 でなくなった）
#   faster-whisper（large-v3・CPU・int8）。型番は作業場所の HF_HOME（無ければ <MARU_WORK>/../whisper/hf）に置く（約 3GB。初回に取ってくる）
#   使い方（部品）：import whisper_hear as WH; WH.hear(x, sr) → ひらがなの書き起こし（漢字・カタカナ・数字は pykakasi でかなに直す）
#   使い方（1 つの音のファイル）：python3 whisper_hear.py <音.wav> …   → ファイルごとに「ひらがな ｜ 書き起こし」
#   av（PyAV）の版の合わない所を通らないよう、音は ffmpeg で 16 kHz の数の並びにして渡す
import os, sys, subprocess, re
import numpy as np

_M = [None]


def model():
    if _M[0] is None:
        hf = os.environ.get("HF_HOME") or os.path.join(os.environ.get("MARU_WORK", "."), "..", "whisper", "hf")
        os.environ["HF_HOME"] = hf
        from faster_whisper import WhisperModel
        _M[0] = WhisperModel(os.environ.get("WHISPER_MODEL", "large-v3"), device="cpu", compute_type="int8")
    return _M[0]


def to16k(x, sr):
    """int16 か float の音（1 本）→ 16 kHz の float32"""
    x = np.asarray(x)
    if x.dtype != np.float32: x = x.astype(np.float32) / (32768.0 if np.abs(x).max() > 2 else 1.0)
    if sr == 16000: return x
    n = int(round(len(x) * 16000 / sr))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def load(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32)


def text(x, sr=16000, prompt=None):
    """書き起こし（漢字まじり）"""
    a = to16k(x, sr)
    segs, _ = model().transcribe(a, language="ja", beam_size=5, condition_on_previous_text=False, initial_prompt=prompt, vad_filter=False)
    return "".join(s.text for s in segs).strip()


_K = [None]


def kana(s):
    """漢字・カタカナ・数字まじり → ひらがな（数字は読みに直せないので残る）"""
    if _K[0] is None:
        import pykakasi
        _K[0] = pykakasi.kakasi()
    return "".join(x["hira"] for x in _K[0].convert(s))


def hear(x, sr=16000, prompt=None):
    """ひらがなの書き起こし（比べる用）"""
    return kana(text(x, sr, prompt))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        t = text(load(p)); print(os.path.basename(p), "｜", kana(t), "｜", t, flush=True)
