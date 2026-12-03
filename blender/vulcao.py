"""
KART RUSH · VULCÃO MALUCO (modo inferno) — cenário modelado por código no Blender.

Rodar:
  python3 blender/vulcao.py                      # tudo + fotos
  python3 blender/vulcao.py -- --so pedra,ilha   # só algumas peças
  python3 blender/vulcao.py -- --sem-render      # só exporta
  (ou: blender -b -P blender/vulcao.py -- ...)

Saídas em modelos/vulcao/ (o jogo troca as peças feitas em código por estas, no mesmo lugar; sem o
arquivo — ou abrindo o jogo direto do computador — continua tudo como antes):
  pedra.glb    3 rochas de basalto fraturadas (pedra_a/b/c)         · cabe na caixa de -1 a 1 (troca o dodecaedro)
  ponta.glb    ponta de obsidiana com rachaduras acesas               · cabe no cone de raio 1 e altura 1
  ilha.glb     ilha de colunas de basalto com borda de lava           · cabe no cilindro raio 1,25 x altura 1
  cranio.glb   crânio de T-rex com as janelas do crânio vazadas (booleano) · mesmas medidas do crânio antigo
  demonio.glb  demônio gigante: corpo / cabeca / mandibula separados (a animação do jogo gira cabeça e boca)
Fotos em blender/previews/vulcao_*.png
"""
import math
import os
import random
import sys

import bpy  # bpy antes do bmesh (exigência do módulo pip)
import bmesh
from mathutils import Matrix, Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import kr  # noqa: E402
from kr import G  # noqa: E402

RAIZ = os.path.dirname(AQUI)
SAIDA = os.path.join(RAIZ, 'modelos', 'vulcao')
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SO = args[args.index('--so') + 1].split(',') if '--so' in args else ['pedra', 'ponta', 'ilha', 'cranio', 'demonio']
RENDER = '--sem-render' not in args
random.seed(7)


def novo():
    kr.reset()
    kr._MATS.clear()


def foto(nome, vistas, chao='#1C1210'):
    if not RENDER:
        return
    kr.palco(chao)
    # lava no fundo: plano emissivo para dar o clima do mapa
    kr.caixa('_lava', 400, 0.1, 400, (0, -0.35, 0), kr.mat('_lava', '#FF5A10', emit='#FF4A00', emit_forca=1.2), raio=0)
    bpy.data.objects['_chao'].hide_render = True
    sc = bpy.context.scene
    sc.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.25, 0.06, 0.03, 1)
    kr.renderizar(os.path.join(AQUI, 'previews', 'vulcao_' + nome + '.png'), vistas, res=(960, 640), amostras=40)


def rocha_cor(p, n, m, base='#3A2E2C', claro='#6A5A52', escuro='#1A1212'):
    """basalto: escurece embaixo e nas reentrâncias, clareia no topo, manchas de ferrugem"""
    t = 0.5 + 0.5 * n.y
    c = kr.mistura(escuro, base, t * 1.4)
    if n.y > 0.55:
        c = kr.mistura('#' + ''.join('%02X' % int(x * 255) for x in c), claro, (n.y - 0.55) * 1.6)
    v = 0.85 + 0.3 * (0.5 + 0.5 * kr.ruido(p, 1.7, 2, 3.1))
    return tuple(min(1, x * v) for x in c)


# ============================================================ PEDRAS
def pedras():
    novo()
    ROCHA = kr.matv('rocha', rough=0.92)
    out = []
    for k, (sem, ach) in enumerate(((1.0, 0.82), (2.0, 0.65), (3.0, 0.9))):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        # pedra QUEBRADA: cada plano aleatório "corta" o que passa dele (faces lisas e quinas vivas)
        rng = random.Random(sem)
        for _ in range(7):
            n = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 1))).normalized()
            d = rng.uniform(0.55, 0.85)
            for v in bm.verts:
                e = v.co.dot(n) - d
                if e > 0:
                    v.co -= n * e
        for v in bm.verts:            # base reta, apoiada no chão
            v.co.z = max(v.co.z, -0.62)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02)
        o = kr._obj('pedra_' + 'abc'[k], bm, ROCHA)
        # achata, entorta e esculpe com ruído (facetas grandes de rocha quebrada)
        for v in o.data.vertices:
            v.co.z *= ach
            v.co.x *= 1.0 + 0.15 * k
        o.data.update()
        kr.deslocar(o, lambda p, s=sem: 0.06 * kr.ruido(p, 2.5, 2, s))
        kr.pintar(o, rocha_cor)
        kr.encaixar(o, (-1, -1, -1), (1, 1, 1))
        o.location = G((k - 1) * 2.6, 0, 0)
        out.append(o)
    print('pedra: triângulos', kr.tris(out))
    for o in out:
        o.location = (0, 0, 0)
    kr.exportar_cores(os.path.join(SAIDA, 'pedra.glb'), out)
    for k, o in enumerate(out):
        o.location = G((k - 1) * 2.8, 1, 0)
    foto('pedra', [('frente', (0, 3.5, 7.5), (0, 0.9, 0), 40)])


