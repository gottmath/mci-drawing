# Formato XZZPCB V1.0 — engenharia reversa

Escopo: arquivos `.pcb` com magic ASCII `XZZPCB V1.0`, amostrados em
`C:\Users\mateos\Desktop\cu\boardfiles\` (99 arquivos, iPhone 8 a 16) e
`C:\Users\mateos\Desktop\cu\_teste.pcb`. Referência cru-zada com o parser
oficial do OpenBoardView (`src/openboardview/FileFormats/XZZPCBFile.cpp`,
commit `d5099f9`, PR #334) e a implementação DES
(`src/openboardview/Crypto/des.c`).

Todo inteiro é **little-endian uint32**, exceto os blocos DES, que são
interpretados como **big-endian**. Não há assinatura, checksum nem tabela de
offsets além dos dois ponteiros do cabeçalho.

---

## 1. Mapa do arquivo

```
0x00  "XZZPCB V1.0" + zeros                  (11 bytes de magic/versão)
0x10  byte de XOR (0 = sem ofuscação)         (1 byte)
0x11  reservado (zeros nas amostras)          (15 bytes)
0x20  main_data_offset        u32             (geralmente 0x20)
0x24  end_of_main_offset      u32             = (0x20 + main_size + 4) - 0x20
0x28  net_data_offset         u32
0x2C..0x3F reservado (zeros)
0x40  main_data_blocks_size   u32             = tamanho da lista de blocos
0x44  primeiro bloco   [type:u8][size:u32][payload:size bytes]
...   blocos sequenciais até 0x44 + main_size
N     net_block_size          u32             em net_start = net_data_offset + 0x20
N+4   net block (registros de rede)
F     trailer opcional: "v6v6555v6v6" + linhas "=OL=..." + JSON
```

Fórmulas verificadas em 99/99 amostras:

* `main_data_start = u32(0x20) + 0x20`
* `main_data_end = main_data_start + 4 + u32(main_data_start)`
* `u32(0x24) + 0x20 == main_data_end`
* `net_data_start = u32(0x28) + 0x20`
* `net_block_size = u32(net_data_start)`
* net block termina em `net_data_start + 4 + net_block_size`

Exemplo (`_teste.pcb`, 2.173.893 bytes):

```
0000 58 5a 5a 50 43 42 20 56 31 2e 30 00 00 00 00 00
0010 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0020 20 00 00 00 fa 3b 1e 00 fe 3b 1e 00 00 00 00 00
0030 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0040 d6 3b 1e 00 01 20 00 00 00 01 00 00 00 c2 d8 71
```

Decodificado: `main_offset=0x20`, `end_offset@0x24=0x1e3bfa`,
`net_offset=0x1e3bfe`, `main_start=0x40`, `main_size=0x1e3bd6`,
`main_end=0x1e3c1a`, `net_start=0x1e3c1e`, `net_size=0x525e`,
net block termina em `0x1e8e80`.

### Ofuscação por XOR (variante documentada no código, ausente nas 99 amostras)

Se `buf[0x10] != 0`, o arquivo foi XORado com essa chave de 1 byte **até**
(o exclusivo) a primeira ocorrência de `v6v6555v6v6`. O `verifyFormat` do
OpenBoardView aplica XOR nos 6 primeiros bytes e compara com `XZZPCB`. Se o
marcador não existir, o XOR cobre o arquivo inteiro. Nas 99 amostras
`buf[0x10] == 0` e o magic já está em claro.

---

## 2. Enquadramento dos blocos

Cada bloco da região principal:

| Offset relativo | Tipo | Significado |
|---|---|---|
| +0 | u8 | tipo do bloco |
| +1 | u32 | tamanho do payload |
| +5 | bytes | payload |

Tipos observados:

| Tipo |Nome | Estrutura | Tratamento no OBV |
|---|---|---|---|
| `0x01` | ARC | 8×u32 | arco; só `layer == 28` entra no contorno |
| `0x02` | VIA | 8×u32 + 1 byte | ignorado pelo OBV |
| `0x03` | POLY/região | 9×u32 | não tratado pelo OBV |
| `0x05` | LINE | 7×u32 | segmento; só `layer == 28` entra no contorno |
| `0x06` | TEXT | ver §7 | ignorado pelo OBV |
| `0x07` | PART/PIN | **DES-ECB** | componentes e pads |
| `0x09` | TEST PAD | ver §8 | pads de teste |

Contagem agregada dos 99 arquivos: `0x01=29.535`, `0x02=223.603`,
`0x03=61`, `0x05=1.257.377`, `0x06=9.373`, `0x07=234.672`, `0x09=2.516`.
A variante `PCB layer` é dominada por `0x05`/`0x02` (traçados e vias), enquanto
as variantes `boardview(Diode value)` e `YiDianTong` são dominadas por `0x06`
(textos de valores) e `0x07`.

---

## 3. DES dos blocos PART

Chave pré-computada (equivalente à derivação original
`E0CF 2E9F 3C33 3C33 XOR 3C33` → string hex `DCFC12AC00000000`):

```
uint64_t key = 0xDCFC12AC00000000;
```

Cada bloco `0x07` é cifrado em ECB, sem IV, em pedaços de 8 bytes. A
convenção de bytes é a crítica (e foi o ponto que travou a primeira tentativa):

```python
block64 = int.from_bytes(chunk_8_bytes, "big")   # NÃO inverter
plain64 = des_decrypt(block64, key)
plain_chunk = plain64.to_bytes(8, "big")         # NÃO inverter
```

Código C equivalente:

```c
input |= (uint64_t)(unsigned char)inpos[7-i] << (i*8);   // = big-endian
output = des(input, key, 'd');
outpos[7-i] = (output >> (i*8)) & 0xff;                   // = big-endian
```

Bloco cifrado de exemplo, em `0x5fdc` de `_teste.pcb`
(`07 | b8 00 00 00 | <184 bytes>`):

```
2a 96 7d 60 eb 9c a3 9d 88 1a e8 4a db 97 6b 03
f0 e4 f2 b1 c0 f2 de 11 7e 76 0c 69 5d 22 d6 67 ...
```

Após DES:

```
00 b3 00 00 00 01 00 00 00 70 44 77 1f a0 73 e2 1d
10 00 00 00 00 01 00 07 00 00 00 43 2d 30 31 2d 31
20 32 06 24 00 00 00 11 00 00 00 9c 52 73 1f 59 b0
30 e1 1d a0 86 01 00 10 27 00 00 00 00 00 00 02 00
40 06 00 00 00 4e 39 37 39 34 35 06 1e 00 00 00 11
50 00 00 00 18 c4 72 1f e8 3d e9 1d c0 27 09 00 a0
```

---

## 4. Bloco PART (0x07) descriptografado

| Offset | Tipo | Campo | Exemplo |
|---|---|---|---|
| 0x00 | u32 | `part_size` — tamanho útil; o bloco físico tem `size+5` bytes | `0xb3 = 179` |
| 0x04 | 18 bytes | reservado / geometria | `01 00 00 00 70 44 77 1f a0 73 e2 1d 00 00 00 00 01 00` |
| 0x16 | u32 | `group_name_size` | `7` |
| 0x1A | bytes | nome do grupo / footprint | `"C-01-12"` |
| G | u8 | marcador fixo `0x06` | `0x06` |
| G+1 | 30 bytes | bloco de label (ver §7) | `24 00 00 00 11 00 00 00 ...` |
| G+31 | u32 | `part_name_size` | `6` |
| G+35 | bytes | **reference designator** (nome do componente) | `"N97945"` |
| G+35+n | ... | sub-blocks até `part_size + 4` | `0x01`, `0x05`, `0x06`, `0x09` |

No exemplo: `G = 0x21`, `G+31 = 0x40`, nome em `0x44..0x49`.

Sub-blocs dentro de PART:

| ID | Ação |
|---|---|
| `0x01` | geometria desconhecida; `u32 size` + `size` bytes, ignorado |
| `0x05` | segmento de linha interno; `u32 size` + payload de 28 bytes |
| `0x06` | label/texto com o próprio nome/valor; formato de §7 |
| `0x09` | **pin/pad** — ver §5 |
| `0x00` | fim / preenchimento |

Os sub-blocks `0x06` carregam strings úteis: em
`iPhone11_Diode value_iPhone 11-A surface.pcb`, o componente `L1` (grupo
`0403-7`) traz labels `"L1"` e `"c1"`; outros arquivos trazem valores de
díodo/lexível nestes labels.

### Índice de componente

Não há campo explícito de número de componente no registro: o índice é
**ordinal**, 1-based, na ordem em que os blocos `0x07`/`0x09` são encontrados.
O mesmo vale para pads: cada `0x09` encontrado acrescenta um pad; o campo
`end_of_pins` do OBV é apenas o contador acumulado.

---

## 5. Pin/pad dentro de PART (sub-bloco 0x09)

| Offset relativo | Tipo | Campo |
|---|---|---|
| +0 | u32 | `pin_size` (o sub-bloco ocupa `size + 4` bytes, incluindo o ID) |
| +4 | u32 | desconhecido (`0x22` no exemplo) |
| +8 | u32 | `x_raw` — coordenada X em 1/10000 inch |
| +12 | u32 | `y_raw` — coordenada Y |
| +16 | 8 bytes | 2×u32 desconhecidos |
| +24 | u32 | `pin_name_size` |
| +28 | bytes | nome/número do pad (`"1"`, `"A1"`, etc.) |
| +28+n | 32 bytes | bytes não decodificados (padrão repetido de coordenadas) |
| +60+n | u32 | `net_index` — índice na tabela de redes |

Exemplo (`_teste.pcb`, pin começando em `0x6d` do bloco descriptografado,
`size = 69`):

```
x_raw = 0x1F774470 = 527.910.000  -> 52.791 unidades -> 5,2791 in
y_raw = 0x1DE273A0 = 501.380.000  -> 50.138 unidades -> 5,0138 in
name  = "1"
net_index = 472 -> "NC" -> mapeado para "UNCONNECTED"
```

Os 32 bytes finais do pin, no exemplo, são
`c0270900 c0270900 01c02709 00c02709 0001c027 0900c027 09000100 00000000`
— contêm repetições de pequenos deltas/coordenadas relativas; a semântica exata
não foi estabelecida (ver §12).

---

## 6. Tabela de redes (net block)

Registros consecutivos, sem contagem prévia:

| Offset | Tipo | Campo |
|---|---|---|
| +0 | u32 | `net_size` — **inclui** os 8 bytes de cabeçalho |
| +4 | u32 | `net_index` (índice lógico, esparso) |
| +8 | bytes | nome, com `net_size - 8` bytes |

Exemplo em `0x1e3c22` de `_teste.pcb`:

```
0f 00 00 00 01 00 00 00 53 4e 65 74 35 34 33
  size=15      index=1         "SNet543"
