# 11本目：6章〜まとめ（S22〜S30）の 3D。scenes11.py の中で exec して使う（同じ名前の道具をそのまま使う）
#   絵コンテ表：../絵コンテ_6toEnd.md。時刻・置き場所は plan11.py（6章〜まとめ の所）
#   舞台：A2 トイレ（ch6_lav・m4_more）／A1 機内（queue25・mw_more）／D 空港（b_ground）／C 透かした機体（ch6_x）／B2 タンクの中（ch6_tank）


def _intervals_vis(ob, ivs):
    """見せる間を何本でも（[(始め, 終わり), ...]）。その外は隠す"""
    hide_key(ob, -100.0, True)
    for a, b in ivs:
        hide_key(ob, a, False); hide_key(ob, b, True)


def _pop_in(ob, t, s1=1.0):
    key(ob, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(ob, "scale", t, (0.001,) * 3)
    key(ob, "scale", t + 0.3, (1.15 * s1,) * 3); key(ob, "scale", t + 0.45, (s1,) * 3)


def seg_line(name, pts, m, r, t0, t1, stop=1.0, n=24):
    """折れ線を n 本の短い筒に分け、t0〜t1 のあいだに始めから順に見せる（stop：どこまでのびるか 0〜1）。戻り値：筒のリスト"""
    P_ = [Vector(p_) for p_ in pts]; L_ = [0.0]
    for i in range(len(P_) - 1): L_.append(L_[-1] + (P_[i + 1] - P_[i]).length)
    def at(u):
        d_ = u * L_[-1]
        for i in range(len(P_) - 1):
            if d_ <= L_[i + 1] or i == len(P_) - 2:
                return P_[i].lerp(P_[i + 1], max(0.0, min(1.0, (d_ - L_[i]) / max(1e-6, L_[i + 1] - L_[i]))))
    obs = []
    for k in range(n):
        u0, u1 = k / n, (k + 1) / n
        if u0 >= stop - 1e-6: break
        a_, b_ = at(u0), at(min(u1, stop)); d_ = b_ - a_
        if d_.length < 1e-5: continue
        o = cyl(m, tuple((a_ + b_) / 2), r, d_.length + r * 0.6, verts=12)
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d_.normalized())
        o["t_show"] = t0 + (t1 - t0) * (u0 / max(1e-6, stop)); obs.append(o)
    return obs


def maru_box(M, t):
    """t のときのまるロボの形の箱（最小・最大の点）。焼いたあとに使う"""
    bpy.context.scene.frame_set(int(round(f(t)))); bpy.context.view_layer.update()
    lo = Vector((1e9, 1e9, 1e9)); hi = Vector((-1e9, -1e9, -1e9))
    for o in [M.h.parent] + list(M.h.parent.children_recursive):
        if o.type != "MESH" or o.hide_render: continue
        for c_ in o.bound_box:
            p_ = o.matrix_world @ Vector(c_)
            lo = Vector((min(lo.x, p_.x), min(lo.y, p_.y), min(lo.z, p_.z))); hi = Vector((max(hi.x, p_.x), max(hi.y, p_.y), max(hi.z, p_.z)))
    return lo, hi


# ======================================================================== A2：トイレの出来事（6章〜9章）
def ch6_lav(P, hinge):
    # 22：地上でも流せる（ウンチを置く → 押す → 約 2 秒 → ゴォッ）
    p4 = poo(PL.POO, 1.0, "poo4")
    key(p4, "scale", -100.0, (0.001,) * 3, "CONSTANT"); key(p4, "scale", PL.T_POO22, (0.001,) * 3); key(p4, "scale", PL.T_POO22 + 0.3, (1.12,) * 3); key(p4, "scale", PL.T_POO22 + 0.45, (1, 1, 1))
    ev(PL.T_POO22, "pop_ui", 0.3, "hole")
    btn_press(P, PL.T_PUSH22)
    rinse(PL.T_PUSH22 + 1.8, PL.T_FLUSH22 + 0.9)
    flap_open(hinge, PL.T_FLUSH22, PL.T_FLUSH22 + 4.0, d=0.2); ev(PL.T_FLUSH22, "gooo", 0.85, "hole")
    air_streaks(PL.T_FLUSH22, PL.T_FLUSH22 + 0.8, n=14, name="air22")
    key(p4, "location", PL.T_FLUSH22, PL.POO); poo_suck(p4, PL.T_FLUSH22 + 0.05, PL.T_FLUSH22 + 0.4, PL.BOWL_HOLE); poo_vis(p4, PL.T_POO22 - 0.05, PL.T_FLUSH22 + 0.42)
    # 25-03：面白がって 3 回押す（1 回ごとに約 2 秒で ゴォッ。声と重なるので小さく）
    for t_ in PL.T_PUSH25:
        btn_press(P, t_); ev(t_ + 2.0, "gooo", 0.35, "hole")
    flap_open(hinge, PL.T_PUSH25[0] + 2.0, PL.T_PUSH25[2] + 3.0, d=0.2)
    air_streaks(PL.T_PUSH25[0] + 2.0, PL.T_PUSH25[2] + 3.0, n=14, name="air25")
    for t_ in PL.T_CNT: btn_press(P, t_)   # 25-04 の小窓：数字と同じ時刻に押す
    # 27-02：押す → 板へ光 → 板から底のふたへの線は途中で止まる（2D の線。ふたは開かない）
    btn_press(P, PL.T_PUSH27)
    lb_ = bpy.data.materials.get("line_btn")
    if lb_: emit_set(lb_, PL.T_PUSH27 + 0.05, 6.0); emit_set(lb_, PL.T_PUSH27 + 0.6, 0.8)


