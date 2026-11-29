# Exceções documentadas do clone

Todo dado do original que pode ser copiado foi copiado byte a byte e verificado em `MCI Drawing\MANIFEST_SHA256.csv`. Os pontos abaixo não são idênticos em nível de bytes e registram o equivalente entregue.

1. **`JCI Drawing.exe` (51.931.136 bytes)** — binário C++/Qt6 compilado, sem código-fonte disponível. O clone é uma reimplementação nativa em Python/Qt (`MCI Drawing.exe`), com as mesmas entradas de dados, os mesmos formatos de arquivo e as interações mapeadas. O hash do binário original não é reproduzível sem o toolchain e o código-fonte originais.
2. **Runtime Qt e WebEngine** — o original distribui Qt6 6.8.x e QtWebEngine próprios; o clone usa PySide6 6.12 com QtWebEngine/Pdf/SerialPort/TextToSpeech equivalentes. Os arquivos originais de runtime foram copiados para `MCI Drawing\` como referência, mas não são carregados pelo executável do clone.
3. **Canal de atualização e licenciamento** — `JCI Drawing Update.exe`, `QtClient.exe`, `serverFile2MM4.jcvf`, `localVer.dat` e verificações de login/VIP/acesso foram preservados apenas como dados clonados; nenhuma rotina do clone os executa.
4. **Identificadores de hardware** — nomes como `JCID_CD01.bin`, `JCID_iBooter.bin` e `JC_M_V1SE.bin` permanecem com grafia original porque são IDs de aparelhos/programadores, não o nome comercial do produto. Toda string voltada ao usuário usa MCI Drawing.
5. **Boards posteriores ao iPhone 16** — varredura pública documentada em `_re\new_boards\ORIGINS.md`: 14 fontes consultadas, 17 anexos `.pcb` confirmados no Badcaps (IDs `3941851–3941869`) e nenhum binário servido por HTTP sem conta, assinatura ou aplicativo proprietário. O espelho ApplIntrnl para na pasta `iPhone16_16Plus`. Resultado: **0 arquivos válidos**, nenhum board fabricado ou substituído; os 99 arquivos disponíveis foram clonados integralmente. Único artefato obtido: PNG de layout anotado do iPhone 17 Pro Max em `_re\new_boards\outros\`, sem conversão.

6. **Protocolo dos programadores JCID** — os 8 `.jar`, `.jcvf`, `.jmps`, `.jmsg`, `.jmpf` e o `device_temporary_config.xml` usam AES/QAESEncryption com entropia ~7,99; chaves derivadas do próprio binário não abriram os blobs. O clone entrega enumeração de portas e console serial TX/RX funcional em `Ferramentas`, e preserva todos os blobs originais byte a byte em `jcf\`. O protocolo de programação proprietário não é reimplementado porque não é recuperável dos dados disponíveis sem a chave.

7. **Binário macOS** — PyInstaller não cross-compila Mach-O a partir do Windows. O código é multiplataforma e `tools\build_macos.sh` gera `MCI Drawing.app` quando executado em um Mac; detalhes em `docs\MACOS.md`.

Cada item foi revisado contra o inventário de funções gerado pela RE.
