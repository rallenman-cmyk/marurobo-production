# まるロボ：PC で描く速さを比べる（16本目の 3 カットを、いまの設定と軽い設定で 1 秒ずつ描く）
#   使い方：はじめに.txt の 1 行を PowerShell に貼って Enter。20 分ほどで終わる
#   結果：C:\marurobo\marurobo_render\bench_v4（Google ドライブにもコピー）。表は bench_result.csv
#   比べること（v4）：EEVEE 32 に、部屋に回る光の下ごしらえ（光の箱を焼く）と明るさの補正を足したとき、Cycles 12 の明るさに近づくか
param([string]$Blender = "")
$ErrorActionPreference = "Continue"
$kit = Split-Path -Parent $PSScriptRoot
$anim = Join-Path $kit "episodes\ep16_leak\anim"
$env:MARU_REQUIRE_REAL = "1"
$env:TEX16 = Join-Path $anim "tex16"
$root = "C:\marurobo"
if (-not (Test-Path $root)) { $root = Split-Path -Parent $kit }
$out = Join-Path $root "render_bench_v4"
$dst = Join-Path $root "marurobo_render\bench_v4"
$log = Join-Path $root "render_log_bench_v4.txt"
$csv = Join-Path $out "bench_result.csv"
New-Item -ItemType Directory -Force -Path $out, $dst | Out-Null

function Note([string]$m) {
  $line = "{0}  {1}" -f (Get-Date -Format "MM/dd HH:mm"), $m
  Write-Host $line
  Add-Content -Path $log -Value $line -Encoding UTF8 -ErrorAction SilentlyContinue
}

# ---------------------------------------------------------------- Blender 4.3 を探す（16本目の手順と同じ場所）
$blender = $Blender
if (-not $blender -or -not (Test-Path $blender)) { $blender = "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe" }
if (-not (Test-Path $blender)) {
  $c = @(Get-ChildItem $root -Directory -Filter "blender-4.3*" -ErrorAction SilentlyContinue | ForEach-Object { Get-ChildItem $_.FullName -Recurse -Depth 1 -Filter blender.exe -ErrorAction SilentlyContinue }) +
       @(Get-ChildItem "C:\Program Files\Blender Foundation" -Filter blender.exe -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.FullName -match "4\.3" }) | Select-Object -First 1
  if ($c) { $blender = $c.FullName }
}
if (-not (Test-Path $blender)) { Note "Blender 4.3 が見つかりません。いつもの 16本目の 1 行を一度走らせて Blender を用意してから、もう一度貼ってください"; exit 1 }

# 本物のまるロボ（story.blend）の場所を 1 回だけ探す（「探す時間」を比べるため、最初の組だけは探させる）
$story = Get-ChildItem $root -Recurse -Filter story.blend -ErrorAction SilentlyContinue | Where-Object { $_.FullName -match "bt_production_v1" } | Select-Object -First 1
if (-not $story) { $story = Get-ChildItem $root -Recurse -Filter story.blend -ErrorAction SilentlyContinue | Select-Object -First 1 }
if (-not $story) { Note "本物のまるロボ（story.blend）が C:\marurobo の中に見つかりません。いつもの素材（marurobo_assets.zip）を展開してから、もう一度貼ってください"; exit 1 }

# ほかの描画が動いている間は待つ（同じグラフィックボードを取り合うと、測った時間が正しくならない）
Add-Type -Namespace Maru -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
[void][Maru.Power]::SetThreadExecutionState([uint32]2147483649)
$waited = $false
while ($true) {
  $busy = @(Get-CimInstance Win32_Process -Filter "Name='blender.exe'" -ErrorAction SilentlyContinue)
  if ($busy.Count -eq 0) { break }
  if (-not $waited) { Note "ほかの描画が動いています。終わるのを待ってから測ります（このままで大丈夫です）"; $waited = $true }
  Start-Sleep -Seconds 120
}

function Q([string]$s) { if ($s -match '\s') { return '"' + $s + '"' }; return $s }