def m4_more(M4):
    """6章〜9章：トイレのまるロボ（元の大きさ）の動き。21-07 の続き"""
    # 22-07：便器にウンチ。胸を張って得意げ（流れないと思っている）
    M4.at(s("22-07") - 0.5, loc=(5.91, 0.29, 0.45), face=20.0, look=-10, interp="CONSTANT")   # 確認役：x 5.95 から前へ傾いて押すと、レンズが壁に入った → 4 cm 手前
    M4.lean(s("22-07") + 0.4, s("22-07") + 0.9, -12.0, hold=e("22-07") - s("22-07") - 0.8)
    M4.at(s("22-08") + 0.1, face=90.0, look=0)                    # 22-08：ボタンの方へ
    M4.push(PL.T_PUSH22 - 0.25, d=0.05)
    M4.at(PL.T_PUSH22 + 0.4, face=30.0, look=-15)
    M4.surprise(PL.T_FLUSH22 + 0.1)                               # 22-09：びっくり
    M4.at(s("22-10") + 0.1, look=-30)                            # 22-10：便器をのぞいて → ぱちぱち（予定の点検：ふちへ歩くと 3 秒、向き直すと 2 秒おくれた → 向きは便器の方のまま、目を下へ）
    M4.blink(s("22-10") + 0.9); M4.blink(s("22-10") + 1.3)
    # 24-05〜24-07 の小窓：帯の機体の印を目で追う（上下に首）
    M4.at(s("24-05") - 0.6, loc=PL.M_STAND, face=-55.0, look=0, interp="CONSTANT")
    M4.at(s("24-05") + 0.8, look=14); M4.at(s("24-05") + 1.8, look=-10)
    M4.at(PL.T_SPIN2 - 0.5, look=-24)
    M4.at(wp("24-07", "高く上がって") + 0.4, look=24)
    # 25-03：面白がって 3 回押す（あいだに小さく跳ねる）→ 25-04 の小窓：数字と同じ時刻に押す → 25-05：ぴたっと止まる
    M4.at(s("25-03") - 0.6, loc=(5.92, 0.28, 0.45), face=90.0, look=0, interp="CONSTANT")   # 確認役：x 6.0 ではレンズが壁に入った
    for i, t_ in enumerate(PL.T_PUSH25):
        M4.push(t_ - 0.25, d=0.05)
        if i < 2: M4.hop(t_ + 0.4, h=0.1, d=0.4, sound=False)   # 確認役：0.05 では跳ねるのが見えなかった
    for t_ in PL.T_CNT: M4.push(t_ - 0.25, d=0.05)
    M4.at(s("25-05") + 1.0, face=-55.0, look=0)   # 確認役 2 回目：25-04 の小窓の終わりで、もうこちらを向いていた → 25-05 の絵になってから向く（向き直りは約 1 秒前から始まる）
    M4.surprise(s("25-05") + 1.8)
    # 26-08・26-10 の小窓：首をかしげる・うなずく
    M4.at(s("26-08") - 0.6, loc=PL.M_STAND, face=-55.0, look=0, interp="CONSTANT")
    M4.confused(wp("26-08", "まちがえる") - 0.2)
    M4.nod(wp("26-10", "ほかの見張りで") + 0.1, n=2)
    # 27-01：ボタンの前（ボタンが見えるよう一歩さがる）→ 27-02：寄って押す（流れない）→ 27-04：目を細めて、そっとさがる
    M4.at(s("27-01") - 0.5, loc=(5.93, 0.28, 0.45), face=90.0, look=0, interp="CONSTANT")
    _c0, _c1 = s("27-01") - 0.45, PL.T_PUSH27 - 0.3
    M4.carry(_c0, _c1, lambda t_, a_=_c0, b_=_c1: (-0.14 * min(1.0, max(0.0, (t_ - a_) / 0.4), max(0.0, min(1.0, (b_ - t_) / 0.4))), 0.0, 0.0))
    M4.push(PL.T_PUSH27 - 0.25, d=0.05)
    M4.at(PL.T_PUSH27 + 0.5, face=60.0, look=-12)
    M4.at(s("27-04") + 0.1, face=-40.0, look=-8)
    M4.tired(s("27-04") + 0.2, e("27-04") + 0.6)
    _d0, _d1 = s("27-04") + 0.3, s("27-04") + 2.3                 # 向きを変えずに、すべるように後ろへ（歩くと向きが変わる）
    M4.carry(_d0, _d1, lambda t_, a_=_d0, b_=_d1: (lambda u: (-0.2 * u, -0.04 * u, 0.0))((lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, (t_ - a_) / (b_ - a_))))))
    # 29-03：頭にハンカチ（after_plane で付ける）→ すべり落ちそう → 29-04：ふちへすべり寄って、体で受け止める → ほっとする
    M4.at(s("29-03") - 0.5, loc=PL.M_STAND, face=20.0, look=-10, interp="CONSTANT")
    M4.surprise(PL.T_SLIP + 0.25)
    M4.at(PL.T_SLIP + 1.4, look=-25)                              # すべるハンカチを目で追う（予定の点検：向き直すと 2.2 秒おくれた → 向きは便器の方のまま）
    _k0, _k1 = PL.T_CATCH0, PL.T_CATCH0 + 0.45                    # あわてて、ふちへすべり寄る（歩くと 2.6 秒おくれた）
    _dk = (HK_CATCH[0] - PL.M_STAND[0], HK_CATCH[1] - PL.M_STAND[1])
    M4.carry(_k0, _k1, lambda t_, a_=_k0, b_=_k1: (lambda u: (_dk[0] * u, _dk[1] * u, 0.0))(min(1.0, max(0.0, (t_ - a_) / (b_ - a_)))))
    M4.lean(PL.T_CATCH0 + 0.3, PL.T_CATCH0 + 0.7, 22.0, hold=1.4)
    M4.relief(e("29-04") + 0.5)
    M4.nod(e("29-07") - 1.1, n=2)                                 # 29-07：うんうん
    M4.at(s("29-08") + 1.0, face=-30.0, look=5)                   # 29-08：こちらを向く（0.3 では 0.6 秒おくれた）


HK_CATCH = (5.90, 0.12, 0.45)   # 29-04：受け止める所（台の便器がわのはし）


