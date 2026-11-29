# Mapa de funções — JCI Drawing → MCI Drawing

A coluna original vem dos recursos extraídos da instalação e da observação do app em execução. A coluna clone é o que o executável entregue implementa.

| Função no original | Evidência | Clone MCI |
|---|---|---|
| Abrir e exibir board view `.pcb` | 99 arquivos `XZZPCB V1.0` embutidos no bundle: blocos tipados, DES-ECB `0xDCFC12AC00000000` nos blocos 0x07, tabela de redes e contorno da camada 28 | `parse_board` + `BoardCanvas` com geometria real e paleta JCID: fundo azul-petróleo, pads amarelos quadrados, rastos ciano/azul, vias e contorno; rótulos desligados por padrão |
| Navegação do board (zoom central, zoom em ponto fixo, pan, adaptação de tamanho) | IDs `IDS_ZOOM_CENTER`, `IDS_ZOOM_FIXED_POINT`, `IDS_PCB_SIZE_ADAPTATION` | roda com zoom no cursor, arraste, botão do meio, `F`, `+`/`-`, `Ctrl+0` |
| Tela dividida do esquemático | ID `IDS_SCHEMATIC_SPLIT_SCREEN` | `Ctrl+Shift+S` mostra segundo canvas sincronizado |
| Ferramentas seta, mão, mira e caneta | barra de ferramentas observada na UI | grupo exclusivo de modos no canvas; caneta desenha anotações |
| Notas do usuário | funcionalidade observada no app original | aba "Notas" no inspetor, salva automaticamente por board |
| Seleção de pads e componentes e visualização de ligações | tabelas de pinos nos `.jmpf` e rede por `net_index` | clique simples/ctrl realça todos os pads da mesma rede, desenha conexões em tracejado e mostra pino/componente/rede/coordenadas no inspetor |
| Busca por componente, pino e rede / busca no esquemático | IDs `IDS_FIND_IN_SCHEMATIC_DIAGRAM` e nomes de redes nos changelogs | `Ctrl+F`, painel inferior, realce no canvas e lista de resultados |
| Camadas, grade e rótulos | registros de camada nos `.pcb` | diálogo de camadas, `G` e `L` |
| Medição de distância | ferramenta de medida do viewer | clique direito em dois pontos, `Esc` limpa |
| Exportação de dados | formatos `.jmps`/`.jmsg` | exportação JSON do board carregado |
| Catálogo hierárquico de dispositivos | `JCID_D11_offical_standard.json` | árvore "Dispositivos e arquivos" com agrupamento por modelo |
| Boards iPhone 17/18 | 17 anexos `.pcb` confirmados em fontes públicas, todos atrás de conta/assinatura; varredura em `_re\new_boards\ORIGINS.md` | não incluídos: nenhum binário `XZZPCB` público; nenhum board fabricado |
| Esquemáticos / PDF | QtWebEngine + SumatraPDF no pacote; 43 PDFs públicos baixados e validados | aba "Esquemático / PDF" com lista embutida e `QPdfDocument`; origens em `MCI Drawing\schematics\ORIGINS.md` |
| Comandos de voz | 16 planilhas `.xlsx` em `downdata\voiceEntries`, extraídas para 16 TSV com CN/EN/RU | paleta com 331 comandos únicos em inglês e síntese de fala via Qt TextToSpeech |
| Programadores e hardware | `jcf\*.jar`, `CH341SER.exe`, libusb/libimobiledevice | aba Ferramentas: enumeração de portas, console serial TX/RX em hex |
| Changelogs EN / CN simplificado / TR chinês tradicional | `lan\*.log` e `jcf\jcPcb*.log` descomprimidos em `_re\extracted\logs\` | textos carregados e disponíveis para busca no app; 442 identificadores QResource em `reference\resource_names.txt` |
| Diagramas de falha | `*.jmpf`, `*.jmps`, `*.jmsg` | arquivos clonados integralmente; integração documentada nas notas de RE |
| Login / VIP / acesso / update | `localVer.dat`, `QtClient.exe`, `JCI Drawing Update.exe` | removidos — nenhuma verificação de conta ou atualização |

O inventário completo de strings e rótulos está em `_re\extracted\INVENTARIO.md` e a especificação do formato em `docs\PCB_FORMAT.md`.
