"""The farmer. Loaded by film.py after its helpers. Every frame the body is rebuilt from simple volumes around
an IK skeleton, then fused and smoothed, so shoulders, elbows, knees and fingers bend as one surface.
Root space: faces +X, +Y is his left, Z up, about 1.7 m tall."""
def fold(scale, st, col, rough=.9, stretch=(1, 1, .45), vary=.12, det=4):
    def f(n, l, b):
        t = noise(n, l, scale, det, stretch); r_ = ramp(n, [(.3, tuple(c*(1-vary*1.6) for c in col)), (.7, tuple(min(1, c*(1+vary)) for c in col))]); l.new(t.outputs[0], r_.inputs[0]); l.new(r_.outputs[0], b.inputs['Base Color']); bump(n, l, b, t.outputs[0], st, .05)
    return f
SHIRT = mat('shirt', fold(9, .55, (.36, .33, .235), vary=.07, stretch=(1, 1, .28), det=1.2), rough=.9, spec=.1); PANT = mat('pant', fold(10, .5, (.085, .115, .17), det=1.2, stretch=(1, 1, .5)), rough=.95, spec=.1); SCARF = mat('scarf', fold(16, .3, (.42, .03, .02)), rough=.95, spec=.1)
SKIN = mat('skin', fold(30, .10, (.33, .155, .08), stretch=(1, 1, 1), vary=.06), rough=.5, spec=.35); _b = SKIN.node_tree.nodes['Principled BSDF']; _b.inputs['Subsurface'].default_value = .06; _b.inputs['Subsurface Color'].default_value = (.6, .14, .06, 1); _b.inputs['Subsurface Radius'].default_value = (.03, .012, .008)
LIP = mat('lip', plain((.34, .10, .07)), rough=.45); HAIR = mat('hair', plain((.012, .010, .009)), rough=.55); EYEW = mat('eyew', plain((.50, .46, .41)), rough=.25, spec=.5); IRIS = mat('iris', plain((.035, .016, .008)), rough=.05, spec=.9); BOOT = mat('boot', fold(25, .4, (.075, .045, .028)), rough=.6)
def m_straw(n, l, b):
    c = n.new('ShaderNodeTexCoord'); w = n.new('ShaderNodeTexWave'); w.wave_type = 'RINGS'; w.rings_direction = 'Z'; w.inputs['Scale'].default_value = 26; w.inputs['Distortion'].default_value = .6
    r_ = ramp(n, [(0, (.36, .22, .08)), (.6, (.66, .47, .20)), (1, (.74, .56, .27))]); l.new(c.outputs['Object'], w.inputs[0]); l.new(w.outputs[0], r_.inputs[0]); l.new(r_.outputs[0], b.inputs['Base Color']); bump(n, l, b, w.outputs[0], .5, .02)
STRAW2 = mat('straw2', m_straw, rough=.85)

_s = [(math.pi*j/12, 2*math.pi*i/18) for j in range(13) for i in range(18)]; SPH = np.array([(math.sin(a)*math.cos(b), math.sin(a)*math.sin(b), math.cos(a)) for a, b in _s])
QF = [((j)*18+i, (j+1)*18+i, (j+1)*18+(i+1) % 18, j*18+(i+1) % 18) for j in range(12) for i in range(18)]
def ell(c, r_, M=None): v = SPH*np.array(r_); return (v if M is None else v @ np.array(M).T)+np.array(c)
def basis(d, ref=(0, 1, 0)):
    d = Vector(d).normalized(); x = Vector(ref).cross(d)
    if x.length < 1e-3: x = Vector((1, 0, 0)).cross(d)
    x.normalize(); return Matrix((x, d.cross(x), d)).transposed()
def cone(p, q, r0, r1, flat=1):                                 # round-ended limb from p to q
    d = Vector(q)-Vector(p); L_ = d.length; z = SPH[:, 2]; R_ = np.where(z < 0, r0, r1); v = np.stack([SPH[:, 0]*R_, SPH[:, 1]*R_*flat, np.where(z < 0, z*r0, L_+z*r1)], 1)
    mid = np.abs(z) < 1e-6; v[mid, 2] = L_/2; v[mid, :2] = SPH[mid, :2]*[(r0+r1)/2, (r0+r1)/2*flat]; return v @ np.array(basis(d)).T+np.array(p)
def tube(p, q, r0, r1, flat=1):                                 # flat-ended sleeve or hem
    d = Vector(q)-Vector(p); L_ = d.length; V = []
    for j in range(13): t = min(1, max(0, (j-1)/10)); k = 0 if j in (0, 12) else 1; V += [((r0+(r1-r0)*t)*k*math.cos(2*math.pi*i/18), (r0+(r1-r0)*t)*k*math.sin(2*math.pi*i/18)*flat, L_*t) for i in range(18)]
    return np.array(V) @ np.array(basis(d)).T+np.array(p)
