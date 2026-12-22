"""QUARTO DOS GIGANTES 2.0 · medidas do projeto (fonte única: planta, 3D e, depois, o jogo).

Tudo em METROS. x = oeste->leste, y = sul->norte, z = altura. Origem: canto sudoeste, no piso.
Conferir as regras do traçado:  python3 blender/quarto/medidas.py
"""
import math

ESCALA = 160            # unidades do jogo por metro
SALA = (6.40, 5.00, 2.70)
PISTA_L = 0.275         # largura da pista (44 unidades)
KART = (0.041, 0.025)   # comprimento e largura aproximada do kart (6,6 x 4 unidades)

# id: (nome, x0, y0, largura em x, profundidade em y, altura)
MOVEIS = {
    'cama':      ('Cama queen',        0.15, 2.95, 1.60, 2.00, 0.55),
    'criado':    ('Criado-mudo',       1.82, 4.52, 0.45, 0.43, 0.55),
    'mesa':      ('Escrivaninha',      3.95, 4.15, 1.80, 0.80, 0.75),
    'cadeira':   ('Cadeira',           4.45, 3.30, 0.50, 0.52, 0.90),
    'guarda':    ('Guarda-roupa',      0.00, 0.30, 0.60, 2.00, 2.30),
    'estante':   ('Estante',           0.00, 2.34, 0.30, 0.55, 1.90),
    'tapete':    ('Tapete',            2.70, 1.10, 2.40, 1.80, 0.01),
}
BRINQUEDOS = {
    'bau':       ('Baú de brinquedos', 1.27, 1.15, 0.50, 0.35, 0.34),
    'urso':      ('Urso de pelúcia',   2.55, 3.22, 0.44, 0.40, 0.52),
    'aspirador': ('Aspirador',         3.55, 2.84, 0.40, 0.28, 0.28),
    'blocos':    ('Blocos de montar',  5.33, 1.15, 0.32, 0.42, 0.30),
    'bola':      ('Bola',              5.35, 2.90, 0.22, 0.22, 0.22),
    'trem':      ('Trem de madeira',   1.28, 1.90, 3.00, 0.09, 0.09),
}
JANELA = (2.30, 0.95, 1.40, 1.30)   # parede norte: x0, peitoril, largura, altura
PORTA = (4.55, 0.80, 2.10)          # parede sul: x0, largura, altura

# Traçado: retas ('r', x, y, z) e arcos ('a', cx, cy, raio, graus0, graus1, z), no sentido da corrida.
# z é a altura no FIM do trecho; a subida é distribuída por igual entre os pontos com altura.
LARGADA = (4.70, 0.60)
TRACADO = [
    ('r', 3.00, 0.60, 0),
    ('a', 3.00, 1.05, .45, -90, -270, 0),     # grampo 1
    ('r', 4.60, 1.50, 0),                     # dominós
    ('a', 4.60, 2.00, .50, -90, 90, 0),       # grampo 2
    ('r', 2.55, 2.50, 0),                     # três tubos + aspirador
    ('a', 2.55, 2.05, .45, 90, 180, 0),
    ('r', 2.10, 1.30, 0),                     # travessia do trem
    ('a', 1.525, 1.12, .575, 0, -180, None),  # subida
    ('r', 0.95, 2.95, .565),                  # pé da cama
    ('r', 0.95, 3.65, .565),
    ('a', 1.40, 3.65, .45, 180, 90, .565),
    ('r', 1.75, 4.10, .565),                  # colchão: salto
    ('r', 3.10, 4.10, None),                  # ponte da janela
    ('r', 3.95, 4.40, .765),
    ('r', 5.40, 4.40, .765),                  # escrivaninha
    ('a', 5.40, 3.90, .50, 90, 15, .765),    # só desce depois de sair da mesa
    ('a', 5.40, 3.90, .50, 15, 0, None),
    ('r', 5.90, 1.10, None),                  # descida do escorregador
    ('a', 5.40, 1.10, .50, 0, -90, 0),
    ('r', 4.70, 0.60, 0),
]
SETORES = [  # (nome, x, y) para numerar nas pranchas
    ('Largada', 4.35, .60), ('Dominós', 3.75, 1.50), ('3 tubos + aspirador', 3.55, 2.50),
    ('Travessia do trem', 2.10, 1.945), ('Subida', .95, 1.75), ('Salto do colchão', .95, 3.35),
    ('Ponte da janela', 2.70, 4.10), ('Escrivaninha', 4.80, 4.40), ('Escorregador', 5.90, 2.60),
]


