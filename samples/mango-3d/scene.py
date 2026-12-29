"""Mango renewal time-lapse, 8 s, 9:16. Blender 3.6 (EEVEE).
Run: xvfb-run -a blender -b -P scene.py -- OUTDIR START END [STEP] [WIDTH] [SAMPLES]"""
import bpy, sys, math, random
import numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--')+1:]
OUT, F0, F1 = A[0], int(A[1]), int(A[2])
STEP = int(A[3]) if len(A) > 3 else 1
W = int(A[4]) if len(A) > 4 else 720
SPP = int(A[5]) if len(A) > 5 else 16
R = random.Random(7); rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; COL = S.collection

# ---------- materials ----------
def mat(name, build, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    b = n['Principled BSDF']; b.inputs['Roughness'].default_value = kw.get('rough', .8)
    b.inputs['Specular'].default_value = kw.get('spec', .25)
    build(n, l, b); return m
def ramp(n, stops):
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1)
    return r
def noise(n, l, scale, detail=6, stretch=None):
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail
    c = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
    if stretch: mp.inputs['Scale'].default_value = stretch
    l.new(c.outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], t.inputs['Vector']); return t
def bump(n, l, b, src, s, d=.02):
    k = n.new('ShaderNodeBump'); k.inputs['Strength'].default_value = s; k.inputs['Distance'].default_value = d
    l.new(src, k.inputs['Height']); l.new(k.outputs[0], b.inputs['Normal'])
def m_bark(n, l, b):
    t = noise(n, l, 9, 5, (1, 1, .28)); r = ramp(n, [(.3, (.045, .028, .018)), (.55, (.16, .105, .07)), (.75, (.30, .22, .155))])
    l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color']); bump(n, l, b, t.outputs[0], 1, .05)