def hankie_after(M4):
    """焼いたあと：29-03〜29-08 のハンカチ（頭の上 → すべって便器のふちにぶら下がる → 体で受け止める → 頭の上にもどる）"""
    hm = mat("hankie", "#8FCBEE", rough=0.85)
    hk = cube(hm, (0, 0, 0), (0.19, 0.19, 0.008), bevel=0.003)   # 試しの絵：0.15 m では体の横で小さく、何か分からなかった
    dm = mat("hankie_dot", "#FFFFFF", rough=0.8)
    for dx, dy in ((-0.04, -0.04), (0.04, 0.0), (-0.01, 0.045), (0.035, -0.045)):
        o = cyl(dm, (dx, dy, 0.0045), 0.012, 0.002, verts=12); o.parent = hk
    hk.rotation_mode = "XYZ"
    # PC の本番（12/7）：体の名前「Maru body」が見つからず止まった（StopIteration）→ 名前に body を含む部品、無ければいちばん大きな部品
    _ms = [o for o in [M4.h.parent] + list(M4.h.parent.children_recursive) if o.type == "MESH"]
    _bo = next((o for o in _ms if "body" in o.name.lower()), None) or max(_ms, key=lambda o: max(o.dimensions) * (o.matrix_world.to_scale()[0]))
    def sph(t):   # 体の球の中心と半径（点検：体の印 M4.body は球の形ではなく、その箱の上ではハンカチが体の中に入った）
        bpy.context.scene.frame_set(int(round(f(t)))); bpy.context.view_layer.update()
        ps_ = [_bo.matrix_world @ Vector(c_) for c_ in _bo.bound_box]; c_ = sum(ps_, Vector()) / 8
        return c_, max((p_ - c_).length for p_ in ps_) / math.sqrt(3)
    def top_at(t):
        c_, r_ = sph(t); return c_ + Vector((0, 0, r_ + 0.005))
    NC = Vector((0, -0.6, 0.8)).normalized()   # 受け止めた所：体の便器がわの上の面
    def catch_at(t):
        c_, r_ = sph(t); return c_ + NC * (r_ + 0.006)
    if os.environ.get("HK_DEBUG"):
        bpy.context.scene.frame_set(int(round(f(s("29-07") + 1.0)))); bpy.context.view_layer.update()
        for o in [M4.h.parent] + list(M4.h.parent.children_recursive):
            if o.type == "MESH" and not o.hide_render:
                ps_ = [o.matrix_world @ Vector(c_) for c_ in o.bound_box]
                print("HKDBG", o.name, o is M4.body, round(min(p_.z for p_ in ps_), 3), round(max(p_.z for p_ in ps_), 3), round(min(p_.y for p_ in ps_), 3), round(max(p_.y for p_ in ps_), 3))
    t = s("29-03") - 0.3
    while t < PL.T_SLIP:
        key(hk, "location", t, tuple(top_at(t)), "LINEAR"); key(hk, "rotation_euler", t, (0, 0, R(15))); t += 0.2
    p0 = top_at(PL.T_SLIP)
    key(hk, "location", PL.T_SLIP, tuple(p0)); key(hk, "rotation_euler", PL.T_SLIP, (0, 0, R(15)))
    c_, r_ = sph(PL.T_SLIP + 0.6)
    key(hk, "location", PL.T_SLIP + 0.6, tuple(c_ + Vector((0, -0.82, 0.57)) * (r_ + 0.006))); key(hk, "rotation_euler", PL.T_SLIP + 0.6, (R(55), 0, R(15)))
    key(hk, "location", PL.T_SLIP + 1.2, (5.93, 0.04, PL.BOWL_TOP + 0.08)); key(hk, "rotation_euler", PL.T_SLIP + 1.2, (R(20), 0, R(10)))
    # 向き：x のまわりに + で回すと、便器がわ（−y）のはしが下がる
    # 試しの絵：60 度に立てると、上からのカメラで細い線にしか見えなかった → ふちの上に半分のって、便器の中へ少しだけ垂れる
    key(hk, "location", PL.T_HANG, (5.93, -0.05, PL.BOWL_TOP + 0.06)); key(hk, "rotation_euler", PL.T_HANG, (R(25), 0, R(8)))   # 当たりの点検：便座の輪に 2 cm より深く入った → 少し上・寝かせる
    key(hk, "location", PL.T_CATCH0 + 0.2, (5.93, -0.07, PL.BOWL_TOP + 0.055)); key(hk, "rotation_euler", PL.T_CATCH0 + 0.2, (R(30), 0, R(8)))   # 少しずつすべる
    # 体で受け止める：前へ傾いた体の、便器がわの上の面にかぶさる（試しの絵：体の横に立てると、カメラから細い線にしか見えなかった）
    # 確認役：ふちのハンカチが 0.4 秒で頭の前へ飛び、レンズを隠した（ワープ）→ ハンカチはふちに残り、まるロボがすべり寄って前の下の面で押さえる
    key(hk, "location", PL.T_CATCH0 + 0.5, (5.93, -0.07, PL.BOWL_TOP + 0.055)); key(hk, "rotation_euler", PL.T_CATCH0 + 0.5, (R(30), 0, R(8)))
    key(hk, "location", e("29-08") + 1.0, (5.93, -0.07, PL.BOWL_TOP + 0.055)); key(hk, "rotation_euler", e("29-08") + 1.0, (R(30), 0, R(8)))
    # 確認役 2 回目：29-07 の頭で頭の上へ戻すと、見せずにワープした → 受け止めた便器のふちに置いたまま（落ちずにすんだ）
    vis(hk, s("29-03") - 0.3, None)
    for o in hk.children: vis(o, s("29-03") - 0.3, None)
    track("hankie", hk, 0.0)
    ev(PL.T_SLIP, "slip", 0.3, "hankie")   # 音の点検：受け止める所の電子音は「体で受け止めました」の声と重なった → 鳴らさない（驚く音は 29-03 で鳴る）


# ======================================================================== A1：機内（25-02 の列・座席のまるロボ）
def queue25():
    """25-02：トイレの扉の前に並ぶ乗客の後ろ姿 3 人（席から通路へ出てくる）。A25a だけ。座っている乗客は、顔の側が映るので隠す"""
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith(("skin", "hair", "shirt")):
            o.hide_render = True
    rnd = random.Random(25)
    for i, x in enumerate((4.95, 4.15, 3.35)):   # 確認役：2 人しか見えず頭が重なった → 間をあける
        root = empty((0.0, 0.0, 0.0))
        sk = mat("qskin%d" % i, rnd.choice(["#F1C7A5", "#E3B48E", "#C99572"]), rough=0.6)
        hr = mat("qhair%d" % i, ["#2B2220", "#4A3426", "#1E1E22"][i], rough=0.7)
        sh = mat("qshirt%d" % i, ["#3E7CB1", "#B5502F", "#5E8C5A"][i], rough=0.8)
        pn = mat("qpants%d" % i, "#2E3440", rough=0.8)
        yq = (0.2, -0.2, 0.26)[i]   # 少しずつ左右にずらす（重なって 1 人に見えないよう）
        parts = [cube(pn, (x, -0.08, 0.42), (0.16, 0.12, 0.84), bevel=0.04), cube(pn, (x, 0.08, 0.42), (0.16, 0.12, 0.84), bevel=0.04),
                 cube(sh, (x, 0.0, 1.1), (0.24, 0.44, 0.58), bevel=0.1), sphere(sk, (x, 0.0, 1.52), 0.11, scale=(1, 0.95, 1.12), seg=24),
                 sphere(hr, (x - 0.02, 0.0, 1.55), 0.115, scale=(1, 0.98, 1.02), seg=24)]
        for o in parts: o.parent = root; o.location.y += yq
        side = (-1, 1, -1)[i]; t0 = s("25-02") + 0.3 + 0.9 * i
        key(root, "location", -100.0, (0.0, side * 1.0, 0.0), "CONSTANT"); key(root, "location", t0, (0.0, side * 1.0, 0.0)); key(root, "location", t0 + 0.8, (0.0, 0.0, 0.0))
        for o in parts: vis(o, t0, None)   # 文ごとの一覧：通路へ出る前から、座席の間に立って見えた → 出る時刻から


def mw_more(Mw):
    """座席の窓のまるロボ：28-07 で体をふって車を見送る・30-01 で満足そうに目を細める"""
    Mw.at(s("28-07") - 0.6, face=180.0, look=-6, interp="CONSTANT")
    Mw.wobble(s("28-07") + 0.3, e("28-07") + 0.5, deg=22, period=0.6)   # 確認役：12 度ではアンテナがゆれるだけに見えた
    ev(s("28-07") + 0.3, "beep_hello", 0.35, "maru_w")
    Mw.at(s("30-01") - 0.6, face=180.0, look=8, interp="CONSTANT")
    Mw.blink(s("30-01") + 0.7); Mw.blink(s("30-01") + 1.3)   # 当たりの点検：ほっとする（沈む）動きは 0.05 でも窓がわのひじかけに体が入った → ゆっくりまばたき


