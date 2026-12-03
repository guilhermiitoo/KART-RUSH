"""
KART RUSH · MONSTRO (caminhão-monstro de brinquedo), modelado 100% por código.

Como rodar (qualquer um dos dois):
  python3 blender/monstro.py                    # com o módulo bpy (pip install bpy)
  blender -b -P blender/monstro.py              # com o Blender instalado

Opções (depois de "--" quando usar o Blender):
  --carroceria arquivo.glb   usa uma carroceria sua (Meshy/Tripo/Blender) no lugar da feita em código;
                             o chassi, a suspensão e as rodas continuam procedurais
  --sem-render               só exporta o .glb (mais rápido)

Saídas:
  modelos/veiculos/monstro.glb        -> o jogo carrega sozinho
  blender/previews/monstro_*.png      -> fotos de estúdio para conferir
"""
import math
import os
import sys

import bpy  # bpy antes do bmesh (exigência do módulo pip)
import bmesh
from mathutils import Matrix, Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import kr  # noqa: E402
from kr import G  # noqa: E402

RAIZ = os.path.dirname(AQUI)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
CARROCERIA = args[args.index('--carroceria') + 1] if '--carroceria' in args else None
RENDER = '--sem-render' not in args

# ------------------------------------------------------------ medidas (unidades do jogo)
R, W = 1.25, 1.0          # raio e largura do pneu
XR, YR, ZR = 2.05, R, 2.1  # roda: lado, altura do eixo, frente/trás
LUGS = 20                  # cravos do pneu

kr.reset()

PINTURA = kr.mat('pintura', '#8E5BE8', rough=0.32, metal=0.05)   # vira a cor do jogador
PRETO = kr.mat('plastico_preto', '#24272E', rough=0.55)
GRAFITE = kr.mat('grafite', '#3A3F4A', rough=0.5, metal=0.3)
CROMO = kr.mat('cromado', '#E4E8EE', rough=0.16, metal=1.0)
LARANJA = kr.mat('laranja', '#FF7A1A', rough=0.35)
AMARELO = kr.mat('amarelo', '#FFD43B', rough=0.35)
PNEU = kr.mat('pneu', '#1E2126', rough=0.88)
FAROL = kr.mat('farol', '#FFF6D0', rough=0.1, emit='#FFE9A0', emit_forca=3)
LANTERNA = kr.mat('lanterna', '#FF2A2A', rough=0.2, emit='#FF1A1A', emit_forca=2.5)


def arco(nome, r_in, r_out, larg, ang, material, centro, lados=16):
    """paralama: pedaço de anel em volta do eixo da roda, aberto para baixo"""
    bm = bmesh.new()
    pf = [(r_in, -larg / 2), (r_out, -larg / 2), (r_out, larg / 2), (r_in, larg / 2)]
    a0 = -ang / 2
    vs = [bm.verts.new((x, -r * math.sin(a0), r * math.cos(a0))) for r, x in pf]
    es = [bm.edges.new((vs[i], vs[(i + 1) % 4])) for i in range(4)]
    f = bm.faces.new(vs)
    r = bmesh.ops.spin(bm, geom=vs + es + [f], cent=(0, 0, 0), axis=(1, 0, 0), angle=ang, steps=lados)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = kr._obj(nome, bm, material)
    o.location = G(*centro)
    kr.bevel(o, 0.04, 2)
    return kr.suave(o, 40)


# ============================================================ RODA (feita uma vez, copiada 4x)