def m_cut(n, l, b):
    c = n.new('ShaderNodeTexCoord'); w = n.new('ShaderNodeTexWave'); w.wave_type = 'RINGS'; w.rings_direction = 'Z'
    w.inputs['Scale'].default_value = 9; w.inputs['Distortion'].default_value = 2.2; w.inputs['Detail Scale'].default_value = 1.2
    r = ramp(n, [(.0, (.20, .095, .035)), (.55, (.42, .235, .095)), (1, (.52, .32, .14))])
    l.new(c.outputs['Object'], w.inputs[0]); l.new(w.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color']); bump(n, l, b, w.outputs[0], .25, .01)
def m_soil(n, l, b):
    t = noise(n, l, 2.2, 5); r = ramp(n, [(.3, (.10, .045, .022)), (.52, (.23, .105, .05)), (.72, (.34, .18, .095))])
    f = noise(n, l, 45, 3); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color']); bump(n, l, b, f.outputs[0], .8, .03)
def leafy(stops, trans=.35):
    def f(n, l, b):
        o = n.new('ShaderNodeObjectInfo'); g = n.new('ShaderNodeVertexColor'); g.layer_name = 'v'
        r = ramp(n, stops); l.new(g.outputs[0], r.inputs[0])
        h = n.new('ShaderNodeHueSaturation'); mr = n.new('ShaderNodeMapRange'); mr.inputs[3].default_value = .75; mr.inputs[4].default_value = 1.2
        l.new(o.outputs['Random'], mr.inputs[0]); l.new(mr.outputs[0], h.inputs['Value']); l.new(r.outputs[0], h.inputs['Color'])
        l.new(h.outputs[0], b.inputs['Base Color'])
        t = n.new('ShaderNodeBsdfTranslucent'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = trans
        l.new(h.outputs[0], t.inputs[0]); l.new(b.outputs[0], mx.inputs[1]); l.new(t.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], n['Material Output'].inputs[0])
    return f
def plain(c): return lambda n, l, b: setattr(b.inputs['Base Color'], 'default_value', (*c, 1))
BARK = mat('bark', m_bark, rough=.95); CUT = mat('cut', m_cut, rough=.7); SOIL = mat('soil', m_soil, rough=1, spec=.05)
LEAF = mat('leaf', leafy([(0, (.022, .10, .014)), (.8, (.06, .22, .025)), (1, (.30, .42, .10))]), rough=.38, spec=.45)
YOUNG = mat('young', leafy([(0, (.30, .10, .035)), (.7, (.30, .24, .04)), (1, (.5, .42, .13))], .45), rough=.4, spec=.4)
DEAD = mat('dead', leafy([(0, (.20, .085, .03)), (1, (.40, .22, .09))], .1), rough=.9)
GRASS = mat('grass', leafy([(0, (.035, .075, .012)), (1, (.20, .34, .06))], .4), rough=.7)
BGL = mat('bgleaf', leafy([(0, (.018, .075, .014)), (1, (.07, .19, .04))], .25), rough=.7, spec=.1); BGW = mat('bgwood', plain((.12, .08, .05)))
def haze(m, near, far, top, c=(.60, .74, .80)):      # distance haze keeps the hero tree readable
    n = m.node_tree.nodes; l = m.node_tree.links; out = n['Material Output']; src = out.inputs[0].links[0].from_socket
    cd = n.new('ShaderNodeCameraData'); mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = near; mr.inputs[2].default_value = far; mr.inputs[4].default_value = top
    e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = .8; x = n.new('ShaderNodeMixShader')
    l.new(cd.outputs['View Distance'], mr.inputs[0]); l.new(mr.outputs[0], x.inputs[0]); l.new(src, x.inputs[1]); l.new(e.outputs[0], x.inputs[2]); l.new(x.outputs[0], out.inputs[0])
HILL = mat('hill', plain((.05, .11, .05)), rough=1)
for q, a_, b_, t_ in ((BGL, 8, 48, .55), (BGW, 8, 48, .55), (SOIL, 9, 55, .55), (GRASS, 9, 50, .45), (HILL, 10, 80, .72)): haze(q, a_, b_, t_)
TWIG = mat('twig', plain((.12, .20, .045)), rough=.6); WOOD2 = mat('wood2', plain((.15, .095, .055)), rough=.85)
TAPE = mat('tape', plain((.88, .88, .84)), rough=.35, spec=.5); BLOOM = mat('bloom', plain((.86, .70, .38)), rough=.7)
def m_fruit(n, l, b):
    c = n.new('ShaderNodeTexCoord'); s = n.new('ShaderNodeSeparateXYZ'); l.new(c.outputs['Object'], s.inputs[0])
    mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.13; mr.inputs[2].default_value = 0
    ripe = ramp(n, [(0, (.80, .42, .035)), (.55, (.78, .26, .03)), (1, (.55, .06, .025))]); l.new(s.outputs[2], mr.inputs[0]); l.new(mr.outputs[0], ripe.inputs[0])
    m = n.new('ShaderNodeMixRGB'); m.inputs[1].default_value = (.10, .26, .03, 1); l.new(ripe.outputs[0], m.inputs[2]); l.new(m.outputs[0], b.inputs['Base Color'])
    for f, v in ((166, 0), (186, 1)): m.inputs[0].default_value = v; m.inputs[0].keyframe_insert('default_value', frame=f)
    b.inputs['Subsurface'].default_value = .08; b.inputs['Subsurface Color'].default_value = (.8, .3, .05, 1)
FRUIT = mat('fruit', m_fruit, rough=.32, spec=.5)

# ---------- helpers ----------
def mesh(name, V, F, mats, col=None, smooth=True, mi=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    for m in mats: me.materials.append(m)
    if col is not None:
        a = me.color_attributes.new('v', 'FLOAT_COLOR', 'POINT'); c = np.repeat(np.asarray(col, float)[:, None], 4, 1); a.data.foreach_set('color', c.ravel())
    me.polygons.foreach_set('use_smooth', [smooth]*len(me.polygons))
    if mi: me.polygons.foreach_set('material_index', mi)
    me.update(); return me
def obj(name, data, loc=(0, 0, 0), rot=None, sc=1, parent=None):
    o = bpy.data.objects.new(name, data); COL.objects.link(o); o.location = loc
    if rot is not None: o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = rot
    o.scale = (sc,)*3; o.parent = parent; return o
def key(o, path, pairs, interp='BEZIER'):
    for f, v in pairs:
        if path == 'scale': v = (max(v, .0001),)*3
        setattr(o, path, v); o.keyframe_insert(path, frame=f)
    if interp != 'BEZIER':
        for fc in o.animation_data.action.fcurves:
            if fc.data_path == path:
                for k in fc.keyframe_points: k.interpolation = interp
def pop(o, f, s, d=12): key(o, 'scale', [(f, 0), (f+d*.7, s*1.08), (f+d, s)])
def curve(pts, r, m, taper=.45):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; c.resolution_u = 8; c.use_fill_caps = True
    sp = c.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for i, (b, p) in enumerate(zip(sp.bezier_points, pts)):
        b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'; b.radius = 1-(1-taper)*i/(len(pts)-1)
    c.bevel_factor_mapping_end = 'SPLINE'; c.materials.append(m); return c
def grow(c, keys):
    for f, v in keys: c.bevel_factor_end = v; c.keyframe_insert('bevel_factor_end', frame=f)
def thick(c, keys):
    for f, v in keys: c.bevel_depth = v; c.keyframe_insert('bevel_depth', frame=f)

# ---------- leaves ----------
def leaf_geo(L=.2, w=.028, droop=.35, n=7):
    V, F, C = [], [], []
    for i in range(n+1):
        t = i/n; hw = w*(math.sin(math.pi*min(1, t**.8))**.8 if 0 < t < 1 else .04)
        a = -droop*t*t; x = L*t*math.cos(a*.6); z = L*t*math.sin(a)
        wav = .004*math.sin(t*15)
        V += [(x, -hw, z+hw*.35+wav), (x, 0, z), (x, hw, z+hw*.35-wav)]; C += [.35+.25*t, 1, .35+.25*t]
        if i: k = 3*i; F += [(k-3, k-2, k+1, k), (k-2, k-1, k+2, k+1)]
    return np.array(V), F, C
def whorl(name, m, count=13, L=.2, lo=.0, hi=1.15, stem=.10):
    V, F, C = [], [], []; off = 0
    for i in range(count):
        v, f, c = leaf_geo(L*R.uniform(.75, 1.15), .026*L/.2, R.uniform(.35, .9))
        el = lo+(hi-lo)*R.random(); az = i*2.4+R.uniform(-.25, .25)
        M = Matrix.Rotation(az, 3, 'Z') @ Matrix.Rotation(-el, 3, 'Y') @ Matrix.Rotation(R.uniform(-.5, .5), 3, 'X')
        v = v @ np.array(M).T; v[:, 2] += -stem*(1-el/hi)
        V.append(v); F += [tuple(q+off for q in g) for g in f]; C += c; off += len(v)
    return mesh(name, np.concatenate(V), F, [m], C)
WH = [whorl(f'wh{i}', LEAF, 19, .215) for i in range(4)]; WY = [whorl(f'wy{i}', YOUNG, 9, .13, .3) for i in range(3)]
v, f, c = leaf_geo(.15, .024, .3); LEAF1 = mesh('leaf1', v, f, [YOUNG], c); DL = mesh('dl', leaf_geo(.17, .028, -.5)[0], f, [DEAD], c)

# ---------- stump ----------
def slope(x, y): return .74+.20*x-.05*y
NA, NH = 96, 40; V = []; F = []; mi = []
def rad(a, h): return .30*(1+.95*math.exp(-h*9)*(.55+.45*math.cos(5*a+.6))+.05*math.sin(3*a+1)+.03*math.sin(7*a+h*4)+.018*math.sin(19*a+3*math.sin(h*9)))
for j in range(NH+1):
    for i in range(NA):
        a = 2*math.pi*i/NA; t = j/NH; r = rad(a, t*.75); x, y = r*math.cos(a), r*math.sin(a); V.append((x, y, -.06+(slope(x, y)+.06)*t))
for j in range(NH):
    for i in range(NA): k = (i+1) % NA; F.append((j*NA+i, j*NA+k, (j+1)*NA+k, (j+1)*NA+i)); mi.append(0)
base = len(V)
for q in range(8):
    for i in range(NA):
        a = 2*math.pi*i/NA; r = rad(a, .75)*(1-.05-q*.13); x, y = r*math.cos(a), r*math.sin(a); V.append((x, y, slope(x, y)+(.004 if q else .003)))
for i in range(NA): k = (i+1) % NA; F.append((NH*NA+i, NH*NA+k, base+k, base+i)); mi.append(0)
for q in range(7):
    for i in range(NA): k = (i+1) % NA; F.append((base+q*NA+i, base+q*NA+k, base+(q+1)*NA+k, base+(q+1)*NA+i)); mi.append(1)
F.append(tuple(base+7*NA+i for i in range(NA))); mi.append(1)
obj('stump', mesh('stump', V, F, [BARK, CUT], mi=mi))

# ---------- ground ----------
def gz(x, y): return .035*np.sin(x*1.3+.5)*np.cos(y*1.1)+.02*np.sin(x*3.1+y*2.3)
N = 180; g = np.linspace(-1, 1, N); g = np.sign(g)*np.abs(g)**2.2*60; X, Y = np.meshgrid(g, g); Z = gz(X, Y)+rng.normal(0, .006, X.shape)
Z += .05*np.exp(-(X**2+Y**2)/.5)
idx = np.arange(N*N).reshape(N, N); Q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
obj('ground', mesh('ground', np.stack([X, Y, Z], -1).reshape(-1, 3), Q.tolist(), [SOIL]))
V, F, C = [], [], []; k = 0
for _ in range(15000):
    r = 1.25+13*R.random()**1.5; a = R.random()*2*math.pi; cx, cy = r*math.cos(a), r*math.sin(a)
    if math.sin(cx*1.7)+math.cos(cy*1.4+cx*.6) < -.75+1.2*(r < 1.7): continue
    z = float(gz(cx, cy)); s = R.uniform(.6, 1.3)*(1+r*.035)
    for _ in range(5):
        b = R.random()*6.28; h = R.uniform(.06, .15)*s; w = .005*s*(1+r*.08); dx, dy = math.cos(b), math.sin(b); ln = R.uniform(.2, .8)*h
        px, py = cx+R.uniform(-.05, .05), cy+R.uniform(-.05, .05)
        V += [(px-dy*w, py+dx*w, z-.01), (px+dy*w, py-dx*w, z-.01), (px+dx*ln*.35+dy*w*.6, py+dy*ln*.35-dx*w*.6, z+h*.6), (px+dx*ln*.35-dy*w*.6, py+dy*ln*.35+dx*w*.6, z+h*.6), (px+dx*ln, py+dy*ln, z+h)]
        F += [(k, k+1, k+2, k+3), (k+3, k+2, k+4)]; C += [0, 0, .6, .6, 1]; k += 5
obj('grass', mesh('grass', V, F, [GRASS], C))
for _ in range(170):
    r = R.uniform(.5, 3.6); a = R.random()*6.28; x, y = r*math.cos(a), r*math.sin(a)
    obj('d', DL, (x, y, float(gz(x, y))+.02+.05*math.exp(-r*r/.5)), Matrix.Rotation(R.random()*6.28, 3, 'Z').to_quaternion(), R.uniform(.6, 1))

V, F = [], []
for i in range(181):
    a = math.radians(i*2); h = 5+2.2*math.sin(a*5)+1.5*math.sin(a*11+1)+.5*math.sin(a*29); V += [(58*math.cos(a), 58*math.sin(a), -2), (58*math.cos(a), 58*math.sin(a), h)]
    if i: k = 2*i; F.append((k-2, k, k+1, k-1))
obj('hills', mesh('hills', V, F, [HILL]))
# ---------- background orchard ----------
UP = Vector((0, 0, 1))
def aim(d, spin=None): return Vector(d).to_track_quat('Z', 'Y') @ Matrix.Rotation(R.random()*6.28 if spin is None else spin, 3, 'Z').to_quaternion()
def bg_tree(seed):
    r = random.Random(seed); V, F, C, mi = [], [], [], []; k = 0
    for j in range(5):
        for i in range(10): a = i*.6283; q = .24-.03*j+.1*(j == 0); V.append((q*math.cos(a), q*math.sin(a), j*.5)); C.append(.3)
    for j in range(4):
        for i in range(10): n = (i+1) % 10; F.append((j*10+i, j*10+n, j*10+10+n, j*10+10+i)); mi.append(1)
    k = 50
    lv, lf, lc = leaf_geo(.42, .075, .5, 3)
    for _ in range(1500):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.25, .8))).normalized(); q = r.uniform(.78, 1)*(1+.13*math.sin(d.x*6)*math.cos(d.y*5+seed))
        p = Vector((d.x*2.0*q, d.y*2.0*q, 3.0+d.z*1.55*q)); M = Matrix.Rotation(math.atan2(d.y, d.x)+r.uniform(-.8, .8), 3, 'Z') @ Matrix.Rotation(r.uniform(-.2, 1), 3, 'Y')
        v = lv @ np.array(M).T+np.array(p); V += v.tolist(); C += [x*(.55+.45*(d.z*.5+.5)) for x in lc]; F += [tuple(i+k for i in g) for g in lf]; mi += [0]*len(lf); k += len(v)
    return mesh(f'bg{seed}', V, F, [BGL, BGW], C, mi=mi)
