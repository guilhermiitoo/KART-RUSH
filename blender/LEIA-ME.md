# Modelagem procedural (Blender por código)

A ideia: **o que é mecânico e preciso** (rodas, suspensão, chassi, peças geométricas) é modelado por código aqui;
**o que é orgânico** (carroceria cheia de curvas, bonecos) pode vir de uma IA de imagem→3D (Meshy, Tripo) ou do Blender à mão.
Os dois se juntam num `.glb` que o jogo carrega sozinho.

## Rodar

Com o Blender instalado:

```bash
blender -b -P blender/monstro.py
```

Ou só com Python (sem abrir o Blender):

```bash
pip install bpy
python3 blender/monstro.py
```

Saídas:
- `modelos/veiculos/monstro.glb` – entra no jogo automaticamente (pelo site/Netlify)
- `blender/previews/monstro_*.png` – fotos de estúdio (Cycles) para conferir antes de testar

Opções:
- `--sem-render` – só exporta, sem as fotos (segundos em vez de ~1 min)
- `--carroceria minha.glb` – usa a **sua** carroceria (do Meshy/Tripo/Blender) e mantém chassi, suspensão e rodas procedurais

Com o Blender instalado, as opções vão depois de `--`:

```bash
blender -b -P blender/monstro.py -- --carroceria blender/entrada/monstro_carroceria.glb
```

## Trazer uma carroceria sua (o fluxo do vídeo)

1. Gere só a **carroceria** (sem rodas, sem suspensão) no Meshy/Tripo, ou modele no Blender.
2. Exporte como `.glb` com a frente apontando para a frente (padrão glTF: frente em +Z).
3. Salve em `blender/entrada/` e rode com `--carroceria`.
4. O script escala e encaixa a carroceria em cima do chassi (3,2 de largura × 6,2 de comprimento).

Para a carroceria pegar a cor do jogador, o material dela precisa se chamar `pintura` (no Blender: aba Material → renomear).

## Nomes que o jogo entende

| Nome no .glb | O que o jogo faz |
|---|---|
| `roda_FE`, `roda_FD`, `roda_TE`, `roda_TD` | giram com a velocidade; as da frente (F) esterçam |
| `chassi…` | fica preso às rodas (não balança) |
| qualquer outro (`carroceria`) | balança na suspensão nas curvas e vibra com o motor |
| material `pintura…` | recebe a cor do jogador |

Isso vale para **qualquer** veículo em `modelos/veiculos/<id>.glb`, inclusive os que você fizer no Blender à mão.

## Arquivos

- `kr.py` – biblioteca: caixas arredondadas, cilindros, tubos entre dois pontos, torno (sólido de revolução), molas, adesivos em relevo, exportar e renderizar. Para formas orgânicas: `massa` (escultura por metaballs; o raio pedido é o raio que aparece), `membro` (bolas ao longo de um segmento), `furar` (furos booleanos), `deslocar`/`ruido` (superfície irregular), `pintar` (cor por vértice) e `reduzir` (decimação). Tudo em **coordenadas do jogo** (x lado, y cima, z frente).
- `vulcao.py` – cenário do Vulcão (modo inferno): ilhas de colunas de basalto, rochas fraturadas, pontas de obsidiana, crânio de T-rex e o demônio gigante. Rodar: `python3 blender/vulcao.py` (ou `-- --so cranio,demonio` para só algumas peças). Saídas em `modelos/vulcao/`, fotos em `blender/previews/vulcao_*.png`.
- `monstro.py` – o caminhão-monstro: pneu balão com cravos em V, aro com beadlock, eixos rígidos com diferencial, four-link, 8 amortecedores com mola, carroceria com blower, santo-antônio, barra de luz e chamas.

Orçamento: ~32 mil triângulos no veículo inteiro (o jogo roda até 6 telas ao mesmo tempo).