# 1 回分を描かせる（窓は出さない）。$findStory が真なら、story.blend を Blender に探させる
function Start-One([string]$clip, [string]$tag, [int]$samples, [int]$w, [int]$h, [string]$noise, [bool]$findStory, [string]$engine = "", [string]$extra = "") {
  $od = Join-Path $out $tag
  New-Item -ItemType Directory -Force -Path $od | Out-Null
  if ($findStory) { Remove-Item Env:\MARU_BLEND -ErrorAction SilentlyContinue } else { $env:MARU_BLEND = $story.FullName }
  if ($noise) { $env:MARU_NOISE = $noise } else { Remove-Item Env:\MARU_NOISE -ErrorAction SilentlyContinue }
  if ($engine) { $env:MARU_ENGINE = $engine } else { Remove-Item Env:\MARU_ENGINE -ErrorAction SilentlyContinue }
  foreach ($k in "MARU_EEVEE_PROBE", "MARU_PROBE_RES", "MARU_PROBE_BOUNCES", "MARU_PROBE_SAMPLES", "MARU_EXPOSURE") { Remove-Item ("Env:\" + $k) -ErrorAction SilentlyContinue }
  foreach ($kv in ($extra -split ";")) { if ($kv -match "^(\w+)=(.+)$") { Set-Item ("Env:\" + $Matches[1]) $Matches[2] } }
  $al = @("-b", "--factory-startup", "--python-exit-code", "1", "--python", (Q (Join-Path $anim "scenes.py")), "--", $clip, (Q $od),
          "--samples", "$samples", "--res", "$w", "$h", "--frames", "24", "47", "--gpu", "--video", "--fast")
  $bl = Join-Path $od ("{0}_blender.txt" -f $clip)
  $p = Start-Process -FilePath $blender -ArgumentList $al -RedirectStandardOutput $bl -RedirectStandardError (Join-Path $od ("{0}_err.txt" -f $clip)) -WindowStyle Hidden -PassThru
  return @{ p = $p; clip = $clip; tag = $tag; bl = $bl; t0 = (Get-Date); samples = $samples; res = "${w}x${h}"; noise = $noise; find = $findStory; par = 1; engine = $(if ($engine) { $engine } else { "cycles" }) }
}

# Blender の記録から、24 コマを描いた時間の合計（秒）とグラフィックボードの名前を読む
function Read-Log($r) {
  $sum = 0.0; $n = 0; $dev = ""
  foreach ($ln in (Get-Content $r.bl -Encoding UTF8 -ErrorAction SilentlyContinue)) {
    if ($ln -match '^Time: (?:(\d+):)?(\d+):(\d+\.\d+)') { $hh = 0; if ($Matches[1]) { $hh = [int]$Matches[1] }; $sum += $hh * 3600 + [int]$Matches[2] * 60 + [double]$Matches[3]; $n++ }
    if ($ln -match '^DEVICE (\S+)') { $dev = $Matches[1] }
  }
  return @{ sum = $sum; n = $n; dev = $dev }
}

function Finish($r, [int]$par) {
  $r.p.WaitForExit()
  $wall = ((Get-Date) - $r.t0).TotalSeconds
  $L = Read-Log $r
  $mp4 = Join-Path (Join-Path $out $r.tag) ("{0}_0024-0047.mp4" -f $r.clip)
  $ok = (Test-Path $mp4) -and ($L.n -ge 24)
  $per = 0.0; if ($L.n -gt 0) { $per = $L.sum / $L.n }
  $row = '{0},{1},{2},{3},{4},{5},{6},{7:F1},{8:F2},{9:F1},{10},{11}' -f $r.tag, $r.clip, $r.samples, $r.res, $r.noise, $r.find, $par, $wall, $per, ($wall - $L.sum), $(if ($ok) { "ok" } else { "NG" }), $r.engine
  Add-Content -Path $csv -Value $row -Encoding UTF8
  if ($ok) { Copy-Item $mp4 (Join-Path $dst ("{0}_{1}.mp4" -f $r.tag, $r.clip)) -Force }
  Copy-Item $r.bl (Join-Path $dst ("{0}_{1}_blender.txt" -f $r.tag, $r.clip)) -Force -ErrorAction SilentlyContinue
  Note ("{0} {1}：{2:F0} 秒（1 コマ {3:F1} 秒、起動と組み立て {4:F0} 秒）{5} {6}" -f $r.tag, $r.clip, $wall, $per, ($wall - $L.sum), $L.dev, $(if ($ok) { "" } else { "★止まりました" }))
}

$clips = @("A02", "B06b", "N12")
# 組：名前・細かさ・幅・高さ・ざらつきの幅・story.blend を探させるか
$sets = @(
  @("s12", 12, 1920, 1080, "", $false, "", ""),
  @("e32", 32, 1920, 1080, "", $false, "eevee", ""),
  @("e32p", 32, 1920, 1080, "", $false, "eevee", "MARU_EEVEE_PROBE=1;MARU_PROBE_RES=24,24,10;MARU_PROBE_BOUNCES=3;MARU_PROBE_SAMPLES=128"),
  @("e32p_ex4", 32, 1920, 1080, "", $false, "eevee", "MARU_EEVEE_PROBE=1;MARU_PROBE_RES=24,24,10;MARU_PROBE_BOUNCES=3;MARU_PROBE_SAMPLES=128;MARU_EXPOSURE=0.4"),
  @("e32p_ex8", 32, 1920, 1080, "", $false, "eevee", "MARU_EEVEE_PROBE=1;MARU_PROBE_RES=24,24,10;MARU_PROBE_BOUNCES=3;MARU_PROBE_SAMPLES=128;MARU_EXPOSURE=0.8")
)
Set-Content -Path $csv -Value "set,clip,samples,res,noise,find_story,parallel,wall_s,render_per_frame_s,startup_s,result,engine" -Encoding UTF8
Note ("はじめます（v4・EEVEE の明るさ合わせ）：3 カット × {0} 組を 1 本ずつ。Blender：{1}" -f $sets.Count, $blender)
$tAll = Get-Date
foreach ($s in $sets) { foreach ($c in $clips) { Finish (Start-One $c $s[0] $s[1] $s[2] $s[3] $s[4] $s[5] $s[6] $s[7]) 1 } }
Copy-Item $csv $dst -Force
Copy-Item $log $dst -Force -ErrorAction SilentlyContinue
$g = @(Get-PSDrive -PSProvider FileSystem | ForEach-Object { $_.Root }) + @($env:USERPROFILE) | ForEach-Object { foreach ($nm in "マイドライブ", "My Drive") { Join-Path $_ $nm } } | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($g) { $gd = Join-Path $g "marurobo_render"; New-Item -ItemType Directory -Force -Path $gd | Out-Null; Copy-Item $dst $gd -Recurse -Force; Note ("Google ドライブ（{0}\bench_v4）にコピーしました" -f $gd) }
[void][Maru.Power]::SetThreadExecutionState([uint32]2147483648)
Note ("ぜんぶ終わりました（{0:F0} 分）。チャットで知らせてください" -f ((Get-Date) - $tAll).TotalMinutes)
