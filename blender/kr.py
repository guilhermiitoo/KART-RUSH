"""
KART RUSH · biblioteca de modelagem procedural para o Blender.

Tudo aqui é pensado em COORDENADAS DO JOGO (1 unidade = 1 unidade do three.js):
  x = lado, y = para cima, z = para a FRENTE do kart.
A função G() converte para o Blender (Z para cima, frente em -Y), que é o que o
exportador glTF transforma de volta em +Z no jogo.

Convenção de nomes que o jogo entende (veja vehBody no index.html):
  roda_FE / roda_FD / roda_TE / roda_TD  -> giram com a velocidade (as da frente esterçam)
  chassi*                                -> fica preso às rodas (não balança)
  carroceria* (ou qualquer outro nome)   -> balança na suspensão nas curvas
  material "pintura*"                    -> recebe a cor do jogador
"""
import math
import os
import bpy  # bpy antes do bmesh (exigência do módulo pip)
import bmesh
from mathutils import Matrix, Vector


# ---------------------------------------------------------------- cena

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in (bpy.data.meshes, bpy.data.materials, bpy.data.objects, bpy.data.curves):
        for b in list(c):
            c.remove(b)


def G(x, y, z):
    """jogo (x, y, z) -> Blender"""
    return Vector((x, -z, y))


# ---------------------------------------------------------------- materiais

_MATS = {}


def hexcor(h):
    """#RRGGBB (sRGB) -> cor linear do Blender"""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, 1.0)


def mat(nome, cor, rough=0.45, metal=0.0, emit=None, emit_forca=2.0, alpha=1.0):
    if nome in _MATS:
        return _MATS[nome]
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = hexcor(cor)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = hexcor(emit)
        b.inputs['Emission Strength'].default_value = emit_forca
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
    _MATS[nome] = m
    return m


# ---------------------------------------------------------------- utilidades de malha

def _obj(nome, bm, material):
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    if material:
        me.materials.append(material)
    return o


def suave(o, angulo=35):
    """sombreamento liso, mas com quinas vivas acima do ângulo"""
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(angulo))
    return o


def bevel(o, largura=0.08, seg=3):
    m = o.modifiers.new('bevel', 'BEVEL')
    m.width = largura
    m.segments = seg
    m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(40)
    m.harden_normals = False
    return o


def aplicar(o):
    """aplica todos os modificadores (malha final)"""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    velho = o.data
    o.data = me
    bpy.data.meshes.remove(velho)
    return o


def transformar(o, M):
    o.data.transform(M)
    o.data.update()
    return o


def juntar(objs, nome):
    """junta várias peças em um objeto (cada uma mantém seu material)"""
    objs = [aplicar(o) for o in objs]
    alvo = objs[0]
    with bpy.context.temp_override(active_object=alvo, selected_editable_objects=objs, selected_objects=objs):
        bpy.ops.object.join()
    alvo.name = nome
    alvo.data.name = nome
    return alvo


def origem_em(o, ponto_blender):
    """move a origem (pivô) do objeto para um ponto, sem mexer a malha no mundo"""
    d = Vector(ponto_blender) - o.location
    o.data.transform(Matrix.Translation(-d))
    o.location += d
    return o


# ---------------------------------------------------------------- primitivas (coordenadas do jogo)

def caixa(nome, w, h, l, pos, material, raio=0.1, seg=3, rot=None):
    """caixa w (lado) x h (altura) x l (comprimento), cantos arredondados"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector((w, l, h)), verts=bm.verts)
    o = _obj(nome, bm, material)
    if rot:
        o.rotation_euler = rot
    o.location = G(*pos)
    if raio > 0:
        bevel(o, min(raio, w / 2.05, h / 2.05, l / 2.05), seg)
    return suave(o)


def cilindro(nome, r, comp, pos, material, eixo='x', lados=24, raio=0.0, r2=None):
    """cilindro (ou cone se r2) ao longo do eixo do jogo"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=r, radius2=r if r2 is None else r2, depth=comp)
    o = _obj(nome, bm, material)
    rot = {'x': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'y': Matrix.Identity(4), 'z': Matrix.Rotation(math.pi / 2, 4, 'X')}[eixo]
    transformar(o, rot)
    o.location = G(*pos)
    if raio > 0:
        bevel(o, raio, 2)
    return suave(o, 50)


def tubo(nome, a, b, r, material, lados=10):
    """tubo reto entre dois pontos do jogo (barras, braços de suspensão, santo-antônio)"""
    A, B = G(*a), G(*b)
    d = B - A
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=r, radius2=r, depth=d.length)
    o = _obj(nome, bm, material)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    transformar(o, q.to_matrix().to_4x4())
    o.location = (A + B) / 2
    return suave(o, 50)