# ======================================================================== D：空港（外）
def b_ground(cl):
    sky_world(1.15)
    gz = PL.GROUND_Z
    # 確認役：青灰色のまだらが海に見え、後ろの建物の屋根のふちが大きなつばさに見えた → 灰色の地面・黄色の線を太く・建物は遠くに低く
    plane(noise_tex_mat("tarmac", "#8B8B86", "#97968F", scale=80.0, rough=1.0), (0, 0, gz), (900, 900))
    ym = mat("ground_line", "#F2C230", rough=0.6)
    for yy_ in (7.2, 12.0, 1.6): plane(ym, (6.0, yy_, gz + 0.01), (160, 0.45))
    bm = mat("terminal", "#C7D0D9", rough=0.5); gm = mat("terminal_glass", "#3B5876", rough=0.1)
    cube(bm, (10.0, -150.0, gz + 5.0), (220, 18, 10)); cube(gm, (10.0, -140.9, gz + 6.0), (216, 0.2, 4.0))
    ac = empty((0, 0, 0)); ac.name = "ac_root"
    airliner(parent=ac)
    gm_ = mat("gear", "#3A3F45", metal=0.5, rough=0.4); tm_ = mat("tire", "#1A1C1F", rough=0.8)
    for gx, gy in ((-11.0, 0.0), (3.0, -2.4), (3.0, 2.4)):
        o = cyl(gm_, (gx, gy, (-0.9 + gz + 0.5) / 2), 0.12, -0.9 - (gz + 0.5)); o.parent = ac
        for dy in (-0.3, 0.3):
            w_ = cyl(tm_, (gx, gy + dy, gz + 0.5), 0.5, 0.35, rot=(R(90), 0, 0), verts=24); w_.parent = ac
    hx, hy, hz = PL.HATCH
    ht = cube(mat("hatch", "#59626C", rough=0.4, metal=0.4), (hx, hy, hz), (0.42, 0.42, 0.025), rot=(R(23.6), 0, 0), bevel=0.01); ht.parent = ac
    hp = empty((hx, hy, hz - 0.02)); hp.parent = ac; track("hatch", hp, 0.0)
    track("ac_tail", empty((PL.FUS_X1 - 2.0, 0.0, 1.0)), 0.0)
    # 28-01：機体がゆっくり進んで止まる（前＝−x）
    key(ac, "location", -100.0, (0, 0, 0), "CONSTANT"); key(ac, "location", PL.T_ARRIVE - 1.05, (0, 0, 0), "CONSTANT")
    key(ac, "location", PL.T_ARRIVE - 1.0, (16.0, 0, 0)); key(ac, "location", e("28-01") - 0.3, (0, 0, 0))
    ev(PL.T_ARRIVE, "hum", 0.2, "ac_tail")
    # 専用の車（白い小さなトラック。字・ロゴなし）：前の方から来て、腹の下の横に止まる → 28-07 で走り去る
    tr = empty((0, 0, 0)); tr.name = "truck_root"
    wm_ = mat("truck_white", "#F4F5F2", rough=0.35, coat=0.3); dk = mat("truck_dark", "#30363D", rough=0.6)
    tx0, ty0 = 0.0, 0.0
    parts = [cube(dk, (0, 0, 0.72), (5.6, 1.8, 0.3)), cube(wm_, (2.05, 0, 1.55), (1.5, 1.95, 1.6), bevel=0.12),
             cube(mat("truck_glass", "#2C4560", rough=0.1), (2.82, 0, 1.92), (0.05, 1.7, 0.6)),
             cube(mat("truck_glass", "#2C4560", rough=0.1), (2.2, -0.985, 1.92), (0.9, 0.04, 0.5)),
             cyl(mat("truck_tank", "#DCE2E8", metal=0.4, rough=0.3), (-0.75, 0, 1.62), 0.78, 3.4, rot=(0, R(90), 0), verts=40),
             cyl(dk, (-0.75, -0.98, 1.05), 0.36, 0.3, rot=(R(90), 0, 0), verts=24),
             cube(mat("truck_stripe", "#2FA6D9", rough=0.5), (-0.75, -0.79, 1.62), (3.2, 0.02, 0.18))]
    for x_, y_ in ((1.9, -0.95), (1.9, 0.95), (-1.8, -0.95), (-1.8, 0.95)):
        parts.append(cyl(mat("tire", "#1A1C1F", rough=0.8), (x_, y_, 0.45), 0.45, 0.3, rot=(R(90), 0, 0), verts=24))
    for o in parts: o.parent = tr
    TX, TY = PL.TRUCK_P
    key(tr, "location", -100.0, (5.5, TY, gz), "CONSTANT"); key(tr, "location", PL.T_TRUCK0, (5.5, TY, gz))
    key(tr, "location", PL.T_TRUCK1, (TX, TY, gz)); key(tr, "location", PL.T_LEAVE, (TX, TY, gz)); key(tr, "location", PL.T_LEAVE + 4.0, (TX + 30.0, TY, gz))
    for o in [tr] + parts: _intervals_vis(o, [(PL.T_TRUCK0 - 0.05, PL.T_LEAVE + 4.5)])
    track("truck", tr, 1.6)
    ev(s("28-03") + 0.05, "hum", 0.25, "truck");   # 音の点検：車が来る前の 28-02（ふたの寄り）で鳴っていた → 28-03 の絵になってから
    ev(PL.T_TRUCK1 - 0.4, "stop", 0.25, "truck"); ev(PL.T_LEAVE, "start", 0.25, "truck")   # 点検：この 2 つが上の説明書きの中に入っていた
    # ホース（すける）：車の巻き → 腹のふた。のびてつながり、中をウンチがころころ車へ
    reel = Vector((TX - 0.75, TY - 0.72, gz + 1.45)); hatch = Vector((hx, hy, hz - 0.03))   # 確認役：巻きの所（車輪の上）で切れて、車のタンクにつながって見えなかった → タンクの横の面から
    hpts = [tuple(reel), (TX - 0.6, TY - 1.5, gz + 0.6), (hx + 0.2, hy + 1.0, gz + 0.9), (hx + 0.05, hy + 0.25, hz - 0.45), tuple(hatch)]
    hm = alpha_mat("hose", "#BFD3E2", 0.38, rough=0.2)
    hs = seg_line("hose", hpts, hm, 0.13, PL.T_HOSE, PL.T_HOSE + 1.0)
    for o in hs: o["hollow"] = 1; _intervals_vis(o, [(o["t_show"], PL.T_LEAVE - 0.6)])
    ev(PL.T_HOSE + 1.0, "click", 0.3, "hatch")
    P_ = [Vector(p_) for p_ in reversed(hpts)]; L_ = [0.0]
    for i in range(len(P_) - 1): L_.append(L_[-1] + (P_[i + 1] - P_[i]).length)
    def along(u):
        d_ = u * L_[-1]
        for i in range(len(P_) - 1):
            if d_ <= L_[i + 1] or i == len(P_) - 2:
                return P_[i].lerp(P_[i + 1], max(0.0, min(1.0, (d_ - L_[i]) / max(1e-6, L_[i + 1] - L_[i]))))
    T_ = 2.4; t_end = e("28-04") + 1.0
    for k in range(6):
        pb = poo((0, 0, 0), 1.6, "poo_h%d" % k, sparkle=False)   # 確認役：1.05 では数ピクセルでウンチと分からなかった
        t = PL.T_TRANS - T_ * k / 6.0; j = 0
        while t < t_end + 0.3:
            for jj in range(9):
                u = jj / 8.0
                key(pb, "location", t + u * T_, tuple(along(u) + Vector((0, 0, -0.09))), "LINEAR")   # ウンチの足もと＝管の中のまん中より下
                key(pb, "rotation_euler", t + u * T_, (0, R(360 * u * 2), 0), "LINEAR")   # 点検：この行が上の説明書きの中に入っていた（転がらなかった）
                key(pb, "scale", t + u * T_, (1.0 if 0.1 < u < 0.9 else 0.01,) * 3, "LINEAR")   # 確認役 2 回目：車のタンクの横の口で、ホースの外に浮いて見えた → 両はしでは小さく（ふた・車の中へ消える）
            t += T_
        poo_vis(pb, PL.T_TRANS, t_end)
        for o in [pb] + list(pb.children_recursive):   # 流れ出す前の、ホースの外（ふたの手前）に見えないよう、ふたから出たものだけ
            pass
    ev(PL.T_TRANS, "roll", 0.3, "hatch")
    return None


