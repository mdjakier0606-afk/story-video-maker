"""Cleft graft close-up, 10 s, 9:16. Shares materials and helpers with scene.py. Units here are about 1 cm.
Run: xvfb-run -a blender -b -P closeup.py -- OUTDIR START END [STEP] [WIDTH] [SAMPLES]"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scene.py')).read().split('# ---------- stump')[0])
UP = Vector((0, 0, 1))
def aim(d): return Vector(d).to_track_quat('Z', 'Y') @ Matrix.Rotation(R.random()*6.28, 3, 'Z').to_quaternion()
LAST = 240; WL = 2.3; RS, RC = .50, .43            # wedge length, rootstock and scion radius

def m_stem(stops, sc):
    def f(n, l, b):
        t = noise(n, l, sc, 8, (1, 1, .22)); r = ramp(n, stops); l.new(t.outputs[0], r.inputs[0])
        v = n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 5; c = n.new('ShaderNodeTexCoord'); l.new(c.outputs['Object'], v.inputs['Vector'])
        s = ramp(n, [(.07, (1, 1, 1)), (.12, (0, 0, 0))]); l.new(v.outputs['Distance'], s.inputs[0])
        m = n.new('ShaderNodeMixRGB'); m.inputs[2].default_value = (.42, .36, .22, 1); l.new(s.outputs[0], m.inputs[0]); l.new(r.outputs[0], m.inputs[1])
        l.new(m.outputs[0], b.inputs['Base Color']); bump(n, l, b, t.outputs[0], .5, .04)
    return f
STOCK = mat('stock', m_stem([(.3, (.055, .13, .02)), (.55, (.11, .21, .035)), (.75, (.20, .24, .07))], 3), rough=.5, spec=.4)
SCION = mat('scionb', m_stem([(.3, (.10, .06, .03)), (.55, (.20, .13, .07)), (.75, (.30, .22, .13))], 3.5), rough=.65)
def m_wood(n, l, b):
    t = noise(n, l, 6, 5, (1, 1, .06)); r = ramp(n, [(.3, (.62, .46, .22)), (.7, (.83, .70, .43))]); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color']); bump(n, l, b, t.outputs[0], .3, .02)
WOOD = mat('wood', m_wood, rough=.45, spec=.45); GREEN = mat('cambium', plain((.24, .50, .05)), rough=.4, spec=.5)
def metal(n, l, b): b.inputs['Base Color'].default_value = (.78, .80, .82, 1); b.inputs['Metallic'].default_value = 1
STEEL = mat('steel', metal, rough=.32); HANDLE = mat('handle', plain((.23, .055, .02)), rough=.35, spec=.5)
FILM = mat('film', plain((.60, .63, .62)), rough=.28, spec=.5)
YOUNG.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .35

def lin(o, path): 
    for fc in o.animation_data.action.fcurves:
        if fc.data_path == path:
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def rs(z): return RS*(1+.02*math.sin(z*2.1)+.05*math.exp(-((z+3.6)/.25)**2))
def opening(z): return .30*max(0, (z+2.6)/2.6)**1.1
QS = [1, .94, .84, .5, .01]
def strip(a, b, n): return [(a+i, a+i+1, b+i+1, b+i) for i in range(n-1)]

# ---------- rootstock: two halves that spread apart ----------
YS = [-1, -.94, -.84, -.5, 0, .5, .84, .94, 1]; AR = [math.radians(-90+180*i/28) for i in range(29)]
opn = []
for s in (1, -1):
    V, F, mi = [], [], []; zs = [-9+9*i/110 for i in range(111)]; prev = None
    for z in zs:
        r = rs(z); a0 = len(V); V += [(s*r*math.cos(a), r*math.sin(a), z) for a in AR]; b0 = len(V); V += [(0, r*y, z) for y in YS]
        if prev:
            q = strip(prev[0], a0, 29); F += q; mi += [0]*len(q); q = strip(prev[1], b0, 9); F += q; mi += [0, 2, 1, 1, 1, 1, 2, 0]
        prev = (a0, b0)
    pr = None
    for i, q in enumerate(QS):
        a0 = len(V); V += [(s*rs(0)*q*math.cos(a), rs(0)*q*math.sin(a), .0) for a in AR]
        if pr is not None: g = strip(pr, a0, 29); F += g; mi += [[0, 2, 1, 1][i-1]]*len(g)
        pr = a0
    o = obj('half', mesh('half', V, F, [STOCK, WOOD, GREEN], mi=mi)); o.shape_key_add(name='B'); k = o.shape_key_add(name='O')
    for v in k.data: v.co.x += s*opening(v.co.z)
    opn.append(k)
for f, v in ((38, 0), (44, .12), (64, .62), (72, .62), (80, .30), (128, .30), (150, 1), (158, .97), (190, .95)):
    for k in opn: k.value = v; k.keyframe_insert('value', frame=f)

# ---------- the leafy top that is cut away ----------
def cyl(r0, r1, h, m, n=32, caps=True, bend=0):
    V, F, mi = [], [], []; H = 30
    for j in range(H+1):
        t = j/H; r = r0+(r1-r0)*t; V += [(r*math.cos(6.28319*i/n)+bend*t*t, r*math.sin(6.28319*i/n), h*t) for i in range(n)]
        if j: F += [((j-1)*n+i, (j-1)*n+(i+1) % n, j*n+(i+1) % n, j*n+i) for i in range(n)]; mi += [0]*n
    if caps:
        for z, r, x in ((0, r0, 0), (h, r1, bend)):
            p = None
            for q, w in zip(QS, (None, 0, 2, 1, 1)):
                a = len(V); V += [(r*q*math.cos(6.28319*i/n)+x, r*q*math.sin(6.28319*i/n), z) for i in range(n)]
                if p is not None: F += [(p+i, p+(i+1) % n, a+(i+1) % n, a+i) for i in range(n)]; mi += [w]*n
                p = a
    return mesh('cyl', V, F, [m, WOOD, GREEN], mi=mi)
top = obj('top', cyl(rs(0), .30, 7, STOCK, bend=.5))
for i in range(9):
    t = .22+.085*i; az = i*2.4+.5; d = Vector((math.cos(az), math.sin(az), 0))
    obj('tl', LEAF1, Vector((.5*t*t, 0, 7*t))+d*.30, (Matrix.Rotation(az, 3, 'Z') @ Matrix.Rotation(-.35, 3, 'Y')).to_quaternion(), R.uniform(17, 23), top).data = LEAF1
g = LEAF1.copy(); g.materials[0] = LEAF
for c in top.children[:6]: c.data = g
top.rotation_mode = 'XYZ'
key(top, 'location', [(21, (0, 0, 0)), (28, (-.9, .3, .25)), (42, (-7.5, 1.5, -7))]); key(top, 'rotation_euler', [(21, (0, 0, 0)), (28, (0, -.28, 0)), (42, (.3, -1.7, .2))]); key(top, 'scale', [(43, 1), (44, 0)])

# ---------- knife: blade along +X from the tip, cutting edge toward -Z ----------
kn = obj('knife', None); kn.rotation_mode = 'XYZ'
V, F, mi = [], [], []; n = 40
for i in range(n+1):
    t = i/n; x = -1.7+4.2*t; top_ = .42; e = -.42+.62*max(0, 1-t/.22)**2.2; th = .055*min(1, .25+t*5)
    V += [(x, 0, e), (x, th*.8, e+.30*(top_-e)), (x, th, top_), (x, -th, top_), (x, -th*.8, e+.30*(top_-e))]
    if i: k = 5*i; F += [(k-5+q, k-5+(q+1) % 5, k+(q+1) % 5, k+q) for q in range(5)]
F += [(0, 1, 2, 3, 4), tuple(5*n+q for q in range(5))]
obj('blade', mesh('blade', V, F, [STEEL], smooth=False), parent=kn)
V, F = [], []
for i in range(31):
    t = i/30; x = 2.4+4.6*t; h = (.40+.07*math.sin(t*9))*(1-max(0, t-.88)**2*40); w = h*.62; V += [(x, w*math.cos(a*.3927), h*math.sin(a*.3927)) for a in range(16)]
    if i: k = 16*i; F += [(k-16+q, k-16+(q+1) % 16, k+(q+1) % 16, k+q) for q in range(16)]
F += [tuple(range(16)), tuple(range(480, 496))]; obj('hd', mesh('hd', V, F, [HANDLE]), parent=kn)
P = math.pi/2; HZ = 1.7                                # HZ: height where the scion waits while it is shaped
wa = math.atan(.31/WL)
kk = [(1, (3.5, -5, .6), (P, 0, -.35)), (12, (1.2, -2.6, .1), (P, 0, -.35)), (22, (-.3, 1.5, 0), (P, 0, -.1)), (29, (3.2, 3.0, 1.5), (P*.6, 0, .3)),
      (38, (0, .1, .62), (0, -.06, P)), (46, (0, .0, -.15), (0, .05, P)), (64, (0, .15, -1.75), (0, -.03, P)), (70, (0, .1, -1.6), (0, 0, P)), (80, (0, .6, 2.2), (0, 0, P)), (86, (2.8, .9, 5.2), (0, 0, P)),
      (92, (.62, .2, HZ+WL+.75), (0, 0, P)), (106, (.12, .0, HZ+.1), (0, 0, P)), (110, (.9, .3, HZ-.4), (0, 0, P)), (114, (1.6, 2.4, HZ+3), (0, 0, P)),
      (119, (-.62, .2, HZ+WL+.75), (0, 0, P)), (132, (-.12, .0, HZ+.1), (0, 0, P)), (136, (-1.2, 1.5, HZ-.3), (0, 0, P)), (146, (-6, 9, HZ+1), (0, 0, P))]
def lerp(a, b, t): return a+(b-a)*t
def lathe(prof, m, sx=1, sy=1, n=28):
    V, F = [], []
    for j, (z, r_) in enumerate(prof):
        V += [(sx*r_*math.cos(6.28319*i/n), sy*r_*math.sin(6.28319*i/n), z) for i in range(n)]
        if j: F += [((j-1)*n+i, (j-1)*n+(i+1) % n, j*n+(i+1) % n, j*n+i) for i in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((len(prof)-1)*n, len(prof)*n))]
    return mesh('la', V, F, [m])
def ball(r_, m, s=(1, 1, 1)):
    return lathe([(-r_*s[2]*math.cos(math.pi*j/14), max(.0005, r_*math.sin(math.pi*j/14))) for j in range(15)], m, s[0], s[1], 20)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'farmer.py')).read().split('class Farmer:')[0])        # the hand that holds the knife, built like the farmer's
def ring(x, th, R_): return Vector((x, R_*.88*math.cos(math.radians(th)), R_*math.sin(math.radians(th))))    # a point beside the handle; 0 = behind it, -90 = below, -180 = viewer's side
hp_ = []; nails = []
for x, r_, end in ((3.30, .335, -212), (4.02, .35, -218), (4.72, .335, -214), (5.34, .29, -205)):
    pts = [ring(x+.10*(th < -100)*(th+100)/-110*-1, th, .40+r_*.93) for th in (35, -20, -62, -104, -146, -180, end)]; rr = [.42, 1.08, 1.0, 1.06, .98, 1.0, .86]; rr[0] = 1.1
    for a, b, p, q in zip(pts, pts[1:], rr, rr[1:]): hp_.append(cone(a, b, r_*p, r_*q))
    t_ = ring(x-.10, end+4, .40+r_*1.68); nails.append((t_, (t_-ring(x-.10, end+4, 0)).normalized(), (ring(x, end, 1)-ring(x, end+25, 1)).normalized(), r_))
th_ = [ring(5.0, 62, 1.15), ring(4.0, 78, .92), ring(3.15, 104, .80), ring(2.45, 118, .76)]
for a, b, p, q in zip(th_, th_[1:], (.56, .47, .42), (.47, .42, .34)): hp_.append(cone(a, b, p, q))
t_ = ring(2.55, 112, 1.10); nails.append((t_, (t_-ring(2.55, 112, 0)).normalized(), Vector((-1, 0, 0)), .40))
hp_ += [ell((4.45, 1.22, .22), (1.55, .62, 1.02)), ell((5.3, 1.35, .55), (1.25, .75, .95)), cone((5.2, 1.4, .5), (7.4, 3.0, 1.3), .92, .80), cone((7.4, 3.0, 1.3), (15, 9.5, 5), .82, 1.35)]
SKIN2 = SKIN.copy(); SKIN2.name = 'skin2'
for q in SKIN2.node_tree.nodes:
    if q.type == 'VALTORGB':
        for e_ in q.color_ramp.elements: e_.color = [c*.66 for c in e_.color[:3]]+[1]
    if q.type == 'TEX_NOISE': q.inputs['Scale'].default_value = 5
    if q.type == 'BUMP': q.inputs['Strength'].default_value = .22
SKIN2.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .62
hb_ = Blob(SKIN2, .085, 5, kn); hb_.set(hp_)
NAIL = mat('nail', plain((.36, .19, .12)), rough=.35, spec=.5)
for p, up_, fw, r_ in nails:
    xx = fw.cross(up_).normalized(); o = obj('nail', ball(1, NAIL, (1, 1, 1)), p-up_*.05, None, parent=kn); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Matrix((xx, up_.cross(xx), up_)).transposed().to_quaternion(); o.scale = (r_*.62, r_*.80, r_*.22)
for f, lo, ro in kk:
    kn.location = lo; kn.rotation_euler = ro; kn.keyframe_insert('location', frame=f); kn.keyframe_insert('rotation_euler', frame=f)
# lean the blade along the wedge face while shaving (blade local X tilt)
for f, v in ((88, 0), (92, wa), (108, wa), (114, 0), (119, -wa), (133, -wa), (138, 0)):
    kn.rotation_euler = (-v, 0, P); kn.keyframe_insert('rotation_euler', index=0, frame=f)
key(kn, 'scale', [(146, 1), (147, 0)])
for fc in kn.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

# ---------- scion with a two-sided wedge, and the slices shaved off it ----------
sc = obj('scion', None); H = 6.2
def rc(z): return RC*(1+.03*math.sin(z*1.7+1)+sum(.13*math.exp(-((z-q)/.16)**2) for q in (3.4, 4.6, 5.6)))
def hx(z): return .012+.31*max(0, z)/WL if z < WL else 9
V, F, mi = [], [], []; zs = [H*i/90 for i in range(91)]; zs = sorted({z for z in zs if abs(z-WL) > .02} | {WL-.001, WL+.001}); NA_, NF_ = 25, 11
n = 2*NA_+2*NF_; FL = [-1, -.96, -.86, -.6, -.3, 0, .3, .6, .86, .96, 1]          # ring = arc, flat, arc, flat
for j, z in enumerate(zs):
    q = rc(z); am = math.acos(min(hx(z)/q, .999)) if z < WL else .05; hh = q*math.cos(am); yy = q*math.sin(am)
    V += [(q*math.cos(am+(math.pi-2*am)*i/(NA_-1)), q*math.sin(am+(math.pi-2*am)*i/(NA_-1)), z) for i in range(NA_)] + [(-hh, -yy*f, z) for f in FL]
    V += [(q*math.cos(math.pi+am+(math.pi-2*am)*i/(NA_-1)), q*math.sin(math.pi+am+(math.pi-2*am)*i/(NA_-1)), z) for i in range(NA_)] + [(hh, yy*f, z) for f in FL]
    if j:
        for i in range(n):
            F.append(((j-1)*n+i, (j-1)*n+(i+1) % n, j*n+(i+1) % n, j*n+i)); u = i % (NA_+NF_); w = 0
            if NA_ <= u < NA_+NF_-1: w = [2, 2, 1, 1, 1, 1, 1, 1, 2, 2][u-NA_]
            mi.append(w if zs[j] < WL else (1 if zs[j-1] < WL and w else 0))
top0 = (len(zs)-1)*n; p = top0
for q, w in zip(QS[1:], (0, 2, 1, 1)):
    a0 = len(V); V += [(V[top0+i][0]*q, V[top0+i][1]*q, H) for i in range(n)]; F += [(p+i, p+(i+1) % n, a0+(i+1) % n, a0+i) for i in range(n)]; mi += [w]*n; p = a0
so_ = obj('scm', mesh('scm', V, F, [SCION, WOOD, GREEN], mi=mi), parent=sc)
so_.data.use_auto_smooth = True; so_.data.auto_smooth_angle = math.radians(40)
key(sc, 'location', [(70, (0, 0, 9)), (86, (0, 0, HZ)), (134, (0, 0, HZ)), (141, (0, 0, .25)), (153, (0, 0, -WL+.06))])
for s, f0, f1 in ((1, 94, 106), (-1, 121, 132)):
    V, F, mi = [], [], []; pr = None
    for j in range(31):
        z = WL*j/30; r = rc(z)+.003; h = min(hx(z), r*.995); am = math.acos(h/r); a0 = len(V)
        V += [(s*r*math.cos(-am+2*am*i/16), r*math.sin(-am+2*am*i/16), z) for i in range(17)]; b0 = len(V); V += [(s*h, r*math.sin(-am+2*am*i/16), z) for i in range(17)]
        if pr: q = strip(pr[0], a0, 17); F += q; mi += [0]*16; q = strip(pr[1], b0, 17); F += q; mi += [1]*16
        pr = (a0, b0)
    F += strip(0, 17, 17); mi += [1]*16
    o = obj('shav', mesh('shav', V, F, [SCION, WOOD], mi=mi), parent=sc); o.rotation_mode = 'XYZ'
    key(o, 'location', [(f0, (0, 0, 0)), (f1, (s*.32, 0, -.05)), (f1+14, (s*3.0, -1.2, -9))]); key(o, 'rotation_euler', [(f0, (0, 0, 0)), (f1, (0, s*.16, 0)), (f1+14, (.6, s*2.6, 0))]); key(o, 'scale', [(f1+14, 1), (f1+15, 0)])
for s, f0 in ((1, 95), (-1, 122)):                 # whole bark that hides the coming cut until the knife is there
    V, F = [], []
    for j in range(41):
        z = -.004+(WL+.30)*j/40; r = rc(max(0, z))+(.008 if j < 37 else .008-.011*(j-36)/4); V += [(s*r*math.cos(b), r*math.sin(b), z) for b in [math.radians(-92+184*i/32) for i in range(33)]]
        if j: F += strip((j-1)*33, j*33, 33)
    o = obj('whole', mesh('whole', V, F, [SCION]), parent=sc); key(o, 'scale', [(1, 1), (f0-1, 1), (f0, 0)], 'CONSTANT')
# buds that wake up at the end
budm = mesh('bud', *(lambda V, F: (V, F))([(.15*math.sin(math.pi*min(1, .12+j/9))*math.cos(i*.6283), .13*math.sin(math.pi*min(1, .12+j/9))*math.sin(i*.6283), .42*j/8) for j in range(9) for i in range(10)], [((j-1)*10+i, (j-1)*10+(i+1) % 10, j*10+(i+1) % 10, j*10+i) for j in range(1, 9) for i in range(10)]), [TWIG])
for z, az, f in ((3.4, -1.9, 196), (4.6, -.5, 192), (5.6, -2.7, 189)):
    d = Vector((math.cos(az), math.sin(az), .75)).normalized(); p = Vector((math.cos(az)*RC*1.02, math.sin(az)*RC*1.02, z)); o = obj('bud', budm, p, aim(d), parent=sc)
    key(o, 'scale', [(f-6, 1), (f+8, 1.5)])
    y = obj('yl', R.choice(WY), p+d*.75, aim(d+UP*.5), parent=sc); key(y, 'scale', [(f, 0), (f+20, 9)])

# ---------- grafting film wound from below the split to above the joint ----------
V, F = [], []; turns = 10; per = 72; tot = turns*per; z0, z1 = -2.75, .55; wd = .52
def sect(z):                                   # (radius, half-gap): the two halves form a stadium shape
    if z < 0: return rs(z), opening(z)
    k = min(1, z/.35); k = k*k*(3-2*k); return rs(0)*(1-k)+rc(z+WL)*k, opening(0)*(1-k)
for i in range(tot+1):
    a = 2*math.pi*i/per-.9; zc = z0+(z1-z0)*i/tot
    for q in range(5):
        z = zc+wd*(q/4-.5); rr, gp = sect(z); e = .035+.035*(1-q/4)+.003*math.sin(a*5+i*.05); ca = math.cos(a); V.append(((rr+e)*ca+gp*max(-1, min(1, ca*6)), (rr+e)*math.sin(a), z+.012*math.sin(a*3+i*.1)))
    if i: k = 5*i; F += [(k-5+q, k-4+q, k+1+q, k+q) for q in range(4)]
fo = obj('film', mesh('film', V, F, [FILM])); bm = fo.modifiers.new('b', 'BUILD'); bm.frame_start = 157; bm.frame_duration = 32

# ---------- backdrop, light, camera ----------
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
tc = n.new('ShaderNodeTexCoord'); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 5.5; t.inputs['Detail'].default_value = 1; l.new(tc.outputs['Generated'], t.inputs['Vector'])
r_ = ramp(n, [(.30, (.02, .06, .018)), (.48, (.07, .19, .04)), (.62, (.22, .40, .10)), (.78, (.72, .80, .48))]); l.new(t.outputs[0], r_.inputs[0])
lp = n.new('ShaderNodeLightPath'); mc = n.new('ShaderNodeMixRGB'); mc.inputs[1].default_value = (.30, .36, .36, 1); l.new(lp.outputs['Is Camera Ray'], mc.inputs[0]); l.new(r_.outputs[0], mc.inputs[2]); l.new(mc.outputs[0], n['Background'].inputs[0])
mr = n.new('ShaderNodeMapRange'); mr.inputs[3].default_value = 1.7; mr.inputs[4].default_value = .7; l.new(lp.outputs['Is Camera Ray'], mr.inputs[0]); l.new(mr.outputs[0], n['Background'].inputs[1])
for nm, en, col, rot in (('sun', 4.2, (1, .92, .78), (50, 0, 62)), ('rim', 2.2, (.85, 1, .8), (65, 0, 205))):
    s_ = bpy.data.lights.new(nm, 'SUN'); s_.energy = en; s_.color = col; s_.shadow_cascade_max_distance = 60; obj(nm, s_).rotation_euler = [math.radians(q) for q in rot]
cam = bpy.data.cameras.new('cam'); cam.lens = 50; co = obj('cam', cam); S.camera = co; tg = obj('tgt', None)
cn = co.constraints.new('TRACK_TO'); cn.target = tg; cn.track_axis = 'TRACK_NEGATIVE_Z'; cn.up_axis = 'UP_Y'
for f, d, an, h, tz in ((1, 16, -58, 4.5, 1.0), (34, 11, -56, 4.6, -.5), (70, 9.5, -52, 4.6, -.7), (90, 13, -54, 4.2, 1.7), (132, 12, -58, 4.0, 1.5), (156, 10, -60, 3.6, -.3), (188, 9.5, -66, 3.2, -.2), (216, 14, -72, 3.2, 1.0)):
    a = math.radians(an); co.location = (d*math.cos(a), d*math.sin(a), h); co.keyframe_insert('location', frame=f); tg.location = (0, 0, tz); tg.keyframe_insert('location', frame=f)
r = S.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x = W; r.resolution_y = W*16//9; r.fps = 24; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95
e = S.eevee; e.taa_render_samples = SPP; e.use_gtao = True; e.gtao_distance = .6; e.gtao_factor = 1.2; e.use_soft_shadows = False; e.shadow_cascade_size = '2048'; e.use_bloom = True; e.bloom_intensity = .02
S.view_settings.view_transform = 'Filmic'; S.view_settings.look = 'High Contrast'; S.view_settings.exposure = -.1; S.frame_end = LAST
import time; t0 = time.time()
for fr in range(F0, F1+1, STEP):
    q = float(np.interp(fr, [1, 161, 180, 187, 219, 240], [1, 134, 153, 157, 189, 216]))   # timed to the voice
    S.frame_set(int(q), subframe=q % 1); r.filepath = f'{OUT}/{fr:04d}.jpg'; bpy.ops.render.render(write_still=True)
print('DONE', time.time()-t0)