def fazer_roda():
    p = []
    # pneu balão: perfil girado no torno
    p.append(kr.torno('pneu', [(0.80, -0.44), (0.97, -0.5), (1.13, -0.5), (1.21, -0.45), (R, -0.36),
                               (R, 0.36), (1.21, 0.45), (1.13, 0.5), (0.97, 0.5), (0.80, 0.44)], PNEU, lados=36))
    # cravos em "V" (chevron), como pneu de monster truck
    for i in range(LUGS):
        a = i / LUGS * 2 * math.pi
        for lado in (-1, 1):
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1)
            bmesh.ops.scale(bm, vec=(0.4, 0.2, 0.14), verts=bm.verts)
            M = (Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((lado * 0.24, 0, R + 0.03))
                 @ Matrix.Rotation(math.radians(24 * lado), 4, 'Z'))
            bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
            p.append(kr._obj('cravo', bm, PNEU))
    # aro: barril + prato rebaixado
    p.append(kr.torno('aro', [(0.82, 0.42), (0.70, 0.42), (0.66, 0.34), (0.66, -0.42), (0.80, -0.44)], LARANJA))
    p.append(kr.cilindro('prato', 0.67, 0.06, (0.06, 0, 0), GRAFITE, lados=36))
    # 6 raios em estrela + cubo cromado com porcas
    for i in range(6):
        a = i / 6 * 2 * math.pi
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        bmesh.ops.scale(bm, vec=(0.12, 0.16, 0.46), verts=bm.verts)
        bmesh.ops.transform(bm, matrix=Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((0.14, 0, 0.42)), verts=bm.verts)
        o = kr._obj('raio', bm, LARANJA)
        kr.bevel(o, 0.04, 2)
        p.append(o)
    p.append(kr.cilindro('cubo', 0.26, 0.22, (0.24, 0, 0), CROMO, lados=24, raio=0.05))
    for i in range(6):
        a = i / 6 * 2 * math.pi + math.pi / 6
        p.append(kr.cilindro('porca', 0.045, 0.12, (0.32, math.cos(a) * 0.17, math.sin(a) * 0.17), PRETO, lados=6))
    p.append(kr.esfera('tampa', 0.13, (0.36, 0, 0), CROMO, escala=(0.6, 1, 1), seg=16))
    # anel beadlock com 16 parafusos (detalhe clássico de monster truck)
    p.append(kr.torno('beadlock', [(0.70, 0.44), (0.86, 0.44), (0.86, 0.48), (0.70, 0.48)], CROMO, fechar=True))
    for i in range(12):
        a = i / 12 * 2 * math.pi
        p.append(kr.cilindro('parafuso', 0.028, 0.06, (0.5, math.cos(a) * 0.78, math.sin(a) * 0.78), PRETO, lados=6))
    return kr.juntar(p, 'roda')


roda = fazer_roda()
rodas = []
for nome, sx, sz in (('roda_FE', 1, 1), ('roda_FD', -1, 1), ('roda_TE', 1, -1), ('roda_TD', -1, -1)):
    c = roda.copy()
    c.data = roda.data.copy()
    c.name = c.data.name = nome
    bpy.context.scene.collection.objects.link(c)
    if sx < 0:   # aro sempre virado para fora
        c.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        c.data.flip_normals()
    c.location = G(sx * XR, YR, sz * ZR)
    rodas.append(c)
bpy.data.objects.remove(roda)

# ============================================================ CHASSI (rígido, preso nas rodas)
ch = []
for s in (-1, 1):
    ch.append(kr.caixa('longarina', 0.26, 0.32, 5.6, (s * 0.72, 1.85, 0), GRAFITE, raio=0.05))
for z in (ZR, -ZR, 0.0):
    ch.append(kr.caixa('travessa', 1.7, 0.22, 0.26, (0, 1.85, z), GRAFITE, raio=0.05))
for sz in (1, -1):
    z = sz * ZR
    # eixo rígido + diferencial ("abóbora")
    ch.append(kr.tubo('eixo', (-XR + 0.42, YR, z), (XR - 0.42, YR, z), 0.15, CROMO, 16))
    ch.append(kr.esfera('diferencial', 0.42, (0.22, YR, z), CROMO, escala=(1, 1, 0.8)))
    ch.append(kr.cilindro('tampa_dif', 0.3, 0.08, (0.22, YR, z - sz * 0.33), GRAFITE, eixo='z'))
    # 4 braços (four-link) do eixo até a longarina, em laranja
    for s in (-1, 1):
        ch.append(kr.tubo('braco_inf', (s * 0.95, YR - 0.15, z), (s * 0.75, 1.72, z - sz * 1.45), 0.075, LARANJA))
        for e in ((s * 0.95, YR - 0.15, z), (s * 0.75, 1.72, z - sz * 1.45)):
            ch.append(kr.esfera('bucha', 0.11, e, GRAFITE, seg=8))
    for s in (-1, 1):
        ch.append(kr.tubo('braco_sup', (0.22 + s * 0.28, YR + 0.3, z), (s * 0.45, 2.0, z - sz * 1.15), 0.06, LARANJA))
    # 2 amortecedores com mola por roda (inclinados, bem mecânicos)
    for s in (-1, 1):
        for dz in (-0.3, 0.3):
            a = (s * (XR - 0.62), YR + 0.08, z + dz)
            b = (s * (XR - 0.82), 2.55, z + dz * 1.4)
            ch.append(kr.tubo('corpo_amort', a, b, 0.085, CROMO))
            A, B = Vector(a), Vector(b)
            ch.append(kr.mola('mola', tuple(A + (B - A) * 0.12), tuple(A + (B - A) * 0.78), 0.15, 6, 0.032, AMARELO))
            ch.append(kr.tubo('copo', tuple(A + (B - A) * 0.78), tuple(A + (B - A) * 0.88), 0.17, GRAFITE))
            for e in (a, b):
                ch.append(kr.esfera('olhal', 0.1, e, GRAFITE, seg=8))
