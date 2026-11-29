# Generates INVENTARIO.md from the extracted artifacts.
import sys, json, struct, re
from pathlib import Path
root = Path(__file__).resolve().parent
out = root / 'INVENTARIO.md'

def read_lines(p):
    return (root / p).read_text(encoding='utf-8', errors='replace').splitlines()

voice = read_lines('voice/allcmdword.tsv')       # id / CN / EN / RU / type
voice_sorted = read_lines('voice/allcmdword_sort.tsv')
resnames = read_lines('qt_resources/resource_names.txt')

L = []
w = L.append
w('# INVENTÁRIO — JCI Drawing (engenharia reversa)')
w('')
w('Alvo somente leitura: `C:\\Program Files (x86)\\JCI Drawing` — saída: `_re\\extracted\\`.')
w('')
w('## 1. O que foi extraído')
w('')
w('| Área | Arquivos | Conteúdo |')
w('|---|---:|---|')
w('| `logs/` | 7 | 6 changelogs zlib + 1 changelog de formato próprio (631 registros) |')
w('| `qt_resources/png/` | 331 | ícones PNG do QResource (324 nomes no índice) |')
w('| `qt_resources/svg/` | 90 | ícones SVG do QResource (100 nomes no índice) |')
w('| `qt_resources/jpeg/` | 401 | varredura JPEG (muitos falsos positivos; 1 JPEG real no EXE) |')
w('| `qt_resources/zlib/` | 11 | fluxos zlib decompressíveis |')
w('| `qt_resources/*.txt` | 4 | índice de nomes, nomes sem extensão, tabelas struct |')
w('| `voice/` | 17 | 16 planilhas de comandos de voz convertidas para TSV |')
w('| `data/` | 41 | JSON, XML (base64), chunks de localVer, blobs internos, strings |')
w('| `jars/` | 8 pastas + listas | diretórios criados; JARs criptografados (ver §8) |')
w('')
w('Total geral gravado: **1002 arquivos**.')
w('')
w('## 2. Rótulos de interface (EN / CN / TR)')
w('')
w('Os três arquivos de idioma em `lan/` e `jcf/` são **changelogs de versão**, não tabelas de UI:')
w('')
w('- `jcPcbEN.log` → inglês (`logs/jcPcbEN.txt`, 309.952 bytes)')
w('- `jcPcbCN.log` → chinês simplificado (`logs/jcPcbCN.txt` e variante `lan/`, 188.669 / 139.503 bytes)')
w('- `jcPcbTR.log` → **chinês tradicional** (“TR” = Traditional, não turco), `logs/jcPcbTR.txt`, 310.305 bytes')
w('- variantes `jcPcb*car.log` → changelog da linha automotiva (27–31 KB cada)')
w('- `Chinese_SimplifiedSoft.log` → formato próprio: magic `78 02 00 00` + registros `[u32 LE len][UTF-8]`; 631 linhas')
w('')
w('Rótulos de UI propriamente ditos foram recuperados de dois lugares:')
w('')
w('1. **Nomes de recursos Qt** (identificadores de widget/botão) — `qt_resources/resource_names.txt`, 442 nomes.')
w('2. **Comandos de voz multilíngues** — `voice/allcmdword.tsv` (CN / EN / RU) e `voice/allcmdword_sort.tsv` (CN / EN / slug / filtros).')
w('')
w('### Identificadores de interface mais relevantes (do índice QResource)')
w('')
w('```text')
w('contents_widget, dialog, message_box, login_dialog, microscopy_widget,')
w('main_window, system_settings, dark_mode, light_mode, body_widget, top_form,')
w('WIFI_dialog, register_dialog, projection_screen_widget, fun_area_page,')
w('right_menu, search_widget, searchbox_dropdown_icon, tabbtn_close_icon,')
w('tabbtn_allclose_icon, btnUpdate, modify_name_icon, change_name_icon,')
w('server_select_bg_icon, switchover_icon, tree_open_icon, tree_close_icon,')
w('left_top_border_icon, right_bottom_border_icon, arror_border_icon,')
w('dottedline_border_icon, passwordLineEdit, passwordLabel, Carkey_, jcidkey')
w('```')
w('')
w('### Domínios funcionais nos rótulos (changelogs EN/CN/TR)')
w('')
w('```text')
w('motherboard wiring diagram / 主板走线图 / 主板走線圖')
w('physical image / 实物图 / 實物圖')
w('resistance value / 阻值 / 阻值')
w('signal chain data / 信号链数据 / 信號鏈數據')
w('location map / 位置图 / 位置圖')
w('Fault Remark / 故障备注 / 故障備註')
w('common repair data / 常用维修资料')
w('charging detection / resistance analysis / protocol analysis')
w('Apple serial number query / EagleTeam zone / total-line data')
w('```')
w('')
w('## 3. Hierarquia de dispositivos')
w('')
w('`downdata/JCID_D11_offical_standard.json` define a árvore raiz (`root`):')
w('')
w('```text')
w('root')
w('├─ iPhone Series')
w('│  └─ iPhoneX Series')
w('│     └─ iPhoneX J5800  → iPhoneX_J5800.zip')
w('└─ Customized Series')
w('   └─ Hulu IC')
w('      ├─ Hulu_J2  → Hulu_J2.zip')
w('      ├─ Hulu_J3  → Hulu_J3.zip')
w('      └─ Hulu_U1  → Hulu_U1.zip')
w('```')
w('')
w('Dispositivos de hardware suportados (nomes de firmware em `jcf/` e imagens em `downdata/img/`):')
w('')
w('```text')
w('JCID_CD01.bin       JCID_CD01       v1.26   (programador / firmware)')
w('JCID_iBooter.bin    JCID_iBooter    v1.25')
w('JCID_iBootMac.bin   JCID_iBootMac   v1.13')
w('JC_M_V1SE.bin       JC_M_V1SE       v8.20   (Linux embarcado; stty 230400)')
w('rbox.bin            JCID_RFFE               (RFFE box)')
w('JC_M_P2408_1.26.bin / JC_M_P2408_1.27.bin')
w('```')
w('')
w('Modelos com ícone em `downdata/img/` (45 PNG): BC01, BC02, BS08, D11, DP20, DT01, DT02,')
w('EH05, ES02, F3000, H310D, H312, H314, H414, H414D, HEAT, HT316, ME02, P2408,')
w('P2408S, P3208, P3208S, PF26, PM02, SP3005, T208, T320, T380, T380S, T3A, T3AS,')
w('T3B, T3BS, T400, T400D, T405, T410, T413, T420 (incl. WIFI/Ru), T420D (incl. WIFI), T425, T515.')
w('')
w('Planilhas de voz por dispositivo (`voice/`, 14 modelos): BS08, ES02, ES03, H310D, H312, H314,')
w('H414D, HT316, P3208, PM02, T320, T400, T413, T420DS — além de `allcmdword` e `allcmdword_sort`.')
w('')
w('## 4. Comandos de voz (lista completa)')
w('')
w('Colunas: **ID | Chinês | Inglês | Russo | Tipo**. Fonte: `voice/allcmdword.tsv`.')
w('')
w('| ID | CN | EN | RU | Tipo |')
w('|---:|---|---|---|---|')
for line in voice[1:]:
    parts = [c.strip() for c in line.split('\t')]
    if len(parts) < 5:
        parts += [''] * (5 - len(parts))
    # escape pipes so markdown stays intact
    parts = [p.replace('|', '\\|') for p in parts[:5]]
    w('| ' + ' | '.join(parts) + ' |')
