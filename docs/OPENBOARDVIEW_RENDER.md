# Características de render detectadas no OpenBoardView

Fonte analisada: `_re\tools\openboardview_src\OpenBoardView-master\src\openboardview\GUI\ColorScheme.cpp` e `BoardView.cpp` (OpenBoardView, open source).

## Paleta detectada

| Elemento | Tema escuro (OBV) | Tema claro (OBV) | Adaptação MCI |
|---|---|---|---|
| Fundo | `0x000000` | `0xffffff` | `#0d3b52` (azul-petróleo do JCID) |
| Preenchimento da placa | `0x2a2a2a` | `0xdddddd` | `#145470`, aplicado por scanlines |
| Contorno da placa | `0xcc2222` | `0x444444` | `#08293a` |
| Pino/test pad | `0x6c5b1f` | `0xd6c68d` | `#f2c84b` (amarelo JCID) |
| Pino selecionado | `0x8888ff` | `0x8888ff` | `#8888ff` (`RATSNEST`) |
| Mesma rede | `0x9999ff` | `0x9999ff` | `#9999ff` (`NET_HIGHLIGHT`) |
| Preenchimento de componente | `0x111111` | `0xffffff77` | não aplicado; pads e rastos são desenhados diretamente |

Decisão: os amarelos/ciano do substrato seguem a captura real do JCID; as cores de seleção e rede seguem o OpenBoardView porque são perceptualmente distintas do amarelo dos pads.

## Algoritmos detectados

- **Preenchimento do substrato:** `BoardView::OutlineGenFillDraw` (`BoardView.cpp:1910`) varre linhas horizontais com passo de `3 / scale` unidades de mundo, calcula interseções com todos os segmentos do contorno, ordena pelo eixo X, remove duplicatas e desenha pares de interseção com espessura de 3px. Implementado em `BoardCanvas._paint_board_fill`.
- **Pads:** `BoardView.cpp:2259–2389` escolhe cor por estado: selecionado, test pad, terra, mesma rede; desenha círculo ou retângulo conforme a geometria. Implementado em `BoardCanvas._paint_geometry` e `_paint_overlays`, com retângulos para pads e círculos para vias.
- **Destaque de rede:** `pinSameNetFillColor` / `pinSelectedFillColor` colorem todos os pinos da rede e as conexões. Implementado redesenhando rastos e vias da rede por cima do pixmap cache, mais linhas tracejadas entre os pads.
- **Cache de desenho:** o OBV usa canais e `ImDrawList`; o MCI usa um `QPixmap` cacheado da geometria e uma camada leve de seleção/overlay por cima.

## Interação corrigida

- Botão esquerdo pressionado + movimento = pan; soltura limpa `_press_position` e `_dragged` e não dispara seleção.
- Botão direito e meio também limpam `_panning` na soltura; `leaveEvent` limpa todo estado quando o cursor sai do canvas. Isso elimina o movimento contínuo após soltar o botão.
- Roda = zoom no ponto do cursor; `F` = ajustar; `L` = rótulos; `G` = grade (desligada por padrão).