def pontos(passo=0.02):
    """[(x, y, z)] ao longo da volta fechada"""
    P, ks = [LARGADA], [(0, 0.0)]
    for t in TRACADO:
        if t[0] == 'r':
            x0, y0 = P[-1]
            n = max(1, round(math.hypot(t[1] - x0, t[2] - y0) / passo))
            P += [(x0 + (t[1] - x0) * i / n, y0 + (t[2] - y0) * i / n) for i in range(1, n + 1)]
        else:
            _, cx, cy, r, a, b, _z = t
            n = max(4, round(abs(math.radians(b - a)) * r / passo))
            P += [(cx + r * math.cos(math.radians(a + (b - a) * i / n)),
                   cy + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(1, n + 1)]
        if t[-1] is not None:
            ks.append((len(P) - 1, t[-1]))
    d = [0]
    for a, b in zip(P, P[1:]):
        d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    Z = [0.0] * len(P)
    for (i, za), (j, zb) in zip(ks, ks[1:]):
        for k in range(i, j + 1):
            Z[k] = za + (zb - za) * (d[k] - d[i]) / ((d[j] - d[i]) or 1)
    P.pop(); Z.pop()  # último = primeiro
    # suaviza só as quinas (planta e altura), em janela curta
    def suave(v, w):
        n = len(v)
        return [sum(v[(i + k) % n] for k in range(-w, w + 1)) / (2 * w + 1) for i in range(n)]
    X, Y = suave([p[0] for p in P], 4), suave([p[1] for p in P], 4)
    return list(zip(X, Y, suave(Z, 6)))


def comprimento(P):
    return sum(math.dist(P[i], P[i - 1]) for i in range(len(P)))


def conferir():
    P = pontos(); n = len(P); L = comprimento(P); m = PISTA_L / 2; ok = True
    inc = max(abs(P[i][2] - P[i - 5][2]) / math.dist(P[i][:2], P[i - 5][:2]) for i in range(n))
    raio = 9
    for i in range(n):
        a, b, c = P[i - 6][:2], P[i][:2], P[(i + 6) % n][:2]
        A, B, C = math.dist(a, b), math.dist(b, c), math.dist(a, c)
        s = abs((b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1]))
        if s > 1e-6: raio = min(raio, A * B * C / (2 * s))
    print(f'volta {L:.1f} m = {L*ESCALA:.0f} u | inclinação máx {inc*100:.0f}% | raio mín {raio:.2f} m | pista {PISTA_L*ESCALA:.0f} u')
    ok &= inc <= .23 and raio >= .35
    # distância entre trechos diferentes da pista
    sep = min((math.dist(P[i], P[j]) for i in range(0, n, 3) for j in range(i + 60, n, 3) if n - (j - i) > 60))
    print(f'menor distância entre eixos de trechos vizinhos {sep:.2f} m'); ok &= sep >= PISTA_L + .04
    for k, (nome, x0, y0, w, d, h) in {**MOVEIS, **BRINQUEDOS}.items():
        if k in ('tapete', 'trem'): continue
        folga = 9
        for x, y, z in P:
            if z > h - .02: continue          # passa por cima
            folga = min(folga, math.hypot(max(x0 - x, 0, x - x0 - w), max(y0 - y, 0, y - y0 - d)) - m)
        t = f'{folga*100:.0f} cm' if folga < 9 else 'pista por cima'
        bad = folga < .03; ok &= not bad
        print(f'  {nome:20s} folga {t}{"  <<< CONFLITO" if bad else ""}')
    borda = min(min(x, SALA[0] - x, y, SALA[1] - y) for x, y, _ in P) - m
    print(f'  paredes              folga {borda*100:.0f} cm'); ok &= borda > .1
    print('TRAÇADO OK' if ok else 'TRAÇADO COM PROBLEMA'); return ok


def js(arq):
    """dados do mapa para o jogo: x = leste, z = sul, y = altura (unidades do jogo, centro do quarto = 0,0)"""
    import json
    P = pontos(); n = round(comprimento(P)/.2); L = [0]
    for a, b in zip(P, P[1:]+P[:1]): L.append(L[-1]+math.dist(a, b))
    pts, j = [], 0
    for k in range(n):
        while L[j+1] < k*L[-1]/n: j += 1
        x, y, z = P[j]; pts.append([round((x-SALA[0]/2)*ESCALA, 1), round((SALA[1]/2-y)*ESCALA, 1), round((z+.0155)*ESCALA, 1)])
    d = {'esc': ESCALA, 'sala': SALA, 'W': PISTA_L*ESCALA, 'pts': pts, 'moveis': {k: v[1:] for k, v in {**MOVEIS, **BRINQUEDOS}.items()}, 'setores': SETORES}
    open(arq, 'w').write('/* gerado por blender/quarto/medidas.py --js: não editar à mão */\nwindow.KRQuarto=' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';\n')


if __name__ == '__main__':
    import sys
    if '--js' in sys.argv: js(sys.argv[sys.argv.index('--js')+1])
    raise SystemExit(0 if conferir() else 1)