BG = [bg_tree(i) for i in range(3)]
for ix in range(-6, 7):
    for iy in range(-6, 7):
        x, y = ix*6.2+R.uniform(-.5, .5), iy*6.2+R.uniform(-.5, .5)
        if math.hypot(x, y) < 12 or (y < 1 and abs(x) < 9): continue
        obj('tree', R.choice(BG), (x, y, 0), Matrix.Rotation(R.random()*6.28, 3, 'Z').to_quaternion(), R.uniform(.85, 1.15))

# ---------- the renewal ----------
def shoot(a, L, lean, start, keep):
    r = rad(a, .72)-.012; d = Vector((math.cos(a), math.sin(a), 0)); p0 = d*r; p0.z = slope(p0.x, p0.y)-.07
    root = obj('s', None, p0)
    P = lambda t: d*(lean*(1-(1-t)**2))+UP*(L*(t**1.25))
    c = curve([P(t) for t in (0, .25, .5, .75, 1)], .013 if keep else .008, TWIG, .5); obj('sc', c, parent=root)
    leaves = []
    grow(c, [(1, 0), (start, 0), (start+26, 1)])
    for i in range(9 if keep else 6):
        t = .28+.7*i/(8 if keep else 5); o = obj('l', LEAF1, P(t), (Matrix.Rotation(i*2.4+a, 3, 'Z') @ Matrix.Rotation(-.55, 3, 'Y')).to_quaternion(), parent=root)
        pop(o, start+26*t-2, R.uniform(.75, 1.1)*(1.15-.4*t), 10); leaves.append((t, o))
    top = obj('wt', R.choice(WY), P(1), aim(UP), parent=root); pop(top, start+24, .62, 9); leaves.append((1, top))
    return root, c, P, d, p0, leaves
