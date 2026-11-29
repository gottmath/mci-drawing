# Compatibilidade macOS

O código é multiplataforma: Qt/PySide6, `pathlib`, `QSettings` e leitura de arquivos não usam APIs Windows. A única chamada específica de desktop (`open_boards_folder`) agora branches por `sys.platform`: `open` no macOS, `xdg-open` no Linux e `os.startfile` no Windows.

## Build

PyInstaller **não** produz um binário Mach-O a partir do Windows. O build macOS deve rodar em um Mac:

```bash
cd "caminho/para/mic drawing"
bash tools/build_macos.sh
```

Saída: `dist_macos/MCI Drawing.app`, com os 99 boards, cache, ícones, voz e dados clonados dentro do bundle.

## Diferenças do pacote Windows

- Windows: `MCI Drawing.exe` único, com todos os recursos extraídos para `_MEIPASS` em memória/temp.
- macOS: `.app` com a mesma árvore de recursos, porque é o formato nativo de aplicativo.

## Verificação no Mac

1. Abrir `MCI Drawing.app`.
2. Confirmar que a árvore "Board files" lista os 99 boards sem pasta externa.
3. Abrir um board e verificar fundo preenchido, pads amarelos e destaque de rede lavanda.