```

Nomes típicos: `SNet543`, `Net1`, `GND`, `PP1V8_IO`,
`50_HBPAD_TO_CPL2_2GHB_JPN`, `NC`, `UNCONNECTED`. Regras de mapeamento:

* pin de PART com net `"NC"` ou `"UNCONNECTED"` → `UNCONNECTED`;
* test pad com esses nomes → net vazia;
* `net_index = 0` normalmente não possui entrada na tabela (test pads sem rede).

---

## 7. Texto (bloco 0x06 e sub-bloco 0x06)

Layout idêntico nos dois contextos:

| Offset | Tipo | Campo |
|---|---|---|
| 0x00 | u32 | `layer_index` (1..30 observados) |
| 0x04 | u32 | `x_raw` |
| 0x08 | u32 | `y_raw` |
| 0x0C | u32 | largura da caixa de texto |
| 0x10 | u32 | altura da caixa |
| 0x14 | u32 | reservado / flags (frequentemente 0) |
| 0x18 | u16 | marcador (2, 4, 258, ...) — provável estilo/fonte |
| 0x1A | u32 | comprimento da string |
| 0x1E | bytes | string ASCII/UTF-8 (terminator não é contado) |

Exemplo real (primeiro bloco `0x06` de
`iPhoneXR_Schematic and boardview_iPhoneXR PCB layer.pcb`, `0x44`, 37 bytes):

```
01 00 00 00 ae 3e 22 1e 7e a8 24 1e f8 8e 00 00
2e 04 00 00 00 00 00 00 02 00 07 00 00 00 52 32 30
30 34 5f 4b
-> layer=1, x=505.560.750, y=505.718.910, w=36.600, h=1.070,
   reserved=0, marker=2, len=7, texto="R2004_K"
