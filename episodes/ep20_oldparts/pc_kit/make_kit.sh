#!/bin/bash
# PC 用の一式 marurobo_ep20.zip を作る：bash make_kit.sh <出力フォルダ> <作業場所（MARU_WORK。tex20 の絵を取る）>
#   19本目の make_kit.sh を写した（場面の作りは scenes20.py）。20本目は 6本目（kit・core・plan）と 3本目の絵コンテの部品、
#   まるロボの部品（marumotion・maru_real・marurig）、3D の中の絵（stage/tex20 の PNG と json → anim/tex20）、声の時刻（placement・script・phrase_t）を入れる
#   点検：ps_lint・py_compile・py_comment_lint（OK 0）・dup_name_check（plan20.py が 0）を通してから zip にする。控え（*_before_*）と __pycache__ は入れない
#   決まり（SKILL 2026-11-27）：手順（gen_ps1.py）を作ってから、この zip を作る（zip には手順が入る）
set -e
EP=$(cd "$(dirname "$0")/.." && pwd); REPO=$(cd "$EP/../.." && pwd); OUT=$(cd "${1:-.}" && pwd); MW=${2:-$MARU_WORK}
S=$REPO/skill/marurobo-video-production/scripts
python3 $S/ps_lint.py $EP/pc_kit/run_pc_render_ep20.ps1
for f in scenes20 plan20 maru17 timing pc_out; do python3 -m py_compile $EP/anim/$f.py; done
for f in scenes20 plan20 maru17 timing pc_out; do
  r=$(python3 $S/py_comment_lint.py $EP/anim/$f.py 2>&1 | tail -1); echo "py_comment_lint $f.py：$r"
  echo "$r" | grep -q "OK" || { echo "説明書きの中に命令が入っています：$f.py"; exit 1; }
done
r=$(python3 $S/dup_name_check.py $EP/anim/plan20.py 2>&1 | tail -1); echo "dup_name_check plan20.py：$r"
echo "$r" | grep -q "DUPNAME 0" || { echo "plan20.py に同じ名前が 2 回あります"; exit 1; }
for f in run_pc_render_ep20.ps1; do grep -q "ep20_v" $EP/pc_kit/$f || { echo "手順に版の名前がありません"; exit 1; }; done
for f in floor_m.png grid.png pcb.png ph_home.png ph_msg.png ph_photo.png tokyo_map.png machines_top.json machines_top.png yamanote.json rack.png roof.png dots_all.png; do
  test -f $MW/stage/tex20/$f || { echo "tex20 の絵がありません：$MW/stage/tex20/$f"; exit 1; }
done
E6=$REPO/episodes/ep06_haizen/anim
T=$(mktemp -d); K=$T/marurobo_ep20
mkdir -p $K/pc_kit $K/episodes/ep20_oldparts/anim/tex20 $K/episodes/ep20_oldparts/voice $K/episodes/ep06_haizen/anim $K/episodes/ep03_ad/storyboard $K/skill/marurobo-video-production/scripts $K/episodes/ep01_earphone/stage/maru
cp $EP/pc_kit/run_pc_render_ep20.ps1 $EP/pc_kit/README_PC.md $EP/pc_kit/はじめに.txt $K/pc_kit/
cp $EP/pc_kit/はじめに.txt $EP/pc_kit/README_PC.md $K/
for f in scenes20 plan20 maru17 timing pc_out; do cp $EP/anim/$f.py $K/episodes/ep20_oldparts/anim/; done
cp $EP/anim/clips.json $K/episodes/ep20_oldparts/anim/
cp $MW/stage/tex20/*.png $MW/stage/tex20/*.json $K/episodes/ep20_oldparts/anim/tex20/
cp $EP/voice/placement.json $EP/voice/script_v1_0.json $EP/voice/phrase_t.json $EP/voice/pause_fix.json $K/episodes/ep20_oldparts/voice/
cp $E6/kit.py $E6/core.py $E6/plan.py $E6/pc_out.py $K/episodes/ep06_haizen/anim/
cp $REPO/episodes/ep03_ad/storyboard/scenes.py $K/episodes/ep03_ad/storyboard/
cp $S/maru_real.py $S/marumotion.py $S/maru_sfx.py $K/skill/marurobo-video-production/scripts/
cp $REPO/episodes/ep01_earphone/stage/maru/marurig.py $K/episodes/ep01_earphone/stage/maru/
(cd $T && rm -f "$OUT/marurobo_ep20.zip" && python3 -c "
import zipfile,os
z=zipfile.ZipFile('$OUT/marurobo_ep20.zip','w',zipfile.ZIP_DEFLATED)
for r,_,fs in os.walk('marurobo_ep20'):
    for f in fs:
        if '__pycache__' in r or '_before_' in f: continue
        z.write(os.path.join(r,f))
z.close()")
rm -rf $T; ls -la $OUT/marurobo_ep20.zip