class Blob:                                                     # a skin over many volumes
    def __init__(s, m, vox, smooth, parent):
        s.me = bpy.data.meshes.new('blob'); s.me.materials.append(m); s.o = obj('blob', s.me, parent=parent)
        r_ = s.o.modifiers.new('r', 'REMESH'); r_.mode = 'VOXEL'; r_.voxel_size = vox; r_.use_smooth_shade = True; k = s.o.modifiers.new('s', 'SMOOTH'); k.factor = .5; k.iterations = smooth
    def set(s, parts):
        s.me.clear_geometry(); F = [tuple(i+k*234 for i in q[::-1]) for k in range(len(parts)) for q in QF]; s.me.from_pydata(np.concatenate(parts).tolist(), [], F); s.me.update(); return s
def ik(a, b, L1, L2, pole):
    d = b-a; n_ = max(.05, min(d.length, L1+L2-.003)); d.normalize(); c = max(-1, min(1, (L1*L1+n_*n_-L2*L2)/(2*L1*n_))); pole = pole-d*pole.dot(d); pole.normalize()
    return a+d*L1*c+pole*L1*math.sqrt(1-c*c), a+d*n_

def hand_parts(w, f, n_, sd, cu, el):                           # wrist, finger direction, palm normal, thumb side, curl, elbow
    fd = (w-el).normalized(); B = Matrix((f, sd, n_)).transposed()
    hp_ = [cone(el+fd*.03, w, .040, .0265), cone(el.lerp(w, .2), el.lerp(w, .5), .041, .036), ell(w+f*.045, (.052, .041, .0165), np.array(B)), ell(w+f*.008, (.03, .029, .021), np.array(B))]
    for i, L_ in enumerate((.041, .046, .043, .034)):
        p = w+f*(.083-.004*abs(i-1.2))+sd*(.0285-.019*i); a = cu*.55; r_ = .0098-.0006*i
        for m_ in (1, .68, .55): d = f*math.cos(a)+n_*math.sin(a)+sd*(.10-.07*i)*(1-cu); e_ = p+d.normalized()*L_*m_; hp_.append(cone(p, e_, r_, r_*.92)); p = e_; a += cu; r_ *= .94
    p = w+f*.022+sd*.026; d = (f*.62+sd*.72+n_*.30*(1+cu)).normalized()
    for m_, r_ in ((.040, .0135), (.032, .0112), (.025, .0098)): e_ = p+d*m_; hp_.append(cone(p, e_, r_, r_*.92)); p = e_; d = (d+f*.35+n_*cu*.55-sd*cu*.35).normalized()
    return hp_
def fist(grip, T, n_, y=-1, bend=.5, off=(.070, .030)):                          # wrist and finger direction for a hand closed round a handle; T: thumb side along the handle
    T = Vector(T).normalized(); n_ = Vector(n_); n_ = (n_-T*n_.dot(T)).normalized(); f = (n_.cross(T)*-y*math.cos(bend)+T*math.sin(bend)).normalized()
    return Vector(grip)-f*off[0]-n_*off[1], f, n_

