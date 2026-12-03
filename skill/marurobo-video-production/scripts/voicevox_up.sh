#!/bin/bash
# VOICEVOX のエンジンを、この作業場所（クラウドの container）で動かす（2026-11-29。声を Gemini から無料の VOICEVOX 夜語トバリに変えた）
#   container は片づけられると消えるので、声を作る前に毎回これを動かす。2 回目からは何もしない
#   docker の本体（dockerd）が止まっていれば起こし、エンジンの image（約 2GB）を取ってきて、localhost:50021 で待つ
set -e
if curl -s -m 3 localhost:50021/version >/dev/null; then echo "エンジンはもう動いている"; exit 0; fi
if ! docker info >/dev/null 2>&1; then
  (dockerd >/tmp/dockerd.log 2>&1 &)
  for i in $(seq 1 30); do docker info >/dev/null 2>&1 && break; sleep 1; done
fi
docker image inspect voicevox/voicevox_engine:cpu-latest >/dev/null 2>&1 || { docker pull voicevox/voicevox_engine:cpu-latest || { docker pull mirror.gcr.io/voicevox/voicevox_engine:cpu-latest && docker tag mirror.gcr.io/voicevox/voicevox_engine:cpu-latest voicevox/voicevox_engine:cpu-latest; }; }   # 2026-12-03：docker.io が 429（取りすぎ）で止まった → mirror.gcr.io から取る
docker run -d --rm --name voicevox -p 50021:50021 voicevox/voicevox_engine:cpu-latest >/dev/null
for i in $(seq 1 60); do curl -s -m 3 localhost:50021/version && echo " で動いた" && exit 0; sleep 3; done
echo "エンジンが起きない（docker logs voicevox を見る）"; exit 1