fruits = []
def bez_dir(P, t): return (P(min(1, t+.02))-P(t-.02)).normalized()
for i in range(4):                                   # weak shoots: removed
    a = math.radians(45+90*i+R.uniform(-9, 9)); st = 12+i*3
    root, c, P, d, p0, lv = shoot(a, R.uniform(.20, .28), .13, st, False); f = 53+i*3
    key(root, 'location', [(f, p0), (f+5, p0+d*.16+UP*.05), (f+13, p0+d*.42-UP*(p0.z-.05))])
    key(root, 'rotation_euler', [(f, (0, 0, 0)), (f+13, (-d.y*1.9, d.x*1.9, 0))]); key(root, 'scale', [(f+13, 1), (f+20, 0)])
for i in range(4):                                   # strong shoots: cut, grafted, grown
    a = math.radians(5+90*i+R.uniform(-8, 8)); st = 8+i*3; L = R.uniform(.46, .52)
    root, c, P, d, p0, lv = shoot(a, L, .22, st, True)
    cutf = 68+i*3; T = .62; grow(c, [(cutf, 1), (cutf+3, T)]); thick(c, [(cutf, .013), (100, .016), (175, .034)])
    for t, o in lv:                                  # tops come away, lower leaves shed later
        f = cutf if t >= T-.05 else 96+i*2
        s = o.scale[0]; key(o, 'scale', [(f, s), (f+7, 0)])
        if t >= T-.05: l0 = o.location.copy(); key(o, 'location', [(f, l0), (f+7, l0+d*.12-UP*.12)])
    G = p0+P(T); gd = bez_dir(P, T); land = cutf+13
    main = obj('scion', None, G); key(main, 'location', [(land-10, G+gd*.45), (land, G-gd*.015)]); key(main, 'scale', [(land-11, 0), (land-10, 1)], 'CONSTANT')
    out = (d*.75+UP*.62).normalized(); ML = R.uniform(.60, .70)
    B = lambda t, out=out, gd=gd, ML=ML: (gd*(t*(1-t)*.9+.0)+out*(t*t*.75+t*.25))*ML
    bc = curve([B(t) for t in (0, .25, .5, .75, 1)], .012, WOOD2, .55); obj('m', bc, parent=main)
    grow(bc, [(1, .26), (land+6, .26), (land+34, 1)]); thick(bc, [(land+6, .012), (178, .030)])
    tape = obj('tape', None, G); hel = []
    q = gd.to_track_quat('Z', 'Y')
    for s in range(61):
        u = s/60; an = u*2*math.pi*6; hel.append(q @ Vector((.0165*math.cos(an), .0165*math.sin(an), -.04+.085*u)))
    tc = curve(hel, .0085, TAPE, 1); tc.resolution_u = 3; obj('t', tc, parent=tape); grow(tc, [(1, 0), (land+1, 0), (land+9, 1)]); tape.scale = (1, 1, 1); key(tape, 'scale', [(land, 1), (120, 1), (175, 1.75)])
    bud = obj('bud', WY[i % 3], B(.27), aim(B(.3)-B(.2)), parent=main); key(bud, 'scale', [(land+5, 0), (land+12, .5), (land+20, .5), (land+30, 0)])
    # secondary + tertiary branches with terminal whorls (how mango carries its leaves)
    side = Vector((-d.y, d.x, 0)); f1 = land+16
    specs = [(.42, d*.35+side*.9+UP*.45), (.5, d*.35-side*.9+UP*.5), (.62, -d*.75+side*.15+UP*.95), (.8, d*.8+side*.45+UP*.2), (.85, d*.7-side*.5+UP*.3), (1, d*.5+UP*.8), (.72, -d*.3-side*.5+UP*1.05), (.7, -d*.2+side*.55+UP*1.0)]
    for t, dr in specs:
        dr = (dr+Vector((R.uniform(-.15, .15),)*3)).normalized(); l = R.uniform(.38, .52); fs = f1+t*14; p = B(t)
        Sx = lambda u, p=p, dr=dr, l=l: p+dr*l*u+UP*.05*u*u
        sc = curve([Sx(u) for u in (0, .33, .66, 1)], .007, WOOD2, .5); obj('b', sc, parent=main)
        grow(sc, [(1, 0), (fs, 0), (fs+20, 1)]); thick(sc, [(fs, .006), (178, .014)])
        for u, off in ((.35, .6), (.55, .5), (.75, -.6), (.88, .7), (1, 0), (.95, .8)):
            td = (dr+Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.3, .8)))*(.8 if off else .15)).normalized(); tl = R.uniform(.12, .24) if off else .04
            q0 = Sx(u); q1 = q0+td*tl; ft = fs+u*18
            tw = curve([q0, q0+td*tl*.5+UP*.01, q1], .0045, TWIG, .6); obj('tw', tw, parent=main); grow(tw, [(1, 0), (ft, 0), (ft+8, 1)])
            ys = obj('y', R.choice(WY), q1, aim(td+UP*.3), parent=main); s = R.uniform(.7, 1); key(ys, 'scale', [(ft+3, 0), (ft+10, s*.9), (ft+15, s*.9), (ft+20, 0)])
            o = obj('w', R.choice(WH), q1, aim(td+UP*.35), parent=main); pop(o, ft+9+R.uniform(0, 4), R.uniform(.85, 1.2), 16)
            wp = G+q1; fruits.append((wp, td, main))

