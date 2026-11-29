# Builds — Windows, macOS e Linux

Todos os builds usam o mesmo código-fonte, os mesmos 99 boards e o cache gzip preparado por `tools/prepare_bundle.py` (428,7 MB → 39,1 MB).

| Plataforma | Comando | Saída | Estado |
|---|---|---|---|
| Windows | `python tools\build_exe.py` | `MCI Drawing.exe` na raiz, onefile | executado e validado |
| macOS | `bash tools/build_macos.sh` em um Mac | `dist_macos/MCI Drawing.app` | script pronto; não executado neste host Windows |
| Linux | `bash tools/build_linux.sh` em Linux x86_64 | `MCI Drawing` na raiz, onefile ELF | script pronto; não executado neste host Windows |

## Por que macOS e Linux não foram compilados aqui

PyInstaller gera binários nativos: não existe cross-compilação de Mach-O ou ELF a partir do Windows. Este host tem `wsl.exe`, mas nenhuma distro instalada, e não há macOS. Os scripts terminam a tarefa no sistema-alvo sem alterar código.

## Detalhes comuns

- Separador de `--add-data`: `;` no Windows, `:` em macOS/Linux.
- Módulos explícitos: `PySide6.QtPdf`, `QtPdfWidgets`, `QtSerialPort`, `QtTextToSpeech`.
- Pastas embutidas: `boardfiles`, `cache` (gzip), `icons`, `voice`, `reference`, `schematics` (43 PDFs), `downdata`, `jcf`, `lan`, `temporary`.
- Caminhos em runtime resolvem `_MEIPASS` (onefile), `_internal` (onedir) ou a árvore-fonte, sem depender de pasta externa.

## Verificação

```bash
python tools/verify_all.py
```

Valida compile, imports, 99 boards, 99 caches gzip, presença dos scripts de build e do executável Windows.
