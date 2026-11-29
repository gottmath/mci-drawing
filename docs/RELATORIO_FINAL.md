# Relatório final — MCI Drawing

## Entrega

- **Aplicativo nativo Windows:** `MCI Drawing.exe` na raiz, executável único com runtime, 99 boards e cache gzip embutidos. `MCI Drawing\` mantém os dados-fonte apenas para auditoria. Cache reduzido de 428,7 MB para 39,1 MB, leitura de board em ~26 ms. Builds das três plataformas em `docs\BUILDS.md`.
- **Pasta portátil:** `MCI Drawing\` — 902 arquivos, ~401,7 MB.
- **Árvore de trabalho:** `C:\Users\mateos\Desktop\mic drawing\`.

## Verificação

`python tools\verify_clone.py` → `VERIFICACAO_OK`:

- 324 arquivos de dados copiados e conferidos por SHA-256 contra a instalação original.
- 99 boards `.pcb` presentes, com hash idêntico ao acervo `cu\boardfiles`. Modelos 17/18 não têm binário público — varredura e 17 anexos bloqueados documentados em `_re\new_boards\ORIGINS.md`.
- 99/99 boards decodificados pelo parser XZZPCB (pads, componentes, redes, camadas e metadados).
- Executável presente e aberto com board de teste: janela `MCI Drawing — <board>.pcb`, com renderização dos pads e rastos. Aberto pela árvore interna, o inspetor confirma o caminho `MCI Drawing\_internal\boardfiles\<board>.pcb` — os boards vêm de dentro do bundle, não de pasta externa.

## Engenharia reversa

- Ghidra 12.2 + JDK Temurin 25: projetos `_re\ghidra_project\MCI_RE_FINAL` (análise profunda até decompilação e tipos C++) e `MCI_RE_EXPORT` (exportação). Inventário em `_re\ghidra_export.txt`: 18.564 linhas, 14.698 funções, 3.835 strings e 14 símbolos Qt relacionados a zoom, PDF, árvore e clipboard; script em `_re\tools\ghidra_scripts\ExportMciInfo.java`.
- 1006 artefatos extraídos em `_re\extracted\`: 442 nomes QResource, 331 PNG, 90 SVG, 7 changelogs descomprimidos, 16 TSV de comandos de voz, 41 blocos de dados e 8 JARs criptografados.
- UI dinâmica: 11 screenshots e hierarquias UIA/Win32 em `_re\ui\`; funções confirmadas (zoom central/ponto fixo, split screen, busca no esquemático, adaptação de tamanho, notas, ferramentas seta/mão/mira/caneta).
- Formato `.pcb`: header `XZZPCB V1.0`, blocos tipados, DES-ECB `0xDCFC12AC00000000` nos blocos 0x07, tabela de redes e contorno da camada 28. Especificação em `docs\PCB_FORMAT.md`.

## Funções no clone

Visualizador de boards com geometria real do XZZPCB e paleta calibrada contra a tela do JCID (fundo azul-petróleo escuro, pads amarelos quadrados e rastos ciano/azul). O preenchimento do substrato usa o algoritmo de scanlines do OpenBoardView (`OutlineGenFillDraw`), adaptado ao cache Qt. Rastos e vias da rede selecionada são redesenhados por cima do cache, com ligações tracejadas entre pads. Pan com botão esquerdo, zoom com roda, medida, camadas, anotações e tela dividida; grade e rótulos desligados por padrão para reduzir ruído. Busca, inspetor com notas, árvore de dispositivos, PDF, console serial, 331 comandos de voz e changelogs. Os 99 boards e o cache de parsing são embutidos no bundle. Board de 31.797 rastos abre em ~2,5s e pinta em ~6ms/quadro.

Sem login, sem conta, sem VIP, sem verificação de acesso, sem atualização automática e sem chamadas aos domínios do fabricante.

## Exceções

Registradas em `docs\EXCECOES.md`: o binário C++/Qt original não é reproduzível byte a byte sem código-fonte; o runtime Qt é o do PySide6; os blobs criptografados de programadores foram preservados, mas o protocolo proprietário não foi reimplementado. Todos os dados e boards são idênticos byte a byte.

## Correcoes finais de interacao

Pan com botao esquerdo, direito e meio e limpo na soltura e no leaveEvent; teste programatico confirma offset estavel apos release. Cores de rede seguem o OpenBoardView: pinSameNet #9999ff e pinSelected #8888ff, contrastando com os pads amarelos. Detalhes em docs/OPENBOARDVIEW_RENDER.md.
