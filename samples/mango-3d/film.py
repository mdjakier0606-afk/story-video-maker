"""Outdoor shots of the full film (every shot except the graft close-up). Builds on scene.py.
Run: xvfb-run -a blender -b -P film.py -- OUTDIR SHOT FIRST STEP [WIDTH] [SAMPLES]   (SHOT: s1 s2 s3 s4 s5 s7 s8 s9)"""
import os, sys
_a = sys.argv[sys.argv.index('--')+1:]
OUTD, SHOT, FIRST, ST = _a[0], _a[1], int(_a[2]), int(_a[3])
W_ = _a[4] if len(_a) > 4 else '720'; SP_ = _a[5] if len(_a) > 5 else '8'
sys.argv = sys.argv[:sys.argv.index('--')+1]+[OUTD, '1', '0', '1', W_, SP_]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scene.py')).read())      # builds the world, renders nothing
LEN = dict(s1=108, s2=134, s3=96, s4=106, s5=110, s7=101, s8=115, s9=72)[SHOT]
for o in (co, tg, so): o.animation_data_clear()
cam.dof.use_dof = SHOT in ('s4', 's5')
def ease(x): x = max(0, min(1, x)); return x*x*(3-2*x)
def seg(x, a, b): return ease((x-a)/(b-a))
def lerp(a, b, t): return a+(b-a)*t

# ---------- farmer ----------
STRAW = mat('straw', plain((.66, .47, .20)), rough=.85);
WICK = mat('wick', plain((.38, .21, .08)), rough=.9); BGC = mat('core', plain((.012, .045, .010)), rough=1)
def lathe(prof, m, sx=1, sy=1, n=28):
    V, F = [], []
    for j, (z, r_) in enumerate(prof):
        V += [(sx*r_*math.cos(6.28319*i/n), sy*r_*math.sin(6.28319*i/n), z) for i in range(n)]
        if j: F += [((j-1)*n+i, (j-1)*n+(i+1) % n, j*n+(i+1) % n, j*n+i) for i in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((len(prof)-1)*n, len(prof)*n))]
    return mesh('la', V, F, [m])
def capsule(L, r0, r1, m):
    P_ = [(-r0*math.cos(a), r0*math.sin(a)) for a in (.05, .5, 1, 1.4)]
    P_ += [(L*t, r0+(r1-r0)*t) for t in (.1, .4, .7, .95)]+[(L+r1*math.sin(a), r1*math.cos(a)) for a in (.2, .7, 1.2, 1.5)]
    return lathe(P_, m, n=16)
def ball(r_, m, s=(1, 1, 1)):
    return lathe([(-r_*s[2]*math.cos(math.pi*j/14), max(.0005, r_*math.sin(math.pi*j/14))) for j in range(15)], m, s[0], s[1], 20)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'farmer.py')).read())
hero = [o for o in COL.objects if o.name.split('.')[0] in ('s', 'sc', 'l', 'wt', 'scion', 'm', 'tape', 't', 'bud', 'b', 'tw', 'y', 'w', 'p', 'st', 'f')]
def hide(objs):
    for o in objs: o.hide_render = True

# ---------- the old giant (rooted on the same stump) ----------
def giant():
    root = obj('giant', None); NH2 = 46; V, F = [], []
    def cen(h): return .10*math.sin(h*.9), .08*math.sin(h*.7+1)
    c0 = cen(0)
    for j in range(NH2+1):
        t = j/NH2; h = 4.6*t; b = cen(h)
        for i in range(NA):
            a = 2*math.pi*i/NA; r_ = rad(a, .75)*(1-.34*t); x, y = r_*math.cos(a), r_*math.sin(a)
            V.append((x+b[0]-c0[0], y+b[1]-c0[1], slope(x, y)*(1-t)+(.74+h)*t))
        if j: F += [((j-1)*NA+i, (j-1)*NA+(i+1) % NA, j*NA+(i+1) % NA, j*NA+i) for i in range(NA)]
    F.append(tuple(range(NA))[::-1]); obj('gtr', mesh('gt', V, F, [BARK, CUT], mi=[0]*(len(F)-1)+[1]), parent=root)
    b = cen(4.6); top_ = Vector((b[0]-c0[0], b[1]-c0[1], 5.2)); blobs = []
    for i in range(11):
        a = i*2.4; el = .35+.11*i; d = Vector((math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el))); L_ = R.uniform(2.3, 3.0); q = top_+Vector((d.x*L_*1.05, d.y*L_*1.05, d.z*L_*1.1+.3))
        obj('gb', curve([top_-UP*.9, top_+d*.7, top_+(q-top_)*.6+UP*.15, q], .15, BARK, .25), parent=root); blobs.append((q, R.uniform(1.15, 1.5)))
    blobs.append((top_+UP*1.9, 1.7))
    for q, r_ in blobs:
        obj('core', ball(r_*.60, BGC, (1.1, 1.1, .85)), q, parent=root)
        for _ in range(115):
            d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.1, .9))).normalized()
            obj('gl', R.choice(WH), q+Vector((d.x*1.1, d.y*1.1, d.z*.85))*r_*R.uniform(.8, 1), aim(d+UP*.25), R.uniform(1.5, 2.1), root)
        for _ in range(8):
            a = R.random()*6.28; p = q+Vector((math.cos(a)*r_*1.12, math.sin(a)*r_*1.12, -r_*.32))
            obj('gf', FM, p, None, R.uniform(2.0, 2.5), root); obj('gs', curve([p, p+UP*.35], .008, TWIG, 1), parent=root)
    return root