```

No sub-bloco de PART o mesmo layout aparece logo após o `u32 size`; por isso
o parser extrai `"N97945"`, `"L1"`, `"c1"`, valores de diodo etc.

---

## 8. Test pad / drill hole (bloco 0x09, fora de PART)

Registro em claro:

| Offset | Tipo | Campo |
|---|---|---|
| +0 | u32 | `pad_number` |
| +4 | u32 | `x_raw` |
| +8 | u32 | `y_raw` |
| +12 | u32 | diâmetro interno |
| +16 | u32 | desconhecido |
| +20 | u32 | comprimento do nome |
| +24 | bytes | nome |
| fim-4 | u32 | `net_index` |

Exemplo (`iPhone11_Diode value_iPhone 11-A surface.pcb`, `0x17d`, 61 bytes):

```
01 00 00 00 10 32 dc 1d 50 a0 ba 1d b0 71 0b 00
00 00 00 00 01 00 00 00 31 80 4f 12 00 80 4f 12 00
...
-> pad_number=1, x_raw=0x1DDC3210 (500.970.000),
   y_raw=0x1DBAA050 (498.770.000), inner=0x000B71B0,
   unknown=0, name="1", net_index=0
```

Cada test pad vira um "componente" sintético chamado `"..." + name`, com um
único pad, para manter compatibilidade com o modelo do OpenBoardView.

---

## 9. VIA (0x02) e região (0x03)

VIA, 33 bytes, **sem campo de camada no início**:

| Offset | Tipo | Campo |
|---|---|---|
| 0x00 | u32 | `x_raw` |
| 0x04 | u32 | `y_raw` |
| 0x08 | u32 | diâmetro externo |
| 0x0C | u32 | diâmetro interno |
| 0x10 | u32 | camada inicial |
| 0x14 | u32 | camada final |
| 0x18 | u32 | `net_index` |
| 0x1C | u32 | desconhecido |
| 0x20 | u8 | byte final |

Exemplo real (`iPhoneXR_Schematic...PCB layer.pcb`, `0xf8a5b`):

```
e0 a9 70 1e a0 8a f3 1d 50 c3 00 00 40 9c 00 00
08 00 00 00 09 00 00 00 5b 02 00 00 01 00 00 00 30
-> x=0x1e70a9e0, y=0x1df38aa0, outer=50000, inner=40000,
   camadas 8->9, net_index=603, unknown=1, byte=0x30