w('')
w('Slugs de comando (`allcmdword_sort.tsv`, coluna 6) — forma canônica para paridade:')
w('')
w('```text')
w(', '.join(l.split('\t')[5].strip() for l in voice_sorted[1:] if len(l.split('\t')) > 5 and l.split('\t')[5].strip()))
w('```')
w('')
w('## 5. Funções deduzidas')
w('')
w('A partir dos changelogs, nomes de recursos, endpoints e formatos:')
w('')
w('- **Esquemas de motherboard** — visualização de wiring diagrams por modelo; adicionados continuamente (ex.: iPhxne18 Duo, A2485_820-02100-A, OPP A6/A6Pro/Realme 14 Pro, DJ Mini5Pro).')
w('- **Imagens físicas e mapas de posição** — galeria por modelo (ex.: MZ 22, SX A15 A156U1, Xiaomi 17, Red MI K90 Pro Max).')
w('- **Tabela de resistências** — valores por modelo, com medição e análise de protocolo.')
w('- **Cadeia de sinais** — dados de signal chain por modelo (Xiaomi Mix Flip/Fold/Fold2).')
w('- **Detecção de corrente /charging** — “充电检测” com análise de resistência e protocolo; download de dados de corrente.')
w('- **Consulta de número de série da Apple** — serial number query com validação e feedback de erro.')
w('- **Fault Remark / Fault Tickets** — anotações de falhas com imagem (picMD5), CRUD via API.')
w('- **Voice control (“Aisha”)** — wake word `Hello, Aisha` / `小爱小爱`; comandos para ligar/desligar fontes, estação de ar quente, estação de solda, exaustor, volume, standby, idioma, tema, atualização; comandos por dispositivo (BS08, H312, T420DS etc.).')
w('- **Conta e sistema** — login/signup, reset de senha, perfil, nick, termos, feedback, promoção, ranking/pontos, pagamentos (`trade/account/charge`), mall.')
w('- **Atualização automática** — verificação de versão por `fileName`, download via CDN `updates.cdn.jcidtech.com`.')
w('- **Área automotiva** — diagramas e peças de carro (`*car.log`, `car2MM4.jar`, `carHelp2MM4.jar`, `pinRcar.jar`).')
w('- **Área EagleTeam** — seção专项 (zone) adicionada em 2024-10.')
w('- **Integração com loja** — `shop.jcdrawing.com` com token de login; links Taobao por modelo.')
w('- **Firmware / dispositivos JCID** — flashing via USB serial (CH341SER driver incluído), loops `stty -F /dev/ttyS1 speed 230400`.')
w('')
w('## 6. URLs e endpoints')
w('')
w('```text')
urls = [
'https://api.jcidtech.com/',
'https://api.jcidtech.com/api/v1/aixun_config_file_new_controller/query',
'https://api.jcidtech.com/api/v1/aixun_option_controller/query',
'https://api.jcidtech.com/api/v1/anti_counterfeit_controller/query',
'https://api.jcidtech.com/api/v1/drawing_current_analysis_controller/add',
'https://api.jcidtech.com/api/v1/drawing_current_analysis_controller/query_list',
'https://api.jcidtech.com/api/v1/drawing_device_specs_controller/query_specs_list',
'https://api.jcidtech.com/api/v1/drawing_fault_remark_controller/add',
'https://api.jcidtech.com/api/v1/drawing_fault_remark_controller/delete',
'https://api.jcidtech.com/api/v1/drawing_fault_remark_controller/feedback_add',
'https://api.jcidtech.com/api/v1/drawing_fault_remark_controller/modify',
'https://api.jcidtech.com/api/v1/drawing_fault_remark_controller/query_list',
'https://api.jcidtech.com/api/v1/drawing_function_note_controller/add',
'https://api.jcidtech.com/api/v1/drawing_function_note_controller/query_byparams',
'https://api.jcidtech.com/api/v1/drawing_raffle_recharge_controller/query',
'https://api.jcidtech.com/api/v1/drawing_raffle_recharge_controller/recharge',
'https://api.jcidtech.com/api/v1/drawing_usage_log_controller/add',
'https://apis.jcidtech.com/api/v1/drawing_external_links_controller/taobaoUrl1..4',
'https://apis.jcidtech.com/uploads/drawingCurrentData/%1',
'https://drawing.jcidtech.com/api/v1/auth/login?username=%1&password=%2&platform=%3',
'https://drawing.jcidtech.com/api/v1/auth/password/reset',
'https://drawing.jcidtech.com/api/v1/auth/register/verify/code',
'https://drawing.jcidtech.com/api/v1/auth/resetpwd/verify/code',
'https://drawing.jcidtech.com/api/v1/auth/signup',
'https://drawing.jcidtech.com/api/v1/file/version?fileName=%1',
'https://drawing.jcidtech.com/api/v1/icar/menu?path=%1',
'https://drawing.jcidtech.com/api/v1/mall/commodity/getDrawingItemAll',
'https://drawing.jcidtech.com/api/v1/mall/commodity/list?category=%1',
'https://drawing.jcidtech.com/api/v1/mall/order/create',
'https://drawing.jcidtech.com/api/v1/trade/account/charge',
'https://drawing.jcidtech.com/api/v1/trade/integral/charge',
'https://drawing.jcidtech.com/api/v1/trade/records/list?recordType=car',
'https://drawing.jcidtech.com/api/v1/translate',
'https://drawing.jcidtech.com/api/v1/universal/file/common/%1',
'https://drawing.jcidtech.com/api/v1/user/agreement/modify',
'https://drawing.jcidtech.com/api/v1/user/behavior/report',
'https://drawing.jcidtech.com/api/v1/user/feedback/list?status=%1&platform=0/1',
'https://drawing.jcidtech.com/api/v1/user/feedback/solved/list?keyword=%1&page=%2&size=%3&platform=0/1',
'https://drawing.jcidtech.com/api/v1/user/feedback/submit',
'https://drawing.jcidtech.com/api/v1/user/nickname/modify',
'https://drawing.jcidtech.com/api/v1/user/password/modify',
'https://drawing.jcidtech.com/api/v1/user/pin/createPinRBatch',
'https://drawing.jcidtech.com/api/v1/user/pin/createPinVBatch',
'https://drawing.jcidtech.com/api/v1/user/pin/queryPinRList?createAccount=%1&accountType=%2',
'https://drawing.jcidtech.com/api/v1/user/profile',
'https://drawing.jcidtech.com/api/v1/user/promotion/info',
'https://drawing.jcidtech.com/api/v1/user/promotion/link',
'https://drawing.jcidtech.com/api/v1/user/promotion/records?index=%1&size=%2',
'https://drawing.jcidtech.com/api/v1/word/bank/list',
'https://drawing.jcidtech.com/api/v1/word/bank/query',
'https://shop.jcdrawing.com/pc/account/login?token=%1&from=jcid',
'https://updates.cdn.jcidtech.com/api/v1/drawing_updates_cdn_controller/download?filename=%1&v=',
'https://drawing.jcidtech.com%1',
'cn.proxy.jcidtech.com',
]
for u in urls: w(u)
w('```')
w('')
w('Chave de crash report presente: `crashReporterKey = f38183db44f1c6f2a7585b787dd34fc5bc3434d5`.')
w('')
w('## 7. Formatos e decodificação')
w('')
w('- **`.log` zlib**: `78 9C` + zlib → UTF-8. 6 arquivos decodificados.')
w('- **`Chinese_SimplifiedSoft.log`**: magic `78 02 00 00` + `[u32 LE length][UTF-8]`; 631 registros.')
w('- **`localVer.dat`**: magic `8C 4D 19 11` + registros `[u32 LE length][payload]`; payload 0 = JSON `{"userId": "hfihtdxx@tyzziz.qzz.io"}`, payload 1 = `23:44:30`, payload 2 = `carHelp2MM4.jar`.')
w('- **QResource (Qt6)**: tabela de nomes com `[u16 BE chars][u32 hash][UTF-16BE name]` em `0xA35CF0..0xA3EA34`; 442 nomes. Struct表格 de 24 bytes com magic 2 detectada em várias regiões.')
w('- **`.xlsx`**: lido via `zipfile` + `sharedStrings.xml` (openpyxl não instalado); 16 planilhas em TSV.')
w('- **`JCID_*.bin`**: cabeçalho `JCID` + nome/versão em ASCII padded com `FF`; firmware Linux embarcado com comandos `syscfg encode`, `stty 230400`.')
w('- **`device_temporary_config.xml`**: base64 → 26.816 bytes de blob criptografado (sem zlib/gzip).')
w('- **`.jcvf`, `.jmps`, `.jmsg`, `.jmpf`, `*.jar`**: entropia ~7.99 — criptografados (QAESEncryption está linkado no EXE).')
w('')
w('## 8. JARs e classes Java')
w('')
w('Os oito JARs em `jcf/` **não são ZIPs válidos** — estão criptografados:')
w('')
w('```text')
w('BUS2MM4.jar          76.450 B')
w('CD012MM4.jar          4.901 B')
w('MBC2MM4.jar          18.423 B')
w('carHelp2MM4.jar     411.028 B')
w('hdmq2MM4.jar          7.447 B')
w('lang2MM4.jar        800.704 B')
w('mp2MM4.jar              249 B')
w('pinR.jar            210.270 B')
w('```')
w('')
w('Testes realizados: zlib/gzip em offsets, XOR de 1 a 4 bytes derivado de `PK\\x03\\x04`,')
w('XOR com MD5/SHA1/SHA256 de nomes de arquivo, AES-128/192/256 ECB/CBC com 739 chaves candidatas')
w('extraídas do EXE (incluindo `jcidkey`, `TopSecret`, `crashReporterKey`) — nenhum produced `PK`.')
w('O EXE contém `QAESEncryption` e `QuaGzipFile`, confirmando AES + gzip no pipeline.')
w('Não há Java/javap instalado; CFR não foi baixado. Nenhuma classe Java recuperada até aqui.')
w('Nomes de JAR adicionais referenciados no EXE: `JCBDC2MM4.jar`, `car2MM4.jar`, `pinRcar.jar`, `LangCar2MM4Jar`, `Car2MM4Jar`.')
w('')
w('## 9. Mapeamento arquivo → função')
w('')
w('```text')
w('JCI Drawing.exe                 EXE Qt6 principal; contém QResource (PNG/SVG) e QAESEncryption')
w('JCI Drawing Update.exe          atualizador')
w('QtClient.exe / QtWebEngineProcess.exe / Snip.exe   componentes auxiliares')
w('Qt6*.dll                        runtime Qt6 (Widgets, Qml, Quick, WebEngine, SerialPort, TextToSpeech...)')
w('D3Dcompiler_47.dll, opengl32sw.dll   renderização')
w('libimobiledevice / libplist / libusbmuxd / libusb0 / libcrypto / libssl   suporte a iOS e USB')
w('jcf/*.jar                       módulos de modelo/dados (criptografados)')
w('jcf/serverFile2MM4.jcvf         arquivo de serviço criptografado (~620 KB)')
w('jcf/FaultRemark.jmps            banco de anotações de falhas criptografado')
w('jcf/PSpecs0..6.jmps             specs de dispositivos por faixa (criptografado)')
w('jcf/FaultTickets.jmsg           tickets de falha (criptografado)')
w('jcf/IDS_*_Duo_*.jmpf            diagrama/tipo de falha iPhxne18 Duo (19,8 MB / 55 KB)')
w('jcf/*.bin                       firmware JCID para programadores')
w('jcf/jcPcb{EN,CN,TR}{,car}.log   changelogs por idioma e linha de produto')
w('lan/Chinese_SimplifiedSoft.log  changelog chinês em formato de registros length-prefixed')
w('jcf/localVer.dat                metadata local: userId, hora, jar ativo')
w('temporary/device_temporary_config.xml  config temporária do dispositivo (base64+AES)')
w('downdata/JCID_D11_offical_standard.json  árvore de modelos padrão D11')
w('downdata/img/*.png              ícones de 45 modelos de dispositivo')
w('downdata/voiceEntries/*.xlsx    tabelas de comandos de voz por modelo')
w('downdata/JC_M_P2408/*.bin       firmware do programador P2408 v1.26/1.27')
w('translations/qt_*.qm            traduções do runtime Qt (29 idiomas)')
w('resources/*                     ICU, WebEngine PAK, V8 snapshot')
w('```')
w('')
w('## 10. Ferramentas entregues')
w('')
w('- `extract_all.py` — logs, JARs, localVer, JSON, XML, XLSX e análise de blobs.')
w('- `extract_qt_resources.py` — extrator QResource Qt6 funcional (árvore de nomes + varredura de blobs).')
w('- `fix_chinese_log.py` — decodificador do formato `78 02`.')
w('- `probe*.py` — sondagens de formatos (documentação técnica do processo).')
w('')
out.write_text('\n'.join(L), encoding='utf-8')
print('INVENTARIO.md written:', len(L), 'lines')