# flower panicles, then fruit on long stalks
def panicle():
    V, F = [], []; ico = [(0, 0, 1), (.94, 0, -.33), (-.47, .82, -.33), (-.47, -.82, -.33)]
    for _ in range(300):
        h = R.random(); r = .055*(1-h)**.8*R.uniform(.35, 1); a = R.random()*6.28; k = len(V); s = R.uniform(.003, .006)
        V += [(r*math.cos(a)+s*x, r*math.sin(a)+s*y, .03+h*.19+s*z) for x, y, z in ico]; F += [(k, k+1, k+2), (k, k+2, k+3), (k, k+3, k+1), (k+1, k+3, k+2)]
    return mesh('pan', V, F, [BLOOM], smooth=False)
PAN = panicle()
V, F = [], []; n1, n2 = 24, 18
for j in range(n2+1):
    t = math.pi*j/n2
    for i in range(n1):
        a = 2*math.pi*i/n1; r = .043*math.sin(t)*(1+.12*math.cos(t)); V.append((r*math.cos(a)+.012*math.sin(t*1.0)*(1-math.cos(t))*.5, r*math.sin(a)*.88, -.062+.062*math.cos(t)))
for j in range(n2):
    for i in range(n1): k = (i+1) % n1; F.append((j*n1+i, (j+1)*n1+i, (j+1)*n1+k, j*n1+k))
