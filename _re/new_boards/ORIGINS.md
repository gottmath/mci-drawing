# ORIGINS — boardviews `.pcb` posteriores ao iPhone 16

Coleta realizada em 29-Nov-2026. Escopo: iPhone 17, 17 Pro, 17 Air, 17 Pro Max, 17E, 18 e qualquer modelo posterior ao 16 com arquivo público.

## Resultado consolidado

| Item | Valor |
|---|---|
| Arquivos `.pcb` válidos (`XZZPCB V1.0`) baixados | **0** |
| Arquivos de outro formato salvos em `outros/` | **1** (PNG, layout anotado) |
| Fontes consultadas | 14 (espelho HTTP, fóruns, GitHub, Telegram, Drive/MEGA, lojas de esquemáticos, Wayback) |
| Arquivos do projeto modificados fora de `_re\new_boards\` | nenhum |

Conclusão: os nomes e números de placa dos conjuntos 17/17 Air/17 Pro/17 Pro Max/17E/18 são amplamente públicos, mas **o binário `.pcb` não é servido por HTTP público em nenhuma das fontes alcançadas**. Todas as rotas que chegam ao binário exigem conta, assinatura, aplicativo proprietário ou pagamento. Isso está documentado abaixo com as URLs exatas e o comportamento observado — não é uma suposição herdada do `INDICE.txt`.

## Critério de validação aplicado

1. `magic` dos primeiros 8 bytes deve ser `XZZPCB` (referência: arquivo já presente `iPhone16_16Plus_iPhone16_16Plus AP+BB YiDianTong.pcb` começa com `XZZPCB V1.0`).
2. Descarto HTML, JSON de erro, páginas de login e redirecionamentos: qualquer resposta cujos bytes iniciais não sejam `XZZPCB` foi rejeitada antes de salvar.
3. Todo arquivo aceito teria tamanho, SHA-256 e URL exata registrados neste documento. Nenhum passou nesse filtro.
4. Nenhum arquivo foi convertido. O único artefato obtido ficou em `outros/` no formato original.

---

## 1. Espelho público ApplIntrnl — não encontrado

| URL | Modelo | Tamanho | SHA-256 | Status |
|---|---|---|---|---|
| `https://www.applintrnl.app/schematics/iPhone/` | 17 / 17 Pro / 17 Air / 17 Pro Max / 17E / 18 | — | — | não encontrado |
| `https://www.applintrnl.app/schematics/` | — | — | — | não encontrado |

O diretório `/schematics/iPhone/` foi listado via HTTP e contém apenas `iPhone8*` a `iPhone16*`, `iPhoneSE2/SE3`, `X/XS/XSMAX/XR` e PDFs antigos. Não existe diretório `iPhone17*`, `iPhone18*` ou equivalente. `/schematics/` só expõe `Macs/`, `iPad/`, `iPhone/`. `/Bundles/` retorna 404.

## 2. Badcaps — bloqueado por conta premium

Thread: `https://badcaps.net/forum/document-software-archive/schematics-and-boardviews/3941850-iphone-17-air-pro-max-820-03415-06-820-03729-10-820-03764-08-820-04153-04-820-04152-06-820-04478-01-boardview-schematic`

A página é pública e lista 17 anexos, todos com link `filedata/fetch?id=...`. Teste direto em `https://www.badcaps.net/filedata/fetch?id=3941855` (com cookie de sessão anônima, Referer e User-Agent de navegador) retornou **HTTP 403** e corpo HTML de login. Variantes testadas: `/forum/filedata/fetch?id=...` → 404; `&type=full` → 403; com session hash anônimo → 403. Wayback (`web.archive.org/cdx` e `archive.org/wayback/available`) não tem snapshot do anexo.

Anexos confirmados no HTML (status: bloqueado por login/premium para todos):

