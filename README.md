# MCI Drawing

Clone nativo do JCI Drawing 1.0.0.0. Desktop Windows e macOS, sem login, sem conta, sem VIP e sem atualização automática.

## Executar

- Baixe `MCI Drawing.exe` em `https://github.com/gottmath/mci-drawing/releases` e execute em qualquer pasta: arquivo único, sem depender do repositório. Restrições em `docs\RELEASE.md`. No macOS, rode `bash tools/build_macos.sh` em um Mac para gerar `dist_macos/MCI Drawing.app`.

- Se preferir rodar do código: `python src\mci_drawing\main.py` (requer PySide6 6.12).

## Estrutura

- `MCI Drawing.exe` — executável único com 99 boards, cache, ícones e dados embutidos. `MCI Drawing\` mantém os arquivos-fonte dos dados para auditoria; o app não depende dessa pasta.
- `MCI Drawing\MANIFEST_SHA256.csv` — hash SHA-256 de cada arquivo copiado, com o caminho de origem.
- `_re\original\` — cópia íntegra da instalação original usada como evidência de RE.
- `_re\extracted\`, `_re\ui\`, `_re\pcb_*` — resultados da engenharia reversa.
- `src\mci_drawing\` — código-fonte do app (Qt/PySide6).
- `tools\clone_assets.py` — recopia e verifica os dados clonados byte a byte.
- `tools\build_exe.py` — gera o executável e o mescla na pasta portátil.
- `docs\` — formatos, inventário de funções e exceções do clone.

## Funções

Abra um `.pcb` pela árvore de dispositivos, por arrastar e soltar ou por `Ctrl+O`. O canvas desenha a geometria real do arquivo — rastos de cobre por camada, pads dimensionados, vias, polígonos e contorno — com rótulos desligados por padrão para não poluir o desenho. Clicar em um pad realça todos os pads da mesma rede e desenha as ligações em tracejado. Zoom com a roda (ponto fixo), zoom central (`Ctrl+0`), pan com arraste ou botão do meio, medida com botão direito, filtro de camadas, grade, `F`, tela dividida (`Ctrl+Shift+S`) e modos seta/mão/mira/caneta. `Ctrl+F` busca componentes, pinos e redes; o inspetor mostra detalhes e notas salvas por board. Há visualizador de PDF, console serial e paleta com 331 comandos de voz.

Nenhuma ação do app exige autenticação, assinatura ou conexão com servidor.