# ======================================================================== C：透かした機体に足す物（6章〜まとめ）
def ch6_x(y, rnd, dm, ins):
    """b_air の最後で呼ぶ。地上のつぶ・地面・空気を抜く機械・高さを見るコンピューター・センサー・重さの台・トイレ 3 つ・ウンチの影 など"""
    G = PL.GROUND
    # ---- 地面の帯（地上の間だけ）
    gp = plane(mat("x_ground", "#5D646B", rough=0.85), (6.0, y, -3.3), (160, 50)); _intervals_vis(gp, G)
    gl = plane(mat("x_ground_line", "#E6B92E", rough=0.6), (6.0, y + 4.0, -3.29), (160, 0.3)); _intervals_vis(gl, G)
    # ---- 地上のつぶ：外も機内と同じ間かく（同じ大きさ・同じ明るさ）。空の上のまばらなつぶは地上の間は隠す
    outs_g = []
    xs = -24.0
    while xs < 38.0:
        zz = -3.0
        while zz < 10.0:
            p_ = Vector((xs + rnd.uniform(-0.1, 0.1), y + rnd.uniform(-0.25, 0.25), zz + rnd.uniform(-0.1, 0.1)))
            if not (PL.FUS_X0 - 1.0 < p_.x < PL.FUS_X1 + 0.5 and abs(p_.z - 1.0) < 2.05) and not (PL.FUS_X1 < p_.x < PL.FUS_X1 + 6.5 and -0.5 < p_.z < 6.5):
                outs_g.append(p_)
            zz += 0.42
        xs += 0.42
    dmo = bpy.data.materials.get("dots_o")   # 試しの絵：外も 0.11 の明るいつぶにすると、機体の形が消えた → 外は空の上と同じ少し暗い色・0.09 m（数は機内と同じ間かく）
    for k in range(3):
        o = dot_cloud("dots_g%d" % k, outs_g[k::3], 0.09, dmo)
        for a, b in G: jiggle(o, a - 0.5, b + 0.5, ph=k * 1.3)
    # 22-06：地上の実験の管の寄り（もしもの絵）。小さなつぶ（14章の寄りと同じ 0.04 m）で、機内も外も同じ間かく・流れない
    T6a, T6b = s("22-06") - 0.25, e("22-06") + 0.8
    dms = bpy.data.materials.get("dots_s")
    for k in range(3):
        o = dot_cloud("dots_gs%d" % k, [p_ for p_ in ins[k::3] if p_.x < 2.0] + [p_ for p_ in outs_g[k::3] if -12 < p_.x < 2.0 and -6 < p_.z < 5], 0.04, dms)
        _intervals_vis(o, [(T6a, T6b)]); jiggle(o, T6a - 0.5, T6b + 0.5, ph=k * 1.1)
    for o in bpy.data.objects:
        if o.name in ("x_tube",) or (o.data and getattr(o.data, "materials", None) and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ("x_tube", "x_tube_rim")):
            hide_key(o, T6a, False); hide_key(o, T6b, True)
    for nm_, a0_, a1_ in (("x_floor", 0.35, 0.85), ("x_win", 0.7, 0.0), ("x_skin", 0.18, 0.1)):
        m_ = bpy.data.materials.get(nm_)
        if m_: alpha_set(m_, T6a, a0_); alpha_set(m_, T6a + 0.05, a1_); alpha_set(m_, T6b, a1_); alpha_set(m_, T6b + 0.05, a0_)
    # ---- 寄りの絵では、空気のつぶ（機内・外）を隠す（試しの絵：タンクの寄りで、0.11 m のつぶが画面いっぱいの白い六角になり、タンク・機械が読めなかった）
    #   見せるのは引きの絵（22-03〜05・23-01〜02・23-06・24-01・24-09・27-05・29-06〜・30）だけ。22-06 は小さなつぶ（下）
    OFF = [(T6a, T6b), (s("23-02") - 0.05, s("23-06") - 0.05), (s("23-07") - 0.05, s("24-01") - 0.05), (s("24-02") - 0.05, s("27-05") - 0.05),   # 24-09 も高さの帯の寄りにしたので隠す
           (s("28-05") - 0.05, s("29-07") - 0.05),
           # 確認役：引きの絵でも、輪で指す物（センサー・板・トイレ・管）がつぶに埋もれた → 27-05・29-06・30-02・30-06 も隠す（30-05 の濃い・うすいは見せる）
           (s("27-05") - 0.05, s("28-01") - 0.05), (s("30-02") - 0.05, s("30-05") - 0.05), (s("30-06") - 0.05, s("30-07") + 5.0)]
    # 見せ隠しは、変わり目ごとに「その時の決まり」で 1 回だけ打つ（試しの絵：地上の終わりの印が、寄りで隠す間の中でつぶをまた出していた）
    edges = sorted(set([a for a, b in OFF + G] + [b for a, b in OFF + G]))
    on_g = lambda t: any(a <= t < b for a, b in G); off_ = lambda t: any(a <= t < b for a, b in OFF)
    for o in bpy.data.objects:
        if o.name.startswith(("dots_in", "dots_out", "dots_g")) and not o.name.startswith("dots_gs"):
            if o.name.startswith("dots_g"): hide_key(o, -100.0, True)
            for t_ in edges:
                if t_ < s("21-07"): continue
                hid = off_(t_ + 1e-3) or (o.name.startswith("dots_g") and not on_g(t_ + 1e-3)) or (o.name.startswith("dots_out") and on_g(t_ + 1e-3))
                hide_key(o, t_, hid)
    # 確認役 2 回目（30-05）：後ろ半分でも、機内のつぶにまぎれて流れが見えなかった → その文の間だけ、機内のつぶをうすく（ぎっしりは見える）
    alpha_set(dm, s("30-05") - 0.06, 1.0); alpha_set(dm, s("30-05") - 0.05, 0.3); alpha_set(dm, e("30-05") + 0.5, 0.3); alpha_set(dm, s("30-06") - 0.06, 1.0)
    # ---- 15章のつぶの流れ（便器 → 管 → タンク → 外）は、流れを言う間だけ（23-06・30-05）
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name == "route_flow":
            hide_key(o, e("15-06") + 1.0, True); hide_key(o, PL.T_FLOW23, False); hide_key(o, PL.T_SKY24, True); hide_key(o, PL.T_FLOW30, False)
    # 5章のタンクのつぶ（残った 3 つに 1 つ）は 6章から隠す（23章は別のつぶ）
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name == "tank_dots":
            hide_key(o, s("21-07"), True)
    tx, _, tz = PL.X_TANK
    # タンクを透かす間：23（つぶが出ていく）・28-05〜28-06（洗う）
    TR = [(s("23-02") + 0.2, PL.T_SKY24), (s("28-05") - 0.3, e("28-06") + 0.8)]
    for m_ in [m for m in bpy.data.materials if m.name.startswith("x_tank")]:
        for a, b in TR: alpha_set(m_, a - 0.3, 1.0); alpha_set(m_, a, 0.22); alpha_set(m_, b, 0.22); alpha_set(m_, b + 0.3, 1.0)
    # ---- 23-04：地上のタンクの中のつぶ（機内と同じ濃さ）→ 3 つに 2 つが機械を通って外へ
    tdm2 = alpha_mat("tank_dots_g", "#FFFFFF", 1.0, emit=1.6)
    OUT_ = [Vector(p_) for p_ in X_OUT_PTS(y)]
    for k in range(30):
        o = sphere(tdm2, (0, 0, 0), 0.075, seg=8)
        p0 = Vector((tx + rnd.uniform(-1.1, 1.1), y + rnd.uniform(-0.2, 0.2), tz + rnd.uniform(-0.4, 0.4)))
        t = s("22-01") - 1.0
        while t < PL.T_SKY24 + 0.5:
            key(o, "location", t, tuple(p0 + Vector((0.04 * math.sin(t * 2.0 + k), 0, 0.04 * math.cos(t * 1.7 + k)))), "LINEAR"); t += 0.25
        if k % 3 != 0:
            t0_ = PL.T_TANK_OUT + 0.09 * k
            key(o, "location", t0_, tuple(p0))
            for j, pp in enumerate([Vector((tx + 0.5, y, tz + 0.3))] + OUT_[1:]):
                key(o, "location", t0_ + 0.45 * (j + 1), tuple(pp), "LINEAR")
            _intervals_vis(o, [(s("22-01") - 1.0, t0_ + 0.45 * len(OUT_) + 0.1)])
        else:
            _intervals_vis(o, [(s("22-01") - 1.0, PL.T_SKY24)])
    # ---- 空気を抜く機械（丸い箱と羽根車。正面をカメラへ）：23-03 で出て、回る間は 23-04〜23-07・24-06
    bx, _, bz = PL.BLOWER
    broot = empty((bx, y + 0.12, bz)); broot.name = "blower_root"
    bparts = [cyl(mat("blower_back", "#4E565F", rough=0.5, metal=0.3), (bx, y + 0.05, bz), 0.34, 0.16, rot=(R(90), 0, 0), verts=40),
              add(bpy.ops.mesh.primitive_torus_add, mat("blower_rim", "#B7C0CA", rough=0.3, metal=0.6), (bx, y + 0.2, bz), rot=(R(90), 0, 0), major_radius=0.34, minor_radius=0.045)]
    hub = empty((bx, y + 0.2, bz)); hub.name = "blower_hub"
    om_ = mat("blower_blade", "#F08A24", rough=0.4, emit=0.25)
    blades = [sphere(mat("blower_hubm", "#E8ECF0", rough=0.3, metal=0.5), (bx, y + 0.21, bz), 0.06, seg=16)]
    for k in range(6):
        a = 2 * math.pi * k / 6
        b_ = cube(om_, (bx + 0.16 * math.cos(a), y + 0.2, bz + 0.16 * math.sin(a)), (0.24, 0.02, 0.075), rot=(0, -a, 0), bevel=0.01); blades.append(b_)
    for o in blades: o.parent = hub; o.matrix_parent_inverse = hub.matrix_world.inverted()
    for o in bparts + [hub]: o.parent = broot; o.matrix_parent_inverse = broot.matrix_world.inverted()
    _pop_in(broot, PL.T_BLOWER)
    for o in bparts + blades: vis(o, PL.T_BLOWER - 0.05, None)
    ev(PL.T_BLOWER, "pop_ui", 0.3, "blower")
    track("blower", empty((bx, y + 0.2, bz)), 0.0)
    SP = [(PL.T_SPIN1, PL.T_SKY24 - 0.4), (PL.T_SPIN2, PL.T_STOP2)]
    def spd(t):
        v = 0.0
        for a, b in SP:
            if a <= t <= b + 0.8: v = max(v, min(1.0, (t - a) / 0.6) * (1.0 if t <= b else max(0.0, 1.0 - (t - b) / 0.8)))
        return v
    ang = 0.0; t = PL.T_BLOWER - 0.5
    hub.rotation_mode = "XYZ"
    while t < s("30-07") + 1.0:
        key(hub, "rotation_euler", t, (0, ang, 0), "LINEAR")
        ang += spd(t) * 0.1 * 2 * math.pi * 2.2; t += 0.1
    ev(PL.T_SPIN1, "start", 0.3, "blower"); ev(PL.T_SPIN2, "start", 0.3, "blower"); ev(PL.T_STOP2, "stop", 0.3, "blower")
    # ---- 高さを見るコンピューター（タンクの前の下の緑の板）と、機械への青緑の線
    ax_, _, az_ = PL.ALT_PCB
    aroot = empty((ax_, y + 0.38, az_)); aroot.name = "alt_root"
    aparts = [cube(mat("alt_pcb", "#2E8B57", rough=0.4), (ax_, y + 0.38, az_), (0.62, 0.03, 0.42), bevel=0.01)]
    for dx, dz, sx, sz in ((-0.15, 0.06, 0.16, 0.12), (0.12, 0.08, 0.12, 0.1), (0.1, -0.1, 0.18, 0.08)):
        aparts.append(cube(mat("chip", "#15181C", rough=0.3), (ax_ + dx, y + 0.405, az_ + dz), (sx, 0.02, sz), bevel=0.005))
    alm = glow_obj_mat("alt_led", "#2FD9C8", 3.0)
    aparts.append(sphere(alm, (ax_ - 0.23, y + 0.41, az_ - 0.14), 0.025, seg=12))
    for o in aparts: o.parent = aroot; o.matrix_parent_inverse = aroot.matrix_world.inverted()
    _pop_in(aroot, PL.T_ALT)
    for o in aparts: vis(o, PL.T_ALT - 0.05, None)
    track("alt_pcb", empty((ax_, y + 0.4, az_)), 0.0)
    ev(PL.T_ALT, "pop_ui", 0.3, "alt_pcb")
    lam = glow_obj_mat("alt_line", "#2FD9C8", 0.0)
    for o in line_tube("alt_line", [(ax_ + 0.2, y + 0.4, az_ + 0.21), (ax_ + 0.2, y + 0.4, -0.08), (bx, y + 0.4, -0.08), (bx, y + 0.4, bz - 0.3)], lam, r=0.03):
        vis(o, PL.T_ALT + 0.3, None)
    emit_set(lam, PL.T_ALT + 0.3, 0.0); emit_set(lam, PL.T_ALT + 0.8, 1.2)
    for t_ in (PL.T_SPIN2 - 0.3, wp("24-10", "この高さを見るコンピューター") + 0.2, wp("27-05", "センサーとコンピューターが") + 0.4, PL.T_C30[1]):
        emit_set(lam, t_, 1.2); emit_set(lam, t_ + 0.3, 6.0); emit_set(lam, t_ + 1.0, 1.2)
        emit_set(alm, t_, 3.0); emit_set(alm, t_ + 0.25, 10.0); emit_set(alm, t_ + 0.5, 3.0); emit_set(alm, t_ + 0.75, 10.0); emit_set(alm, t_ + 1.0, 3.0)
        ev(t_, "chichi", 0.3, "alt_pcb")
    # ---- タンクの上のセンサー（小さな黒い丸）
    sx_, _, sz_ = PL.X_SENSOR
    sm_ = glow_obj_mat("x_sensor", "#1A2026", 0.0)
    so = sphere(sm_, (sx_, y + 0.1, sz_), 0.1, scale=(1, 1, 0.6), seg=20); vis(so, s("26-01") - 1.0, None)
    track("x_sensor", so, 0.0)
    for t_ in (wp("26-10", "1つの見張りが") + 0.1, wp("27-05", "センサーと") - 0.1, PL.T_C30[2]):
        emit_set(sm_, t_, 0.0); emit_set(sm_, t_ + 0.3, 4.0); emit_set(sm_, t_ + 1.4, 0.0)
    # ---- 重さを測る台（タンクの下）
    pm_ = glow_obj_mat("x_scale", "#7E8B97", 0.0)
    sc_ = [cube(pm_, (tx, y, tz - 0.66), (2.3, 0.7, 0.07), bevel=0.02)] + [cube(pm_, (tx + dx, y + dy, tz - 0.78), (0.1, 0.1, 0.18)) for dx in (-1.0, 1.0) for dy in (-0.25, 0.25)]
    for o in sc_: vis(o, s("26-09") - 0.3, None)
    track("x_scale", empty((tx, y + 0.35, tz - 0.66)), 0.0)
    for t_ in (wp("26-09", "タンクの重さ") - 0.1, wp("26-10", "ほかの見張りで") + 0.1):
        emit_set(pm_, t_, 0.0); emit_set(pm_, t_ + 0.3, 2.5); emit_set(pm_, t_ + 1.6, 0.0)
    # ---- トイレの中の板（30-06「ボタンの奥」）
    lx, _ = PL.X_LAV
    lbm = glow_obj_mat("x_lav_pcb", "#2E8B57", 0.3)
    lb = cube(lbm, (lx + 0.42, y + 0.3, 0.75), (0.05, 0.03, 0.2)); vis(lb, s("27-05") - 1.0, None)
    track("x_lav_pcb", lb, 0.0)
    for t_ in (wp("27-05", "センサーとコンピューターが") + 0.2, PL.T_C30[0]):
        emit_set(lbm, t_, 0.3); emit_set(lbm, t_ + 0.3, 5.0); emit_set(lbm, t_ + 1.4, 0.3)
    # ---- 28-05：タンクを洗う水（青い線が回る）→ 底に少しの青い液
    wsm = glow_obj_mat("wash", "#8FD0FF", 0.0); emit_set(wsm, PL.T_WASH, 0.0); emit_set(wsm, PL.T_WASH + 0.3, 2.5); emit_set(wsm, PL.T_CLEAN - 0.2, 2.5); emit_set(wsm, PL.T_CLEAN + 0.4, 0.0)
    for k in range(16):
        o = sphere(wsm, (0, 0, 0), 0.03, scale=(1, 1, 3.5), seg=8); vis(o, PL.T_WASH, PL.T_CLEAN + 0.5)
        t = PL.T_WASH - 1.0
        while t < PL.T_CLEAN + 0.6:
            a = 2 * math.pi * (k / 16.0 + (t - PL.T_WASH) * 0.8)
            key(o, "location", t, (tx + 0.8 * math.sin(a * 0.5 + k), y + 0.3 * math.sin(a), tz + 0.35 * math.cos(a)), "LINEAR"); t += 0.1
    ev(PL.T_WASH, "flush_home", 0.25, "x_tank_c")
    cm_ = alpha_mat("clean_liquid", "#3F9BE8", 0.0, emit=0.4)
    cl_ = cube(cm_, (tx, y, tz - 0.47), (1.8, 0.5, 0.1), bevel=0.04)
    alpha_set(cm_, PL.T_CLEAN, 0.0); alpha_set(cm_, PL.T_CLEAN + 0.8, 0.8); vis(cl_, PL.T_CLEAN, e("28-06") + 1.0)
    ev(PL.T_CLEAN + 0.1, "choro", 0.3, "x_tank_c")
    # ---- 29-02：管の横に、元の大きさのまるロボの白い影（管の太さが目の大きさくらい）
    ghm = alpha_mat("ghost", "#FFFFFF", 0.8, emit=0.8)   # 文ごとの一覧：0.55 ではうすくて分かりにくかった
    gx_, gz_ = 8.0, -0.68   # 試しの絵：管と同じ高さでは影が管に重なった → 管のすぐ下に並べる
    groot = empty((gx_, y + 0.25, gz_))
    gparts = [sphere(ghm, (gx_, y + 0.25, gz_), 0.17, seg=24), sphere(glow_obj_mat("ghost_eye", "#2FD9C8", 1.5), (gx_, y + 0.41, gz_ + 0.02), 0.055, scale=(1, 0.3, 1), seg=16)]
    for o in gparts: o.parent = groot; o.matrix_parent_inverse = groot.matrix_world.inverted(); vis(o, PL.T_GHOST - 0.05, e("29-02") + 0.8)
    _pop_in(groot, PL.T_GHOST)
    track("x_ghost", groot, 0.0); track("x_pipe29", empty((gx_ + 0.6, y, -0.35)), 0.0)
    ev(PL.T_GHOST, "pop_ui", 0.3, "x_ghost")
    # ---- 29-06：前の方のトイレ 2 つと管 → 1 か所に × → トイレが 3 つ順に暗くなる
    pmat_ = glow_obj_mat("x_pipe6", "#2FD9C8", 3.0)
    lav_xs = PL.X_LAVS + [lx]
    for i, lxx in enumerate(PL.X_LAVS):
        lvm = alpha_mat("x_lav6_%d" % i, "#F4EEDF", 0.55)
        parts_ = [cube(lvm, (lxx, y, 0.75), (0.95, 1.0, 1.5)), cyl(mat("x_bowl6_%d" % i, "#FFFFFF", rough=0.3), (lxx + 0.1, y, 0.2), 0.2, 0.4)]
        parts_ += line_tube("x_pipe6_%d" % i, [(lxx + 0.1, y, 0.0), (lxx + 0.1, y, -0.35), (lx + 0.1, y, -0.35)], pmat_, r=0.08)
        for o in parts_: vis(o, PL.T_LAVS + 0.15 * i, None)
        track("x_lav6_%d" % i, parts_[0], 0.0)
    ev(PL.T_LAVS, "pop_ui", 0.3, "x_lav6_0")
    track("x_clog", empty((PL.CLOG_X, y, -0.35)), 0.0)
    dkm = alpha_mat("lav_dark", "#0B1016", 0.0)
    for i, lxx in enumerate(lav_xs):
        o = cube(dkm if i == 0 else alpha_mat("lav_dark%d" % i, "#0B1016", 0.0), (lxx, y + 0.02, 0.75), (1.0, 1.06, 1.56)); vis(o, PL.T_DARK - 0.1, e("29-06") + 1.0)
        m_ = o.data.materials[0]; alpha_set(m_, PL.T_DARK + 0.4 * i, 0.0); alpha_set(m_, PL.T_DARK + 0.4 * i + 0.3, 0.85)
        ev(PL.T_DARK + 0.4 * i, "putsu", 0.25, "x_clog")
    track("x_lav_c", empty((lx, y, 1.6)), 0.0)
    # 29-01〜29-05：管を細く（文ごとの一覧：0.09 m の管が影のまるロボより太く見え、「細い」に見えなかった）。トイレ → タンクの道だけ、その間は 0.35 倍
    for o in bpy.data.objects:
        if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name in ("route0", "route1", "route2"):
            sc0 = tuple(o.scale)
            key(o, "scale", s("29-01") - 0.3, sc0, "CONSTANT"); key(o, "scale", s("29-01") - 0.25, (0.35, 0.35, 1.0), "CONSTANT"); key(o, "scale", s("29-06") - 0.25, (0.35, 0.35, 1.0), "CONSTANT"); key(o, "scale", s("29-06") - 0.2, sc0)
    track("x_pipe30", empty(((lx + tx) / 2, y, -0.35)), 0.0)
    for i, t_ in enumerate(PL.T_R30): ev(t_, "pi", 0.2, "")
    return None


