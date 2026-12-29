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
SKIN = mat('skin', plain((.30, .145, .075)), rough=.55); SHIRT = mat('shirt', plain((.72, .24, .05)), rough=.85); PANT = mat('pant', plain((.06, .09, .17)), rough=.9)
STRAW = mat('straw', plain((.66, .47, .20)), rough=.85); BOOT = mat('boot', plain((.05, .035, .025)), rough=.6); DARK = mat('dark', plain((.012, .01, .01)), rough=.3)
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
class Farmer:                                                  # faces local +X, 1.7 m tall
    U, L = .29, .27
    def __init__(s, loc, yaw):
        s.root = obj('farmer', None, loc); s.root.rotation_euler = (0, 0, yaw)
        for y in (-.095, .095):
            obj('leg', lathe([(.07, .062), (.12, .066), (.45, .078), (.8, .10), (.95, .105)], PANT), (0, y, 0), parent=s.root)
            obj('boot', ball(.07, BOOT, (1.75, .95, .9)), (.05, y, .055), parent=s.root)
        obj('hip', lathe([(.80, .09), (.84, .135), (.92, .15), (.965, .15)], PANT, .82, 1.12), parent=s.root)
        s.up = obj('up', None, (0, 0, .88), parent=s.root); s.up.rotation_mode = 'XYZ'
        obj('torso', lathe([(-.02, .135), (.08, .15), (.2, .155), (.35, .175), (.47, .18), (.54, .15), (.585, .085), (.61, .05)], SHIRT, .78, 1.12), parent=s.up)
        obj('neck', lathe([(.55, .052), (.68, .05)], SKIN), parent=s.up)
        s.head = obj('head', None, (.012, 0, .70), parent=s.up); s.head.rotation_mode = 'XYZ'
        obj('h', ball(.098, SKIN, (1, .9, 1.25)), (0, 0, .03), parent=s.head)
        obj('nose', ball(.018, SKIN, (1.1, .9, 1.3)), (.098, 0, .02), parent=s.head)
        for y in (-.036, .036):
            obj('eye', ball(.012, DARK, (.6, 1, 1.2)), (.089, y, .052), parent=s.head)
            obj('brow', ball(.02, DARK, (.4, 1, .22)), (.088, y, .078), parent=s.head)
            obj('ear', ball(.022, SKIN, (.7, .5, 1.3)), (0, y*2.5, .035), parent=s.head)
        obj('mou', ball(.034, DARK, (.35, 1, .22)), (.088, 0, -.018), parent=s.head)
        obj('hat', lathe([(.075, .24), (.083, .245), (.092, .20), (.098, .125), (.16, .112), (.20, .09), (.212, .03)], STRAW), (-.01, 0, 0), parent=s.head)
        s.arm = {}
        for k, y in (('R', -.215), ('L', .215)):
            sh = Vector((0, y, .50))
            u = obj('ua', capsule(s.U, .056, .046, SHIRT), sh, parent=s.up); f = obj('fa', capsule(s.L, .037, .029, SKIN), parent=s.up); h = obj('hand', ball(.042, SKIN, (.75, .95, 1.5)), parent=s.up)
            for q in (u, f, h): q.rotation_mode = 'QUATERNION'
            s.arm[k] = (sh, u, f, h); s.reach(k, sh+Vector((.05, math.copysign(.05, y), -.52)))
    def reach(s, k, p, world=False):                           # two-bone arm; p is the wrist target
        if world: bpy.context.view_layer.update(); p = s.up.matrix_world.inverted() @ Vector(p)
        sh, u, f, h = s.arm[k]; d = Vector(p)-sh; n_ = max(.05, min(d.length, s.U+s.L-.002)); d.normalize()
        c = max(-1, min(1, (s.U**2+n_**2-s.L**2)/(2*s.U*n_)))
        pole = Vector((-.5, math.copysign(.6, sh.y), -.75)); pole = (pole-d*pole.dot(d)).normalized()
        el = sh+d*s.U*c+pole*s.U*math.sqrt(max(0, 1-c*c)); hd = sh+d*n_; fd = (hd-el).normalized()
        u.rotation_quaternion = (el-sh).to_track_quat('Z', 'Y'); f.location = el; f.rotation_quaternion = fd.to_track_quat('Z', 'Y')
        h.location = hd+fd*.035; h.rotation_quaternion = f.rotation_quaternion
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
        w_ = math.sin(t*5)*.02; fm.up.rotation_euler = (0, -.10, 0); fm.head.rotation_euler = (0, -.55, 0)
        fm.root.location.z = max(0, math.sin(t*4.2))**2*.09*(u < .45)
        fm.reach('R', (.24, -.12, 1.02+w_)); fm.reach('L', (.30, .20, .98-w_) if u < .6 else (.06, .30, .02))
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
    def upd(u, t):
        prog = lerp(-.38, .20, min(1, u/.56)); on = u < .58; yy = .16*math.sin(t*9.5) if on else 0
        sw.location = (prog, yy-.10-seg(u, .57, .66)*2.2, .74+.20*prog+.004); sw.rotation_euler = (0, -math.atan(.20), 0); sw.scale = (1,)*3 if u < .64 else (.0001,)*3
        th = 1.45*max(0, (u-.60)/.40)**2.3; g_.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(th, 4, 'Y') @ Matrix.Translation(-piv)
        for o, ph, y0, v in dust:
            q = (t*1.6+ph) % 1; o.location = (prog-.36-.25*q*v, y0-.25+.1*v*q, max(.012, .66+.10*q-1.0*q*q)) if on else (0, 0, -5)
        v = seg(u, .55, .95); a = math.radians(lerp(-128, -112, u)); d = lerp(2.9, 7.2, v)
        co.location = (d*math.cos(a), d*math.sin(a), lerp(1.45, 1.7, v)); tg.location = (.5*v, 0, lerp(.95, 2.3, v)); cam.lens = lerp(36, 28, v)