# ============================================================ PONTA DE OBSIDIANA
def ponta():
    novo()
    OBS = kr.matv('obsidiana', rough=0.18, metal=0.25)
    pecas = []

    def espinho(nome, base, h, r, incl, gira, lados=6):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=r, radius2=r * 0.05, depth=h)
        bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
        # facetas tortas: cada anel gira um pouco (cristal lascado)
        for v in bm.verts:
            a = v.co.z / h * 0.6
            x, y = v.co.x, v.co.y
            v.co.x, v.co.y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        o = kr._obj(nome, bm, OBS)
        transformar_local(o, Matrix.Rotation(gira, 4, 'Z') @ Matrix.Rotation(incl, 4, 'X'))
        o.location = G(*base)
        return o

    pecas.append(espinho('principal', (0, 0, 0), 1.0, 0.33, 0.0, 0.2))
    for i in range(5):
        a = i / 5 * math.tau + 0.4
        pecas.append(espinho('lasca', (math.cos(a) * 0.32, 0, math.sin(a) * 0.32), 0.25 + 0.2 * random.random(),
                             0.12, 0.45 + 0.2 * random.random(), a + math.pi / 2, 5))
    o = kr.juntar(pecas, 'ponta')
    kr.pintar(o, lambda p, n, m: kr.mistura('#120C16', '#3A2A4A', 0.3 + 0.7 * max(0, n.y) + 0.2 * kr.ruido(p, 3, 2, 1)))
    kr.encaixar(o, (-1, -0.5, -1), (1, 0.5, 1))
    print('ponta: triângulos', kr.tris([o]))
    kr.exportar_cores(os.path.join(SAIDA, 'ponta.glb'), [o])
    o.matrix_world = Matrix.Translation(G(0, 4, 0)) @ Matrix.Diagonal((2.2, 2.2, 8, 1))
    foto('ponta', [('frente', (6, 6, 20), (0, 3.5, 0), 40)])


def transformar_local(o, M):
    o.data.transform(M)
    o.data.update()


