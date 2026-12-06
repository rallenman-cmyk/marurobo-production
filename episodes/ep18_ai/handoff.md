# 18本目「もしも、AI が人間より賢くなったら？」：引き継ぎ（2026-12-06、冒頭〜2章の下書き v3 が承認。次は 3章）

## いまの状態（2026-12-06、v2 を上げた。ユーザーの確認待ち）
- 台本 v1.0 は承認ずみ（218 文・約 20 分半）。台本レビュー `MARU-AIIF-v1_0`。
- 動画レビュー：v1（コメント 9 件）→ **MARU-AIIF-v2 を上げた**（0:00〜7:20＝01-01〜09-11、84 文）。修正対応表 `fixreports/MARU-AIIF-v1-v2-20261206T0050`（控え `review_video/fr_v1_v2.json`・`explain_v1_v2.json`）、点検表 `点検_v2.md`（関所合格）、版のデータ `review_video/version_v2.json`、`meta/request` を set ずみ。工程の札は「工程:動画レビュー」。絵コンテ表は `絵コンテ_v2.md`。
- v2 で直したこと（くわしくは feedback_log「18本目 v2 で直した結果」）：吹き出しの左右／01-04 の「AI → 次のAI → その次のAI → ？」／01-07 の左右の比べ／02-02 を工場の組み立てが速くなる絵に（E02b を描き直し）／速さの札と吹き出しをカットごとに 1 か所（overlays18.py の `_spd_plan`・`_bub_mode`。どこに置いてもまるロボにかかるカットでは出さない）／05-09 のカメラを台の右うしろへ（B05d を描き直し）／08-05a の前／いまの比べ／式・数の札を言い終わって 1 秒残す。
- v2 の結果：8 件は確認、0:03 の吹き出しだけ再修正「上下逆」→ 聞いて「右上が質問、その下が答え」→ **MARU-AIIF-v3 を上げた**（fixreports/MARU-AIIF-v2-v3-20261206T0110・点検_v3.md・version_v3.json。01-01 の 2D だけ変更、音と字幕は v2 と同じ）。
- **冒頭〜2章（01-01〜09-11）は v3 で承認（2026-12-06、ユーザー「承認したので進めて」。9 件とも確認）。**
- **次：3章（台本 v1.0 の「3章 速くなり続ける・中が見えない」＝S10 建つ間かくが短くなる・S11 黒い箱の中へ。7:55〜10:45）の動く下書きを作る。**
  1. `絵コンテ_v2.md` に S10・S11 の表を足す（文ごとに見せる物・動き・カメラ・札・音・まるロボ）。舞台 B（原っぱ・夜）→ C（黒い箱の中）。塔・札・小さなロボの決まりは表の「全体の決まり」と v1〜v3 の直し（札はカットごとに 1 か所・式は言い終わって 1 秒・言う前の約束を絵に使わない）をそのまま守る。
  2. `anim/plan18.py`・`scenes18.py`（CUTS）・`overlays18.py` に S10・S11 を足し、`--camcheck`・`--list` → 試し描き（`--stills`）→ 全部描く → `assemble.py --from <S10 の頭の字幕の切れ目> --to <S11 の終わり>`（SKILL §2.6：章だけの下書きは --from を字幕の切れ目に）。
  3. 点検（点検表 v4 として 3章の分）→ 関所 → 動画レビューに MARU-AIIF-v4（3章の下書き）として上げる。
- 作業場所は消えている前提：Blender 4.3.2・VOICEVOX（`voicevox_up.sh` → 声 218 本を `voicevox_maru.py`。stage/script/script_v2_timed.json は voice/script_v1_0.json の写し、tts_text.json・tweak.json を stage/voice/tobari へ）・字（Noto Sans CJK JP の Bold／Black を stage/av/fonts/700Bold・900Black に置き、札の道具が読む名前 NotoSansJP_700Bold.ttf・NotoSansJP_900Black.ttf で写しかリンク）・BGM（下の asset を mp4 → mp3 に入れ物だけ替えて stage/bgm/bgm_q・f・n.mp3）・faster-whisper と pykakasi（pip）。

## ファイルの場所
- 絵コンテ表 `絵コンテ_v2.md`（最後の 2 つの節「下書き v1 で、この表から変えた所」「v2 で変えた所」を必ず読む）。
- 声 `voice/`（yomi18.py・tweak.json・placement.json）。声の本体は作業場所だけ：消えたら `voicevox_up.sh` → `make_script_json.py` → `voicevox_maru.py`。
- 3D と組み立て `anim/`：札を重ねた絵を組み立てずに見る `ov_preview.py`・札の跳び／まるロボへのかかりを数える `spd_jump_check.py`・plan18.py（時刻・置き場所）・scenes18.py（場面。`--camcheck`・`--list`・`--track`）・overlays18.py（札と 2D の絵）・assemble.py・maru17.py。
- 作業場所（声・描いた絵）は container にしかない（v2 はこのセッションで全部作り直した：声 218 本は v1 と同じ長さ・字は Noto Sans CJK JP を 700Bold／900Black に置き、札の道具が読む名前 NotoSansJP_700Bold.ttf などで写しを作る）。新しいセッションでは声を作り直し（同じ物ができる）、全場面を描き直す（約 2 時間）。
- 描く：`bash anim/render_all.sh <blender> $MARU_WORK/rd1 [場面…]`（480×270・4 サンプル・3 コマおき）。組む：`python3 anim/assemble.py $MARU_WORK/rd1 $MARU_WORK/stage/av/fonts <出力.mp4> --to 439.999`。
- BGM（Lyria。作り直すと別の曲）は動画レビューの asset：Q 051ac4540737e223ccb5b830742deaa8・F 8566179c3f94178de384a607bb5f0ecd・N 1b0a979000480d630db374cbe082a265。大きさは bgm/bgm_bus.py の RMS 0.0062。

## 点検の道具（この回で使った順）
- `anim/tag_overlap_check.py`（札どうし 0）・`anim/cover_check.py`（札がまるロボの体に 0。残るのはアンテナの先だけ）・`anim/hitcheck.py <場面> maru,book`（全場面 0）・`scenes18.py --camcheck`（0）・`MARU_PLANONLY=1`（動きの遅れ）。
- 聞き取りは Whisper（ユーザー決定）：字幕は `anim/sub_hear.py`、通しは `skill/.../scripts/listen_mix_whisper.py`（混ぜた音を文ごとに聞く。この回で作った）。
- 文ごとの 3 枚 `anim/line_sheet.py`、一瞬の絵 `flash_check.py`、関所 `pre_upload_gate.py`。

## この版で分かったこと（決まりにも書いた）
- 確認役に 3 枚の表を見せると、0.9 秒の動き（塔が建つ）を「ない」と言う → つなげた動画で確かめてから直す。
- `maru17.py` の運ぶ物（follow）は、場面の 2 秒前からしか計算しない穴があった（本が置き場に残った）→ 直した。ほかの回の maru17.py にも同じ穴がある（SKILL.md に書いた）。
- 速さの札は、まるロボをよける先を 6 つ持ち、画面の中に収める。言葉の 0.1 秒前に出す絵は、0.35 秒以内に場面が変わるなら変わり目に合わせる（overlays18.py）。
- まるロボの動きの遅れが 3 つ残る（向き直り約 1 秒：193.7・211.4・294.9 秒）。絵では目立たなかったが、本番の前にもう一度見る。