# ======================================================================== B2：タンクの中（26 の音で測るセンサー）
def ch6_tank():
    cx, cy, cz = PL.TANK
    sm = mat("tank_sensor", "#2C333B", rough=0.35, metal=0.5); pm = mat("tank_sensor_prong", "#AEB7C1", rough=0.25, metal=0.8)
    sx = cx - PL.TANK_R + 0.02; sz = cz + 2.6
    so_ = [cube(sm, (sx + 0.06, cy, sz), (0.14, 0.42, 0.42), bevel=0.02)]
    for dz in (-0.11, 0.11):
        so_.append(cube(pm, (sx + 0.4, cy, sz + dz), (0.56, 0.14, 0.05), bevel=0.012))
    for o in so_: vis(o, s("26-01") - 1.0, None)   # 前の章のタンクの中の絵（承認ずみ）を変えないよう、7章から
    gap = empty((sx + 0.45, cy, sz)); gap.name = "sensor_gap"; track("sensor_gap", gap, 0.0)
    # 26-06：ポップなウンチの層（3 段）が下から上がり、すき間に届く（液は見せない）→ 26-08 の前に下へもどす
    fr = empty((0, 0, 0)); fr.name = "fill_root"
    rnd = random.Random(26); k_ = PL.M_S / PL.M_SMALL * 0.95
    for lay in range(3):
        n_ = 0; tries = 0
        while n_ < 34 and tries < 500:
            tries += 1
            r_ = 2.9 * math.sqrt(rnd.random()); a_ = rnd.uniform(0, 2 * math.pi)
            px_, py_ = cx + r_ * math.cos(a_), cy + r_ * math.sin(a_)
            pb = poo((px_, py_, cz - 0.36 * lay + rnd.uniform(-0.05, 0.05)), k_, "poo_fill%d_%d" % (lay, n_), sparkle=False)
            pb.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); pb.parent = fr
            n_ += 1
    top0, top1 = cz - 0.5, cz + 2.6 - 0.11 - 0.34 * 1.0 + 0.04
    key(fr, "location", -100.0, (0, 0, top0 - cz), "CONSTANT"); key(fr, "location", PL.T_LAYER, (0, 0, top0 - cz))
    key(fr, "location", PL.T_FULL, (0, 0, top1 - cz)); key(fr, "location", s("26-08") - 0.05, (0, 0, top1 - cz), "CONSTANT"); key(fr, "location", s("26-08"), (0, 0, top0 - cz))   # 一瞬の点検：0.2 秒前では、26-07 の終わりに層が下がるのが見えた
    for o in fr.children_recursive:
        if o.type in ("MESH", "CURVE"): vis(o, PL.T_LAYER - 0.1, s("26-08"))
    ev(PL.T_LAYER, "pop_many", 0.25, "sensor_gap")
    # 26-08：すき間に小さな灰色のよごれ
    dt = sphere(mat("dirt", "#8D9298", rough=0.9), (sx + 0.55, cy, sz - 0.075), 0.045, scale=(1.5, 1.1, 0.7), seg=16)
    _pop_in(dt, PL.T_DIRT); vis(dt, PL.T_DIRT - 0.05, None)
    ev(PL.T_DIRT, "putsu", 0.25, "sensor_gap")
