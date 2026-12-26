"""Oyen Masih Menunggu: 60 s vertical 3D short. Every frame is a pure function of time.
blender -b --factory-startup -P scene.py -- OUT W H SAMPLES THREADS f1,f2,... | a:b:step"""
import bpy, sys, math, random, os
from mathutils import Vector as V, Matrix
OUT, W, H, SPP, THR, FR = sys.argv[sys.argv.index('--')+1:]
FPS = 12
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; COL = S.collection
D = .6  # deck height

# ---------- helpers
def mat(name, c, rough=.7, metal=0, emit=0, vary=0, stripes=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*c, 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    if vary or stripes:
        r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        if stripes:
            tc = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexWave')
            w.bands_direction = stripes[1]; w.inputs['Scale'].default_value = stripes[2]
            w.inputs['Distortion'].default_value = 2.5; w.inputs['Detail Scale'].default_value = 1.5
            nt.links.new(tc.outputs['Object'], w.inputs['Vector']); nt.links.new(w.outputs['Fac'], r.inputs[0])
            e[0].position = .12; e[1].position = .32
            e[0].color = (*stripes[0], 1); e[1].color = (*c, 1)
        else:
            o = nt.nodes.new('ShaderNodeObjectInfo'); nt.links.new(o.outputs['Random'], r.inputs[0])
            e[0].color = (*[x*(1-vary) for x in c], 1); e[1].color = (*[min(1, x*(1+vary)) for x in c], 1)
        nt.links.new(r.outputs[0], b.inputs['Base Color'])
    return m
def empty(p=(0,0,0), parent=None):
    o = bpy.data.objects.new('e', None); COL.objects.link(o); o.location = p; o.parent = parent; return o
def fin(o, m, parent, smooth=True):
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    o.parent = parent; return o
def ball(p, s, m, parent=None, rot=(0,0,0)):
    if not isinstance(s, tuple): s = (s,)*3
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1, location=p, rotation=rot)
    o = bpy.context.object; o.scale = s; return fin(o, m, parent)
def cone(p, r1, r2, d, m, parent=None, rot=(0,0,0), sc=(1,1,1), smooth=True, v=40):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=d, location=p, rotation=rot)
    o = bpy.context.object; o.scale = sc
    fin(o, m, parent, False)
    if smooth:
        for q in o.data.polygons: q.use_smooth = len(q.vertices) == 4
    return o
def box(p, s, m, parent=None, rot=(0,0,0), bev=.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p, rotation=rot); o = bpy.context.object; o.scale = s
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2
    return fin(o, m, parent, False)
def tube(pts, r, m, parent=None, taper=None):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True
    s = c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u = True; s.order_u = 3
    for i, q in enumerate(pts):
        s.points[i].co = (*q, 1); s.points[i].radius = taper[i] if taper else 1
    o = bpy.data.objects.new('c', c); COL.objects.link(o); c.materials.append(m); o.parent = parent; return o
def blob(parts, m, parent, voxel=.012):
    os_ = [ball(p, s, m, None, *r) for p, s, *r in parts]
    bpy.ops.object.select_all(action='DESELECT')
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]; bpy.ops.object.join(); o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 12
    bpy.ops.object.convert(target='MESH'); o = bpy.context.object
    return fin(o, m, parent)
class Limb:
    def __init__(s, r, m, parent, r2=None):
        s.o = cone((0,0,0), r, r2 or r, 1, m, parent); s.a = ball((0,0,0), r, m, parent); s.b = ball((0,0,0), r2 or r, m, parent)
    def set(s, p, q):
        p, q = V(p), V(q); d = q-p
        s.o.rotation_mode = 'QUATERNION'; s.o.rotation_quaternion = d.to_track_quat('Z', 'Y')
        s.o.location = (p+q)/2; s.o.scale = (1, 1, d.length); s.a.location = p; s.b.location = q; return s
def show(root, on):
    for o in [root, *root.children_recursive]: o.hide_render = not on
def lerp(a, b, k): return a+(b-a)*k
def ease(k): k = min(1, max(0, k)); return k*k*(3-2*k)
def mix(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(a, b))
def ramp(keys, k):
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if k <= b: return mix(x, y, ease((k-a)/(b-a)))
    return keys[-1][1]