elif SHOT == 's4':                                             # shoots burst out
    base = lambda u: 6+44*(.35*seg(u, .02, .97)+.65*u)
    def upd(u, t): shot_cam(u, (1.75, -128, 1.32, (0, 0, .74), 40), (2.0, -92, 1.18, (0, 0, .92), 38))
elif SHOT == 's5':                                             # weak shoots removed
    base = lambda u: lerp(50, 51.5, u/.5) if u < .5 else lerp(51.5, 67.5, min(1, (u-.5)/.42))
    for o in COL.objects:                                      # let every cut shoot reach the ground before the shot ends
        if o.name.split('.')[0] == 's' and o.animation_data:
            for fc in o.animation_data.action.fcurves:
                for k in fc.keyframe_points:
                    for h in (k.handle_left, k.co, k.handle_right): h.x = 53+(h.x-53)*.45
    def upd(u, t): shot_cam(u, (2.55, -96, 1.75, (0, 0, .86), 38), (2.3, -62, 1.95, (0, 0, .82), 38))
elif SHOT == 's7':                                             # leaves, branches, flowers
    base = lambda u: lerp(94, 158, u*.96)
    def upd(u, t): shot_cam(u, (3.0, -104, 1.35, (0, 0, 1.05), 38), (5.0, -84, 1.35, (0, 0, 1.42), 36))
else:                                                          # s8 picking by hand, s9 closing view
    camd = Vector((math.cos(math.radians(-78)), math.sin(math.radians(-78)), 0)); side_ = Vector((-camd.y, camd.x, 0))
    cand = [p for p in PICK if 1.02 < p[1].z < 1.55 and p[1].dot(side_) > .55 and p[1].dot(camd) > -.35]
    fo_, fp, fs_ = max(cand or PICK, key=lambda p: p[1].dot(side_)+.5*p[1].dot(camd))
    par = fo_.parent; loc0 = fo_.location.copy(); fo_.animation_data_clear(); fo_.scale = (fs_,)*3
    stand = Vector((fp.x, fp.y, 0))+side_*.42+camd*.16; dr = fp-stand
    fm = Farmer((stand.x, stand.y, float(gz(stand.x, stand.y))), math.atan2(dr.y, dr.x))
    bk = obj('basket', lathe([(0, .13), (.05, .16), (.16, .19), (.17, .20), (.185, .20), (.185, .175), (.13, .165)], WICK), stand+camd*.50-side_*.05)
    RIPE = FRUIT.copy(); RIPE.node_tree.animation_data_clear(); FMR = FM.copy(); FMR.materials[0] = RIPE     # basket is ripe from the start
    for n_ in RIPE.node_tree.nodes:
        if n_.type == 'MIX_RGB': n_.inputs[0].default_value = 1
    for i in range(9):
        a = i*2.4; q = Matrix.Rotation(1.4, 3, 'X').to_quaternion() @ Matrix.Rotation(a, 3, 'Z').to_quaternion()
        obj('bf', FMR, bk.location+Vector((.04*math.sqrt(i)*math.cos(a), .04*math.sqrt(i)*math.sin(a), .25+.012*(i % 3)-.05)), q, 1.25)
    if SHOT == 's8': base = lambda u: lerp(168, 192, min(1, u/.34))
    else:
        base = lambda u: 192
        g_ = giant(); g_.location = (-7.5, 7.5, 0)
        o = bpy.data.objects.new('stump2', bpy.data.objects['stump'].data); COL.objects.link(o); o.location = (-7.5, 7.5, 0)
    def upd(u, t):
        k1, k2 = (seg(u, .28, .52), seg(u, .60, .88)) if SHOT == 's8' else (1, 1)
        fm.up.rotation_euler = (0, .10*k1*(1-k2), 0); fm.head.rotation_euler = (0, lerp(-.12, .18, k2), 0); bpy.context.view_layer.update()
        M = fm.up.matrix_world.copy(); hand0, show, grab = M @ Vector((.10, -.27, .02)), M @ Vector((.36, -.10, .36)), fp-UP*.04*fs_
        p = hand0.lerp(grab, k1).lerp(show, k2); dirp = (p-(M @ fm.arm['R'][0])).normalized(); fm.reach('R', p-dirp*.075, True)
        fo_.location = loc0.lerp(show-par.matrix_world.translation+UP*.04*fs_+dirp*.03, k2)
        if SHOT == 's8': shot_cam(u, (5.6, -90, 1.5, (fp.x*.6, fp.y*.6, 1.12), 38), (4.0, -84, 1.45, (stand.x*.80, stand.y*.80, 1.10), 38))
        else: shot_cam(u, (6.6, -80, 1.6, (stand.x*.45, stand.y*.45, 1.3), 36), (10.4, -64, 2.2, (-.9, 1.4, 2.6), 33))
so.rotation_euler[2] = math.radians({'s3': 0, 's4': 14, 's5': 22}.get(SHOT, 40))
t0 = time.time()
for i in range(FIRST, LEN+1, ST):
    u = (i-1)/(LEN-1); q = base(u); S.frame_set(int(q), subframe=q % 1); upd(u, (i-1)/24)
    r.filepath = f'{OUTD}/{SHOT}_{i:04d}.jpg'; bpy.ops.render.render(write_still=True)
print('DONE', SHOT, time.time()-t0)