# ============================================================ ILHA DE BASALTO
def ilha():
    novo()
    ROCHA = kr.matv('basalto', rough=0.9)
    BRASA = kr.mat('brasa', '#FF6A1A', rough=0.5, emit='#FF5A10', emit_forca=3)
    pecas = []
    # colunas hexagonais num favo: mais altas no meio, tampas levemente inclinadas
    a = 0.19
    for q in range(-7, 8):
        for r in range(-7, 8):
            x = a * 1.5 * q
            z = a * math.sqrt(3) * (r + q / 2)
            d = math.hypot(x, z)
            if d > 1.08:
                continue
            h = 0.55 + 0.35 * (1 - d) + 0.12 * kr.ruido(Vector((x, 0, z)), 2.2, 2, 4) + random.uniform(-0.05, 0.05)
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=a * 0.97, radius2=a * 0.95, depth=h)
            bmesh.ops.translate(bm, vec=(0, 0, h / 2 - 0.5), verts=bm.verts)
            topo = [v for v in bm.verts if v.co.z > h / 2 - 0.5 - 1e-4]
            ix, iz = random.uniform(-0.08, 0.08), random.uniform(-0.08, 0.08)
            for v in topo:
                v.co.z += v.co.x * ix + v.co.y * iz
            col = kr._obj('coluna', bm, ROCHA)
            transformar_local(col, Matrix.Rotation(math.pi / 6, 4, 'Z'))
            col.location = G(x, 0, z)
            pecas.append(col)
    # saia de entulho na base + anel de lava em brasa encostando na rocha
    saia = kr.torno('saia', [(1.25, -0.5), (1.2, -0.38), (1.08, -0.2), (0.9, -0.05)], ROCHA, lados=28, fechar=False)
    anel = kr.torno('anel_lava', [(1.27, -0.47), (1.32, -0.47), (1.32, -0.43), (1.27, -0.43)], BRASA, lados=28, fechar=True)
    for t in (saia, anel):   # o torno gira em volta do eixo X (rodas): deita o eixo para a vertical
        transformar_local(t, Matrix.Rotation(-math.pi / 2, 4, 'Y'))
    kr.deslocar(saia, lambda p: 0.05 * kr.ruido(p, 4, 2, 2))
    pecas += [saia, anel]
    o = kr.juntar(pecas, 'ilha')

    def cor(p, n, m):
        if n.y > 0.6:   # tampas das colunas mais claras, com variação por coluna
            return kr.mistura('#3E3430', '#6A5C54', 0.5 + 0.5 * kr.ruido(p, 6, 1, 8))
        return kr.mistura('#120C0C', '#34282A', (p.y + 0.5) * 1.2)
    kr.pintar(o, cor)
    kr.encaixar(o, (-1.32, -0.5, -1.32), (1.32, 0.5, 1.32))
    print('ilha: triângulos', kr.tris([o]))
    kr.exportar_cores(os.path.join(SAIDA, 'ilha.glb'), [o])
    o.matrix_world = Matrix.Diagonal((12, 12, 3.4, 1)) @ Matrix.Translation(G(0, 0.5, 0))
    foto('ilha', [('frente', (0, 26, 44), (0, 0, 0), 40)])