# ---------- materials
wood = mat('wood', (.30,.15,.07), .65, vary=.3); wall = mat('wall', (.33,.42,.36), .8, vary=.14)
dark = mat('dark', (.11,.055,.03), .7); roofm = mat('roof', (.28,.09,.06), .8, vary=.2)
grass = mat('grass', (.10,.20,.05), .95); blade = mat('blade', (.17,.33,.07), .9); path = mat('path', (.42,.29,.17), .95)
leafm = mat('leaf', (.06,.19,.06), .7, vary=.35); trunk = mat('trunk', (.22,.14,.09), .9); hill = mat('hill', (.09,.17,.14), 1)
oren = mat('oren', (.85,.30,.05), .8, stripes=((.50,.12,.015), 'Z', 5)); oren2 = mat('oren2', (.85,.30,.05), .8, stripes=((.50,.12,.015), 'X', 6))
orenp = mat('orenp', (.80,.27,.045), .8); white = mat('white', (.88,.82,.74), .85); pink = mat('pink', (.8,.32,.28), .5)
black = mat('black', (.008,.007,.007), .12); glint = mat('glint', (1,1,1), .3, emit=2.5)
skin = mat('skin', (.45,.23,.13), .6); shirt = mat('shirt', (.20,.40,.42), .85); hair = mat('hair', (.8,.8,.8), .9)
songkok = mat('songkok', (.012,.011,.014), .75); sarong = mat('sarong', (.10,.15,.30), .85, stripes=((.03,.045,.12), 'X', 4))
bluep = mat('blue', (.04,.16,.42), .45); cream = mat('cream', (.75,.68,.55), .4); fishm = mat('fish', (.5,.27,.08), .35)
lampm = mat('lamp', (1,.55,.18), .5, emit=4); winm = mat('win', (.05,.06,.08), .25, emit=1); moonm = mat('moon', (1,.95,.8), .5, emit=3)
starm = mat('star', (1,1,1), .5, emit=3); rainm = mat('rain', (.45,.58,.8), .3, emit=.16); dry = mat('dry', (.45,.17,.04), .8, vary=.4)
next(n for n in winm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Color'].default_value = (1,.5,.17,1)
for m in (starm, rainm, glint, winm, moonm, lampm): m.cycles.emission_sampling = 'NONE'
def emitof(m, v): next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = v

# ---------- set
bpy.ops.mesh.primitive_plane_add(size=160); fin(bpy.context.object, grass, None, False)
def mesh(name, vs, fs, m):
    d = bpy.data.meshes.new(name); d.from_pydata(vs, [], fs); d.materials.append(m)
    o = bpy.data.objects.new(name, d); COL.objects.link(o); return o
px = lambda y: .15+.55*math.sin((y+1)*.33)*min(1, max(0, (-y-1)/3))
vs = []; fs = []
for i in range(80):
    y = -.6-i*.35; vs += [(px(y)-.55, y, .012), (px(y)+.55, y, .012)]
    if i: n = 2*i; fs.append((n-2, n-1, n+1, n))
mesh('path', vs, fs, path)
vs = []; fs = []
for _ in range(9000):
    x, y = random.uniform(-7, 7), random.uniform(-16, 1)
    if abs(x-px(y)) < .58+random.random()*.12 or (y > -.15 and abs(x) < 2.4) : continue
    a = random.random()*6.28; h = random.uniform(.05, .17); n = len(vs); c, s = math.cos(a)*.012, math.sin(a)*.012
    vs += [(x-c, y-s, 0), (x+c, y+s, 0), (x+random.uniform(-.05,.05), y+random.uniform(-.05,.05), h)]; fs.append((n, n+1, n+2))
mesh('blades', vs, fs, blade)
for i in range(22): box((-2.31+i*.22, 1.0, D-.03), (.212, 2.5, .06), wood, bev=.006)
box((0,-.26,D-.12), (4.84,.05,.2), dark)
for x in (-2.2,-.9,1.2,2.2): box((x,-.1,.25), (.14,.14,.5), dark)
for i in range(16): box((0, 2.2, D+.09+i*.18), (4.8, .06, .181), wall, bev=.012)
box((-1.05,2.15,D+.95), (.92,.07,1.9), dark); box((-1.05,2.13,D+.93), (.78,.06,1.78), wood)
ball((-.75,2.08,D+.9), .035, cream)
box((.85,2.15,D+1.25), (1.0,.07,.95), dark); box((.85,2.13,D+1.25), (.84,.05,.79), winm)
box((.85,2.09,D+1.25), (.04,.04,.8), dark); box((.85,2.09,D+1.25), (.84,.04,.04), dark)
for x in (-2.2, 2.2): box((x,-.1,D+1.3), (.13,.13,2.6), dark)
for x in (-1.0, 1.3):   # railings either side of the steps
    a, b = (-2.2, x) if x < 0 else (x, 2.2)
    box((x,-.1,D+.33), (.09,.09,.66), dark); box(((a+b)/2,-.1,D+.62), (b-a,.07,.06), dark)
    for k in range(int((b-a)/.17)): box((a+.14+k*.17,-.1,D+.3), (.035,.035,.6), dark, bev=0)
for i in range(13): box((0, 2.4-i*.27, D+3.02-i*.075), (5.4,.30,.035), roofm, rot=(.27,0,0), bev=.008)
box((0,-.1,D+2.42), (4.6,.1,.12), dark)
for i, z in enumerate((.4,.2)): box((.15,-.42-i*.28,z-.03), (1.3,.30,.06), wood); box((.15,-.42-i*.28,z/2-.03), (1.1,.05,z), dark)
B = (.18, 1.45)          # bench
for i in range(4): box((B[0], B[1]-.17+i*.115, D+.40), (1.55,.105,.04), wood)
for x in (-.68,.68):
    for y in (-.15,.17): box((B[0]+x,B[1]+y,D+.19), (.06,.06,.38), dark)
    box((B[0]+x,B[1]+.22,D+.65), (.06,.05,.55), dark)
for z in (.62,.76,.90): box((B[0],B[1]+.2,D+z), (1.55,.03,.09), wood)
LX = (-.62,.35,D+1.95)  # lantern
cone((LX[0],LX[1],D+2.35), .008,.008,.55, dark); cone(LX, .08,.08,.17, lampm); cone((LX[0],LX[1],LX[2]+.12), .13,.03,.08, dark); cone((LX[0],LX[1],LX[2]-.1), .1,.1,.03, dark)
def slipper(x, y, z, r, parent=None):
    e = empty((x,y,z), parent); e.rotation_euler.z = r
    ball((0,0,.014), (.05,.125,.014), bluep, e)
    tube([(-.045,.01,.02),(-.03,-.03,.05),(0,-.075,.03)], .008, cream, e); tube([(.045,.01,.02),(.03,-.03,.05),(0,-.075,.03)], .008, cream, e)
    return e
slipper(-.42,.12,D,.10); slipper(-.27,.10,D,-.06)
bowl = empty((.62,.22,D)); cone((0,0,.03), .075,.115,.06, cream, bowl); cone((0,0,.0605), .1,.1,.004, dark, bowl)
fish = empty((.62,.22,D+.075)); ball((0,0,0), (.085,.03,.02), fishm, fish); cone((.09,0,0), .035,.004,.05, fishm, fish, rot=(0,-1.57,0), sc=(.4,1,1))
def palm(x, y, h, lean):
    top = V((x+lean, y, h)); tube([(x,y,0),(x+lean*.25,y,h*.5),top], .13, trunk, taper=[1.3,.9,.7])
    for i in range(11):
        a = i*.571+x; L = random.uniform(1.5,2.1); d = V((math.cos(a),math.sin(a),0))
        n = 9; vs=[]; fs=[]; sd = V((-d.y,d.x,0))
        for k in range(n):
            u = k/(n-1); c = top+d*L*u+V((0,0,.55*math.sin(u*2.1)-1.15*u*u)); w = .24*math.sin(min(1,u*1.1+.12)*3.0)
            vs += [c-sd*w-V((0,0,w*.5)), c, c+sd*w-V((0,0,w*.5))]
            if k: q = 3*k; fs += [(q-3,q-2,q+1,q),(q-2,q-1,q+2,q+1)]
        mesh('frond', vs, fs, leafm)
for a in ((-3.0,-7,4.6,.7),(3.4,-10,5.4,-.8),(-4.4,-13,5.8,.6),(5,-15,5.5,-.5),(-3.7,1.2,5.2,-.3),(3.8,2.5,5.6,.5)): palm(*a)
for _ in range(34):
    x = random.choice((-1,1))*random.uniform(2.6,9); y = random.uniform(-20,-4); s = random.uniform(.35,.95)
    ball((x,y,s*.5), (s,s*.9,s*.75), leafm)
for x, y, r in ((-14,-42,11),(6,-50,15),(22,-44,10)): ball((x,y,-3), (r*1.6,r,r*.62), hill)

# ---------- Oyen
def cathead(parent, p, asleep=False):
    h = empty(p, parent); h.rotation_mode = 'XYZ'
    blob([((0,0,0),(.135,.118,.112)), ((.06,-.045,-.035),(.065,.06,.055)), ((-.06,-.045,-.035),(.065,.06,.055))], oren2, h)
    eyes = []
    for s in (-1,1):
        cone((s*.082,.0,.115), .052,.006,.11, orenp, h, rot=(.05,s*.32,0), sc=(1,.55,1)); cone((s*.080,-.018,.107), .034,.004,.08, pink, h, rot=(.05,s*.32,0), sc=(1,.45,1))
        ball((s*.024,-.108,-.038), (.034,.03,.026), white, h)
        if asleep: tube([(s*.085,-.092,.012),(s*.06,-.116,-.004),(s*.034,-.119,.010)], .0045, black, h)
        else:
            e = empty((s*.057,-.098,.014), h); ball((0,0,0), (.029,.021,.033), black, e); ball((-.009,-.0195,.012), .0065, glint, e); ball((.009,-.0195,-.010), .0035, glint, e); eyes.append(e)
        for k in range(3): tube([(s*.05,-.118,-.036+k*.008),(s*.12,-.125,-.045+k*.017),(s*.185,-.105,-.062+k*.026)], .0012, white, h)
    ball((0,-.137,-.018), (.013,.009,.009), pink, h); return h, eyes
class Sit: pass
def cat_sit():
    c = Sit(); c.root = empty(); c.body = empty((0,0,0), c.root)
    blob([((0,.06,.16),(.125,.14,.165)),((0,-.02,.22),(.098,.09,.15)),((.085,.06,.085),(.07,.115,.085)),((-.085,.06,.085),(.07,.115,.085)),
          ((.048,-.085,.10),(.034,.036,.11)),((-.048,-.085,.10),(.034,.036,.11)),((0,-.035,.32),(.075,.075,.07))], oren, c.body)
    ball((0,-.064,.225), (.058,.056,.10), white, c.body)
    for s in (-1,1): ball((s*.049,-.112,.026), (.037,.05,.027), white, c.body); ball((s*.1,-.045,.022), (.036,.05,.022), white, c.body)
    c.tail = empty((.03,.17,.035), c.root)
    tube([(0,0,0),(.10,.05,0),(.20,-.03,0),(.22,-.15,.0),(.17,-.22,.012)], .031, orenp, c.tail, [1,1,1,.95,.8]); ball((.17,-.22,.012), .027, white, c.tail)
    c.head, c.eyes = cathead(c.root, (0,-.06,.415)); return c
def cat_curl():
    c = Sit(); c.root = empty(); c.body = empty((0,0,0), c.root)
    blob([((.03,.03,.085),(.20,.155,.09)),((.12,0,.095),(.115,.125,.095)),((-.07,.04,.085),(.12,.12,.08)),((-.02,-.10,.035),(.12,.05,.034))], oren2, c.body)
    c.tail = empty((0,0,0), c.root)
    tube([(.21,.03,.04),(.23,-.10,.034),(.12,-.185,.032),(0,-.20,.032),(-.06,-.19,.034)], .031, orenp, c.tail, [1,1,1,.95,.8]); ball((-.06,-.19,.034), .027, white, c.tail)
    c.head, c.eyes = cathead(c.root, (-.135,-.08,.105), True); c.head.rotation_euler = (.12,.22,-.25); return c
sit = cat_sit(); curl = cat_curl()

# ---------- Atuk
def ghostmat():
    m = bpy.data.materials.new('ghost'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    o = N('ShaderNodeOutputMaterial'); mx = N('ShaderNodeMixShader'); t = N('ShaderNodeBsdfTransparent'); e = N('ShaderNodeEmission'); lw = N('ShaderNodeLayerWeight'); mu = N('ShaderNodeMath')
    e.inputs[0].default_value = (1,.72,.38,1); e.inputs[1].default_value = 1.1; lw.inputs[0].default_value = .45; mu.operation = 'MULTIPLY_ADD'; mu.name = 'k'
    L(lw.outputs['Facing'], mu.inputs[0]); ge = N('ShaderNodeNewGeometry'); inv = N('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; fr = N('ShaderNodeMath'); fr.operation = 'MULTIPLY'; L(ge.outputs['Backfacing'], inv.inputs[1]); L(inv.outputs[0], fr.inputs[0]); L(mu.outputs[0], fr.inputs[1]); L(fr.outputs[0], mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m
gm = ghostmat()
def atukhead(root, p):
    h = empty(p, root)
    ball((0,0,0), (.148,.145,.165), skin, h); ball((0,.03,-.01), (.153,.13,.13), hair, h); cone((0,.005,.145), .150,.138,.13, songkok, h, sc=(1,1.05,1))
    ball((0,-.15,-.012), (.027,.03,.028), skin, h)
    for s in (-1,1):
        ball((s*.15,0,-.01), (.022,.035,.045), skin, h); tube([(s*.076,-.134,.018),(s*.052,-.150,.044),(s*.028,-.146,.018)], .0055, black, h)
        tube([(s*.085,-.125,.062),(s*.055,-.143,.072),(s*.025,-.145,.062)], .008, hair, h)
        ball((s*.032,-.143,-.05), (.042,.018,.015), hair, h, (0,s*.3,0))
        bpy.ops.mesh.primitive_torus_add(major_radius=.034, minor_radius=.0032, location=(s*.052,-.152,.026), rotation=(1.57,0,0)); fin(bpy.context.object, black, h)
    ball((0,-.09,-.13), (.06,.055,.06), hair, h); return h
def atuk_sit():
    a = Sit(); a.root = empty()
    blob([((0,-.02,.50),(.20,.18,.12)),((.08,-.20,.50),(.11,.24,.095)),((-.08,-.20,.50),(.11,.24,.095)),((.08,-.37,.30),(.10,.085,.24)),((-.08,-.37,.30),(.10,.085,.24)),((0,-.37,.25),(.13,.07,.18))], sarong, a.root, .018)
    blob([((0,.02,.70),(.19,.145,.22)),((0,.02,.88),(.20,.115,.13)),((0,0,.99),(.07,.07,.08))], shirt, a.root, .018)
    for s in (-1,1): ball((s*.08,-.42,.035), (.045,.10,.035), skin, a.root)
    a.L = [Limb(.062, shirt, a.root, .052).set((-.2,.02,.90),(-.25,-.08,.66)), Limb(.05, shirt, a.root, .04).set((-.25,-.08,.66),(-.10,-.24,.61))]; ball((-.09,-.26,.61), (.045,.055,.03), skin, a.root)
    a.up, a.fo = Limb(.062, shirt, a.root, .052), Limb(.05, shirt, a.root, .04); a.hand = ball((0,0,0), (.045,.055,.03), skin, a.root)
    a.head = atukhead(a.root, (0,-.015,1.17)); return a
def arm(a, h):
    h = V(h); s = V((.2,.02,.90)); e = (s+h)/2+V((.03,.05,-.05)); a.up.set(s, e); a.fo.set(e, h); a.hand.location = h+V((0,-.01,-.01))
def atuk_walk():
    a = Sit(); a.root = empty()
    cone((0,0,.42), .20,.17,.72, sarong, a.root, sc=(1,.8,1))
    a.feet = [ball((s*.08,0,.04), (.05,.11,.04), black, a.root) for s in (-1,1)]
    blob([((0,.02,.90),(.185,.14,.24)),((0,.03,1.08),(.20,.115,.13)),((0,0,1.2),(.07,.07,.08))], shirt, a.root, .018)
    Limb(.062, shirt, a.root, .048).set((-.2,.02,1.1),(-.27,-.02,.74)); ball((-.27,-.03,.70), .045, skin, a.root)
    Limb(.062, shirt, a.root, .048).set((.2,.02,1.1),(.27,-.14,.84)); ball((.27,-.17,.82), .045, skin, a.root)
    tube([(.27,-.10,.86),(.27,-.17,.88),(.27,-.2,.80),(.28,-.24,.02)], .014, dark, a.root)
    box((-.28,-.03,.52), (.10,.27,.26), trunk, a.root, bev=.03)
    a.head = atukhead(a.root, (0,-.015,1.37)); return a
old = atuk_sit(); gho = atuk_sit(); walk = atuk_walk()
arm(gho, (.10,-.24,.61)); gho.head.rotation_euler = (.42,0,.24); bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
parts = [o for o in gho.root.children_recursive if o.type == 'MESH' and not o.data.name.startswith('Torus')]
for o in parts:
    m = o.matrix_world.copy(); o.data.transform(m); o.parent = None; o.matrix_world = Matrix(); o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); g = bpy.context.object
q = g.modifiers.new('r','REMESH'); q.mode = 'VOXEL'; q.voxel_size = .011; q.use_smooth_shade = True
q = g.modifiers.new('s','SMOOTH'); q.factor = .5; q.iterations = 5
bpy.ops.object.convert(target='MESH'); bpy.context.object.parent = gho.root
for o in gho.root.children_recursive:
    if o.type in ('MESH','CURVE'): o.data.materials.clear(); o.data.materials.append(gm); o.visible_shadow = False
for a in (old, gho): a.root.location = (B[0]-.28, B[1]-.02, D)

# ---------- weather, sky, lights, camera
RH = 5.0; vs = []; fs = []
for _ in range(2600):
    x, y, z = random.uniform(-3.5,3.5), random.uniform(-1.9,-.75), random.uniform(0,RH)
    for k in (0,1,2):
        zz = z+k*RH; n = len(vs); w = .0011
        vs += [(x-w,y,zz),(x+w,y,zz),(x+w+.010,y,zz+.15),(x-w+.010,y,zz+.15)]; fs.append((n,n+1,n+2,n+3))
rain = mesh('rain', vs, fs, rainm); rain.visible_shadow = False
leaves = []
for i in range(16):
    o = mesh('dl', [(0,-.06,.012),(.020,-.035,.006),(.027,0,.006),(.018,.032,.010),(0,.058,.022),(-.018,.032,.010),(-.027,0,.006),(-.020,-.035,.006),(0,0,0)], [(8,i,(i+1)%8) for i in range(8)], dry); o['s'] = [random.random() for _ in range(6)]; leaves.append(o)
stars = empty()
for _ in range(150):
    a, e = random.uniform(0,6.28), random.uniform(.12,1.3); ball((70*math.cos(a)*math.cos(e),70*math.sin(a)*math.cos(e),70*math.sin(e)), random.uniform(.06,.17), starm, stars)
moon = ball((-9,-60,25), 2.6, moonm)
def light(kind, p, **k):
    d = bpy.data.lights.new('l', kind); o = bpy.data.objects.new('l', d); COL.objects.link(o); o.location = p
    for a, b in k.items(): setattr(d, a, b)
    return o
sun = light('SUN', (0,0,9), angle=.05); lamp = light('POINT', (LX[0],LX[1]-.02,LX[2]-.2), color=(1,.55,.22), shadow_soft_size=.09)
fill = light('AREA', (1.5,-4.5,3.2), size=3.5); fill.rotation_euler = (V((0,1,1))-fill.location).to_track_quat('-Z','Y').to_euler(); fill.visible_camera = False
gl = light('POINT', (B[0]-.28,B[1]-.55,D+1.0), color=(1,.7,.38), shadow_soft_size=.3)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
wo = N('ShaderNodeOutputWorld'); bg = N('ShaderNodeBackground'); tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); rp = N('ShaderNodeValToRGB')
Lk(tc.outputs['Generated'], sx.inputs[0]); Lk(sx.outputs[2], rp.inputs[0]); Lk(rp.outputs[0], bg.inputs[0]); Lk(bg.outputs[0], wo.inputs[0]); rp.color_ramp.elements[1].position = .55
def sky(lo, hi, st):
    rp.color_ramp.elements[0].color = (*lo,1); rp.color_ramp.elements[1].color = (*hi,1); bg.inputs[1].default_value = st
def sunat(az, el, c, st):     # az: 0 = in front of the house (-Y), + towards +X
    d = V((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el))); sun.rotation_euler = d.to_track_quat('Z','Y').to_euler(); sun.data.color = c; sun.data.energy = st
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(cam); S.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36
def look(p, t, lens, fstop=0):
    p, t = V(p), V(t); cam.location = p; cam.rotation_euler = (t-p).to_track_quat('-Z','Y').to_euler(); cam.data.lens = lens
    cam.data.dof.use_dof = bool(fstop); cam.data.dof.focus_distance = (t-p).length
    if fstop: cam.data.dof.aperture_fstop = fstop

