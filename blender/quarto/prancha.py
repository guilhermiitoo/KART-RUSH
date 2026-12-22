"""Pranchas do projeto (HTML com cotas) a partir das fotos do quarto.py.
  python3 blender/quarto/prancha.py PASTA_DAS_FOTOS     -> prancha-1.html e prancha-2.html na mesma pasta"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medidas as M
D = os.path.abspath(sys.argv[1]); SX, SY, SZ = M.SALA; E = M.ESCALA
n = lambda v, c=2: f'{v:.{c}f}'.replace('.', ',')
P = M.pontos(); L = M.comprimento(P)
CSS = '''*{box-sizing:border-box}body{margin:0;background:#F4F1EA;color:#1D2B3A;font:400 15px/1.4 Inter,sans-serif;width:1700px;padding:44px 52px}
header{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2px solid #1D2B3A;padding-bottom:14px}h1{font:700 34px/1.1 "Inter Display",Inter;margin:0}header p{margin:0;text-align:right;color:#51606E}
main{display:grid;gap:36px;margin-top:22px}h2{font:700 17px Inter;margin:0 0 8px}table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}td,th{padding:5px 6px;border-bottom:1px solid #D5D0C4;text-align:right}td:first-child,th:first-child{text-align:left}th{font-weight:600;color:#51606E}
ol{margin:0;padding:0;list-style:none}ol li{display:flex;gap:10px;align-items:center;padding:5px 0}i{font:700 13px Inter;background:#1D2B3A;color:#fff;border-radius:50%;width:24px;height:24px;display:inline-grid;place-items:center;flex:none}section{margin-bottom:26px}svg{display:block;width:100%;height:auto;overflow:visible}svg text{font-family:Inter}'''
def pagina(arq, titulo, corpo, cols):
    open(f'{D}/{arq}', 'w').write(f'<!DOCTYPE html><meta charset="utf-8"><style>{CSS}main{{grid-template-columns:{cols}}}</style><header><h1>{titulo}</h1><p>Quarto dos Gigantes 2.0 · KART RUSH<br>Medidas em metros · 1 m = {E} unidades do jogo</p></header>{corpo}')
def pino(x, y, k, r=19): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#1D2B3A" stroke="#fff" stroke-width="3"/><text x="{x}" y="{y+r*.36}" text-anchor="middle" font-size="{r*1.1}" font-weight="700" fill="#fff">{k}</text>'
def cota(a, b, t, lado, tam=26, cor='#B3261E'):
    """linha de cota entre dois pontos já deslocados; lado = deslocamento do texto"""
    dx, dy = b[0]-a[0], b[1]-a[1]; q = math.hypot(dx, dy); u, v = -dy/q*9, dx/q*9; ang = math.degrees(math.atan2(dy, dx)); ang = ang-180 if ang >= 90 else ang+180 if ang < -90 else ang
    s = f'<g stroke="{cor}" stroke-width="2.5"><line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}"/>' + ''.join(f'<line x1="{p[0]-u}" y1="{p[1]-v}" x2="{p[0]+u}" y2="{p[1]+v}"/>' for p in (a, b)) + '</g>'
    mx, my = (a[0]+b[0])/2+lado[0], (a[1]+b[1])/2+lado[1]
    return s + f'<text transform="translate({mx} {my}) rotate({ang})" text-anchor="middle" dominant-baseline="central" font-size="{tam}" font-weight="700" fill="{cor}" stroke="#F4F1EA" stroke-width="7" paint-order="stroke">{t}</text>'

# ---------------- prancha 1: isométrica
J = json.load(open(f'{D}/iso.json')); o, ex, ey, ez = (J['eixo'][k] for k in 'oxyz')
def pj(x, y, z): return [o[i]+x*(ex[i]-o[i])+y*(ey[i]-o[i])+z*(ez[i]-o[i]) for i in (0, 1)]
s = f'<svg viewBox="0 0 {J["w"]} {J["h"]}"><image href="iso.png" width="{J["w"]}" height="{J["h"]}"/>'
s += cota(pj(0, -.42, -.1), pj(SX, -.42, -.1), f'{n(SX)} m', (-24, 34), 34) + cota(pj(SX+.42, 0, -.1), pj(SX+.42, SY, -.1), f'{n(SY)} m', (24, 34), 34) + cota(pj(-.3, -.12, 0), pj(-.3, -.12, SZ), f'{n(SZ)} m', (-26, 0), 34)
for k, (a, p) in enumerate(J['setores'], 1): s += pino(*p, k, 25)
s += '</svg>'
W = M.PISTA_L
prop = [('Kart', M.KART[0], '#D9483B'), ('Largura da pista', W, '#F07C22'), ('Altura do colchão', .55, '#48678A'), ('Altura da mesa', .75, '#B98556'), ('Largura da cama', 1.6, '#48678A'), ('Altura do guarda-roupa', 2.3, '#8C9AA5')]
bar = ''.join(f'<tr><td>{a}<div style="height:7px;width:{max(3, v/2.3*230):.0f}px;background:{c};margin-top:3px"></div></td><td>{n(v)}</td><td>{v/M.KART[0]:.0f}</td></tr>' for a, v, c in prop)
pagina('prancha-1.html', 'Prancha 1 · Vista isométrica, sem teto', f'''<main><div>{s}</div><div><section><h2>Trechos da corrida, em ordem</h2><ol>{"".join(f"<li><i>{k}</i>{a}</li>" for k, (a, _, _) in enumerate(M.SETORES, 1))}</ol></section>
<section><h2>Proporções</h2><table><tr><th>Medida</th><th>metros</th><th>em karts</th></tr>{bar}</table></section></div></main>''', '1fr 330px')

# ---------------- prancha 2: planta
J = json.load(open(f'{D}/planta.json')); o, ex, ey = (J['eixo'][k] for k in 'oxy'); k = ex[0]-o[0]
X = lambda x: round(o[0]+x*k, 1)
Y = lambda y: round(o[1]-y*k, 1)
s = f'<svg viewBox="-190 -120 {J["w"]+300} {J["h"]+250}"><image href="planta.png" width="{J["w"]}" height="{J["h"]}"/><g stroke="#1D2B3A" stroke-opacity=".28" stroke-width="1.5">'
for i in range(7): s += f'<line x1="{X(i)}" x2="{X(i)}" y1="{Y(SY)}" y2="{Y(0)}"/>'
for i in range(6): s += f'<line y1="{Y(i)}" y2="{Y(i)}" x1="{X(0)}" x2="{X(SX)}"/>'
s += '</g><g font-size="24" font-weight="600" fill="#51606E" text-anchor="middle">' + ''.join(f'<text x="{X(i)}" y="{Y(0)+72}">{i}</text>' for i in range(7)) + ''.join(f'<text x="{X(0)-62}" y="{Y(i)+8}">{i}</text>' for i in range(6)) + '</g>'
s += cota((X(0), Y(0)+125), (X(SX), Y(0)+125), f'{n(SX)} m', (0, 26), 32) + cota((X(0)-125, Y(0)), (X(0)-125, Y(SY)), f'{n(SY)} m', (-24, 0), 32)
jx, _, jw, _ = M.JANELA; px, pw, _ = M.PORTA
for a, b, t in [(0, jx, ''), (jx, jx+jw, 'janela '), (jx+jw, SX, '')]: s += cota((X(a), Y(SY)-75), (X(b), Y(SY)-75), f'{t}{n(b-a)}', (0, -22), 25)
s += f'<text x="{X(px+pw/2)}" y="{Y(0)+34}" text-anchor="middle" font-size="24" font-weight="700" fill="#fff">porta {n(pw)}</text>'
s += cota((X(3.9), Y(.6-W/2)), (X(3.9), Y(.6+W/2)), f'pista {n(W, 3)}', (-104, 0), 25).replace('rotate(-90.0)', '')
itens = {**M.MOVEIS, **M.BRINQUEDOS}; letras = 'ABCDEFGHIJKLM'; linhas = ''
for l, (q, (nome, x, y, w, d, h)) in zip(letras, itens.items()):
    s += f'<rect x="{X(x)}" y="{Y(y+d)}" width="{w*k:.1f}" height="{d*k:.1f}" fill="none" stroke="#1D2B3A" stroke-width="3" stroke-dasharray="10 6"/>'
    cx, cy = X(x)+22, Y(y+d)+22
    if q in ('urso', 'aspirador', 'blocos', 'bola', 'trem', 'bau'): cx, cy = X(x+w)+4, Y(y+d)-4
    s += f'<rect x="{cx-20}" y="{cy-20}" width="40" height="40" rx="6" fill="#F4F1EA" stroke="#1D2B3A" stroke-width="3"/><text x="{cx}" y="{cy+10}" text-anchor="middle" font-size="27" font-weight="700" fill="#1D2B3A">{l}</text>'
    linhas += f'<tr><td><b>{l}</b> · {nome}</td><td>{n(x)}</td><td>{n(y)}</td><td>{n(w)}</td><td>{n(d)}</td><td>{n(h)}</td></tr>'
ordem = []
for i, (a, x, y) in enumerate(M.SETORES, 1): s += pino(X(x), Y(y), i, 23)
for a, x, y, g in [('', 3.05, .60, 180), ('', 5.90, 3.5, 90), ('', .95, 2.6, -90), ('', 3.35, 4.19, -14)]: s += f'<path transform="translate({X(x)} {Y(y)}) rotate({g})" d="M-20-16L18 0L-20 16L-10 0Z" fill="#FFD34D" stroke="#1D2B3A" stroke-width="2.5"/>'
s += '</svg>'
# perfil de altura
i0 = min(range(len(P)), key=lambda i: math.dist(P[i][:2], M.LARGADA)); Q = P[i0:]+P[:i0]; d = [0]
for a, b in zip(Q, Q[1:]): d.append(d[-1]+math.dist(a, b))
pw_, ph = 1560, 130; fx = lambda v: 40+v/L*pw_; fy = lambda z: 150-z/.8*ph
pf = f'<svg viewBox="0 0 1640 190"><path d="M{fx(0)} {fy(0)}' + ''.join(f'L{fx(a):.1f} {fy(p[2]):.1f}' for a, p in zip(d[::4], Q[::4])) + f'L{fx(L)} {fy(0)}Z" fill="#F07C22" fill-opacity=".25" stroke="#F07C22" stroke-width="3"/><g font-size="15" fill="#51606E">'
for z in (0, .55, .75): pf += f'<line x1="40" x2="{40+pw_}" y1="{fy(z)}" y2="{fy(z)}" stroke="#1D2B3A" stroke-opacity=".25"/><text x="0" y="{fy(z)+5}">{n(z)}</text>'
for v in range(0, int(L)+1, 2): pf += f'<text x="{fx(v)}" y="180" text-anchor="middle">{v} m</text>'
for i, (a, x, y) in enumerate(M.SETORES, 1):
    j = min(range(len(Q)), key=lambda t: math.dist(Q[t][:2], (x, y))); pf += pino(round(fx(d[j]), 1), round(fy(Q[j][2]), 1), i, 12)
pf += '</g></svg>'
inc = max(abs(P[i][2]-P[i-5][2])/math.dist(P[i][:2], P[i-5][:2]) for i in range(len(P)))
pagina('prancha-2.html', 'Prancha 2 · Planta baixa e traçado', f'''<main><div>{s}</div><div><section><h2>Posição e tamanho</h2><table><tr><th>Item</th><th>x</th><th>y</th><th>larg.</th><th>prof.</th><th>alt.</th></tr>{linhas}</table><p style="color:#51606E;margin:8px 0 0">x e y marcam o canto inferior esquerdo de cada item, contados do canto inferior esquerdo do quarto.</p></section>
<section><h2>Pista</h2><table><tr><td>Volta</td><td>{n(L,1)} m ({L*E:.0f} unidades)</td></tr><tr><td>Largura</td><td>{n(W,3)} m ({W*E:.0f} unidades)</td></tr><tr><td>Raio mínimo no eixo</td><td>0,45 m</td></tr><tr><td>Inclinação máxima</td><td>{inc*100:.0f}%</td></tr></table></section></div></main><section style="margin-top:20px"><h2>Altura da pista ao longo da volta (m)</h2>{pf}</section>''', '1fr 480px')