FM = mesh('fruit', V, F, [FRUIT])
ctr = Vector((0, 0, 1.55)); outer = sorted(fruits, key=lambda q: -((q[0]-ctr).length+.15*q[1].z)); R.shuffle(outer[:80])
for w, td, par in outer[:34]:
    o = obj('p', PAN, w-par.location, aim(td+UP*.8), parent=par); f = 141+R.uniform(0, 6); key(o, 'scale', [(f, 0), (f+9, 1.1), (f+14, 1.1), (f+21, 0)])
used = []; PICK = []
for w, td, par in outer:
    od = Vector((w.x, w.y, 0)).normalized(); w2 = w+od*.05
    if len(used) >= 26: break
    if w.z < 1.15 or any((w2-u).length < .17 for u in used): continue
    used.append(w2); ln = R.uniform(.10, .18); f = 157+R.uniform(0, 7); lp = w2-par.location
    tc = curve([w-par.location, lp+UP*.01, lp-UP*ln], .003, TWIG, .9); obj('st', tc, parent=par); grow(tc, [(1, 0), (f-2, 0), (f+8, 1)])
    for k in range(R.choice((1, 1, 2))):
        o = obj('f', FM, lp-UP*(ln-.004-.03*k)+Vector((.045*k, .03*k, 0)), Matrix.Rotation(R.random()*6.28, 3, 'Z').to_quaternion(), parent=par); s = R.uniform(1.3, 1.6)
        PICK.append((o, w2-UP*ln, s))
        key(o, 'scale', [(f+4, 0), (f+22, s)])