# ---------- story
CUTS = [0,8,15,24,32,40,46,52,60]
GOLD = dict(lo=(1,.50,.22), hi=(.28,.36,.62)); NIGHT = ((.030,.045,.10),(.008,.013,.04))
def state(t):
    n = max(i for i in range(8) if CUTS[i] <= t+1e-6); u = t-CUTS[n]; k = u/(CUTS[n+1]-CUTS[n]); e = ease(k)
    n += 1
    show(old.root, n in (1,2)); show(gho.root, n == 8); show(walk.root, n == 3); show(sit.root, n <= 6); show(curl.root, n >= 7)
    show(fish, n <= 2); show(stars, n in (5,8)); moon.hide_render = n != 8; rain.hide_render = n != 5
    lamp.data.energy = 0; gl.data.energy = 0; emitof(lampm, .15); emitof(winm, .15); fill.data.energy = 60; fill.data.color = (.8,.88,1)
    # Oyen's idle life
    sit.body.scale = (1,1,1+.008*math.sin(t*2.6)); curl.body.scale = (1,1,1+.03*math.sin(t*1.7)); sit.tail.rotation_euler.z = .10*math.sin(t*1.3)
    bl = .08 if (t % 3.4) < .15 else 1
    for y in sit.eyes: y.scale = (1,1,bl)
    sit.root.rotation_euler = (0,0,0); hr = [0,0,0]; sit.head.location = (0,-.06,.415)
    for i, o in enumerate(leaves):
        o.hide_render = n not in (4,6,7); s = o['s']; z = D+.012+max(0, 2.4*((s[0]*1.5+.25)-u/7)) if n != 4 else 1e-2
        fall = min(1, (z-D-.012)*3); q = t*(1+s[1]*1.5)+s[2]*9
        o.location = (-1.3+2.8*s[3]+.18*fall*math.sin(q), -.15+1.0*s[4], z) if n != 4 else (-2+4*s[3], -2.2+1.4*s[4], .03)
        o.rotation_euler = (fall*math.sin(q*1.3), fall*math.cos(q), s[5]*6.28+fall*q*.4)
    if n in (1,2):
        sky(GOLD['lo'], GOLD['hi'], .55); sunat(-.75,.36,(1,.56,.26),4.2)
        sit.root.location = (B[0]+.24, B[1]-.02, D+.42); sit.root.rotation_euler.z = -.25
        sp = math.sin(t*2.0); arm(old, (.47, -.02+.045*sp, .985-.008*sp)); hr = [.10+.05*sp, .10, -.42]
        old.head.rotation_euler = (.16+.03*math.sin(t*1.1), 0, .42)
        if n == 1: look(mix((.55,-5.0,1.75),(.25,-3.3,1.6),e), mix((.1,1,1.55),(.12,1,1.38),e), 42)
        else:
            look(mix((.75,-1.15,1.72),(.45,-1.0,1.66),e), (.16,1.35,1.40), 58, 2.8)
            fill.data.energy = 110; fill.data.color = (1,.86,.72)
            if 2.6 < u < 5.4:
                for y in sit.eyes: y.scale = (1,1,.12)
    elif n == 3:
        sky((1,.70,.52),(.30,.45,.70), .75); sunat(.55,.30,(1,.72,.48),3.0)
        sit.root.location = (.32,.16,D); y = lerp(-1.6,-9.0,k); walk.root.location = (px(y), y, .012+.018*abs(math.sin(t*3.6)))
        turn = ease((u-2.2)/.6)*(1-ease((u-4.2)/.6)); walk.root.rotation_euler = (0,.025*math.sin(t*3.6),0); walk.head.rotation_euler.z = 1.1*turn
        for i, f in enumerate(walk.feet): f.location.y = .11*math.sin(t*3.6+i*math.pi); f.location.z = .04+.03*max(0,math.cos(t*3.6+i*math.pi))
        hr = [-.04,.10*math.sin(t*.8),.05]; look(mix((.62,1.20,1.72),(.54,1.08,1.56),e), mix((.27,-1.6,.86),(.27,-2.4,.90),e), 27)
    elif n == 4:
        c = ramp([(0,(1,.74,.5)),(.45,(1,.96,.88)),(1,(1,.42,.16))], k)
        sky(ramp([(0,(1,.75,.6)),(.45,(.62,.78,.95)),(1,(.95,.38,.18))],k), ramp([(0,(.35,.45,.7)),(.45,(.22,.42,.80)),(1,(.20,.18,.40))],k), .6)
        sunat(lerp(1.25,-1.25,k), .22+.62*math.sin(k*math.pi), c, 3.6); sit.root.location = (.15,.08,D)
        hr = [.02+.22*ease((k-.72)/.2), 0, .55*math.sin(k*9.4)]; look(mix((.35,-3.7,.95),(.18,-2.7,1.02),e), mix((.15,.3,1.12),(.15,.2,.95),e), 48)
    elif n == 5:
        sky(*NIGHT, 1.0); sunat(.6,.8,(.45,.6,1),.35); emitof(lampm, 5); emitof(winm, .05); lamp.data.energy = 26*(1+.05*math.sin(t*11)*math.sin(t*3.1)); fill.data.color = (.35,.5,1); fill.data.energy = 55
        sit.root.location = (.05,.20,D); rain.location.z = -((t*7.0) % RH); sit.body.scale = (1+.006*math.sin(t*31),1,.97)
        hr = [.24-.26*ease((u-3)/1.0)*(1-ease((u-6)/1.2)),.03*math.sin(t*29)*.4,.12]; look(mix((-.25,-3.5,1.35),(-.12,-2.5,1.22),e), mix((-.08,.3,1.35),(0,.2,1.08),e), 48)
        if math.fmod(u,8) > 5.55 and u < 5.72: sky((.5,.6,.9),(.3,.4,.7),1.2)
    elif n == 6:
        sky((.75,.72,.70),(.45,.50,.58), .75); sunat(-.9,.5,(1,.86,.72),1.6); sit.root.location = (.13,.80,D); hr = [.32,0,-.40]
        look(mix((-.62,-1.35,1.12),(-.46,-1.22,1.04),e), mix((-.25,.12,.78),(-.18,.14,.80),e), 46, 2.0)
    elif n == 7:
        sky((.62,.33,.36),(.12,.13,.30), .6); sunat(-1.1,.18,(1,.45,.28),1.5); emitof(lampm, 3*e); lamp.data.energy = 14*e
        curl.root.location = (.06,.24,D); look(mix((-.45,-1.75,1.55),(-.30,-1.25,1.28),e), (-.08,.17,.68), 50, 4)
    else:
        sky(*NIGHT, 1.1); sunat(.5,.7,(.5,.65,1),.7); emitof(lampm, 3); lamp.data.energy = 9; fill.data.color = (.4,.55,1); fill.data.energy = 40
        curl.root.location = (.06,.24,D); g = ease((u-1.0)/2.4)
        m = gm.node_tree.nodes['k']; m.inputs[1].default_value = .75*g; m.inputs[2].default_value = .22*g; gl.data.energy = 13*g
        gho.root.scale = (1,1,1+.004*math.sin(t*1.6)); look(mix((-.05,-2.1,1.62),(.05,-4.0,1.75),e), mix((0,.7,1.0),(.08,1,1.45),e), 40)
    sit.head.rotation_euler = hr
    for l in (lamp, gl): l.hide_render = l.data.energy < .01