# barra de direção + cardãs
ch.append(kr.tubo('barra_direcao', (-XR + 0.5, YR - 0.32, ZR + 0.42), (XR - 0.5, YR - 0.32, ZR + 0.42), 0.06, CROMO))
ch.append(kr.tubo('cardan', (0.22, YR, -ZR + 0.42), (0.0, 1.62, 0), 0.09, CROMO))
ch.append(kr.tubo('cardan', (0.0, 1.62, 0), (0.22, YR, ZR - 0.42), 0.09, CROMO))
ch.append(kr.caixa('motor', 0.9, 0.55, 1.2, (0, 1.75, 0.0), GRAFITE, raio=0.1))
chassi = kr.juntar(ch, 'chassi')

# ============================================================ CARROCERIA (balança nas curvas)


def carroceria_procedural():
    b = []
    b.append(kr.caixa('base', 3.1, 0.9, 6.0, (0, 2.5, 0), PINTURA, raio=0.3, seg=4))
    b.append(kr.caixa('capo', 2.8, 0.55, 2.15, (0, 3.15, 1.92), PINTURA, raio=0.25, seg=4))
    # tomada de ar (blower) cromada no capô
    b.append(kr.caixa('blower', 0.9, 0.3, 0.9, (0, 3.55, 1.75), GRAFITE, raio=0.08))
    b.append(kr.caixa('boca', 0.75, 0.22, 0.5, (0, 3.8, 1.85), CROMO, raio=0.06))
    b.append(kr.caixa('boca_furo', 0.6, 0.05, 0.36, (0, 3.92, 1.85), PRETO, raio=0.02))
    # cabine aberta: laterais, painel e banco
    for s in (-1, 1):
        b.append(kr.caixa('lateral_cab', 0.24, 0.62, 2.1, (s * 1.43, 3.2, -0.45), PINTURA, raio=0.1))
    b.append(kr.caixa('painel', 2.6, 0.45, 0.38, (0, 3.2, 0.72), PRETO, raio=0.12))
    b.append(kr.caixa('banco', 1.5, 0.2, 1.3, (0, 2.97, -0.6), PRETO, raio=0.08))
    b.append(kr.caixa('encosto', 1.5, 1.0, 0.26, (0, 3.5, -1.28), PRETO, raio=0.1))
    # caçamba
    for s in (-1, 1):
        b.append(kr.caixa('cacamba_lado', 0.22, 0.55, 1.7, (s * 1.43, 3.2, -2.1), PINTURA, raio=0.08))
    b.append(kr.caixa('tampa_tras', 3.08, 0.55, 0.22, (0, 3.2, -2.9), PINTURA, raio=0.08))
    # santo-antônio + barra de faróis
    for s in (-1, 1):
        b.append(kr.tubo('arco', (s * 1.3, 2.95, -1.55), (s * 1.12, 5.0, -1.5), 0.1, PRETO))
        b.append(kr.tubo('reforco', (s * 1.12, 4.6, -1.5), (s * 1.3, 3.3, -2.85), 0.07, PRETO))
    b.append(kr.tubo('arco_topo', (-1.12, 5.0, -1.5), (1.12, 5.0, -1.5), 0.1, PRETO))
    b.append(kr.caixa('barra_luz', 2.3, 0.28, 0.3, (0, 5.2, -1.5), PRETO, raio=0.08))
    for x in (-0.78, -0.26, 0.26, 0.78):
        b.append(kr.cilindro('luz_barra', 0.14, 0.08, (x, 5.2, -1.33), FAROL, eixo='z'))
    # escapamentos cromados saindo da caçamba
    for s in (-1, 1):
        b.append(kr.cilindro('escape', 0.15, 1.9, (s * 1.05, 4.05, -2.0), CROMO, eixo='y', lados=20))
        b.append(kr.cilindro('escape_ponta', 0.18, 0.2, (s * 1.05, 5.05, -2.0), PRETO, eixo='y', lados=20))
    # frente: grade, faróis, para-choque
    b.append(kr.caixa('grade', 2.1, 0.6, 0.1, (0, 2.6, 3.02), PRETO, raio=0.04))
    for x in (-0.7, -0.35, 0, 0.35, 0.7):
        b.append(kr.caixa('grade_barra', 0.09, 0.5, 0.08, (x, 2.6, 3.08), CROMO, raio=0.03))
    for s in (-1, 1):
        b.append(kr.cilindro('aro_farol', 0.27, 0.1, (s * 1.2, 2.75, 3.03), CROMO, eixo='z', raio=0.03))
        b.append(kr.cilindro('farol', 0.2, 0.06, (s * 1.2, 2.75, 3.09), FAROL, eixo='z'))
        b.append(kr.caixa('lanterna', 0.42, 0.24, 0.08, (s * 1.12, 2.72, -3.03), LANTERNA, raio=0.03))
    b.append(kr.caixa('parachoque', 3.3, 0.32, 0.3, (0, 2.05, 3.12), CROMO, raio=0.12))
    b.append(kr.caixa('parachoque_tras', 3.3, 0.32, 0.3, (0, 2.05, -3.12), CROMO, raio=0.12))
    # paralamas pretos sobre as rodas
    for s in (-1, 1):
        for sz in (1, -1):
            b.append(arco('paralama', 1.42, 1.56, 1.05, math.radians(118), PRETO, (s * XR, YR, sz * ZR)))
    # chamas pintadas em relevo em cima do capô (apontando para trás, como nos hot rods)
    for s in (-1, 1):
        cx = s * 0.78
        chama = [(cx - 0.36, 2.78), (cx + 0.36, 2.78), (cx + 0.34, 1.95), (cx + 0.16, 2.25), (cx + 0.08, 1.12),
                 (cx - 0.06, 1.85), (cx - 0.2, 1.42), (cx - 0.27, 2.05), (cx - 0.36, 1.7)]
        miolo = [(cx - 0.22, 2.7), (cx + 0.22, 2.7), (cx + 0.2, 2.2), (cx + 0.08, 2.38), (cx + 0.03, 1.7),
                 (cx - 0.07, 2.15), (cx - 0.2, 2.0)]
        if s < 0:
            chama, miolo = [(-x + 2 * cx, z) for x, z in chama][::-1], [(-x + 2 * cx, z) for x, z in miolo][::-1]
        b.append(kr.placa('chama', chama, 0.02, LARANJA, plano='xz', pos=(0, 3.415, 0)))
        b.append(kr.placa('chama_miolo', miolo, 0.03, AMARELO, plano='xz', pos=(0, 3.415, 0)))
    return kr.juntar(b, 'carroceria')