| URL exata | Arquivo | Tamanho informado |
|---|---|---|
| `https://www.badcaps.net/forum/filedata/fetch?id=3941851` | iPhone 17 Air SUB PCB layer.pcb | 449.5 KB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941855` | iPhone 17 Air 820-03415-06 Boardview.pcb | 1.37 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941856` | iPhone 17 Air 820-03415-06.pcb | 1.56 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941857` | iPhone 17 Pro 820-03729-10 BB PCB layer.pcb | 1.55 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941858` | iPhone 17 Pro Max 820-04152-06 BB PCB layer.pcb | 1.54 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941859` | iPhone 17 820-03764-08 PCB layer_BB.pcb | 1.81 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941860` | iPhone 17 Pro Max AP+BB 820-04153-04 820-04152-06.pcb | 1.82 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941861` | iPhone 17 Pro AP+BB Boardview.pcb | 1.90 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941862` | iPhone 17 Pro AP+BB.pcb | 2.01 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941863` | iPhone 17 AP+BB 820-03764-08 820-04478-01.pcb | 2.14 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941864` | iPhone 17 Pro 820-03727-09 AP PCB layer.pcb | 2.11 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941865` | iPhone 17 Pro Max 820-04153-04 AP PCB layer.pcb | 2.22 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941866` | iPhone 17 820-04478-01 PCB layer_AP.pcb | 2.44 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941867` | iPhone 17 Air 820-03415-06 PCB layer.pcb | 3.22 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941868` | iPhone 17 Mid level diode value.pcb | 3.49 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941869` | iPhone 17 Pro Mid level diode value.pcb | 4.20 MB |
| `https://www.badcaps.net/forum/filedata/fetch?id=3941852..3941854` | Component explain.pdf (Air / Pro / Pro Max) | 328–390 KB |

Álbum relacionado `https://www.badcaps.net/special/albums/3151090-` também não expõe links de arquivo para visitantes.

## 3. RepairLap — bloqueado (HTTP 403)

| URL | Modelo | Tamanho | SHA-256 | Status |
|---|---|---|---|---|
| `https://repairlap.com/threads/iphone-17-air-pro-max-boardview-schematics.31957` | 17 / 17 Air / 17 Pro / 17 Pro Max | — | — | bloqueado (403 com `Invoke-WebRequest` e `curl` + UA de navegador) |

O índice do tópico é indexado por busca e confirma os mesmos nomes de `.pcb` do Badcaps, incluindo `iPhone 17 Pro AP+BB Boardview.pcb`, `iPhone 17 Pro Max AP+BB 820-04153-04 820-04152-06.pcb` e `iPhone 17 AP+BB 820-03764-08 820-04478-01.pcb`. A página não abre para cliente não autenticado. O navegador integrado da sessão não estava conectado, então não houve segunda via de renderização.

## 4. DominikCell / HandSchematic — exige aplicativo

| URL | Modelo | Tamanho | SHA-256 | Status |
|---|---|---|---|---|
| `https://dominikcell.com/modelos/apple-iphone-17/` | 17 | — | — | bloqueado por aplicativo (sem HTTP do binário) |
| `https://dominikcell.com/modelos/apple-iphone-17-pro` | 17 Pro | — | — | bloqueado por aplicativo |
| `https://dominikcell.com/modelos/apple-iphone-17-air` | 17 Air | — | — | bloqueado por aplicativo |
| `https://dominikcell.com/modelos/apple-iphone-17-pro-max` | 17 Pro Max | — | — | bloqueado por aplicativo |

HTML verificado: os botões "Abrir Archivo" são URIs customizadas, não links HTTP. Exemplos exatos extraídos:

- `handschematic://open?file=%2FApple%2FiPhone%2FIphone%2017%2FDiode%20iPhone17%20Boardview.pcb`
- `handschematic://open?file=%2FApple%2FiPhone%2FIphone%2017%2FiPhone%2017%20820-03764-08%20PCB%20layer_BB.pcb`
- `handschematic://open?file=%2FApple%2FiPhone%2FIphone%2017%2FiPhone%2017%20820-04478-01%20PCB%20layer_AP.pcb`
- `handschematic://open?file=%2FApple%2FiPhone%2FIphone%2017%2FiPhone%2017%20AP%2BBB%20820-03764-08%20820-04478-01.pcb`

Não há endpoint HTTP de download no HTML, JS ou atributos da página — apenas o esquema `handschematic://`, que depende do cliente desktop com conta.

## 5. DZKJ / XZZ Tools — lista pública, binário via software

| URL | Modelo | Tamanho | SHA-256 | Status |
|---|---|---|---|---|
| `https://www.dzkj16888.com/index.php?c=read&id=29899&page=1` | 17 (`IPhone17-820-03764-08 PCB Layer_BB.pcb`) | — | — | bloqueado por software/conta |
| `https://www.dzkj16888.com/index.php?c=read&id=29968&page=1` | 17 Pro (`IPhone17Pro-AP+BB Boardview.pcb`) | — | — | bloqueado por software/conta |
| `https://www.dzkj16888.com/index.php?c=list&sortid=4&page=68` | 17 (`IPhone17-Mid Level Diode Value.pcb`) | — | — | bloqueado por software/conta |
| `https://www.dzkj16888.com/index.php?c=read&id=30018&page=1` | 18 (apenas guia PDF de microfone) | — | — | não é boardview |
| `https://xzztools.com` / `https://www.xzztools.com/download/XZZSetup.exe` | — | 31.597.128 bytes (instalador) | não calculado (descartado) | instalador baixado e inspecionado; sem `.pcb` no pacote |