# ---------- shots ----------
def shot_cam(u, a, b, k=ease):                                 # a, b = (distance, angle, height, target, lens)
    t = k(u); d, an, h, lens = (lerp(a[i], b[i], t) for i in (0, 1, 2, 4)); T = Vector(a[3]).lerp(Vector(b[3]), t); an = math.radians(an)
    co.location = (T.x+d*math.cos(an), T.y+d*math.sin(an), h); tg.location = T; cam.lens = lens
base = lambda u: 1                                             # which moment of scene.py's time-lapse to show
if SHOT == 's1':                                               # stump to fruit in one breath
    base = lambda u: 1+191*min(1, u/.92)
    def upd(u, t): shot_cam(u, (2.7, -118, 1.4, (0, 0, .75), 38), (6.0, -72, 1.55, (0, 0, 1.33), 38), lambda x: seg(x, .25, .85))
elif SHOT == 's2':                                             # fruit out of reach
    base = lambda u: 192
    hide(hero); g_ = giant(); fm = Farmer((1.25, -1.75, 0), math.radians(125))
    def upd(u, t):
        v = seg(u, .34, .60)*(1-seg(u, .72, .86)); d = lerp(6.0, 8.6, v); a = math.radians(-80+6*u)
        co.location = (.45+d*math.cos(a), -.6+d*math.sin(a), lerp(1.25, 1.1, v)); tg.location = (.45, -.6, lerp(1.35, 5.6, v)); cam.lens = lerp(36, 31, v)
        c = (t % 1.05)/1.05 if u < .46 else 0                     # crouch, stretch, small jump, land
        cr = math.sin(math.pi*min(1, c/.42)) if c < .42 else (.55*math.sin(math.pi*(c-.80)/.20) if c > .80 else 0); up_ = max(0, math.sin(math.pi*(c-.42)/.38)) if .42 < c < .80 else 0
        fm.face(t, 0, 1-seg(u, .74, .88)); dn = seg(u, .74, .88); w_ = .012*math.sin(t*6); z_ = 1.50-.15*cr+.10*up_; sh_ = Vector((0, 0, 0))
        fm.pose(z=.96-.13*cr, dz=.16*up_, lean=-.05+.12*cr, hp=-.55+.45*dn, hy=.30*dn, feet={k: (.02*y, 0, .45*up_) for k, y in (('R', -1), ('L', 1))},
                hands={'R': (Vector((.20, -.20, z_+.32*(1-.0*cr)+.16*up_+w_)), (.25, .1, 1), (.9, 0, -.2), .12+.3*(1-up_)), **({'L': (Vector((.24, .20, z_+.26+.16*up_-w_)), (.25, -.1, 1), (.9, 0, -.2), .12+.3*(1-up_))} if dn < .02 else {'L': (Vector((.24, .20, z_+.26)).lerp(Vector((.05, .30, .88)), dn), Vector((.25, -.1, 1)).lerp(Vector((.35, .1, -1)), dn), Vector((.9, 0, -.2)).lerp(Vector((-.1, -1, 0)), dn), .38)})})