```

Bloco `0x03` (36 bytes): `layer:u32` seguido de 4 pares de coordenadas
(`u32 x, u32 y`); nas amostras os dois últimos pares costumam ser zero. É um
traço preenchido/polígono; o significado exato não é usado pelo OpenBoardView.

---

## 10. Coordenadas, camadas e escala

* Fator global: `XZZ_GLOBAL_SCALE = 10000`. Coordenada lida em milímetros
  implícitos: `coord = raw // 10000` (divisão inteira, truncamento para baixo).
* O campo chamado `scale` no código do OBV dentro de ARC/LINE é na verdade
  **largura de traço** (ex.: `0x4e20 = 20000` em LINE, `0x2e630 = 190000` em
  ARC). O OBV o ignora e sempre divide por 10000.
* Origem: a menor X e menor Y entre todos os pontos dos segmentos de contorno
  (`layer == 28`, inclusive arcos aproximados por 9 segmentos). Esse
  `(tx, ty)` é subtraído de pads e do próprio contorno. Arcos são convertidos
  em 9 segmentos (10 pontos) com `cos/sen` e ângulos também divididos por
  10000.
* Intervalos observados em LINE/ARC: `1..9`, `16`, `17`, `18`, `28`, `29`,
  `30`. Convenção do OBV: `1..16` camadas de trilha, `17` silk, `18..27`
  arte, `28` borda da placa. `29/30` aparecem em arcos de algumas placas.