# ============================================================ CRÂNIO DE T-REX
def cranio():
    """medidas do crânio antigo do jogo (antes da escala 2,2): de z -8 (nuca) a z 17 (focinho), y 0..16, x ±7,5"""
    novo()
    OSSO = kr.matv('osso', rough=0.62)
    OLHO = kr.mat('olho', '#FF8A1F', rough=0.3, emit='#FF6A10', emit_forca=3)
    DENTE = kr.matv('dente', rough=0.4)
    # massa óssea: caixa craniana alta e larga atrás, focinho estreito e alto na frente (T-rex é "caixote")
    E = [((0, 10.6, -2.2), 4.6, (1.35, 1.15, 1.0)), ((0, 10.8, 2.6), 4.2, (1.2, 1.15, 1.05))]
    E += [((0, 9.4, 7.4), 3.4, (0.9, 1.1, 1.25)), ((0, 8.6, 11.4), 2.9, (0.85, 1.05, 1.25)), ((0, 8.0, 15.0), 2.3, (0.9, 1.0, 1.05))]
    E += [((s * 5.0, 7.4, 0.2), 2.2, (0.7, 1.25, 1.7)) for s in (-1, 1)]         # bochechas (quadrado jugal)
    E += [((s * 3.2, 14.4, 2.4), 1.35, (1, 0.7, 1.7)) for s in (-1, 1)]          # crista sobre os olhos
    E += [((0, 12.2, 9.5), 1.1, (0.8, 0.6, 3.2))]                                # quilha do nariz
    sup = kr.massa('cranio_sup', E, OSSO, resolucao=0.36)
    # janelas do crânio atravessando de lado a lado (booleano): órbita, antorbital, narina, temporais
    kr.furar(sup, [((0, 11.3, 3.4), (9, 2.0, 1.9)),
                   ((0, 9.0, 8.6), (9, 1.6, 2.7)),
                   ((0, 8.9, 15.8), (9, 0.7, 0.9)),
                   ((0, 8.0, -1.6), (9, 1.6, 1.5))] +
              [((s * 2.6, 15.2, -2.6), (1.4, 2.6, 2.2)) for s in (-1, 1)])
    # mandíbula: em "V", fina e alta, um pouco aberta
    J = []
    for s in (-1, 1):
        J += [(p, r, (0.65, 1.6, 1.0)) for p, r in kr.membro((s * 5.1, 2.75, -3), (s * 1.9, 1.85, 15), 1.05, 0.75)]
    J += [((0, 2.0, 15.4), 1.1, (1.9, 1.2, 1.0))]
    inf = kr.massa('mandibula', J, OSSO, resolucao=0.32)
    pecas = [kr.reduzir(sup, 5000), kr.reduzir(inf, 1400)]
    # dentes: cones curvos, maiores no meio do focinho
    for s in (-1, 1):
        for i in range(9):
            z = 5.5 + i * 1.12
            L = 1.6 + 0.9 * math.sin(i / 8 * math.pi)
            d = kr.cilindro('dente', 0.38, L, (s * (3.7 - 0.12 * i), 5.6 - L / 2, z), DENTE, eixo='y', lados=6, r2=0.04)
            transformar_local(d, Matrix.Rotation(math.pi, 4, 'X'))
            pecas.append(d)
        for i in range(7):
            z = 6.5 + i * 1.2
            L = 1.2 + 0.6 * math.sin(i / 6 * math.pi)
            pecas.append(kr.cilindro('dente_inf', 0.32, L, (s * (3.4 - 0.12 * i), 3.6 + L / 2, z), DENTE, eixo='y', lados=6, r2=0.04))
    # olhos acesos no fundo das órbitas + vértebras do pescoço
    for s in (-1, 1):
        pecas.append(kr.esfera('olho', 1.5, (s * 3.7, 11.3, 3.4), OLHO, seg=12))
    for k in range(3):
        z = -8.5 - k * 2.6
        pecas.append(kr.reduzir(kr.massa('vertebra', [((0, 8.5 - k * 1.2, z), 1.8, (1.4, 1, 0.9)), ((0, 11 - k * 1.2, z), 0.9, (0.6, 1.6, 0.6)),
                                           ((-1.8, 8.6 - k * 1.2, z), 0.8, (1.4, 0.6, 0.6)), ((1.8, 8.6 - k * 1.2, z), 0.8, (1.4, 0.6, 0.6))], OSSO, 0.4), 500))
    o = kr.juntar(pecas, 'cranio')

    def cor(p, n, m):
        if m == 'dente':
            return kr.mistura('#E8DCC0', '#FFF8E6', 0.5 + 0.5 * n.y)
        sujo = 0.5 + 0.5 * kr.ruido(p, 0.35, 3, 6)
        c = kr.mistura('#8A6E50', '#E8DCC0', 0.25 + 0.75 * (0.5 + 0.5 * n.y) * (0.6 + 0.4 * sujo))
        if p.y < 3:                       # chamuscado perto da lava
            c = kr.mistura('#2A1A12', '#' + ''.join('%02X' % int(x * 255) for x in c), p.y / 3)
        return c
    kr.pintar(o, cor)
    print('crânio: triângulos', kr.tris([o]))
    kr.exportar_cores(os.path.join(SAIDA, 'cranio.glb'), [o])
    foto('cranio', [('tres4', (26, 16, 30), (0, 8, 3), 42), ('lado', (34, 9, 4), (0, 8, 3), 45)])


