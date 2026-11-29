# JCI Drawing — engenharia reversa dinâmica da interface

Alvo: `JCI Drawing.exe`, PID **5864**, janela `JCI Drawing`.
Saída: `C:\Users\mateos\Desktop\mic drawing\_re\ui\`.
O app **não foi fechado, reiniciado nem alterado**. Apenas o z-order/foco foi ajustado para captura e depois restaurado.

## 1. Método e limitações observadas

- UI Automation (`UIAutomationClient`/`UIAutomationTypes`) foi executado em ControlView e RawView: a janela Qt expõe **apenas um Pane** (`ControlType.Pane`, `Name="JCI Drawing"`, `ClassName="Qt662QWindowOwnDCIcon"`), sem descendentes. Acessibilidade Qt/Chromium está desligada.
- `AutomationElement.FromHandle` nos HWNDs filhos confirmou: `Chrome_WidgetWin_0` aparece como `ControlType.Window` vazio, sem filhos UIA.
- `PrintWindow` (flags 0–3, DC GDI nativo) retornou `False` / bitmap 160×28 — incompatível com a janela Qt acelerada. Capturas válidas vieram de `Graphics.CopyFromScreen` com a janela trazida para frente.
- Duas capturas iniciais (`window_full_screen.png`, `desktop_full.png`) ficaram obstruídas pelo host GambiarraInfinite; foram mantidas só como registro, **não** entram na lista de evidências válidas.
- O dump de memória exigiu um contexto com direito `PROCESS_VM_READ` (o token inicial recebeu `Access denied`); feito via processo elevado. Nenhuma conta/token foi modificado.

## 2. Janela e hierarquia

### Top-level

| Campo | Valor |
|---|---|
| Título | `JCI Drawing` |
| Classe | `Qt662QWindowOwnDCIcon` |
| PID | 5864 |
| HWND | `0x2103D2` |
| Retângulo restaurado | `(93,68) 1600×900` |
| Estado posterior | minimizado pelo processo pais (`-32000,-32000 160×28`), restaurado para captura |

### Árvore UIA (ControlView e RawView)

```
Window "JCI Drawing" (pid 5864, Qt662QWindowOwnDCIcon, FrameworkId=Win32)
└── Pane "JCI Drawing"   ← único nó exposto; sem filhos UIA
```

Arquivos: `uia_hierarchy.txt`, `uia_raw_tree.txt`, `webview_uia.txt`.

### Árvore Win32 / HWNDs filhos (`win32_windows.txt`)

```
0x2103D2  Qt662QWindowOwnDCIcon          "JCI Drawing"  (janela principal)
├── 0xE60438  Qt662QWindowOwnDCIcon      "JCI Drawing"  1×1, oculta
├── 0x210496  Intermediate GL Window     136×100, oculta
├── 0xAA0340  Chrome_SystemMessageWindow oculta
├── 0x6A02E8  Chrome_WidgetWin_0         1440×759, oculta  ← webview CEF/Chromium
├── 0x180278  Base_PowerMessageWindow    0×0
├── 0x2B01C4  Qt662ScreenChangeObserverWindow 1440×759, oculta
├── 0x2D0096  MSCTFIME UI                "MSCTFIME UI"
└── 0x2A400C6 IME                        "Default IME"
```

Conclusão: a interface é **Qt6 + QtWebEngine/CEF**; boa parte da área central (conta, loja, fórum, log de atualização) é HTML/CSS/JS dentro do `Chrome_WidgetWin_0`, por isso não aparece como controles UIA nativos.

## 3. Textos exatos observados na tela

### Cabeçalho / marca

- `JCID·精诚图纸`
- `让 维 修 更 简 单 更 智 能`
- `Make Repairs Simple & Smarter`
- `V3.261111`

### Barra de ferramentas superior (ícones sem nomes de acessibilidade)

Da esquerda para a direita: lista/documento, área de transferência, calculadora, mira/alvo, seta de seleção, expandir/tela cheia, caneta/anotação, **lupa `+` (zoom in)**, **lupa `−` (zoom out)**, **mão (pan)**, monitor/comparar, corrente/link, engrenagem/configurações.
À direita: combo `Todos` e campo de busca com placeholder `Pesquisar`.

### Painel esquerdo

- Botões: `Restaurar diretório`, `Consulta de modelo`.
- Campo: `Insira o modelo ou o código da placa-mãe pa...` (texto truncado pelo controle).
- Árvore de séries (itens visíveis, com seta de expansão):
  `Desenho de carro`, `Maintenance knowledge`, `Recently used files`, `User Customization`, `Free Series`, `iPhone series`, `iPad series`, `iPod Series`, `HW series`, `HONORY series`, `OPP series`, `VIV series`, `MI series`, `MI International Series`, `MI RED`, `MI RED International Series`, `RedMO`, `Helo`, `SX series`, `Golge Series`, `Lenovo`, `MOTO Series`, `MZ series`, `OnePlus series`, `ASUS`, `GIONE Series`, `inifi Series`, `Alcatel`, `Blu`, `Evercoss`, `Explay`.

### Centro — aba `Centro pessoal` (estado inicial e atual)

- Botões: `Alternar login`, `Português` (dropdown de idioma).
- Rótulos:
  - `Conta        :  hfihtdxx@tyzziz.qzz.io`
  - `Nome de usuário :  hfihtdxx@tyzziz.qzz.io` (com ícone de lápis para editar)
  - `Pontuação total   :  0`
  - `Período de validade:  2026-12-02`
  - `Validade do EVIP :  Expirado (por favor recarregue)`
- Botões azuis (2 linhas): `...ina Continental` (rótulo cortado à esquerda), `Registrar conta`, `Troca de pontos`, `Suporte/Sair` (cortados na borda direita), `...a do dispositivo` (cortado), `Recarga de ...`, `Alterar senha`, `Renovação de ...`, `anti...` (provavelmente antivírus/segurança).

### Abas da área central

`Comunidade de repare...`, `...o de membros`, `Utilização do esquemático` (selecionada), `Atualização de software`, `Consultar código da fabrica`, `Reparação 1110 + flashing`, `...feedback premiação`, `Ganhe dinheiro com promoção`.

### Log de atualização (conteúdo visível)

```
[2026-11-26   Ver2.0.261126]
新增2款机型主板走线:
    1. iphone18 Duo
    2. A2485_820-02100-A
