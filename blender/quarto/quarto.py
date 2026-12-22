"""QUARTO DOS GIGANTES 2.0 · maquete 3D do quarto (Blender por código, em metros).

  python3 blender/quarto/quarto.py --saida PASTA [--vista iso|planta] [--rascunho] [--blend ARQ]

Gera a foto da vista e um .json com a posição de cada ponto na imagem (usado por prancha.py).
As medidas vêm todas de medidas.py.
"""
import json, math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medidas as M

arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
SAIDA, VISTA, RASC = os.path.abspath(arg('--saida', '.')), arg('--vista', 'iso'), '--rascunho' in sys.argv
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
SX, SY, SZ = M.SALA

# ------------------------------------------------------------ materiais
def lin(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return (*[x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c], 1)
_m = {}
def mat(cor, rough=.55, metal=0, emit=0, bump=0, escala=60, tecido=False, madeira=None):
    k = (cor, rough, metal, emit, bump, escala, tecido, madeira)
    if k in _m: return _m[k]
    m = bpy.data.materials.new('m%d' % len(_m)); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; N = nt.nodes.new; L = nt.links.new
    b.inputs['Base Color'].default_value = lin(cor); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = lin(cor); b.inputs['Emission Strength'].default_value = emit
    if tecido and 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value = .35
    if bump or madeira:
        tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); no = N('ShaderNodeTexNoise')
        L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], no.inputs['Vector']); no.inputs['Scale'].default_value = escala
    if madeira:   # veio esticado no eixo pedido
        mp.inputs['Scale'].default_value = tuple(.07 if 'xyz'[i] == madeira else 1 for i in range(3))
        no.inputs['Scale'].default_value = 38; no.inputs['Detail'].default_value = 6
        r = N('ShaderNodeValToRGB'); c = lin(cor)
        r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72
        r.color_ramp.elements[0].color = (c[0]*.62, c[1]*.55, c[2]*.48, 1); r.color_ramp.elements[1].color = tuple(min(1, v*1.18) for v in c[:3]) + (1,)
        L(no.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color'])
    if bump:
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .004
        L(no.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    _m[k] = m; return m
def vidro():
    if 'v' not in _m:
        m = bpy.data.materials.new('vidro'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = lin('#D5EEF5'); b.inputs['Roughness'].default_value = .08; b.inputs['Alpha'].default_value = .28
        _m['v'] = m
    return _m['v']
CARV, CARV2 = mat('#B98556', .45, madeira='x'), mat('#B98556', .45, madeira='z')
CARVY = mat('#B98556', .45, madeira='y')
BRANCO, CREME, PRETO, CROMO = mat('#F3F0EA', .4), mat('#E9DFCF', .6), mat('#22252B', .4), mat('#C9CDD2', .22, 1)

# ------------------------------------------------------------ formas (x0,y0,z0 = canto; medidas em metros)
def obj(nome, me, m, suave=False):
    o = bpy.data.objects.new(nome, me); sc.collection.objects.link(o)
    if m: me.materials.append(m)
    if suave: me.shade_smooth()
    return o
def bisel(o, r, seg=3):
    if r:
        b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = seg; b.limit_method = 'ANGLE'; o.data.shade_smooth()
        o.modifiers.new('n', 'WEIGHTED_NORMAL')
    return o
def caixa(x, y, z, w, d, h, m, r=.006, rot=0, seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free()
    o = obj('caixa', me, m); o.location = (x + w/2, y + d/2, z + h/2); o.rotation_euler.z = rot
    return bisel(o, min(r, w*.45, d*.45, h*.45), seg)
def cil(x, y, z, r, h, m, r2=None, eixo='z', n=32, b=.003):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    me = bpy.data.meshes.new('y'); bm.to_mesh(me); bm.free(); o = obj('cil', me, m); o.location = (x, y, z + (h/2 if eixo == 'z' else 0))
    if eixo == 'x': o.rotation_euler.y = math.pi/2
    if eixo == 'y': o.rotation_euler.x = math.pi/2
    return bisel(o, min(b, h*.3), 2)
def bola(x, y, z, r, m, e=(1, 1, 1), rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=r); me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    o = obj('bola', me, m, True); o.location = (x, y, z); o.scale = e; o.rotation_euler = rot; return o
def tubo(P, r, m, res=10):
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.resolution_u = res; cu.use_fill_caps = True
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(P) - 1)
    for q, p in zip(s.bezier_points, P): q.co = p; q.handle_left_type = q.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('tubo', cu); sc.collection.objects.link(o); cu.materials.append(m); return o
def pano(x, y, z, w, d, h, m, onda, r=.04, nx=70, ny=70, cai=0, semente=0):
    """tecido: grade ondulada com borda arredondada; cai = quanto desce nas laterais"""
    from mathutils import noise
    bm = bmesh.new(); V = {}
    for i in range(nx+1):
        for j in range(ny+1):
            u, v = i/nx, j/ny; X, Y = x+u*w, y+v*d
            q = noise.noise(Vector((X*3.1+semente, Y*2.6, 1.7)))*.6 + noise.noise(Vector((X*8+semente, Y*5, 4)))*.3
            e = min(u*w, (1-u)*w, v*d if cai else 1, (1-v)*d if cai < 0 else 1)
            Z = z + h + onda*q
            if cai and e < r: Z -= abs(cai)*(1-math.sqrt(max(0, 1-(1-e/r)**2))) 
            V[i, j] = bm.verts.new((X, Y, Z))
    for i in range(nx):
        for j in range(ny): bm.faces.new((V[i, j], V[i+1, j], V[i+1, j+1], V[i, j+1]))
    me = bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); o = obj('pano', me, m, True)
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .02; return o
def almofada(cx, cy, z, w, d, h, m, rot=0, inc=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=14, use_grid_fill=True)
    for v in bm.verts:
        x, y = v.co.x, v.co.y; e = max(0, (1-abs(x)**3.2)*(1-abs(y)**3.2))**.45
        v.co = Vector((x*w/2*(1-.05*(1-abs(y))), y*d/2*(1-.05*(1-abs(x))), v.co.z*h/2*(.12+.88*e)))
    me = bpy.data.meshes.new('a'); bm.to_mesh(me); bm.free(); o = obj('almofada', me, m, True); o.location = (cx, cy, z+h/2); o.rotation_euler = (inc, 0, rot); return o

# ------------------------------------------------------------ casca do quarto
def casca():
    tons = ['#C49A6C', '#BC9063', '#CBA376', '#B78B5E', '#C69D72']
    caixa(-.12, -.12, -.12, SX+.24, SY+.24, .1, mat('#8C7358', .8), 0)
    y, k = 0, 0
    while y < SY - .001:                       # tábuas de 16 cm, emendas desencontradas
        d = min(.16, SY-y); x = -random.random()*1.1
        while x < SX:
            a, b = max(0, x), min(SX, x+1.3)
            if b-a > .01: caixa(a+.0008, y+.0008, -.02, b-a-.0016, d-.0016, .02, mat(random.choice(tons), .42, madeira='x'), .0015, seg=1)
            x += 1.3
        y += d; k += 1
    par, par2, rod = mat('#DCE5E3', .85, bump=.12, escala=240), mat('#EFE8DC', .85, bump=.12, escala=240), BRANCO
    x0, z0, w, h = M.JANELA; t = .12
    for a in ((-t, SY, 0, x0+t, t, SZ), (x0+w, SY, 0, SX-x0-w+t, t, SZ), (x0, SY, 0, w, t, z0), (x0, SY, z0+h, w, t, SZ-z0-h)): caixa(*a, par, 0)
    caixa(-t, 0, 0, t, SY, SZ, par2, 0)
    # paredes sul e leste cortadas baixas, como numa maquete
    px, pw, _ = M.PORTA; c = .10
    caixa(-t, -t, 0, px+t, t, c, par2, 0); caixa(px+pw, -t, 0, SX-px-pw+t, t, c, par2, 0); caixa(SX, 0, 0, t, SY, c, par, 0)
    for a in ((0, SY-.015, 0, SX, .015, .09), (0, 0, 0, .015, SY, .09)): caixa(*a, rod, .004)
    # janela com caixilho, vidro, peitoril e cortinas
    f = .05
    for a in ((x0, SY-.02, z0, w, .1, f), (x0, SY-.02, z0+h-f, w, .1, f), (x0, SY-.02, z0, f, .1, h), (x0+w-f, SY-.02, z0, f, .1, h), (x0+w/2-f/2, SY, z0, f, .07, h), (x0, SY+.01, z0+h*.62, w, .05, .03)): caixa(*a, BRANCO, .005)
    caixa(x0-.06, SY-.1, z0-.03, w+.12, .13, .03, BRANCO, .008); caixa(x0+.03, SY+.03, z0+.03, w-.06, .006, h-.06, vidro(), 0)
    cil(x0+w/2, SY-.09, z0+h+.16, .013, w+.7, CROMO, eixo='x')
    for lado in (0, 1):
        cx = x0-.30 if lado == 0 else x0+w-.05; cw = .35; bm = bmesh.new(); n = 90; A = []
        zb = .62 if lado == 0 else .80         # curtas: ficam acima do criado-mudo e da mesa
        for i in range(n+1):
            u = i/n; yy = SY-.09+.028*math.sin(u*math.pi*13)
            A.append((bm.verts.new((cx+u*cw, yy, z0+h+.15)), bm.verts.new((cx+u*cw, SY-.09+.038*math.sin(u*math.pi*13+.3), zb))))
        for i in range(n): bm.faces.new((A[i][0], A[i+1][0], A[i+1][1], A[i][1]))
        me = bpy.data.meshes.new('cort'); bm.to_mesh(me); bm.free(); o = obj('cortina', me, mat('#7F9FA6', .9, tecido=True), True); o.modifiers.new('s', 'SOLIDIFY').thickness = .004

# ------------------------------------------------------------ móveis
def cama():
    _, x, y, w, d, h = M.MOVEIS['cama']
    for a in (x+.04, x+w-.10):
        for b in (y+.04, y+d-.10): caixa(a, b, 0, .06, .06, .12, CARV2)
    caixa(x, y, .10, w, d-.04, .18, CARV, .012); caixa(x-.02, y+d-.05, .10, w+.04, .05, 1.0, CARV, .02)
    caixa(x+.02, y+.02, .27, w-.04, d-.08, .24, mat('#F4F1EA', .8, tecido=True, bump=.2, escala=90), .05, seg=6)
    lencol, colcha = mat('#F2EEE6', .85, tecido=True), mat('#48678A', .9, tecido=True, bump=.4, escala=140)
    pano(x-.012, y-.012, .27, w+.024, 1.42, .275, colcha, .010, r=.05, cai=.27)
    pano(x-.016, y+1.30, .29, w+.032, .20, .27, lencol, .008, r=.05, cai=0, ny=20)
    almofada(x+.40, y+1.72, .50, .66, .40, .17, lencol, .04, .12); almofada(x+1.19, y+1.72, .50, .66, .40, .17, lencol, -.05, .12)
    almofada(x+1.30, y+1.50, .53, .36, .30, .13, mat('#E0A04A', .9, tecido=True, bump=.4), .2, .3)
def criado():
    _, x, y, w, d, h = M.MOVEIS['criado']; caixa(x, y, .10, w, d, h-.10, BRANCO, .01)
    for a in (x+.03, x+w-.06):
        for b in (y+.03, y+d-.06): caixa(a, b, 0, .03, .03, .1, CARV2, .003)
    for z in (.13, .335): caixa(x+.015, y-.012, z, w-.03, .014, .19, BRANCO, .004); cil(x+w/2, y-.022, z+.095, .012, .02, CROMO, eixo='y')
    cil(x+.17, y+.24, h, .06, .02, mat('#D9B382', .5)); cil(x+.17, y+.24, h, .035, .20, mat('#E8E2D8', .35), .02)
    cil(x+.17, y+.24, h+.18, .13, .17, mat('#FFE3B0', .8, emit=1.6), .085)
    caixa(x+.27, y+.10, h, .13, .19, .025, mat('#B5483F'), .003, .15)
def mesa():
    _, x, y, w, d, h = M.MOVEIS['mesa']; caixa(x, y, h-.035, w, d, .035, CARV, .006)
    for b in (y+.05, y+d-.09): caixa(x+.04, b, 0, .04, .04, h-.035, PRETO, .004)
    caixa(x+w-.46, y+.12, .06, .42, d-.16, h-.10, BRANCO, .006)
    for k in range(3): caixa(x+w-.45, y+.108, .08+k*.205, .40, .014, .195, BRANCO, .004); caixa(x+w-.31, y+.094, .17+k*.205, .12, .012, .012, PRETO, .003)
    # monitor, livros e luminária no fundo da mesa (a pista usa a faixa da frente)
    cx = x+.66; cil(cx, y+.68, h, .10, .012, PRETO); caixa(cx-.02, y+.70, h, .04, .02, .22, PRETO)
    caixa(cx-.31, y+.665, h+.13, .62, .028, .36, PRETO, .008); caixa(cx-.297, y+.661, h+.147, .594, .005, .33, mat('#3B7FB0', .2, emit=.7), 0)
    for i, (c, hh) in enumerate(zip(['#C8553D', '#E9B44C', '#3D7A78', '#E6DFD0', '#5B5F97', '#8FB996'], [.23, .21, .25, .22, .24, .20])): caixa(x+1.12+i*.034, y+.60, h, .031, .17, hh, mat(c), .003)
    lx, ly = x+1.58, y+.70; V = mat('#D9634C', .35); cil(lx, ly, h, .075, .02, V); tubo([(lx, ly, h+.02), (lx+.05, ly, h+.24), (lx-.02, ly-.02, h+.40), (lx-.14, ly-.06, h+.42)], .008, CROMO)
    o = cil(lx-.17, ly-.07, h+.33, .075, .10, V, .03); bola(lx-.17, ly-.07, h+.345, .035, mat('#FFE7B8', .5, emit=6))
    cil(x+.13, y+.66, h, .04, .10, mat('#3D7A78', .4))
    for i in range(6): o = cil(x+.13+.014*math.cos(i), y+.66+.014*math.sin(i), h+.03, .0038, .17, mat(['#E9B44C', '#C8553D', '#3B7FB0'][i % 3])); o.rotation_euler = (.12*math.sin(i*2), .12*math.cos(i*2), 0)
    # prateleira de parede
    caixa(x+.15, SY-.22, 1.62, 1.5, .22, .03, CARV, .004)
    for i in range(15): caixa(x+.22+i*.036, SY-.18, 1.65, .032, .15, .19+.06*random.random(), mat(random.choice(['#C8553D', '#E9B44C', '#3D7A78', '#E6DFD0', '#5B5F97', '#8FB996', '#2F4858'])), .002)
    cil(x+.98, SY-.11, 1.65, .05, .09, mat('#EDE7DD', .5), .06)
    for i in range(16): bola(x+.98+.05*math.cos(i*2.4), SY-.11+.05*math.sin(i*2.4), 1.78+.01*(i % 5), .035, mat('#4F8A55', .7), (.35, 1, 1.5), (.5*math.sin(i), .5*math.cos(i), i))
    foguete(x+1.35, SY-.11, 1.65, 1.0)
def foguete(x, y, z, s):
    b, v = mat('#F1EEE8', .3), mat('#D9483B', .3); cil(x, y, z+.05*s, .032*s, .13*s, b); cil(x, y, z+.18*s, .032*s, .07*s, v, .002); cil(x, y, z+.02*s, .02*s, .03*s, PRETO, .028*s)
    for i in range(3): a = i*2.094; o = caixa(x-.004+.04*s*math.cos(a), y-.02+.04*s*math.sin(a), z, .008, .04*s, .07*s, v, .002); o.rotation_euler.z = a+math.pi/2
def cadeira():
    _, x, y, w, d, h = M.MOVEIS['cadeira']; t = mat('#5E7F86', .85, tecido=True, bump=.4, escala=150)
    caixa(x+.02, y+.06, .44, w-.04, d-.08, .06, t, .028, seg=5); caixa(x+.04, y, .56, w-.08, .05, .34, t, .024, seg=5)
    for a in (x+.05, x+w-.08):
        for b in (y+.04, y+d-.07): caixa(a, b, 0, .03, .03, .45, CARV2, .006)
        caixa(a, y+.015, .44, .03, .025, .40, CARV2, .005)
def guarda():
    _, x, y, w, d, h = M.MOVEIS['guarda']; caixa(x, y, .06, w-.02, d, h-.06, CARV2, .006); caixa(x, y+.02, 0, w-.06, d-.04, .07, PRETO, 0); caixa(x, y, h, w, d, .012, CARVY, .003)
    n = 4
    for i in range(n):
        a = y+.01+i*(d-.02)/n; caixa(x+w-.022, a+.003, .08, .022, (d-.02)/n-.006, h-.10, BRANCO, .004)
        caixa(x+w, a+((d-.02)/n-.05 if i % 2 == 0 else .035), 1.0, .018, .012, .26, CROMO, .004)
    for i, c in enumerate(['#D8C3A0', '#8FA9A8']): caixa(x+.10, y+.2+i*.85, h+.012, .40, .62, .24, mat(c, .8), .012)
def estante():
    _, x, y, w, d, h = M.MOVEIS['estante']
    for b in (y, y+d-.02): caixa(x, b, 0, w, .02, h, CARV2, .003)
    caixa(x, y, 0, .01, d, h, CARV2, 0)
    for k in range(6):
        z = .05+k*(h-.07)/5; caixa(x, y, z, w, d, .02, CARVY, .003)
        if k == 5: break
        a = y+.03
        while a < y+d-.09:
            b = random.uniform(.02, .04); caixa(x+.05, a, z+.02, .19, b-.002, random.uniform(.18, .28), mat(random.choice(['#C8553D', '#E9B44C', '#3D7A78', '#E6DFD0', '#5B5F97', '#8FB996', '#2F4858', '#D98E73'])), .002); a += b
            if random.random() < .10: a += .06
def tapete():
    _, x, y, w, d, h = M.MOVEIS['tapete']
    caixa(x, y, .001, w, d, .008, mat('#E8DFCE', .95, bump=.8, escala=300, tecido=True), .004); caixa(x+.09, y+.09, .002, w-.18, d-.18, .0085, mat('#5F8794', .95, bump=.8, escala=300, tecido=True), .003); caixa(x+.15, y+.15, .003, w-.30, d-.30, .009, mat('#E8DFCE', .95, bump=.8, escala=300, tecido=True), .003)

# ------------------------------------------------------------ brinquedos
def brinquedos():
    B = M.BRINQUEDOS; cores = ['#D9483B', '#2F7FC1', '#F2B632', '#3FA35B', '#8A5BB5']
    _, x, y, w, d, h = B['bau']; caixa(x, y, 0, w, d, h*.72, CARV, .008); o = caixa(x-.01, y-.01, h*.72, w+.02, d+.02, .05, mat('#3D7A78', .4), .012); 
    for a in (x+.06, x+w-.09): caixa(a, y-.006, 0, .03, d+.012, h*.72, mat('#3D7A78', .4), .003)
    for i, (a, b) in enumerate([(.10, .10), (.26, .20), (.40, .12)]): bola(x+a, y+b, h*.72+.05+.045, .045, mat(cores[i], .4))
    # urso
    _, x, y, w, d, h = B['urso']; p, p2 = mat('#B07A48', .95, bump=1, escala=420, tecido=True), mat('#E3BD8E', .95, bump=1, escala=420, tecido=True); cx, cy = x+w/2, y+d*.6
    bola(cx, cy, .15, .13, p, (1, .85, 1.12)); bola(cx, cy-.05, .15, .095, p2, (1, .75, 1.05)); bola(cx, cy, .37, .115, p, (1.08, .95, 1)); bola(cx, cy-.09, .345, .05, p2, (1.1, .9, .85)); bola(cx, cy-.137, .36, .014, PRETO, (1.4, .8, 1))
    for s in (-1, 1):
        bola(cx+s*.09, cy, .465, .042, p, (1, .6, 1)); bola(cx+s*.09, cy-.017, .465, .026, p2, (1, .5, 1)); bola(cx+s*.045, cy-.104, .395, .011, PRETO)
        bola(cx+s*.145, cy-.05, .19, .05, p, (.9, .9, 1.7), (.5, -s*.5, 0)); bola(cx+s*.10, cy-.16, .055, .058, p, (1, 1.7, .95), (0, 0, s*.25)); bola(cx+s*.122, cy-.255, .058, .040, p2, (1, .25, 1))
        o = cil(cx+s*.035, cy-.105, .262, .024, .05, mat('#C8323A', .6), .006, eixo='x'); o.rotation_euler.y = -s*math.pi/2
    # aspirador
    _, x, y, w, d, h = B['aspirador']; v = mat('#C93A3A', .25); cy = y+d/2
    bola(x+.19, cy, .13, .13, v, (1.35, .95, .85)); cil(x+.28, cy, .13, .085, .17, vidro()); cil(x+.28, cy, .295, .088, .02, PRETO); bola(x+.28, cy, .19, .05, mat('#9A8F84', .9), (1, 1, .8))
    for s in (-1, 1): cil(x+.12, cy+s*.115, .075, .075, .03, PRETO, eixo='y'); cil(x+.12, cy+s*.132, .075, .035, .01, CROMO, eixo='y')
    tubo([(x+.10, cy-.01, .22), (x+.17, cy, .33), (x+.29, cy, .30)], .012, PRETO)
    tubo([(x+.02, cy, .13), (x-.12, cy+.03, .15), (x-.20, cy-.10, .22), (x-.12, 2.53, .24), (3.57, 2.50+M.PISTA_L/3, .135)], .021, mat('#4A4E57', .5, bump=1, escala=30))
    # blocos
    _, x, y, w, d, h = B['blocos']
    def bloco(bx, by, bz, c, n=2, r=0):
        L = .078*n/2; o = caixa(bx, by, bz, L, .078, .072, mat(cores[c], .3), .003, r); 
        for i in range(n):
            for j in range(2):
                a, b = (i+.5)*.039-L/2, (j+.5)*.039-.039; X = bx+L/2+a*math.cos(r)-b*math.sin(r); Y = by+.039+a*math.sin(r)+b*math.cos(r); cil(X, Y, bz+.072, .012, .009, mat(cores[c], .3), n=20, b=.001)
    for bx, by, bz, c, n in [(0, 0, 0, 0, 4), (.16, 0, 0, 1, 4), (.02, .1, 0, 2, 4), (.18, .1, 0, 3, 2), (.04, .02, .072, 2, 4), (.20, .02, .072, 0, 2), (.06, .09, .072, 4, 2), (.08, .02, .144, 3, 4), (.10, .02, .216, 1, 2), (.05, .27, 0, 1, 4), (.22, .31, 0, 0, 2)]: bloco(x+bx, y+by, bz, c, n)
    _, x, y, w, d, h = B['bola']; bola(x+w/2, y+d/2, w/2, w/2, mat('#F2B632', .35)); 
    for r in ((0, 0, 0), (math.pi/2, 0, 0)):
        bm = bmesh.new(); bpy.ops.mesh.primitive_torus_add(location=(x+w/2, y+d/2, w/2), rotation=r, major_radius=w/2, minor_radius=.006, major_segments=64); bpy.context.object.data.materials.append(mat('#D9483B', .35))
    # trem de madeira: trilho passa pela pista no nível do chão
    _, x, y, w, d, h = B['trem']; t = mat('#D9B27C', .5, madeira='x'); m = M.PISTA_L/2
    for a, b in ((x, 2.10-m-.02), (2.10+m+.02, x+w)):
        caixa(a, y+.012, .009, b-a, .015, .012, t, .002); caixa(a, y+d-.027, .009, b-a, .015, .012, t, .002)
        n = int((b-a)/.06)
        for i in range(n): caixa(a+(i+.3)*(b-a)/n, y, .003, .022, d, .008, CARVY, .002)
    for i, c in enumerate([0, 1, 2]):
        bx = 2.75+i*.17; cy = y+d/2; caixa(bx, cy-.032, .035, .14, .064, .014, CARV, .003)
        for s in (-1, 1):
            for a in (.03, .11): cil(bx+a, cy+s*.033, .036, .016, .01, PRETO, eixo='y', n=20)
        if i: caixa(bx+.012, cy-.028, .048, .116, .056, .04, mat(cores[c], .4), .006)
        else: cil(bx+.055, cy, .076, .026, .09, mat(cores[c], .4), eixo='x'); caixa(bx+.09, cy-.03, .048, .045, .06, .07, mat(cores[1], .4), .005); cil(bx+.03, cy, .095, .009, .035, PRETO, .013)

# ------------------------------------------------------------ pista
def faixa(P, l0, l1, dz, m, h=0, passo=1, filtro=None):
    """fita (ou barra, com h) ao longo da pista, entre os deslocamentos laterais l0 e l1"""
    n = len(P); bm = bmesh.new(); R = []
    for i in range(0, n, passo):
        a, b = P[(i-2) % n], P[(i+2) % n]; q = math.hypot(b[0]-a[0], b[1]-a[1]); nx, ny = -(b[1]-a[1])/q, (b[0]-a[0])/q; x, y, z = P[i]
        L = [(x+nx*l0, y+ny*l0, z+dz), (x+nx*l1, y+ny*l1, z+dz)]
        if h: L += [(x+nx*l1, y+ny*l1, z+dz+h), (x+nx*l0, y+ny*l0, z+dz+h)]
        R.append([bm.verts.new(v) for v in L])
    k = len(R); c = len(R[0])
    for i in range(k):
        if filtro and not filtro(i): continue
        A, B = R[i], R[(i+1) % k]
        for j in range(c if h else 1): bm.faces.new((A[j], B[j], B[(j+1) % c], A[(j+1) % c]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free(); return obj('pista', me, m)
def pista():
    P = M.pontos(); m = M.PISTA_L/2; n = len(P); lar = mat('#F07C22', .35)
    faixa(P, -m, m, .004, mat('#F07C22', .35), .010)                    # base de plástico
    faixa(P, -m+.012, m-.012, .0145, mat('#4B4F58', .6, bump=.3, escala=500), .001)
    for s in (-1, 1):
        faixa(P, s*(m-.010) if s < 0 else m-.010, s*m if s < 0 else m, .012, lar, .022)
        faixa(P, s*(m-.026)-.004, s*(m-.026)+.004, .0165, BRANCO)
    faixa(P, -.004, .004, .0166, mat('#FFD34D', .5), filtro=lambda i: i % 8 < 4)
    # apoios: colunas de blocos sob os trechos no ar (não embaixo da cama nem da mesa)
    dent = lambda x, y, k: (lambda q: q[1]-.05 < x < q[1]+q[3]+.05 and q[2]-.05 < y < q[2]+q[4]+.05)(M.MOVEIS[k])
    cor = ['#D9483B', '#2F7FC1', '#F2B632', '#3FA35B']; u = 0
    for i in range(0, n, 24):
        x, y, z = P[i]
        if z < .06 or dent(x, y, 'cama') or dent(x, y, 'mesa'): continue
        a, b = P[i-2], P[(i+2) % n]; r = math.atan2(b[1]-a[1], b[0]-a[0]); k = max(1, round(z/.075)); u += 1
        for j in range(k): caixa(x-.035, y-.085, j*z/k, .07, .17, z/k-.0015, mat(cor[(j+u) % 4], .3), .004, r)
    # largada quadriculada + pórtico
    def trans(x, y): i = min(range(n), key=lambda i: math.dist(P[i][:2], (x, y))); return P[i]
    lx, ly, _ = trans(4.70, .60)
    for i in range(3):
        for j in range(10): caixa(lx+i*.02, ly-.125+j*.025, .0165, .02, .025, .0008, BRANCO if (i+j) % 2 else PRETO, 0)
    for s in (-1, 1): cil(lx+.03, ly+s*(m+.02), 0, .009, .22, CROMO)
    caixa(lx+.022, ly-m-.03, .17, .016, M.PISTA_L+.06, .055, mat('#D9483B', .4), .004)
    # dominós, alternando os lados
    for i in range(6):
        x = 3.25+i*.20; s = 1 if i % 2 else -1; caixa(x, 1.50+s*.072-.034, .016, .016, .068, .135, mat('#F6F1E4' if i % 2 else '#2E3A59', .3), .004)
        for a in (-.015, .015):
            for b in (.05, .11): cil(x-.001, 1.50+s*.072+a, .016+b, .006, .002, PRETO if i % 2 else BRANCO, eixo='x', n=16, b=0)
    # três tubos
    for k, c in enumerate(['#D9483B', '#2F7FC1', '#F2B632']):
        yy = 2.50+(k-1)*.083; bm = bmesh.new(); A = []
        for i in range(25):
            t = math.pi*i/24; A.append([bm.verts.new((xx, yy+.040*math.cos(t), .016+.085*math.sin(t)**.8)) for xx in (3.38, 3.72)])
        for i in range(24): bm.faces.new((A[i][0], A[i+1][0], A[i+1][1], A[i][1]))
        me = bpy.data.meshes.new('tb'); bm.to_mesh(me); bm.free(); o = obj('tubo', me, mat(c, .25), True); o.modifiers.new('s', 'SOLIDIFY').thickness = .004
    # salto do colchão
    faixa(P, -.09, .09, .0175, mat('#A985D8', .5), filtro=lambda i: math.dist(P[i][:2], (.95, 3.35)) < .10)
    # karts no grid (tamanho real no jogo)
    for i in range(8):
        x, y = 4.80+(i//2)*.075+(i % 2)*.03, .60+(-.05 if i % 2 else .05); c = mat(cor[i % 4], .25); caixa(x, y-.010, .020, .041, .020, .008, c, .003); caixa(x+.018, y-.006, .027, .016, .012, .008, PRETO, .003); bola(x+.024, y, .040, .006, mat('#F1D2A9'))
        for a in (.008, .033):
            for s in (-1, 1): cil(x+a, y+s*.0115, .0215, .0055, .005, PRETO, eixo='y', n=16, b=0)

casca(); cama(); criado(); mesa(); cadeira(); guarda(); estante(); tapete(); brinquedos(); pista()

# ------------------------------------------------------------ luz, câmera e foto
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = lin('#DCE8F5'); bg.inputs[1].default_value = .55
def luz(tipo, loc, alvo, e, cor, tam):
    l = bpy.data.lights.new('l', tipo); l.energy = e; l.color = lin(cor)[:3]
    if tipo == 'SUN': l.angle = tam
    else: l.size = tam
    o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(alvo)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
topo = VISTA == 'planta'
luz('SUN', (7, -4, 9) if not topo else (4.2, 1.5, 9), (3, 3, 0), 2.6, '#FFF0DA', .06 if not topo else .12)
luz('AREA', (3.2, 2.5, 6), (3.2, 2.5, 0), 130, '#FFFFFF', 5)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.type = 'ORTHO'; cam.clip_end = 60
if topo:
    co.location = (SX/2, SY/2, 20); W, H = 2100, 1656; cam.ortho_scale = 6.8
else:
    al = Vector((3.2, 2.5, 1.15)); az, el = math.radians(-47), math.radians(36)
    co.location = al+20*Vector((math.cos(az)*math.cos(el), math.sin(az)*math.cos(el), math.sin(el))); co.rotation_euler = (al-co.location).to_track_quat('-Z', 'Y').to_euler(); W, H = 2200, 1960; cam.ortho_scale = 8.7
r = sc.render; r.resolution_x, r.resolution_y = (W//3, H//3) if RASC else (W, H); r.engine = 'CYCLES'; r.film_transparent = True
sc.cycles.samples = 16 if RASC else 32; sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -.25 if topo else .3
bpy.context.view_layer.update()
pr = lambda p: (lambda v: [round(v.x*W, 1), round((1-v.y)*H, 1)])(world_to_camera_view(sc, co, Vector(p)))
J = {'w': W, 'h': H, 'pista': [pr(p) for p in M.pontos()[::6]], 'setores': [[a, pr((x, y, min(M.pontos(), key=lambda p: math.dist(p[:2], (x, y)))[2]))] for a, x, y in M.SETORES],
     'topo': {k: pr((v[1]+v[3]/2, v[2]+v[4]/2, v[5])) for k, v in {**M.MOVEIS, **M.BRINQUEDOS}.items()},
     'eixo': {'o': pr((0, 0, 0)), 'x': pr((1, 0, 0)), 'y': pr((0, 1, 0)), 'z': pr((0, 0, 1))}}
json.dump(J, open(f'{SAIDA}/{VISTA}.json', 'w'))
if arg('--blend'): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg('--blend')), compress=True)
r.image_settings.file_format = 'PNG'; r.filepath = f'{SAIDA}/{VISTA}.png'; bpy.ops.render.render(write_still=True)
print('ok', VISTA, len(bpy.data.objects), 'peças')