def carroceria_importada(caminho):
    """encaixa uma carroceria pronta (Meshy/Tripo/Blender) em cima do chassi"""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=caminho)
    novos = [o for o in bpy.data.objects if o not in antes and o.type == 'MESH']
    for o in [o for o in bpy.data.objects if o not in antes and o.type != 'MESH']:
        bpy.data.objects.remove(o)
    for o in novos:
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
    corpo = kr.juntar(novos, 'carroceria')
    vs = [v.co for v in corpo.data.vertices]
    mn = Vector([min(v[i] for v in vs) for i in range(3)])
    mx = Vector([max(v[i] for v in vs) for i in range(3)])
    tam = mx - mn   # Blender: x = lado, y = comprimento, z = altura
    s = min(3.2 / tam.x, 6.2 / tam.y)
    c = (mn + mx) / 2
    corpo.data.transform(Matrix.Translation(G(0, 2.05, 0)) @ Matrix.Scale(s, 4) @ Matrix.Translation((-c.x, -c.y, -mn.z)))
    print('carroceria importada: escala', round(s, 3))
    return corpo


carroceria = carroceria_importada(CARROCERIA) if CARROCERIA else carroceria_procedural()

# ============================================================ exportar + fotos
pecas = rodas + [chassi, carroceria]
for o in pecas:
    print(f'  {o.name:12s} {kr.tris([o]):6d} triângulos')
print('TOTAL:', kr.tris(pecas), 'triângulos')
kr.exportar(os.path.join(RAIZ, 'modelos', 'veiculos', 'monstro.glb'), pecas)

if RENDER:
    kr.palco()
    kr.renderizar(os.path.join(AQUI, 'previews', 'monstro.png'), [
        ('frente', (9.5, 5.2, 10.5), (0, 2.3, 0.3), 45),
        ('tras', (-10, 3.2, -9), (0, 2.0, 0), 45),
        ('lado', (13, 1.6, 0.2), (0, 2.0, 0), 50),
    ])