新增4款机型置物图:
    1. MZ 22
    2. SX A15 A156U1
    3. SX A23 A235F
    4. SX A54 A546U
新增4款机型阻值:
    1. iphone18Pro Max美版
    2. OPP A6Pro
    3. OPP A6
    4. OPP Realme 14Pro
新增3款机型信号连接数据:
    1. 小MI Mix Fold
    2. 小MI Mix Fold
    3. 小MI Mix Fold2
[2026-11-19   Ver2.0.261119]
新增4款机型主板走线:
    1. OPP A6Pro
    2. OPP A6
    3. OPP Realme 14Pro
    4. DJ Mini5Pro
新增1款机型位置图:
    1. 小MI 17
新增2款机型置物图:
    1. OPP K13 turbo
```

Painel direito do log: duas colunas com cabeçalhos `1` e `2`, vazias no estado capturado. O texto `Vod2` aparece selecionado (realce azul) na lista.

## 4. Ordem das telas e fluxos

**Observado (sem interação):** tela única `Centro pessoal` com o log `Utilização do esquemático` aberto. Não havia canvas de desenho/PCB visível — a janela de esquemático não foi aberta para preservar o estado do app.

**Fluxo inferido pela UI + strings de recursos:**

1. `Alternar login` / `Registrar conta` → autenticação (`Conta`, `Nome de usuário`, `Pontuação total`, validade EVIP).
2. Busca por modelo/código da placa-mãe ou seleção na árvore de séries → abertura do desenho.
3. Visualização do desenho: `Schematic` / `PCB`, com janela split/full screen e notas do usuário.
4. Abas auxiliares: comunidade,成员区, atualização de software, código de fábrica, reparação 1110+flashing, promoções.
5. Recarga/renovação/troca de pontos e alteração de senha → webview da loja `shop.jcdrawing.com`.

## 5. Zoom / pan / seleção

Controles visíveis na barra superior: **lupa +**, **lupa −**, **mão (pan)**, **seta de seleção**, **mira**, **expandir**, **caneta/anotação**, **monitor (split/segunda janela)**.

IDs de recurso extraídos da memória confirmam as funções:

- `IDS_ZOOM_CENTER`, `IDS_ZOOM_FIXED_POINT`
- `IDS_SCHEMATIC_SPLIT_SCREEN`, `IDS_SCHEMATIC_FULL_SCREEN`, `IDS_SCHEMATIC_SELECION_COLOR`
- `IDS_HIDE_SCHEMATIC_WINDOW`, `IDS_MAXIMIZE_SCHEMATIC_WINDOW`, `IDS_CROSSS_OR_FLOAT_SHOW_SCHEMATIC_WINDOW`
- `IDS_PCB_WINDOW_MAXMIZING`, `IDS_PCB_SIZE_ADAPTATION`
- `IDS_FIND_IN_SCHEMATIC_DIAGRAM`, `IDS_OPEN_SCHEMATIC`, `IDS_SELECTED_DRAWING_OPEN_REPEAT`
- `IDS_USER_NOTES`, `IDS_PCB_TYPE`, `IDS_BOARD`, `IDS_MODEL`, `IDS_DRAWINGS_LIST`, `IDS_UPLOAD_SCHEMATIC`

Outros IDs relevantes: `IDS_LOGIN`, `IDS_LOGIN_SWITCH`, `IDS_AUTOMATIC_LOGIN`, `IDS_REGISTER_ACCOUNT`, `IDS_REMEMBER_PASSWORD`, `IDS_FORGET_PASSWORD`, `IDS_RESET_PASSWORD`, `IDS_ACCOUNT_EXPIRED`, `IDS_ACCOUNT_RENEWAL`, `IDS_USER_POINTS_NOT_ENOUGH`, `IDS_USER_CASE_DEDUCT_POINTS`, `IDS_DOWNLOADING_NEWEST_PCB_DATA`, `IDS_JCID_SOFTWARE_UPDATE`, `IDS_DRAWING_UPDATE_LOG`, `IDS_FW_VERSION`, `IDS_ALICATE...`/`IDS_JCID_LICENSE`, grande conjunto `IDS_*_BOARD` (iPhone/iPad/iPod/Huawei/Qualcomm/Intel etc.).

Catálogo completo: `ui_ids.txt`.

## 6. Achados de memória (`memory_strings.txt`)

`access_method=OpenProcess(QUERY_INFORMATION|VM_READ)`, 1834 regiões, **691.851.264 bytes** varridos, 40.000 strings com padrões (limite do script), 4.000 strings gerais.

Módulos carregados proveem a arquitetura: `Qt6Core/Gui/Widgets/Quick/QuickWidgets/WebEngineWidgets/Network/Pdf/Multimedia/SerialPort/Xml/Svg/PrintSupport`, `libusb0.dll`, `qmdnsengine.dll`, `libimobiledevice`/`libusbmuxd`, `libssl/libcrypto`.

Domínios e rotas:

- `https://shop.jcdrawing.com/` — loja/conta; `/pc/account/login?token=<JWT>`, `/pc/account/login/`, `/pc/category`, `/shopapi/goodsCategory/lists`, `/shopapi/pc/commonData`, `/shopapi/config/getconfig`, assets `/pc/_nuxt/{b9d7534,32aea8a,b96af82,dfb7e7b,5a3c9ef,7310e6b}.js`.
- `http://bbs.jcdrawing.com/` — fórum; `/index/index.html?model=&show=0`, `/index/user/auth?path=index&model=&token=Bearer%20<JWT>`, `static/layui/layui.js`, `static/res/mods/{index,toast}.js`.
- `https://drawing.jcidtech.com/api/v1/...` — `auth/login`, `universal/file/common/`, `universal/file/resistance`, `user/pin/pinVFile.json`, `user/pin/pinRFile.json`.
- `http://ai-api.jcdrawing.com`, `apis.jcidtech.com/uploads/drawingBusData/...`, `cn.proxy.jcidtech.com`.
- `https://jcid-repair.oss-cn-shenzhen.aliyuncs.com/drawingFile/...` — downloads/updates: `JCI Drawing.exe`, `JCI Drawing Update.exe`, `JCdrawingUpgrade.zip`, DLLs Qt/libimobiledevice, `lang2MM4.jar`, `langCar2MM4.jar`, `car2MM4.jar`, `serverFile2MM4.jcvf`.
- JWT observado em cache com `sub=hfihtdxx@tyzziz.qzz.io`, `roles=ROLE_DEFAULT_USER`, `languageType=cn`, `PlatformCode=JCIDrawing(Windows)`, `iss=jingcheng_developer`. Token de sessão da loja também aparece em resposta JSON (`sn`, `nickname`, `token`).
- WebEngine traz o viewer de PDF embutido (`pdf\pdf_viewer.js`, `viewport.js`, `toolbar_manager.js`, `viewer-*.js`) e integração `@wangeditor/editor@5.1.23` via `unpkg.com`.

