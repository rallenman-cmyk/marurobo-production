# 18本目「もしも、AI が人間より賢くなったら？」：引き継ぎ（2026-12-06、5章の下書き v9 を上げた）

## いまの状態
- 台本 v1.0 承認。冒頭〜4章（〜14-03）は MARU-AIIF-v7 まで承認ずみ。
- **折り返し・5章（S15〜S17、15-01〜17-11、23 文）の動く下書きを MARU-AIIF-v8 として上げた。** 動画の 0:00 が本編の 719.23 秒（`assemble.py … --from 719.23 --to 824.4`）。点検表 `点検_v8.md`（関所合格）、版のデータ `review_video/version_v8.json`、`meta/request` を set ずみ。工程の札は「工程:動画レビュー」。ユーザーの確認待ち。
- **v8 のコメント 1 件（17-06「黄色の丸いらない」）を直して MARU-AIIF-v9 を上げた**：17-06 と 17-03 の黄色の輪をやめた（2D だけ。描き直しなし）。点検表 `点検_v9.md`（関所合格）、`review_video/version_v9.json`、修正対応表 `review_video/fr_v8_v9.json`（fixreports MARU-AIIF-v8-v9-20261206T1440）、meta/request を set ずみ。ユーザーの確認待ち。
- 決まったこと：15-01 からの BGM は夕方の曲 F（朝の曲は作らない。19 秒目から入れる）。17-05「ぴたっ」は Whisper が「きたっ」と書くが、このまま上げて耳で聞く（ユーザーの選択）。

## 次にすること
1. v9 のコメントを直す（コメントは動画レビューの `comments`、version_id＝MARU-AIIF-v9）。直したら修正対応表（fixreports）も書く。17-05「ぴたっ」のコメントがあれば、言葉を替える案を質問の画面で出す。
2. 承認されたら 6章（S18〜、18-01「では、その日は、いつ来るのか。」824.57 秒〜。舞台 D のまま）。

## 5章で作った物（くわしくは 絵コンテ_v2.md の S15〜S17 と最後の節）
- 部屋 A：左のかべに扉（15-03 で外へ開き、朝の光）、15-01 で明るさがもどる（plan18 の T_BACK0/1・A_DOOR_*）。
- 舞台 D＝朝の原っぱ（scenes18.py の d_field・d_sky）：B と同じ所・塔 2〜7 本・台・黒い箱。20 万体などは出さない。
- ドミノ 30 枚（dominoes()）：たおれ方は plan18.dom_sim（次の板の背中より前へ行けない計算）。板の絵は anim/dom_icons.py（`python3 anim/dom_icons.py $MARU_WORK/stage/tex18` で作ってから描く。2D の丸い札も同じ絵）。
- 2D（overlays18.py）：dombadge・quote・trip（電車の絵）・smooth（なめらか／つまずき）・「◀◀」。

## 作業場所の作り直し（新しいセッション）
- Blender 4.3.2・字（NotoSansCJKjp-Bold/Black を 700Bold・900Black に置き、NotoSansJP_700Bold.ttf などの名前でも写す）・VOICEVOX（voicevox_up.sh → voicevox_maru.py。tts_text.json・tweak.json を stage/voice/tobari に写す。101 番は終わりに無音を足して 3.351 秒）・BGM は動画レビューの asset（`handoff_4章まで.md`。中身は mp3 なので `-c:a copy -f mp3`）・faster-whisper・pykakasi。
- 描く：`bash anim/render_all.sh <blender> $MARU_WORK/rd1 <カット…>`（5章の 23 カットで約 40 分）。

## 点検の道具（5章で使った）
tag_overlap_check.py・cover_check.py・hitcheck.py <カット> maru dom0,…,dom29（動く板を相手に）・maru_gap.py <カット> dom_body0（押す所のすき間）・camcheck.py・camdist.py・MARU_PLANONLY=1・line_sheet.py・flash_check.py・sub_hear.py（HEAR_FROM/HEAR_TO）・listen_mix_whisper.py・subs_sync_check.py・pre_upload_gate.py。