# ---------- render
r = S.render; r.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = int(SPP); c.use_adaptive_sampling = True; c.adaptive_threshold = .06
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 2; c.diffuse_bounces = 1; c.use_fast_gi = True; c.fast_gi_method = 'REPLACE'; c.ao_bounces_render = 1; S.world.light_settings.distance = 3; S.world.light_settings.ao_factor = .6; c.glossy_bounces = 1; c.transmission_bounces = 1; c.transparent_max_bounces = 24
c.use_light_tree = False; c.denoising_prefilter = 'FAST'; c.sample_clamp_indirect = 2; c.sample_clamp_direct = 8; c.caustics_reflective = c.caustics_refractive = False
r.resolution_x = int(W); r.resolution_y = int(H); r.resolution_percentage = 100; r.use_persistent_data = True; r.threads_mode = 'FIXED'; r.threads = int(THR)
S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = .45
try: S.view_settings.look = 'AgX - Medium High Contrast'
except TypeError as x: print(x)
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97
if ':' in FR: a, b, s = map(int, FR.split(':')); frames = range(a, b, s)
else: frames = [int(x) for x in FR.split(',')]
os.makedirs(OUT, exist_ok=True)
import time
for f in frames:
    p = f'{OUT}/{f:04d}.jpg'
    if os.path.exists(p): continue
    t0 = time.time(); state(f/FPS); c.seed = f; r.filepath = OUT+f'/tmp{f:04d}.jpg'; bpy.ops.render.render(write_still=True); os.rename(r.filepath, p); print('FRAME', f, round(time.time()-t0,2), flush=True)