def esfera(nome, r, pos, material, escala=(1, 1, 1), seg=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bmesh.ops.scale(bm, vec=Vector((escala[0], escala[2], escala[1])), verts=bm.verts)
    o = _obj(nome, bm, material)
    o.location = G(*pos)
    return suave(o, 80)


def torno(nome, perfil, material, lados=40, fechar=False):
    """sólido de revolução em volta do eixo X do jogo.
    perfil = [(raio, x), ...] — como um torno mecânico (pneus, aros, cubos)"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0, r)) for r, x in perfil]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    if fechar:
        es.append(bm.edges.new((vs[-1], vs[0])))
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(1, 0, 0), angle=2 * math.pi, steps=lados, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return suave(_obj(nome, bm, material), 40)


def mola(nome, a, b, r, espiras, r_fio, material, lados=8):
    """mola helicoidal de a até b (pontos do jogo)"""
    A, B = G(*a), G(*b)
    d = B - A
    n = espiras * 10
    cu = bpy.data.curves.new(nome, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r_fio
    cu.bevel_resolution = 1
    sp = cu.splines.new('POLY')
    sp.points.add(n)
    for i in range(n + 1):
        t = i / n
        ang = t * espiras * 2 * math.pi
        sp.points[i].co = (r * math.cos(ang), r * math.sin(ang), t * d.length, 1)
    o = bpy.data.objects.new(nome, cu)
    bpy.context.scene.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    om = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(om)
    me.materials.clear()
    me.materials.append(material)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    transformar(om, q.to_matrix().to_4x4())
    om.location = A
    return suave(om, 60)


def placa(nome, pontos2d, espessura, material, plano='xz', pos=(0, 0, 0), lado=1):
    """polígono 2D extrudado (adesivos, chamas, emblemas).
    plano 'zy' = na lateral do carro (pontos = (z, y)); 'xz' = em cima (pontos = (x, z))"""
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], p[1], 0)) for p in pontos2d]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    nv = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, espessura), verts=nv)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = _obj(nome, bm, material)
    if plano == 'zy':   # u = z do jogo, v = y, normal = x (lado)
        M = Matrix(((0, 0, lado, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    else:               # u = x, v = z, normal = y (em cima)
        M = Matrix(((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    transformar(o, M)
    if M.determinant() < 0:
        o.data.flip_normals()
    o.location = G(*pos)
    return o


def espelhar_x(o, nome):
    """cópia espelhada no lado oposto do carro"""
    c = o.copy()
    c.data = o.data.copy()
    c.name = nome
    bpy.context.scene.collection.objects.link(c)
    aplicar(c)
    c.data.transform(Matrix.Translation(c.location) @ Matrix.Scale(-1, 4, (1, 0, 0)) @ Matrix.Translation(-c.location))
    c.location.x = -c.location.x
    c.data.flip_normals()
    return c


def tris(objs):
    t = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        t += len(me.loop_triangles)
        o.evaluated_get(dg).to_mesh_clear()
    return t


# ---------------------------------------------------------------- exportar / renderizar

def exportar(caminho, objs):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(o in objs)
    bpy.ops.export_scene.gltf(filepath=caminho, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True, export_texcoords=False,
                              export_normals=True, export_materials='EXPORT')
    print('exportado:', caminho, os.path.getsize(caminho) // 1024, 'KB')


def _cam(nome, olho, alvo, lente=50):
    cd = bpy.data.cameras.new(nome)
    cd.lens = lente
    c = bpy.data.objects.new(nome, cd)
    bpy.context.scene.collection.objects.link(c)
    c.location = G(*olho)
    c.rotation_euler = (G(*alvo) - G(*olho)).to_track_quat('-Z', 'Y').to_euler()
    return c


def palco(cor_chao='#E9E2D6'):
    """chão de estúdio + luzes (não vai para o .glb)"""
    sc = bpy.context.scene
    w = bpy.data.worlds.new('mundo')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.62, 0.75, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.5
    chao = caixa('_chao', 80, 0.2, 80, (0, -0.1, 0), mat('_chao', cor_chao, rough=0.8), raio=0)
    luzes = []
    for nome, pos, forca, tam in (('_key', (-8, 12, 9), 2600, 8), ('_fill', (10, 6, 4), 900, 10), ('_rim', (2, 9, -12), 1800, 6)):
        ld = bpy.data.lights.new(nome, 'AREA')
        ld.energy = forca
        ld.size = tam
        lo = bpy.data.objects.new(nome, ld)
        sc.collection.objects.link(lo)
        lo.location = G(*pos)
        lo.rotation_euler = (G(0, 1.5, 0) - G(*pos)).to_track_quat('-Z', 'Y').to_euler()
        luzes.append(lo)
    return [chao] + luzes


def renderizar(caminho, vistas, res=(1280, 800), amostras=48):
    """vistas = [(nome, olho, alvo, lente)] -> um PNG por vista"""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = amostras
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Punchy'
    saidas = []
    for nome, olho, alvo, lente in vistas:
        sc.camera = _cam('_cam_' + nome, olho, alvo, lente)
        sc.render.filepath = caminho.replace('.png', '_' + nome + '.png')
        bpy.ops.render.render(write_still=True)
        saidas.append(sc.render.filepath)
        print('render:', sc.render.filepath)
    return saidas
