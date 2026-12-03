# Modelos 3D (Meshy)

O jogo já tem os 6 pilotos e os 6 veículos feitos em código. Para trocar um deles por um modelo do Meshy, suba o arquivo `.glb` com o nome certo nesta pasta:

| Piloto | Arquivo | Veículo | Arquivo |
|---|---|---|---|
| CAPY | `modelos/personagens/capy.glb` | CAPIVARA | `modelos/veiculos/capivara.glb` |
| FOX | `modelos/personagens/fox.glb` | FOGUETE | `modelos/veiculos/foguete.glb` |
| RICKY | `modelos/personagens/ricky.glb` | TURBO | `modelos/veiculos/turbo.glb` |
| ZORP | `modelos/personagens/zorp.glb` | NEON | `modelos/veiculos/neon.glb` |
| HAMMY | `modelos/personagens/hammy.glb` | MONSTRO | `modelos/veiculos/monstro.glb` |
| OSSUDO | `modelos/personagens/ossudo.glb` | FANTASMA | `modelos/veiculos/fantasma.glb` |

O que o jogo faz sozinho:
- **Piloto:** ajusta a altura, centraliza no banco do veículo e coloca o volante na frente dele.
- **Veículo:** ajusta o tamanho pelo comprimento (6,6 m no jogo) e centraliza.
- **Falta de arquivo:** se o arquivo não existir, continua usando o modelo feito em código.

O que muda com o veículo do Meshy:
- **Cor e número:** ele fica com as cores da textura dele e não mostra o número. Se um material se chamar `pintura`, ele pinta com a cor do jogador.
- **Rodas:** num modelo de uma peça só, as rodas não giram. Se o `.glb` tiver peças chamadas `roda_FE`, `roda_FD`, `roda_TE` e `roda_TD`, elas giram e as da frente esterçam; peças `chassi…` ficam presas às rodas. Veja `blender/LEIA-ME.md` (o MONSTRO já é feito assim).

Dicas para gerar no Meshy:
- **Pose do piloto:** **sentado, com as mãos para a frente** (como se segurasse um volante), **sem o carro**.
- **Veículo sem piloto:** gere com o **banco vazio**, porque o piloto entra separado.
- **Leveza:** use o modelo leve (baixo polígono) e textura 1024. O jogo roda com até 6 telas ao mesmo tempo.
- **Direção:** a frente do modelo deve olhar para a frente (padrão do Meshy).

Os modelos só carregam pelo site (Netlify). Abrindo o `index.html` direto do computador, aparece o modelo feito em código.

## Cenário do Vulcão (Blender por código)

`modelos/vulcao/*.glb` são gerados pelo script `blender/vulcao.py` (rodar: `python3 blender/vulcao.py`) e entram no jogo pelo `deluxe/dx-vulcao-blender.js`:

| Arquivo | Troca no mapa |
|---|---|
| `ilha.glb` | ilhas de pedra no mar de lava → colunas de basalto hexagonais com borda de lava |
| `pedra.glb` | rochas das curvas técnicas → 3 rochas fraturadas (`pedra_a/b/c`) |
| `ponta.glb` | pontas da cratera e estalactites do túnel → obsidiana com lascas |
| `cranio.glb` | crânio da Cratera do Dino → crânio de T-rex com as janelas vazadas |
| `demonio.glb` | demônio gigante → `corpo`, `cabeca` e `mandibula` (a animação continua girando cabeça e boca) |

Cada peça foi modelada para caber na mesma caixa da peça antiga, então só a malha muda: lugar, giro e tamanho continuam os mesmos.