* Pads de PART e test pads são sempre marcados como `Top`; não há bit de
  face no registro.
* Dentro de PART, os sub-blocks `0x05` usam `layer_index = 17` e replicam o
  formato de LINE (28 bytes).

---

## 11. Trailer (metadados do fornecedor)

Após o net block pode existir:

```
v6v6555v6v6
===PCB...
{"part":[{"reference":"...","value":"...","alias":"..."}, ...]}
```

* A linha `v6v6555v6v6` é o marcador usado também para limitar o XOR.
* Linhas `=OL=<ref>(<pad>)` mapeiam aliases/pontos de teste
  (ex.: `=OL=N100242(J7)`).
* O JSON é um catálogo `part` com `reference`, `value`, `alias` e, às vezes,
  `pad: [{name: ...}]` — por exemplo, em `_teste.pcb` há 2.582 entradas com
  `alias` (`N100220 → U4200`, `C0472 → C1816`); em
  `iPhoneXR...PCB layer.pcb` há uma entrada `TP0530` com pad `1`.
* O trailer **não é lido** pelo OpenBoardView; o parser expõe esses dados em
  `metadata` (`ol_pairs`, `json`).

---

## 12. Campos ambíguos / não resolvidos

| Campo | Situação |
|---|---|
| 18 bytes em `PART+0x04` | Parece geometria/identificador; contém u32 e coordenadas, sem uso conhecido |
| 4 bytes em `PIN+0x04` | Valor fixo `0x22` em muitas amostras; finalidade desconhecida |
| 8 bytes em `PIN+0x16` | Dois u32; primeiro varia (ex.: 430000), segundo costuma 0 |
| 32 bytes no fim do PIN | Repetição de deltas/coordenadas; não decodificada |
| `marker:u16` em TEXT | 2, 4, 258 etc.; provável estilo/fonte/flags |
| bloco `0x03` | 9 u32; provável polígono/preenchimento, semanticamente não confirmado |
| camadas 18..27, 29, 30 | Rotuladas "unknown" no código upstream |
| bytes 0x11..0x1F e 0x2C..0x3F | Reservados, sempre zero nas amostras |
| `net_index = 0` | Ausente da tabela; tratado como "sem rede" |
| trailer JSON | Esquema varia por fornecedor/arquivo; apenas `part` foi observado |

---

## 13. Uso do parser

```powershell
cd 'C:\Users\mateos\Desktop\mic drawing\_re'
python pcb_parser_proto.py 'C:\Users\mateos\Desktop\cu\_teste.pcb'
python pcb_parser_proto.py 'C:\Users\mateos\Desktop\cu\_teste.pcb' --json board.json
```

O `--json` exporta `header`, `counts`, `layers`, `components`, `pads`
(incluindo `x_raw/y_raw` e `x/y` já transladados), `nets`, `outline_segments`,
`outline_arcs`, `metadata` e `artifacts`. O resumo impresso traz magic,
offsets, distribuição de blocos, contagens, translação e exemplos.

Para o adaptador do aplicativo, o módulo também expõe:

```python
from pcb_parser_proto import parse_pcb

data = parse_pcb(path)   # dict pronto, sem classes customizadas
# data["pads"]       -> [{x, y, layer, net, component, number, ...}]
# data["components"] -> [{ref, x, y, layer, ...}]
# data["nets"]       -> {nome: [índices]}
# data["layers"]     -> [{index, name, ...}]
# data["metadata"]   -> trailer + header + counts + translation
```

---

## 14. Validação nos 99 arquivos

(preenchido após a varredura completa — ver relatório final abaixo)
