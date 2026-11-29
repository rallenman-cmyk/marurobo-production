# PC の本番描画の設定（scenes.py が描く前に exec する。sc・_argv は呼ぶ側のもの）。3本目の anim/pc_out.py と同じ
#   --gpu   ：グラフィックボードで描く（OPTIX → CUDA → HIP → ONEAPI の順に探す。なければ CPU のまま）
#   --video ：コマを PNG ではなく mp4（H.264・高画質）で書く。名前は <クリップ>_<始め4桁>-<終わり4桁>.mp4（Blender が付ける）
import bpy as _bpy
if "--gpu" in _argv:
    _pr = _bpy.context.preferences.addons["cycles"].preferences
    _got = None
    for _t in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            _pr.compute_device_type = _t; _pr.get_devices()
            _ds = [d for d in _pr.devices if d.type == _t]
            if _ds:
                for d in _pr.devices: d.use = (d.type == _t)
                _got = _t; break
        except Exception:
            pass
    if _got:
        sc.cycles.device = "GPU"
        if _got == "OPTIX": sc.cycles.denoiser = "OPTIX"
    print("DEVICE", _got or "CPU")
if "--video" in _argv:
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"
    sc.render.ffmpeg.codec = "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    sc.render.ffmpeg.ffmpeg_preset = "GOOD"
    sc.render.ffmpeg.audio_codec = "NONE"
# 速さの比べ（bench）だけで使う：MARU_NOISE があれば、ざらつきの許す幅を変える。ふだんは何もしない
import os as _os
if _os.environ.get("MARU_NOISE"):
    sc.cycles.adaptive_threshold = float(_os.environ["MARU_NOISE"])
print("BENCH samples=%d threshold=%.3f persist=%s" % (sc.cycles.samples, sc.cycles.adaptive_threshold, sc.render.use_persistent_data))
# 速さの比べ（bench）だけで使う：MARU_ENGINE=eevee なら、同じ場面を EEVEE（速い描き方）で描く。細かさは --samples のまま
if _os.environ.get("MARU_ENGINE") == "eevee":
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = sc.cycles.samples
    sc.eevee.use_shadows = True
    sc.eevee.use_raytracing = _os.environ.get("MARU_EEVEE_RT") == "1"
    if _os.environ.get("MARU_EEVEE_GI") == "1":
        # 光の跳ね返り（画面の中で近くの物から回る光）を入れる。Cycles の明るさに近づけるため
        sc.eevee.use_raytracing = True
        sc.eevee.use_fast_gi = True
        sc.eevee.fast_gi_method = "GLOBAL_ILLUMINATION"
        sc.eevee.fast_gi_distance = float(_os.environ.get("MARU_GI_DIST", "0"))
        sc.eevee.ray_tracing_options.resolution_scale = "2"
        sc.eevee.ray_tracing_options.trace_max_roughness = 0.5
    if _os.environ.get("MARU_EEVEE_PROBE") == "1":
        # 部屋の中に回る光を、描く前に計算しておく（光の箱＝irradiance volume を、見えている物の範囲に置いて焼く）
        import mathutils as _mu, time as _tm
        _ms = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and max(o.dimensions) < 60]
        _pts = [o.matrix_world @ _mu.Vector(c) for o in _ms for c in o.bound_box]
        _lo = _mu.Vector([min(p[i] for p in _pts) for i in range(3)]); _hi = _mu.Vector([max(p[i] for p in _pts) for i in range(3)])
        _bpy.ops.object.lightprobe_add(type="VOLUME", location=(_lo + _hi) / 2)
        _pv = _bpy.context.object; _pv.scale = (_hi - _lo) / 2
        _pv.data.resolution_x, _pv.data.resolution_y, _pv.data.resolution_z = [int(x) for x in _os.environ.get("MARU_PROBE_RES", "12,12,6").split(",")]; _pv.data.bake_samples = int(_os.environ.get("MARU_PROBE_SAMPLES", "256"))
        sc.eevee.gi_diffuse_bounces = int(_os.environ.get("MARU_PROBE_BOUNCES", "2"))
        _t0 = _tm.time(); _bpy.ops.object.lightprobe_cache_bake(subset="ALL")
        print("BENCH probe_bake_s=%.1f size=%s" % (_tm.time() - _t0, tuple(round(x, 1) for x in (_hi - _lo))))
    if _os.environ.get("MARU_EXPOSURE"):
        sc.view_settings.exposure = float(_os.environ["MARU_EXPOSURE"])
    print("BENCH engine=EEVEE samples=%d rt=%s gi=%s exposure=%.2f" % (sc.eevee.taa_render_samples, sc.eevee.use_raytracing, sc.eevee.use_fast_gi, sc.view_settings.exposure))