As páginas de leitura exibem o nome do `.pcb` e uma captura `.pcb.png` (`images/dzkj/iPhone/...`), mas nenhum link de arquivo para visitante; o download real passa pelo cliente DZKJ/XZZ com registro (teste gratuito de 3 dias). Instalador XZZ baixado: strings só revelam URLs de certificados GlobalSign, nenhum endpoint de arquivo. Nenhum `.pcb` extraído.

## 6. Serviços pagos / assinatura — não encontrado (sem binário público)

| URL | Modelo | Status |
|---|---|---|
| `https://boardray.com/en/schematics/iphone/iphone-17` | 17 | "Sign in to view" — sem arquivo no HTML; nenhum endpoint `api/` ou `.pcb` no JS |
| `https://boardray.com/en/schematics/iphone/iphone-17-pro` | 17 Pro | bloqueado por conta |
| `https://boardray.com/en/schematics/iphone/iphone-17e` | 17E | bloqueado por conta |
| `https://w2rsolutions.in/blog/post/iphone-17` | 17 | páginas descritivas; arquivos exigem assinatura do app W2R |
| `https://w2rsolutions.in/blog/post/iphone-17-pro` | 17 Pro | assinatura |
| `https://w2rsolutions.in/blog/post/iphone-17-air` | 17 Air | assinatura |
| `https://w2rsolutions.in/blog/post/iphone-17e` | 17E | assinatura |
| `https://scorpionrepair.com/sdm_downloads/scorpion-repair-download` | 17 Pro Max / 17 Pro / 17 | ZIP do aplicativo (senha `scorpion`); arquivos internos exigem assinatura de US$ 59/ano |
| `https://notebookschematics.com/iphone-17-pro-schematic-iphone-17-pro-max-schematic/` | 17 Pro / Pro Max | PDF de US$ 39,90; página irmã anuncia boardview, também pago |
| `https://www.ipanicfull.com/conteudo.php` | 17 / 17 Air / 17 Pro Max | "Acesso VIP" — login e assinatura (R$ 79–189) |
| `https://dominikcell.com/modelos/apple-iphone-17/` (ver item 4) | 17 | — |

## 7. GitHub — não encontrado

Buscas executadas na API pública de repositórios (`https://api.github.com/search/repositories?q=...`):

- `iphone+17+boardview` → 0
- `iphone+17+schematic` → 0
- `820-03764` → 0
- `iphone+schematic+collection` → 0
- `apple+schematics+boardview` → apenas `trace-boardviewer/trace-boardviewer` e `subkoks/apple-all-schematic` (ferramentas, sem arquivos de 17)
- `XZZPCB` → `slimeinacloak/XZZPCB-ImHex`, `sjohnson1021/XZZPCB-Layer-Viewer`, `nitefood/pcb-part-renamer`, `Crystalline-Entity/XZZ-DZKJ-Exporter` (parsers, sem dados)
- `boardview+files` → repos de ferramentas/conversores, nenhum com `.pcb` de iPhone 17

Árvore Git completa de `subkoks/apple-all-schematic` inspecionada via API: apenas código Python/Swift e documentação; `docs/channel-sources.md` registra explicitamente "No files were downloaded or inspected". `https://github.com/search?q=XZZPCB+V1.0&type=code` exige login ("Sign in to search code"), e a busca de repositórios `iphone 17 boardview` via web retornou 0 resultados. Nenhum `.pcb` pós-16 em repositório público localizado.

## 8. Telegram — canais públicos checados, sem documentos `.pcb`

Canais pesquisados via preview público `https://t.me/s/<canal>?q=<termo>`:

