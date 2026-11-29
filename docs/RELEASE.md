# Release — MCI Drawing 1.0.0

O binário publicado em `https://github.com/gottmath/mci-drawing/releases` é um arquivo único. Baixar o repositório não é necessário para executar o aplicativo.

## Como executar

1. Baixe `MCI Drawing.exe` na release.
2. Coloque o arquivo em qualquer pasta.
3. Execute com duplo clique.

Não instala, não pede login, não consulta servidor do fabricante e não exige a pasta `MCI Drawing\` nem os arquivos `.pcb` soltos ao lado.

## Conteúdo embutido

- Runtime PySide6/Qt e módulos Pdf, SerialPort e TextToSpeech.
- 99 boards `.pcb` do acervo iPhone 8–16/SE2/SE3.
- 43 esquemáticos PDF (105,8 MB), com URL, tamanho e SHA-256 em `schematics\ORIGINS.md`.
- Cache de parsing gzip dos 99 boards.
- Ícones QResource, tabelas de voz e dados clonados do JCI.

## Restrições documentadas

- Windows 10/11 x86_64. Não é binário macOS nem Linux; esses builds saem em outra rodada.
- O executável tem ~182 MB e usa extração temporária em `_MEI*` na primeira execução; o primeiro launch pode levar alguns segundos a mais.
- Boards posteriores ao iPhone 16 não estão incluídos: nenhum binário `XZZPCB` público foi localizado. Evidência em `_re\new_boards\ORIGINS.md`.
- A renderização é nativa Qt com geometria real dos blocos do `.pcb` e paleta calibrada contra o JCID/OpenBoardView; não é uma cópia byte a byte do binário C++ original.

## Verificação feita

Cópia isolada do `.exe` em pasta vazia, sem o repositório: janela `MCI Drawing 1.0.0` aberta, árvore com 99 boards e renderização funcional.