# ---------- light, sky, camera ----------
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
tc = n.new('ShaderNodeTexCoord'); sx = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'], sx.inputs[0])
sky = ramp(n, [(0, (.80, .80, .70)), (.10, (.62, .78, .86)), (.45, (.16, .40, .74))]); l.new(sx.outputs[2], sky.inputs[0])
cl = n.new('ShaderNodeTexNoise'); cl.inputs['Scale'].default_value = 2.6; cl.inputs['Detail'].default_value = 8; mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6)
l.new(tc.outputs['Generated'], mp.inputs[0]); l.new(mp.outputs[0], cl.inputs['Vector'])
for f in (1, 192): mp.inputs['Location'].default_value = (f*.006, 0, 0); mp.inputs['Location'].keyframe_insert('default_value', frame=f)
cr = ramp(n, [(.50, (0, 0, 0)), (.68, (1, 1, 1))]); l.new(cl.outputs[0], cr.inputs[0]); mx = n.new('ShaderNodeMixRGB'); mx.inputs[2].default_value = (.95, .95, .93, 1)
l.new(cr.outputs[0], mx.inputs[0]); l.new(sky.outputs[0], mx.inputs[1]); l.new(mx.outputs[0], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = .85
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.6; sun.color = (1, .90, .74); sun.angle = .02; sun.shadow_cascade_max_distance = 30
so = obj('sun', sun); so.rotation_euler = (math.radians(48), 0, math.radians(28))
for f, z in ((1, 12), (192, 48)): so.rotation_euler[2] = math.radians(z); so.keyframe_insert('rotation_euler', frame=f)
cam = bpy.data.cameras.new('cam'); cam.lens = 38; co = obj('cam', cam); S.camera = co; tg = obj('tgt', None)
cn = co.constraints.new('TRACK_TO'); cn.target = tg; cn.track_axis = 'TRACK_NEGATIVE_Z'; cn.up_axis = 'UP_Y'
for f, dist, ang, h, tz in ((1, 2.15, -118, 1.42, .66), (60, 2.35, -108, 1.45, .80), (96, 2.6, -98, 1.45, .98), (148, 6.5, -80, 1.6, 1.33), (192, 6.9, -70, 1.5, 1.36)):
    a = math.radians(ang); co.location = (dist*math.cos(a), dist*math.sin(a), h); co.keyframe_insert('location', frame=f); tg.location = (0, 0, tz); tg.keyframe_insert('location', frame=f)
cam.dof.use_dof = True; cam.dof.focus_object = tg; cam.dof.aperture_fstop = 2.2

r = S.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x = W; r.resolution_y = W*16//9; r.fps = 24; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95
e = S.eevee; e.taa_render_samples = SPP; e.use_gtao = True; e.gtao_distance = .35; e.gtao_factor = 1.2; e.shadow_cascade_size = '2048'; e.use_soft_shadows = False; e.use_bloom = True; e.bloom_intensity = .025
S.view_settings.view_transform = 'Filmic'; S.view_settings.look = 'High Contrast'; S.view_settings.exposure = .08
import time; t0 = time.time()
for fr in range(F0, F1+1, STEP):
    S.frame_set(fr); r.filepath = f'{OUT}/{fr:04d}.jpg'; bpy.ops.render.render(write_still=True)
print('DONE', time.time()-t0)