elif SHOT == 's3':                                             # saw, then the giant tips over
    base = lambda u: 192
    hide(hero); g_ = giant(); sw = obj('saw', None); sw.rotation_mode = 'XYZ'; V, F = [], []; nt = 46
    for i in range(nt+1):
        y = -.75+1.35*i/nt; k = -.13-.05*(1-i/nt); V += [(.022 if i % 2 else 0, y, 0), (k, y, .0025), (k, y, -.0025)]
        if i: k = 3*i; F += [(k-3, k-2, k+1, k), (k-3, k, k+2, k-1), (k-2, k-1, k+2, k+1)]
    obj('sb', mesh('sb', V, F, [mat('steel2', plain((.55, .57, .60)), rough=.3, spec=.9)], smooth=False), parent=sw)
    H_ = [(-.10, -.74), (-.25, -.76), (-.30, -.86), (-.27, -.97), (-.12, -.99), (-.03, -.93), (-.03, -.80), (-.10, -.74)]
    obj('sh', curve([Vector((x, y, 0)) for x, y in H_], .024, WOOD2, 1), parent=sw)
    dust = [(obj('du', ball(.0055, STRAW), (0, 0, -5)), R.random(), R.uniform(-.25, .1), R.uniform(.3, 1)) for _ in range(46)]
    piv = Vector((.31, 0, slope(.31, 0)))
    fm = Farmer((-.34, -1.42, .0), math.radians(90)); A_ = .57     # he saws, then a cut to a wide view where he stands clear of the fall
    def upd(u, t):
        on = u < A_; prog = lerp(-.22, .16, min(1, u/A_)); ph_ = math.sin(t*9.5); yy = .15*ph_+.10
        sw.location = (prog, yy, .74+.03*prog+.004); sw.rotation_euler = (0, -math.atan(.03), 0)
        th = 1.45*max(0, (u-.60)/.40)**2.3; g_.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(th, 4, 'Y') @ Matrix.Translation(-piv)
        for o, ph, y0, v in dust:
            q = (t*1.6+ph) % 1; o.location = (prog-.20-.25*q*v, y0-.25+.1*v*q, max(.012, .66+.10*q-1.0*q*q)) if on else (0, 0, -5)
        fm.face(t, 0, 0 if on else .8, (.8, 2.9))
        if on:
            fm.place((-.36+.5*(prog+.03), -1.40, float(gz(-.36, -1.4))+.02), math.radians(90))
            gp = fm.world(Vector((prog-.20, yy-.975, sw.location.z))); w_, f_, n_ = fist(gp, (0, 1, 0), (.15, 0, -1), -1, .25)
            kn = Vector((.30, .20, .60)); ln_ = .80+.05*ph_
            fm.pose(x=-.02+.035*ph_, z=.87, lean=ln_, twist=.10+.13*ph_, hp=-.30, feet={'R': (-.26, 0, .10), 'L': (.24, 0, 0)}, hands={'R': (w_, f_, n_, 1.02), 'L': (kn, (.8, -.35, -.55), (-.2, 0, -1), .45)})
            a = math.radians(lerp(-166, -156, u/A_)); d = lerp(3.15, 2.95, u/A_); co.location = (-.1+d*math.cos(a), -.55+d*math.sin(a), 1.25); tg.location = (-.05, -.62, .93); cam.lens = 34
        else:
            v = seg(u, A_, 1); fm.place((-1.25, -.85, float(gz(-1.25, -.85))+.01), math.radians(25)); sw.location = fm.M @ Vector((.02, -.31, .62)); sw.rotation_euler = (0, 0, 0)
            sw.matrix_world = fm.M @ Matrix.Translation((.14, -.30, .74)) @ Matrix.Rotation(-1.38, 4, 'Y') @ Matrix.Rotation(-math.pi/2, 4, 'Z') @ Matrix.Translation((.20, .97, 0))        # blade up
            w_, f_, n_ = fist((.14, -.30, .74), (.98, 0, -.19), (0, 1, 0), -1, .1)
            fm.pose(lean=-.04-.03*v, hp=-.18+.25*v, hy=-.45, twist=-.10, hands={'R': (w_, f_, n_, 1.0), 'L': (Vector((.12, .27, .90)), (.2, 0, -1), (0, -1, 0), .4)})
            a = math.radians(lerp(-114, -109, v)); d = lerp(6.6, 7.3, v); co.location = (d*math.cos(a), d*math.sin(a), 1.65); tg.location = (.35, 0, lerp(2.0, 1.75, v)); cam.lens = 28
