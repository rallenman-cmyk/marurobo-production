# 18本目「もしも、AI が人間より賢くなったら？」：引き継ぎ（2026-12-06、6章の下書き v10 を上げた）

## いまの状態
- 台本 v1.0 承認。冒頭〜5章（〜17-11）は承認ずみ（5章は MARU-AIIF-v9）。
- **6章（S18〜S19、18-01〜19-13、25 文）の動く下書きを MARU-AIIF-v10 として上げた。** 動画の 0:00 が本編の 824.45 秒（`assemble.py … --from 824.45 --to 961.1`）。点検表 `点検_v10.md`（関所合格）、版のデータ `review_video/version_v10.json`、`meta/request` を set ずみ。工程の札は「工程:動画レビュー」。ユーザーの確認待ち。
- 次：v10 のコメントを直す（動画レビューの `comments`、version_id＝MARU-AIIF-v10。直したら修正対応表 fixreports も書く）。承認されたら 7章（S20〜S22、20-01「さて、筋書きにもどると……。」961.25 秒〜）。

## PC の本番描画（ユーザー「パソコンでの描写も並行して依頼しておいて」→ 質問の画面で「冒頭〜6章まで全部」）
- 依頼 `20261206-225535-ep18_v1`（全部描き・183 カット・27,447 コマ・--order 18）。🖥PC描画の係に知らせた。終わりの知らせは係から来る（自分で見回らない）。受け取りは Google ドライブ `marurobo_render/ep18_v1`（`scripts/drive_watch.py`）。
- 一式は `pc_kit/`（`python3 pc_kit/gen_ps1.py ep18_v1` で手順 → `bash pc_kit/make_kit.sh <出力> $MARU_WORK` で zip。zip を広げた形で 4 つの舞台のカットを試しに描いて通った）。
- 本物の体の直し（荷台のふちを隠す keep_hidden）を 20本目から写した。**本物の体で、物をくわえる・運ぶ所（本・ドミノの 3 枚目）を最初に見る**（こちらの代わりの体では分からない。SKILL 20本目）。
- **2026-12-08 描き終わり（789 分・止まった所なし）。ドライブから 360 本（＋記録 183 本）を受け取り、全部 1920×1080・コマ数が合うのを確かめた（drive_watch.py ep18_v1:360。作業場所の pcdl/dl_pc/ep18_v1）。** 本物の体で、本を運ぶ所（B07f・B08：本は口のあたりで前に出る）・ドミノの 3 枚目をくわえる所（D17c：板は顔の前、めりこみは見えない）・暗い場面の頭の上（C11b・C11c ほか 10 カット：荷台のふちは出ない）を見た。
- 本番の通しを組むには、18本目の assemble.py に本番の組み方（MARU_FINAL：PC の絵を 1920×1080 で組む。20本目の assemble.py と anim/pc_frames.py）を写す。全部の章の OK が出てから。
- 6章 v10 にコメントが出て 3D を直したら、そのカットだけ `request.py … --only <カット> --fresh`（同じ版の名前のとき）で頼み直す。

## 6章で作った物（くわしくは 絵コンテ_v2.md の 6章の表と最後の節）
- 舞台 D（朝の原っぱ）の手前に年の物さし（plan18 の RY・RX0・R_YR＝1 年 0.5 m・ryx()）。scenes18.py の g_ruler（帯がのびて出る・目もり・旗 3 本 _pin・「20年」の矢印・橙と青の光の広がり）。帯の物は全部 829.3 秒から出す（5章の絵は変えていない）。
- まるロボ：列の頭 → 帯の左はし（今）→ 2027 の旗の右 0.9 m（M_27）→ 19-05 で 2047 の旗の左（M_47）へ 10 m 歩く。
- 2D（overlays18.py の P4KIND）：sticky18・bus18・survey19・q19・two19・hw19・bars19・paper18、引用 quote。年の札・旗の札は「板を出すカットの間は隠す」「年の札どうしが重なれば右を出さない」。
- カメラは `anim/cam6.py` で数で決めた（板を出すカットは、まるロボの頭が y 345 より下）。試しの絵に札を重ねる道具 `anim/still_ov.py`。
- 字幕：18-11 は 2 行の 1 枚（subs_one.py の PIECES）。読みの表 yomi18.py に「何%」（半角）を足した。

## 作業場所の作り直し（新しいセッション）
- `handoff_5章まで.md` と同じ（Blender 4.3.2・字は github の NotoSansCJKjp-Bold/Black を 700Bold/・900Black/ に、NotoSansJP_700Bold.ttf の名前でも・VOICEVOX（101 番は 3.351 秒）・BGM は動画レビューの asset（`handoff_4章まで.md`）・faster-whisper・pykakasi）。ドミノの絵は `python3 anim/dom_icons.py $MARU_WORK/stage/tex18`。
- 6章の 22 カット＋つなぎの D17l を `render_all.sh` で描くと約 45 分。組むと anim/subs_events*.json が書き換わるので git checkout でもどす。

## 点検の道具（6章で使った）
cam6.py・still_ov.py・hitcheck.py <カット> maru,pin60・camcheck.py・camdist.py・MARU_PLANONLY=1・line_sheet.py（FROM=824.45 FIRST_NO=163 LAST_NO=187）・tag_overlap_check.py・cover_check.py（1.0 倍では頭の点が 0.8 m 上。絵で見る）・flash_check.py・sub_hear.py（HEAR_FROM/HEAR_TO）・subs_sync_check.py（置き場所の表と聞き取りを 824.45 秒ずらした写しで）・listen_mix_whisper.py・pre_upload_gate.py。