- `SMART_PHONE_SCHEMATICS` — post "Iphone 17 promax" contém **3 fotos**, nenhum anexo de documento (mensagens 1234–1236)
- `mobileshematic`, `schematicmobile`, `Mac_Shematic_Santale`, `realschematic_com`, `schematicsandbios`, `BoardviewSchematics`, `boardviews` —buscas por `iphone 17`, `boardview pcb`, `820-037` não retornaram nenhum `tgme_widget_message_document`
- `haliunlock` — listas de atualização Borneo mencionam `IPHONE 17 MAIN BITMAP` e `IPHONE 17 (ESIM) Hardware Solutions`, mas os posts não trazem anexos; links MEGA presentes em outros posts daquele canal (ex.: `https://mega.nz/folder/WwdDwBQR#O4BoSYsj7HEXIhFPyvk5DQ`, 177,84 MB) não foram listáveis via API pública (endpoint `/api?c=1` devolve HTML). Nenhum `.pcb` obtido dali.
- `gsmfastest` — menções a "Boardview" e iPhone 17 Pro/17 Pro Max em contexto de serviço de unlock, sem arquivo de boardview.

## 9. Google Drive / Instagram — baixado, mas não é boardview

| URL exata | Modelo | Tamanho | SHA-256 | Status |
|---|---|---|---|---|
| `https://drive.google.com/uc?export=download&id=11Ibn9sIbz1iH7g9Zq6s5muPXzF0b6oQL` (referenciado em `https://www.instagram.com/p/DdYwJnTpVdG/` e republicado em `https://www.instagram.com/p/DedIQ3oAF5z/`) | iPhone 17 Pro / Pro Max | 6.057.283 bytes | `2B53459130CFBB839B15A9A849BED2FF4163B92A599F034ABEFCA733D9A8B86B` | **baixado**, porém é PNG (`\x89PNG`), não `.pcb` |

Arquivo salvo: `outros/iPhone17ProMax_layout_image_from_drive.png`. Conteúdo conferido: montagem de fotos anotadas da motherboard (A19 Pro, U4000, U3000 Qualcomm, U8600 Nova etc.), não é boardview interativo. Magic `XZZPCB` ausente — mantido em `outros/`, sem conversão.

## 10. Outras tentativas

- `https://zhizhensolutions.com/downloads/` — instalador público `zhizhen_setup_v1.4.3.1.rar` (40,03 MB, MediaFire `4c8rapte3harqra`), baixado. Arquivo RAR5 com cabeçalho criptografado; senhas anunciadas/testadas (`1234`, `123456`, `zhizhen`, `zhizhensolutions` e variações) não abriram o arquivo. Sem `.pcb` extraível.
- `https://forum-gsmdevelopers.com/threads/...9110` — anuncia diagramas de distribuição de componentes do iPhone 17 Air; sem anexos de boardview.
- Wayback Machine: `https://web.archive.org/cdx/search/cdx?url=badcaps.net/filedata/fetch?id=39418*` sem resultados; `archive.org/wayback/available` para `id=3941855` sem snapshots.
- Buscas por `filetype:pcb`, por nomes exatos (`820-03764-08.pcb`, `iPhone 17 Air 820-03415-06 Boardview.pcb`, `IPhone17Pro-AP+BB`) e por `XZZPCB` em Bing/Google/websearch: apenas páginas de índice/loja/assinatura, nenhuma URL de arquivo bruto.

---

## Cobertura por modelo (o que foi confirmado publicamente)

| Modelo | Nomes/números de placa confirmados | Binário `.pcb` público |
|---|---|---|
| iPhone 17 | 820-03764-08, 820-04478-01 | não |
| iPhone 17 Air | 820-03415-06, 820-03869-04, SUB PCB layer | não |
| iPhone 17 Pro | 820-03729-10, 820-03727-09 | não |
| iPhone 17 Pro Max | 820-04153-04, 820-04152-06 | não |
| iPhone 17E | enumerado em BoarDray/W2R/DominikCell | não |
| iPhone 18 / 18 Pro / Air 2 | apenas guias e artigos de especificação | não |
| iPhone Air (2025) | listado em BoarDray/DominikCell | não |

## Como reproduzir a validação

```powershell
$files = Get-ChildItem 'C:\Users\mateos\Desktop\mic drawing\_re\new_boards' -Recurse -File
foreach ($f in $files) {
    $b = [System.IO.File]::ReadAllBytes($f.FullName)[0..7]
    $magic = [System.Text.Encoding]::ASCII.GetString($b)
    "{0} | {1} bytes | {2} | {3}" -f $f.Name, $f.Length, $magic, (Get-FileHash $f.FullName -Algorithm SHA256).Hash
}
```

A pasta `new_boards\` está intencionalmente sem arquivos `.pcb`: nenhum candidato passou no teste de magic. `outros\` contém apenas o PNG documentado acima.