elif SHOT == 's4':                                             # shoots burst out
    base = lambda u: 6+44*(.35*seg(u, .02, .97)+.65*u)
    def upd(u, t): shot_cam(u, (1.75, -128, 1.32, (0, 0, .74), 40), (2.0, -92, 1.18, (0, 0, .92), 38))
elif SHOT == 's5':                                             # weak shoots removed
    base = lambda u: lerp(50, 51.5, u/.5) if u < .5 else lerp(51.5, 67.5, min(1, (u-.5)/.42))
    base = lambda u: lerp(48, 52, u)
    wk_ = [o for o in COL.objects if o.name.split('.')[0] == 's' and o.animation_data]
    P0 = {}
    for o in wk_: S.frame_set(40); P0[o] = o.location.copy(); o.animation_data_clear(); o.scale = (1, 1, 1); o.rotation_euler = (0, 0, 0)
    ang = lambda o: math.degrees(math.atan2(P0[o].y, P0[o].x)) % 360
    wk_.sort(key=lambda o: {1: 0, 2: 1, 3: 2, 0: 3}[int(ang(o)//90)]); CT = [1.25, 2.05, 2.85, 3.65]     # shoots in the order he reaches them, and when he cuts each
    yaw = math.radians(225); hd_ = Vector((math.cos(yaw), math.sin(yaw), 0)); fm = Farmer(-hd_*.80+UP*float(gz(.56, .56))+UP*.02, yaw)
    sec = obj('sec', None); sec.rotation_mode = 'QUATERNION'; GRP = mat('grip', plain((.50, .03, .02)), rough=.4, spec=.5); STL = mat('steel3', plain((.50, .52, .55)), rough=.25, spec=.9); hv = []
    for s_ in (1, -1):                                         # +Z points along the blades, the pivot is at the origin
        h_ = obj('hv', None, parent=sec); h_.rotation_mode = 'XYZ'; hv.append((h_, s_))
        obj('hg', curve([Vector((0, 0, 0)), Vector((s_*.014, 0, -.03)), Vector((s_*.019, 0, -.075)), Vector((s_*.012, 0, -.125))], .0075, GRP, 1), parent=h_)
        obj('hb', mesh('hb', [(-s_*.006, 0, -.004), (-s_*.017, .0, .02), (-s_*.012, 0, .05), (0, 0, .064), (s_*.002, 0, .02), (s_*.004, 0, -.004)]+[(-s_*.006, s_*.004, -.004), (-s_*.017, s_*.004, .02), (-s_*.012, s_*.003, .05), (0, s_*.001, .064), (s_*.002, s_*.004, .02), (s_*.004, s_*.004, -.004)],
            [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)]+[(q, (q+1) % 6, 6+(q+1) % 6, 6+q) for q in range(6)], [STL], smooth=False), parent=h_)
    tgt_ = [P0[o]+Vector((P0[o].x, P0[o].y, 0)).normalized()*.022+UP*.055 for o in wk_]
    def upd(u, t):
        fm.face(t, .15, 0, (.7, 2.4, 4.0)); k = 0; cl = 0
        for o, c in zip(wk_, CT):                                # the cut shoot tips away and drops
            q = max(0, t-c-.04); d = Vector((P0[o].x, P0[o].y, 0)).normalized(); d2 = Matrix.Rotation(1.0 if o is wk_[3] else 0, 3, 'Z') @ d; e_ = min(1, q/.5); gr = float(gz(d2.x*.8, d2.y*.8))+.045
            z_ = P0[o].z+.10*e_-(P0[o].z+.10-gr)*e_*e_; o.location = P0[o]*(1-min(1, e_*1.6))+(P0[o]+d2*.0)*min(1, e_*1.6)+d2*.50*e_; o.location.z = z_ if q else P0[o].z
            ax = Vector((-d2.y, d2.x, 0)); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Matrix.Rotation(1.55*ease(e_), 3, ax).to_quaternion(); cl = max(cl, 1-min(1, abs(t-c)/.13))
        rest = Vector((.30, .10, 1.12)); rest = fm.M @ rest       # tool tip path: hover, dip to the shoot, cut, lift, next
        keys = [(-1, rest), (.45, rest)]
        for g_, c in zip(tgt_, CT): keys += [(c-.10, g_), (c+.10, g_)]
        keys += [(CT[-1]+.55, rest), (9, rest)]
        for (ta, pa), (tb, pb) in zip(keys, keys[1:]):
            if ta <= t <= tb: v = ease((t-ta)/(tb-ta)); tip = pa.lerp(pb, v)+UP*(.17 if (pb-pa).length > .02 else 0)*math.sin(math.pi*v); break
        far = min(1, max(0, (hd_.dot(tip)+.25)/.5)); T_ = (hd_*.75-UP*.66).normalized(); lt = fm.world(tip)
        Tl = Vector((.75, 0, -.66)).normalized(); piv_ = lt-Tl*.040; gp = piv_-Tl*.072; w_, f_, n_ = fist(gp, Tl, (.1, 1, .25), -1, .75)
        ln_ = .62+.32*far; fm.pose(x=.06, z=.92-.03*far, lean=ln_, twist=.55*max(-.6, min(.6, lt.y))+.10, hp=-.10, feet={'R': (-.02, 0, 0), 'L': (-.10, 0, 0)}, hands={'R': (w_, f_, n_, .95-.18*(1-cl)), 'L': (Vector((.12, .24, .66)), (.5, -.2, -.8), (-.6, -.3, -.4), .4)})
        M3 = fm.M.to_3x3(); zc = M3 @ Tl; xc = (M3 @ f_); xc = (xc-zc*xc.dot(zc)).normalized(); sec.rotation_quaternion = Matrix((xc, zc.cross(xc), zc)).transposed().to_quaternion(); sec.location = fm.M @ piv_
        for h_, s_ in hv: h_.rotation_euler = (0, s_*(.26*(1-cl)), 0)
        shot_cam(u, (3.25, -92, 1.62, (.10, .12, 1.02), 38), (2.95, -66, 1.72, (.12, .12, 1.0), 38))
elif SHOT == 's7':                                             # leaves, branches, flowers
    base = lambda u: lerp(94, 158, u*.96)
    def upd(u, t): shot_cam(u, (3.0, -104, 1.35, (0, 0, 1.05), 38), (5.0, -84, 1.35, (0, 0, 1.42), 36))
else:                                                          # s8 picking by hand, s9 closing view
    camd = Vector((math.cos(math.radians(-78)), math.sin(math.radians(-78)), 0)); side_ = Vector((-camd.y, camd.x, 0))
    cand = [p for p in PICK if 1.02 < p[1].z < 1.55 and p[1].dot(side_) > .55 and p[1].dot(camd) > -.35]
    fo_, fp, fs_ = max(cand or PICK, key=lambda p: p[1].dot(side_)+.5*p[1].dot(camd))
    par = fo_.parent; loc0 = fo_.location.copy(); fo_.animation_data_clear(); fo_.scale = (fs_,)*3
    stand = Vector((fp.x, fp.y, 0))+side_*.47+camd*.17; dr = fp-stand
    fm = Farmer((stand.x, stand.y, float(gz(stand.x, stand.y))), math.atan2(dr.y, dr.x)); toc = (fm.M.to_3x3().inverted() @ camd); tsg = math.copysign(1, toc.y)
    bk = obj('basket', lathe([(0, .13), (.05, .16), (.16, .19), (.17, .20), (.185, .20), (.185, .175), (.13, .165)], WICK), stand+camd*.42-side_*.42)
    RIPE = FRUIT.copy(); RIPE.node_tree.animation_data_clear(); FMR = FM.copy(); FMR.materials[0] = RIPE     # basket is ripe from the start
    for n_ in RIPE.node_tree.nodes:
        if n_.type == 'MIX_RGB': n_.inputs[0].default_value = 1
    for i in range(9):
        lay = i < 6; a = i*math.pi/3+.3; c_ = side_*(.095*math.cos(a) if lay else .05*(i-7))+camd*(.080*math.sin(a) if lay else .03*(-1)**i)
        d_ = Matrix.Rotation((-.7, .5, .15, -.3, .8, -.1, .45, -.5, .2)[i], 3, 'Z') @ side_*(-1)**i; q = (-(d_-UP*.12*(-1)**i)).normalized().to_track_quat('Z', 'Y')     # lying down, seen from the side
        obj('bf', FMR, bk.location+c_+UP*(.185 if lay else .245)+q @ Vector((0, 0, .062*1.3)), q, 1.3)
    if SHOT == 's8': base = lambda u: lerp(168, 192, min(1, u/.34))
    else:
        base = lambda u: 192
        g_ = giant(); g_.location = (-7.5, 7.5, 0)
        o = bpy.data.objects.new('stump2', bpy.data.objects['stump'].data); COL.objects.link(o); o.location = (-7.5, 7.5, 0)
    def upd(u, t):
        wk = min(1, .50+.50*u/.25) if SHOT == 's8' else 1; k1, k2 = (seg(u, .27, .50), seg(u, .58, .84)) if SHOT == 's8' else (1, 1)
        fm.face(t, seg(u, .62, .85) if SHOT == 's8' else 1, .5*seg(u, .7, .9), (.75, 2.6, 4.45) if SHOT == 's8' else (1.3, 2.7)); g, sw_ = fm.walk(wk); br = .004*math.sin(t*2.2)
        ctr = fp-UP*.062*fs_; Cg = fm.world(ctr); f0 = Vector((1, 0, .25)).normalized(); n0 = Vector((-.15, 0, 1))           # cup the mango from below
        grab = Cg-f0*.068-(n0-f0*n0.dot(f0)).normalized()*(.016+.056*fs_)
        a_ = dict(lean=.03+.10*k1*(1-k2), twist=tsg*.62*k2, hp=lerp(lerp(.05, -.10, k1), .16, k2)*1.0, hy=tsg*.55*k2*(1-.25*seg(u, .9, 1)))
        T2 = Matrix.Rotation(a_['twist'], 3, 'Z'); show = Vector((g['x'], 0, .905))+T2 @ Vector((.33, -.10, .30+br)); idle = Vector((g['x']+.07+.16*sw_, -.255, .87+.03*abs(sw_)))
        w1 = idle.lerp(grab, k1); w1.z -= .10*math.sin(math.pi*k1); w1 = w1.lerp(show, k2); w1.z += .03*math.sin(math.pi*k2)*0
        f1 = Vector((.25+.3*sw_, 0, -1)).lerp(f0, k1).lerp(T2 @ Vector((.55, .80, .12)), k2); n1 = Vector((-.1, 1, .05)).lerp(n0, k1).lerp(Vector((0, 0, 1))+T2 @ Vector((-.25, 0, 0)), k2)
        cl = lerp(.38, .16, seg(k1, .2, .8)); cl = lerp(cl, .46, seg(u, .50, .57) if SHOT == 's8' else 1)
        fm.pose(**g, **a_, hands={'R': (w1, f1, n1, cl), 'L': (Vector((g['x']+.07-.16*sw_, .255, .87+.03*abs(sw_))), (.25-.3*sw_, 0, -1), (-.1, -1, 0), .38)})
        if k2 > 0:
            f1.normalize(); nn = (n1-f1*n1.dot(f1)).normalized(); Cw = fm.M @ (w1+f1*.068+nn*(.016+lerp(.056, .043, k2)*fs_)); ax = fm.M.to_3x3() @ f1.cross(nn)
            q1 = Matrix.Rotation(0, 3, 'Z').to_quaternion(); q2 = (-ax).to_track_quat('-Z', 'Y'); Q = q1.slerp(q2, k2); fo_.rotation_mode = 'QUATERNION'; fo_.rotation_quaternion = Q
            fo_.location = Cw+Q @ Vector((0, 0, .062*fs_))-par.matrix_world.translation
        else: fo_.location = loc0
        if SHOT == 's8': shot_cam(u, (5.6, -90, 1.5, (fp.x*.6, fp.y*.6, 1.12), 38), (2.75, -80, 1.42, (stand.x*.86, stand.y*.86, 1.12), 38))
        else: shot_cam(u, (6.6, -80, 1.6, (stand.x*.45, stand.y*.45, 1.3), 36), (10.4, -64, 2.2, (-.9, 1.4, 2.6), 33))
so.rotation_euler[2] = math.radians({'s3': 0, 's4': 14, 's5': 22}.get(SHOT, 40))
t0 = time.time()
for i in range(FIRST, LEN+1, ST):
    u = (i-1)/(LEN-1); q = base(u); S.frame_set(int(q), subframe=q % 1); upd(u, (i-1)/24)
    r.filepath = f'{OUTD}/{SHOT}_{i:04d}.jpg'; bpy.ops.render.render(write_still=True)
print('DONE', SHOT, time.time()-t0)