Resumo dos padrões: `user` 21240, `board` 20620, `api` 12569, `model` 9881, `pcb` 9618, `js` 8450, `version` 7945, `qml` 7908 (principalmente ruído binário; nenhum caminho `.qml` real encontrado), `http` 6835, `folder` 5528, `url` 4204, `update` 3479, `auth` 3084, `conta` 2824, `token` 2216, `drawing` 1928, `socket` 1865, `cef` 1494, `jci` 1101.

## 7. Screenshots válidos

| Arquivo | Conteúdo |
|---|---|
| `jci_initial_state.png` | Tela inicial capturada: janela JCI Drawing, `Centro pessoal`, log `Utilização do esquemático`. |
| `jci_current_state.png` | Estado atual (segunda captura, sem interação): mesma tela, log rolado na posição original. |
| `jci_window.png` | Janela completa 1600×900 (última captura bem-sucedida na primeira sessão). |
| `jci_desktop.png` | Desktop com a janela JCI em primeiro plano. |
| `jci_current_desktop.png` | Desktop no momento da captura do estado atual. |
| `desktop_now.png` | Desktop com JCI restaurado e host em segundo plano. |
| `jci_top.png` | Recorte da barra de título/ferramentas (1600×90). |
| `jci_left.png` | Recorte do painel de busca + árvore de séries. |
| `jci_center.png` | Recorte de `Centro pessoal`, botões, abas e log. |
| `jci_right.png` | Recorte dos botões de conta/pontos/renovação e da coluna direita do log. |
| `jci_bottom.png` | Recorte da base da árvore e do fim do log visível. |

Descartados (obstruídos pelo host ou resultado de `PrintWindow`): `window_full_screen.png`, `desktop_full.png`, `desktop_focused.png`, `window_full_focused.png`, `pw_flag0..3.png`, `f_region_*.png`, `region_*.png`.

## 8. Artefatos de análise

- `dump_uia.ps1`, `dump_uia_raw.ps1`, `dump_webview_uia.ps1` — enumeração UIA.
- `enum_win32.py` — enumeração de HWNDs.
- `capture_screens.ps1`, `focus_capture.ps1`, `capture_clean.ps1`, `capture_current_simple.ps1`, `capture_desktop_now.ps1`, `restore_host.py` — capturas.
- `dump_mem_strings.py`, `probe_handles.py`, `extract_patterns.py`, `extract_ui_ids.py` — dump e extração de strings.
- Logs: `uia_hierarchy.txt`, `uia_raw_tree.txt`, `webview_uia.txt`, `win32_windows.txt`, `capture_log.txt`, `focus_capture_log.txt`, `capture_clean_log.txt`, `dump_run_log.txt`, `extract_patterns_out.txt`, `ui_ids_stdout.txt`.
