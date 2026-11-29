# Método de engenharia reversa

- **Evidência:** cópia integral da instalação em `_re\original\`, com `SHA256SUMS.txt` de 266 arquivos. A instalação original não foi modificada.
- **Triagem estática:** PE do `JCI Drawing.exe` identificado como Qt6 C++ nativo, com QtWebEngine, QML compilado em recursos Qt, libusb/libimobiledevice e camada Java em `jcf\`. Ghidra 12.2 instalado em `_re\tools\ghidra` com JDK Temurin 25 em `_re\tools\jdk25`; a análise usa o `analyzeHeadless` nativo porque o bridge do CLI externo é incompatível com a API 12.2.
- **Recursos:** extração da árvore QResource embutida, descompactação zlib dos logs `lan\*.log` e `jcf\*.log`, descompactação dos `.jar`, leitura de `.jcvf/.jmps/.jmsg/.jmpf`, JSON e planilhas `.xlsx`. Resultados em `_re\extracted\`.
- **Dynamicamente:** o app original foi deixado aberto pelo operador; árvore UI Automation, screenshots e strings da memória do processo em `_re\ui\`.
- **Formato de board:** os 99 arquivos `.pcb` começam com `XZZPCB V1.0`; o parser é validado contra todo o acervo e cruzado com o comportamento do OpenBoardView. Especificação em `docs\PCB_FORMAT.md`.
- **Verificação final:** `python tools\verify_clone.py` confere hashes, contagem de boards, decodificação e presença do executável.