# ============================================================ DEMÔNIO GIGANTE
def demonio():
    """referenciais iguais aos do jogo (dx-map-vulcao.js):
       corpo  -> grupo do demônio (lava em y≈3, pois o grupo fica em y=-3)
       cabeca -> pivô em (0,30,0) do corpo (a cabeça gira para olhar os karts)
       mandibula -> pivô em (0,1,4) da cabeça (abre para cuspir fogo)"""
    novo()
    PELE = kr.matv('pele', rough=0.7)
    CHIFRE = kr.matv('chifre', rough=0.45, metal=0.1)
    OLHO = kr.mat('olho', '#FF2A10', rough=0.3, emit='#FF3A10', emit_forca=3)
    BOCA = kr.mat('boca', '#FF5A1A', rough=0.5, emit='#FF4A10', emit_forca=4)
    DENTE = kr.matv('dente', rough=0.35)

    # ---------- CORPO: tronco saindo da lava, ombros enormes, braços apoiados com garras
    E = [((0, -6, -4), 21, (1.25, 0.9, 0.85)), ((0, 10, -2), 14, (1.1, 0.9, 0.8)), ((0, 22, 0), 7, (1, 1.2, 1))]
    for s in (-1, 1):
        E += [((s * 30, 6, 2), 14, (1.1, 0.95, 1.0))]                                    # ombro / trapézio
        E += [((s * 20, 4, 10), 9.5, (1.0, 0.9, 0.8))]                                    # peitoral
        E += [(p, r) for p, r in kr.membro((s * 36, 4, 6), (s * 46, -4, 18), 11, 9)]   # braço descendo
        E += [(p, r) for p, r in kr.membro((s * 46, -4, 18), (s * 41, 0, 30), 9, 7.5)] # antebraço vindo à tona
        E += [((s * 40, 0.5, 32), 8.5, (1.25, 0.55, 1.15))]                              # mão espalmada na beira
        for f in range(4):                                                               # dedos
            fx = s * (33 + f * 5)
            E += [(p, r) for p, r in kr.membro((fx, 1.0, 34), (fx + s * (f - 1.5) * 0.8, 0.6, 41 + abs(f - 1.5)), 2.4, 1.9)]
    for k in range(6):                                                                    # espinhos nas costas
        E += [((0, 26 - k * 5, -12 - k * 2.2), 3.2 - k * 0.25, (0.8, 1.6, 1.0))]
    corpo = kr.massa('corpo', E, PELE, resolucao=1.6)
    corpo = kr.reduzir(corpo, 7000)
    pc = [corpo]
    for s in (-1, 1):
        for f in range(4):   # garras: cones pretos curvos saindo da ponta dos dedos
            fx = s * (33 + f * 5) + s * (f - 1.5) * 0.8
            g = kr.cilindro('garra', 1.6, 6, (fx, 1.6, 42 + abs(f - 1.5) + 3), CHIFRE, eixo='z', lados=6, r2=0.08)
            transformar_local(g, Matrix.Rotation(-0.5, 4, 'X'))
            pc.append(g)
    for k in range(6):   # espinhos dorsais em chifre
        e = kr.cilindro('espinho', 2.6 - k * 0.25, 9 - k * 0.8, (0, 30 - k * 5, -14 - k * 2.3), CHIFRE, eixo='y', lados=6, r2=0.1)
        transformar_local(e, Matrix.Rotation(-0.6, 4, 'X'))
        pc.append(e)
    corpo = kr.juntar(pc, 'corpo')

    # ---------- CABEÇA (no referencial da cabeça)
    H = [((0, 12, -2), 19, (1.0, 1.0, 0.95)), ((0, 4, 14), 9, (1.3, 0.7, 0.9)), ((0, 1, 20), 6, (1.2, 0.55, 0.8))]
    for s in (-1, 1):
        H += [((s * 9, 18.5, 16), 6.5, (1.4, 0.7, 1.0))]                     # sobrancelha brava (testa saliente)
        H += [((s * 15, 6, 10), 7, (1.0, 0.9, 1.0))]                         # maçãs do rosto
        H += [(p, r) for p, r in kr.membro((s * 19, 15, 0), (s * 31, 22, -6), 4.5, 1.2)]   # orelhas pontudas
        H += [((s * 9, 12.5, 19.5), 5.2, (1.15, 0.9, 0.8), True)]            # órbitas fundas
        H += [((s * 2.6, 6.5, 24.5), 1.6, (1, 0.8, 1.5), True)]              # narinas
    H += [((0, -3, 18), 9, (1.5, 0.7, 1.0), True)]                           # boca (abre espaço para a mandíbula)
    cab = kr.reduzir(kr.massa('cabeca_pele', H, PELE, resolucao=1.1), 5200)
    ph = [cab]
    for s in (-1, 1):
        ph.append(kr.esfera('olho', 3.6, (s * 9, 12.6, 19.2), OLHO, escala=(1.15, 0.85, 0.7), seg=14))
        # chifres: curva que sai da testa, abre para fora, sobe e entorta para a frente; anéis de crescimento
        # sai de lado quase na horizontal e vai virando para cima (curva clássica de demônio)
        pts, x, y, z, r = [], s * 15, 24, -2, 5.6
        for k in range(7):
            pts.append(((x, y, z), r))
            x += s * (6.5 - k * 1.0)
            y += 2.0 + k * 1.5
            z += -1.2 + k * 0.5
            r *= 0.8
        E2 = []
        for i in range(len(pts) - 1):
            E2 += kr.membro(pts[i][0], pts[i + 1][0], pts[i][1], pts[i + 1][1])
        ch = kr.massa('chifre', [(p, r) for p, r in E2], CHIFRE, resolucao=0.9)
        ph.append(kr.reduzir(ch, 1200))
        ph.append(kr.cilindro('ponta_chifre', pts[-1][1] * 1.1, 5, (x, y + 1.5, z), CHIFRE, eixo='y', lados=8, r2=0.05))
    for t in range(8):   # presas de cima (as do meio maiores)
        L = 5.2 if t in (1, 6) else 3.4
        d = kr.cilindro('presa', 1.2 if t in (1, 6) else 0.9, L, (-9.6 + t * 2.75, 1.0 - L / 2, 21.5 - abs(t - 3.5) * 0.7), DENTE, eixo='y', lados=6, r2=0.06)
        transformar_local(d, Matrix.Rotation(math.pi, 4, 'X'))
        ph.append(d)
    cabeca = kr.juntar(ph, 'cabeca')
    origem_ref(cabeca, (0, 30, 0))

    # ---------- MANDÍBULA (no referencial da mandíbula)
    J = [((0, -5, 8), 13, (1.3, 0.55, 1.1)), ((0, -6.5, 18), 8, (1.2, 0.6, 0.9)), ((0, -9, 20), 4.5, (1.0, 0.7, 0.8))]
    J += [((0, -1.6, 12), 9.5, (1.15, 0.45, 1.0), True)]                    # concavidade da boca
    mand = kr.reduzir(kr.massa('mandibula_pele', J, PELE, resolucao=1.0), 2600)
    pj = [mand, kr.esfera('lingua', 7.5, (0, -3.6, 11), BOCA, escala=(1.15, 0.35, 1.0), seg=16)]
    for t in range(7):
        L = 4.2 if t in (0, 6) else 2.8
        pj.append(kr.cilindro('presa', 1.0 if t in (0, 6) else 0.75, L, (-8.4 + t * 2.8, -2.6 + L / 2, 18.8 - abs(t - 3) * 0.9), DENTE, eixo='y', lados=6, r2=0.06))
    mandibula = kr.juntar(pj, 'mandibula')
    origem_ref(mandibula, (0, 31, 4))

    def cor(p, n, m):
        if m == 'dente':
            return kr.mistura('#D8CCB0', '#FFF4DC', 0.5 + 0.5 * n.y)
        if m == 'chifre':
            return kr.mistura('#1A100C', '#5A4434', 0.3 + 0.5 * (0.5 + 0.5 * kr.ruido(p, 0.6, 2, 4)) + 0.2 * n.y)
        base = kr.mistura('#2A0606', '#7A1A12', 0.35 + 0.45 * (0.5 + 0.5 * n.y) + 0.2 * kr.ruido(p, 0.08, 3, 2))
        if p.y < 6:                         # pele chamuscada perto da lava
            base = kr.mistura('#120404', '#' + ''.join('%02X' % int(x * 255) for x in base), max(0, (p.y + 6) / 12))
        # veios de magma: faixas finas de ruído pintadas nos vértices (degradê suave, sem quadriculado)
        v = abs(kr.ruido(p, 0.07, 3, 11))
        if v < 0.035:
            base = kr.mistura('#FF8A2A', '#' + ''.join('%02X' % int(x * 255) for x in base), (v / 0.035) ** 1.5)
        return base
    for o in (corpo, cabeca, mandibula):
        kr.pintar(o, cor)
    pecas = [corpo, cabeca, mandibula]
    for o in pecas:
        print(f'  {o.name:10s} {kr.tris([o]):6d} triângulos')
    kr.exportar_cores(os.path.join(SAIDA, 'demonio.glb'), pecas)
    # foto: monta a pose do jogo (cabeça no pivô, boca um pouco aberta)
    mandibula.rotation_euler = (-0.35, 0, 0)
    foto('demonio', [('frente', (70, 60, 170), (0, 34, 8), 35), ('lado', (170, 45, 40), (0, 32, 4), 35)])


def origem_ref(o, pivo_jogo):
    """a peça já foi modelada no referencial do pivô (cabeça, mandíbula): só coloca o objeto no pivô.
    No .glb o nó leva a posição do pivô e os vértices ficam no referencial da peça — o jogo pendura a malha
    direto no grupo que gira (parts.head / parts.jaw)."""
    o.location = G(*pivo_jogo)


ACOES = {'pedra': pedras, 'ponta': ponta, 'ilha': ilha, 'cranio': cranio, 'demonio': demonio}
for nome in SO:
    print('====', nome)
    ACOES[nome]()