class Farmer:
    UA, FA, TH, SH = .285, .25, .415, .415
    def __init__(s, loc, yaw):
        s.M = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z'); s.root = obj('farmer', None, loc); s.root.rotation_euler = (0, 0, yaw)
        s.shirt = Blob(SHIRT, .013, 9, s.root); s.pant = Blob(PANT, .013, 8, s.root); s.hand = {k: Blob(SKIN, .0048, 4, s.root) for k in 'RL'}; s.neck = Blob(SKIN, .008, 5, s.root); s.scarf = Blob(SCARF, .009, 4, s.root)
        s.boot = {}
        for k in 'RL':
            b = Blob(BOOT, .008, 6, s.root); b.set([ell((-.012, 0, -.045), (.045, .040, .045)), cone((0, 0, .0), (0, 0, .07), .046, .050), cone((-.02, 0, -.05), (.12, 0, -.055), .040, .036), ell((.135, 0, -.058), (.05, .043, .030)), tube((-.0, 0, -.092), (0, 0, -.075), .05, .05, .9), cone((-.03, 0, -.08), (.14, 0, -.08), .012, .012)]); b.o.rotation_mode = 'XYZ'; s.boot[k] = b.o
        h = s.head = obj('head', None, parent=s.root); h.rotation_mode = 'QUATERNION'; sg = (-1, 1)
        Blob(SKIN, .0052, 5, h).set([ell((-.012, 0, .075), (.098, .078, .095)), ell((.018, 0, .012), (.074, .063, .085)), ell((.035, 0, -.045), (.047, .048, .040)), ell((.066, 0, -.066), (.021, .024, .018)), cone((.080, 0, .040), (.100, 0, .001), .011, .0165), cone((.080, -.034, .055), (.080, .034, .055), .013, .013), cone((-.016, 0, -.055), (-.010, 0, -.01), .046, .050)]
          + [ell((.092, y*.012, -.004), (.013, .010, .010)) for y in sg]+[ell((.056, y*.036, -.002), (.028, .025, .024)) for y in sg]+[ell((-.004, y*.080, .018), (.018, .011, .030)) for y in sg])
        s.lids, s.brow = [], []
        for y in sg:
            obj('ew', ball(.0145, EYEW), (.0760, y*.030, .031), parent=h); obj('ir', ball(.0092, IRIS, (.55, 1, 1)), (.0882, y*.0295, .0305), parent=h); s.lids.append(obj('lid', ball(.0165, SKIN, (.98, 1.08, .62)), (.0752, y*.030, .0405), parent=h))
            s.brow.append(Blob(HAIR, .0035, 2, h).set([cone((.095, y*.014, .066), (.082, y*.046, .059), .0058, .0038)]).o)
        Blob(HAIR, .0032, 2, h).set([cone((.0985, y*.004, -.0185), (.084, y*.034, -.030), .0088, .0042) for y in sg])
        s.lip = obj('lip', curve([Vector((.0905-9*y*y, y, -.041+12*y*y)) for y in (-.030, -.015, 0, .015, .030)], .0048, LIP, 1), parent=h)
        Blob(HAIR, .007, 4, h).set([ell((-.030, 0, .062), (.088, .083, .078)), ell((-.055, 0, .0), (.050, .068, .055))]+[cone((-.004, y*.078, .06), (.006, y*.074, .022), .013, .008) for y in sg])
        pr = [(.108, .205), (.110, .212), (.117, .205), (.118, .17), (.120, .13), (.126, .112), (.150, .108), (.185, .098), (.212, .075), (.222, .045), (.224, .012)]; me = lathe(pr, STRAW2, 1.04, .98, 56)
        for v in me.vertices: q = max(0, (math.hypot(v.co.x, v.co.y)-.11)/.1); a = math.atan2(v.co.y, v.co.x); v.co.z += q*(-.018*math.cos(a)+.016*math.cos(2*a+.4)-.006)
        hat = obj('hat', me, (-.012, 0, -.022), parent=h); hat.rotation_euler = (0, -.06, 0); obj('band', lathe([(.124, .1135), (.126, .1165), (.146, .1125), (.148, .108)], SCARF, 1.04, .98, 56), parent=hat)
        s.pose()
    def place(s, loc, yaw): s.M = Matrix.Translation(loc) @ Matrix.Rotation(yaw, 4, 'Z'); s.root.location = loc; s.root.rotation_euler = (0, 0, yaw)
    def face(s, t, smile=0, up=0, blinks=(1.1, 3.0, 4.4)):      # blink, smile, raised brows
        b = max(max(0, 1-abs(t-x)/.09) for x in blinks); b = min(1, b*1.5)
        for o, y in zip(s.lids, (-1, 1)): o.location = (lerp(.0752, .0768, b), y*.030, lerp(.0405-.002*smile, .0315, b)); o.scale = (1, 1, 1+.62*b)
        for o in s.brow: o.location = (0, 0, .006*up+.002*smile-.002*b)
        for p, y in zip(s.lip.data.splines[0].bezier_points, (-.030, -.015, 0, .015, .030)):
            c = Vector((.0905-9*y*y+.002*smile*(1-abs(y)/.03), y*(1+.20*smile), -.041+(12+9*smile)*y*y-.003*smile)); d = c-p.co; p.co = c; p.handle_left += d; p.handle_right += d
    def world(s, p): return s.M.inverted() @ Vector(p)
    def pose(s, x=0, z=.965, dz=0, lean=0, twist=0, hp=0, hy=0, feet=None, hands=None):
        """x, z: hips; dz: height off the ground; feet[k] = (x, lift, pitch); hands[k] = (wrist, fingers dir, palm normal, curl)"""
        P = Vector((x, 0, z+dz)); A = Matrix.Rotation(twist, 3, 'Z') @ Matrix.Rotation(lean, 3, 'Y'); T_ = lambda *p: P+A @ Vector(p); An = np.array(A); s.T_ = T_; s.A = A
        parts = [ell(T_(0, 0, .09), (.122, .158, .15), An), ell(T_(.004, 0, .21), (.126, .160, .16), An), ell(T_(.008, 0, .33), (.122, .172, .165), An), cone(T_(-.005, -.150, .450), T_(-.005, .150, .450), .066, .066), cone(T_(0, 0, .46), T_(0, 0, .535), .088, .062), tube((0, 0, -.13), (0, 0, .16), .158, .134, 1.0)]
        A2 = np.array(Matrix.Rotation(twist*.35, 3, 'Z') @ Matrix.Rotation(lean, 3, 'Y')); parts[-1][:, 1] *= 1.16; parts[-1] = parts[-1] @ A2.T+np.array(P)          # hem follows the hips
        for k, y in (('R', -1), ('L', 1)):
            sh = T_(0, y*.183, .445); q = (hands or {}).get(k)
            w = Vector(q[0]) if q else T_(.07, y*.255, -.045)
            el, w = ik(sh, w, s.UA, s.FA, A @ Vector((-.75, y*.45, -.55))); fd = (w-el).normalized()
            f = Vector(q[1]).normalized() if q else fd; n_ = Vector(q[2]) if q else A @ Vector((-.1, -y, 0)); n_ = (n_-f*n_.dot(f)).normalized(); cu = q[3] if q else .38; sd = f.cross(n_)*y*-1       # sd points to the thumb side
            parts += [cone(sh, el, .060, .050), tube(sh.lerp(el, .62), sh.lerp(el, 1.0)+fd*.045, .056, .064), ell(el, (.060, .060, .060))]; B = Matrix((f, sd, n_)).transposed()
            hp_ = hand_parts(w, f, n_, sd, cu, el)
            s.hand[k].set(hp_)
        s.shirt.set(parts); s.scarf.set([cone(T_(.068*math.cos(a), .072*math.sin(a), .520-.022*math.cos(a)), T_(.068*math.cos(a+.7), .072*math.sin(a+.7), .520-.022*math.cos(a+.7)), .021, .021) for a in np.arange(0, 6.3, .7)]+[cone(T_(.085, .018, .485), T_(.128, .035, .385), .017, .024, .5), cone(T_(.085, -.005, .485), T_(.131, -.012, .405), .016, .022, .5)])
        lg = [ell(P+Vector((0, 0, -.02)), (.118, .152, .115))]; H = Matrix.Rotation(twist*.3, 3, 'Z')
        for k, y in (('R', -1), ('L', 1)):
            fx_, lift, pit = (feet or {}).get(k, (x+.02*y, 0, 0)); hip = P+H @ Vector((0, y*.082, -.045)); an = Vector((fx_, y*.105, .092+lift+dz)); kn_, an = ik(hip, an, s.TH, s.SH, Vector((1, y*.10, 0)))
            lg += [cone(hip, kn_, .083, .060), cone(kn_, an+Vector((0, 0, .04)), .061, .050), tube(kn_.lerp(an, .55), kn_.lerp(an, .95), .058, .069)]; b = s.boot[k]; b.location = an; b.rotation_euler = (0, pit, y*.13)
        hq = Matrix.Rotation(twist+hy, 3, 'Z') @ Matrix.Rotation(lean*.4+hp, 3, 'Y'); s.neck.set([cone(T_(-.006, 0, .47), T_(.012, 0, .665)+hq @ Vector((-.020, 0, -.012)), .056, .051)])
        s.pant.set(lg); s.head.location = T_(.012, 0, .665); s.head.rotation_quaternion = (Matrix.Rotation(twist+hy, 3, 'Z') @ Matrix.Rotation(lean*.4+hp, 3, 'Y')).to_quaternion()
    def walk(s, q, dist=.95):                                   # q 0..1: four steps that end standing at x = 0
        X = lambda a: -dist+dist*(a*.75+.25*ease(a)); fe = {}
        for k, st in (('R', ((0, .27, -.60), (.5, .78, .015))), ('L', ((.25, .53, -.27), (.75, 1, .045)))):
            px = -dist+(.03 if k == 'L' else -.05); li = pi_ = 0
            for a, b, nx in st:
                if q >= b: px = nx
                elif q > a: v = (q-a)/(b-a); li = .085*math.sin(math.pi*v); pi_ = .55*math.sin(math.pi*min(1, v*1.7))*(1-v)-.25*math.sin(math.pi*v)*v; px = lerp(px, nx, ease(v)); break
                else: break
            fe[k] = (px, li, pi_)
        return dict(x=X(q), z=.925+.018*math.cos(q*4*2*math.pi)*(1-q)+.04*q, feet=fe), math.sin(q*2*2*math.pi)*(1-ease((q-.7)/.3))
