# Quarto dos Gigantes 2.0: projeto

Fase de projeto: **nada disto está ligado no jogo ainda**. O mapa atual continua em `deluxe/dx-map-quarto.js`.

- `prancha-1.png`: vista isométrica sem teto, com cotas e proporções
- `prancha-2.png`: planta baixa, posição de cada item, traçado e perfil de altura
- `mapas-atuais.png`: vista aérea dos 5 mapas atuais
- `real-quarto.png`, `real-kart.png`, `real-cama.png`: visual realista (`--vista quarto|kart|cama`, uns 5 min cada)
- `quarto.blend`: a cena para abrir no Blender

## Mudar uma medida

Tudo sai de `blender/quarto/medidas.py`. Depois de editar, na raiz do repositório (precisa de `pip install bpy`):

```bash
python3 blender/quarto/medidas.py
```

Confere folgas, raio das curvas e inclinação. Se der `TRAÇADO OK`, refaça as fotos e as pranchas:

```bash
mkdir -p saida && python3 blender/quarto/quarto.py --saida saida --vista iso --blend docs/quarto/quarto.blend
```

```bash
python3 blender/quarto/quarto.py --saida saida --vista planta && python3 blender/quarto/prancha.py saida
```

As pranchas saem em HTML dentro de `saida/`. `--rascunho` faz uma foto pequena em segundos.
