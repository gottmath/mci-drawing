# INVENTÁRIO — JCI Drawing (engenharia reversa)

Alvo somente leitura: `C:\Program Files (x86)\JCI Drawing` — saída: `_re\extracted\`.

## 1. O que foi extraído

| Área | Arquivos | Conteúdo |
|---|---:|---|
| `logs/` | 7 | 6 changelogs zlib + 1 changelog de formato próprio (631 registros) |
| `qt_resources/png/` | 331 | ícones PNG do QResource (324 nomes no índice) |
| `qt_resources/svg/` | 90 | ícones SVG do QResource (100 nomes no índice) |
| `qt_resources/jpeg/` | 401 | varredura JPEG (muitos falsos positivos; 1 JPEG real no EXE) |
| `qt_resources/zlib/` | 11 | fluxos zlib decompressíveis |
| `qt_resources/*.txt` | 4 | índice de nomes, nomes sem extensão, tabelas struct |
| `voice/` | 17 | 16 planilhas de comandos de voz convertidas para TSV |
| `data/` | 41 | JSON, XML (base64), chunks de localVer, blobs internos, strings |
| `jars/` | 8 diretórios vazios | JARs criptografados — nenhuma classe extraída (ver §8) |

Total geral gravado: **1006 arquivos**.

## 2. Rótulos de interface (EN / CN / TR)

Os três arquivos de idioma em `lan/` e `jcf/` são **changelogs de versão**, não tabelas de UI:

- `jcPcbEN.log` → inglês (`logs/jcPcbEN.txt`, 309.952 bytes)
- `jcPcbCN.log` → chinês simplificado (`logs/jcPcbCN.txt` e variante `lan/`, 188.669 / 139.503 bytes)
- `jcPcbTR.log` → **chinês tradicional** (“TR” = Traditional, não turco), `logs/jcPcbTR.txt`, 310.305 bytes
- variantes `jcPcb*car.log` → changelog da linha automotiva (27–31 KB cada)
- `Chinese_SimplifiedSoft.log` → formato próprio: magic `78 02 00 00` + registros `[u32 LE len][UTF-8]`; 631 linhas

Rótulos de UI propriamente ditos foram recuperados de dois lugares:

1. **Nomes de recursos Qt** (identificadores de widget/botão) — `qt_resources/resource_names.txt`, 442 nomes.
2. **Comandos de voz multilíngues** — `voice/allcmdword.tsv` (CN / EN / RU) e `voice/allcmdword_sort.tsv` (CN / EN / slug / filtros).

### Identificadores de interface mais relevantes (do índice QResource)

```text
contents_widget, dialog, message_box, login_dialog, microscopy_widget,
main_window, system_settings, dark_mode, light_mode, body_widget, top_form,
WIFI_dialog, register_dialog, projection_screen_widget, fun_area_page,
right_menu, search_widget, searchbox_dropdown_icon, tabbtn_close_icon,
tabbtn_allclose_icon, btnUpdate, modify_name_icon, change_name_icon,
server_select_bg_icon, switchover_icon, tree_open_icon, tree_close_icon,
left_top_border_icon, right_bottom_border_icon, arror_border_icon,
dottedline_border_icon, passwordLineEdit, passwordLabel, Carkey_, jcidkey
```

### Domínios funcionais nos rótulos (changelogs EN/CN/TR)

```text
motherboard wiring diagram / 主板走线图 / 主板走線圖
physical image / 实物图 / 實物圖
resistance value / 阻值 / 阻值
signal chain data / 信号链数据 / 信號鏈數據
location map / 位置图 / 位置圖
Fault Remark / 故障备注 / 故障備註
common repair data / 常用维修资料
charging detection / resistance analysis / protocol analysis
Apple serial number query / EagleTeam zone / total-line data
```

## 3. Hierarquia de dispositivos

`downdata/JCID_D11_offical_standard.json` define a árvore raiz (`root`):

```text
root
├─ iPhone Series
│  └─ iPhoneX Series
│     └─ iPhoneX J5800  → iPhoneX_J5800.zip
└─ Customized Series
   └─ Hulu IC
      ├─ Hulu_J2  → Hulu_J2.zip
      ├─ Hulu_J3  → Hulu_J3.zip
      └─ Hulu_U1  → Hulu_U1.zip
```

Dispositivos de hardware suportados (nomes de firmware em `jcf/` e imagens em `downdata/img/`):

```text
JCID_CD01.bin       JCID_CD01       v1.26   (programador / firmware)
JCID_iBooter.bin    JCID_iBooter    v1.25
JCID_iBootMac.bin   JCID_iBootMac   v1.13
JC_M_V1SE.bin       JC_M_V1SE       v8.20   (Linux embarcado; stty 230400)
rbox.bin            JCID_RFFE               (RFFE box)
JC_M_P2408_1.26.bin / JC_M_P2408_1.27.bin
```

Modelos com ícone em `downdata/img/` (45 PNG): BC01, BC02, BS08, D11, DP20, DT01, DT02,
EH05, ES02, F3000, H310D, H312, H314, H414, H414D, HEAT, HT316, ME02, P2408,
P2408S, P3208, P3208S, PF26, PM02, SP3005, T208, T320, T380, T380S, T3A, T3AS,
T3B, T3BS, T400, T400D, T405, T410, T413, T420 (incl. WIFI/Ru), T420D (incl. WIFI), T425, T515.

Planilhas de voz por dispositivo (`voice/`, 14 modelos): BS08, ES02, ES03, H310D, H312, H314,
H414D, HT316, P3208, PM02, T320, T400, T413, T420DS — além de `allcmdword` e `allcmdword_sort`.

## 4. Comandos de voz (lista completa)

Colunas: **ID | Chinês | Inglês | Russo | Tipo**. Fonte: `voice/allcmdword.tsv`.

| ID | CN | EN | RU | Tipo |
|---:|---|---|---|---|
| 1 | 小艾小艾 | Hello, Aisha | Привет, Аиша | 唤醒词 |
| 2 | 连接电源 | Connect power | Подключите питание | 命令词 |
| 3 | 断开电源 | Disconnect power | Отключите питание | 命令词 |
| 4 | 连接风枪 | Connect hot air rework station | Подключите термовоздушной станции | 命令词 |
| 5 | 断开风枪 | Disconnect hot air rework station | Отключите термовоздушной станции | 命令词 |
| 6 | 连接焊台 | Connect soldering station | Подключите паяльную станцию | 命令词 |
| 7 | 断开焊台 | Disconnect soldering station | Отключите паяльную станцию | 命令词 |
| 8 | 芝麻开门 | Open sesame | Откройся, сезам | 命令词 |
| 9 | 芝麻风枪 | Sesame hot air rework station | Сезам термовоздушной станции | 命令词 |
| 10 | 芝麻焊台 | Sesame soldering station | Сезам паяльная станция | 命令词 |
| 11 | 芝麻电源 | Sesame power | Сезам питание | 命令词 |
| 12 | 连接吸烟仪 | Connect fume extractor | Подключить вытяжку дыма | 命令词 |
| 13 | 断开吸烟仪 | Disconnect fume extractor | Отключить вытяжку дыма | 命令词 |
| 14 | 音量增大 | Volume up | Громкость вверх | 命令词 |
| 15 | 增大音量 | Increase volume | Увеличить громкость | 命令词 |
| 16 | 音量减小 | Volume down | Громкость вниз | 命令词 |
| 17 | 减小音量 | Decrease volume | Уменьшить громкость | 命令词 |
| 18 | 音量一 | Volume one | Громкость первый | 命令词 |
| 19 | 音量二 | Volume two | Громкость второй | 命令词 |
| 20 | 音量三 | Volume three | Громкость третий | 命令词 |
| 21 | 音量四 | Volume four | Громкость четвертый | 命令词 |
| 22 | 音量五 | Volume five | Громкость пятый | 命令词 |
| 23 | 音量六 | Volume six | Громкость шестой | 命令词 |
| 24 | 音量七 | Volume seven | Громкость седьмой | 命令词 |
| 25 | 休眠两分钟 | Standby two minutes | Сон две минуты | 命令词 |
| 26 | 休眠五分钟 | Standby five minutes | Сон пять минут | 命令词 |
| 27 | 间隔一分钟 | One minute spacing | Интервал в одну минуту | 命令词 |
| 28 | 间隔两分钟 | Two minutes spacing | Разница в две минуты | 命令词 |
| 29 | 间隔三分钟 | Three minutes spacing | Разницей в три минуты | 命令词 |
| 30 | 间隔四分钟 | Four minutes spacing | Разница в четыре минуты | 命令词 |
| 31 | 间隔五分钟 | Five minutes spacing | Разница в пять минут | 命令词 |
| 32 | 打开按键音 | Key tone ON | Звук клавиш  ВКЛ | 命令词 |
| 33 | 关闭按键音 | Key tone OFF | Звук клавиш ВЫКЛ | 命令词 |
| 34 | 打开语音播报 | Voice broadcast ON | Включить голосовую трансляцию | 命令词 |
| 35 | 关闭语音播报 | Voice broadcast OFF | Отключить голосовое вещание | 命令词 |
| 36 | 清除所有设备 | Clear all devices | Стереть все устройства | 命令词 |
| 37 | 断开本设备 | Disconnect this device | Отключить это устройство | 命令词 |
| 51 | 系统设置 | System settings | Настройки системы | 命令词 |
| 52 | 深色模式 | Dark mode | Темный режим | 命令词 |
| 53 | 浅色模式 | Light mode | Светлый режим | 命令词 |
| 54 | 打开声音 | Sound ON | Звук ВКЛ | 命令词 |
| 55 | 关闭声音 | Sound OFF | Звук ВЫКЛ | 命令词 |
| 56 | 切换中文 | Switch to Chinese | Переключить на китайский язык | 命令词 |
| 57 | 切换英文 | Switch to English | Переключить на английский язык | 命令词 |
| 58 | 切换俄文 | Switch to Russian | Переключить на русский язык | 命令词 |
| 59 | 检查更新 | Check update | Проверить обновление | 命令词 |
| 60 | 下载更新 | Download update | Загрузить обновление | 命令词 |
| 61 | 确定 | Confirm | Подтвердить | 命令词 |
| 62 | 取消 | Cancel | Отменить | 命令词 |
| 63 | 还原出厂 | Reset | Сбросить | 命令词 |
| 64 | M一通道 | M one channel | M один канал | 命令词 |
| 65 | M二通道 | M two channel | M два канал | 命令词 |
| 66 | M三通道 | M three channel | M три канал | 命令词 |
| 67 | 保存 | Save | Cохранять | 命令词 |
| 68 | 曲线界面 | Curve interface | Кривая интерфейс | 命令词 |
| 69 | 数字界面 | Digital interface | Цифровой интерфейс | 命令词 |
| 70 | 解除锁定 | Unlock | Разблокировать | 命令词 |
| 71 | 打开网络 | Network ON | Сеть ВКЛ | 命令词 |
| 72 | 关闭网络 | Network OFF | Сеть ВЫКЛ | 命令词 |
| 73 | 主界面 | Home | Главная | 命令词 |
| 74 | 下一项 | Next | Далее | 命令词 |
| 80 | 极速模式 | Top speed mode | Турбо режим | 命令词 |
| 81 | 标准模式 | Standard mode | Стандартный режим | 命令词 |
| 82 | 柔和模式 | Soft mode | Мягкий режим | 命令词 |
| 83 | 强制加热 | Force heating | Принудительный нагрев | 命令词 |
| 84 | 连续加热 | Continuous heating | Постоянный нагрев | 命令词 |
| 85 | 冷风模式 | Cold air mode | Режим холодного воздуха | 命令词 |
| 86 | 连续冷风 | Continuous cold air | Постоянный холодный ветер | 命令词 |
| 87 | 停止加热 | Stop heating | Остановить отопление | 命令词 |
| 88 | 分段拆焊 | Segment Dismantle | Распайка сегментов | 命令词 |
| 89 | 曲线拆焊 | Curve Dismantle | Распайка кривая | 命令词 |
| 90 | 休眠风速 | Standby wind speed | Сон скорость ветра | 命令词 |
| 91 | 切换用户一 | Switch to user one | Переключение на пользователя один | 命令词 |
| 92 | 切换用户二 | Switch to user two | Переключение на пользователя два | 命令词 |
| 93 | 切换用户三 | Switch to user three | Переключение на пользователя три | 命令词 |
| 94 | 拆卸C批优 | Remove Central Processing Unit | Удаление центрального процессора | 命令词 |
| 95 | 安装C批优 | Install Central Processing Unit | Установка центрального процессора | 命令词 |
| 96 | 拆安卓字库 | Remove Android Hard Disk | Удаление жесткого диска Android | 命令词 |
| 97 | 爱凤除胶 | iPhone glue cleaning | Очистка клея iPhone | 命令词 |
| 98 | 拆主板座子 | Remove main board socket | Снимите разъем основной платы | 命令词 |
| 100 | 左边通道 | Left channel | Левый канал | 命令词 |
| 101 | 右边通道 | Right channel | Правый канал | 命令词 |
| 102 | 温度补偿 | Temperature compensation | Температурная компенсация | 命令词 |
| 103 | 打开补偿 | Compensation ON | Компенсация ВКЛ | 命令词 |
| 104 | 关闭补偿 | Compensation OFF | Компенсация ВЫКЛ | 命令词 |
| 105 | 休眠温度 | Standby temperature | Сон температура | 命令词 |
| 106 | 打开休眠 | Standby ON | Сон ВКЛ | 命令词 |
| 107 | 关闭休眠 | Standby OFF | Сон ВЫКЛ | 命令词 |
| 108 | 休眠十秒 | Standby ten seconds | Сон десять секунд | 命令词 |
| 109 | 休眠三十秒 | Standby thirty seconds | Сон тридцать секунд | 命令词 |
| 110 | 休眠一分钟 | Standby one minute | Сон одна минута | 命令词 |
| 111 | 五分钟 | Five minutes | Пять минут | 命令词 |
| 112 | 十分钟 | Ten minutes | Десять минут | 命令词 |
| 113 | 三十分钟 | Thirty minutes | Тридцать минут | 命令词 |
| 114 | 六十分钟 | Sixty minutes | Шестьдесят минут | 命令词 |
| 115 | 打开休眠延迟 | Standby delay ON | Сон задержка ВКЛ | 命令词 |
| 116 | 关闭休眠延迟 | Standby delay OFF | Сон задержка ВЫКЛ | 命令词 |
| 117 | 华氏度 | Fahrenheit | Фаренгейт | 命令词 |
| 118 | 摄氏度 | Celsius | Цельсия | 命令词 |
| 119 | 打开屏保 | Screen saver ON | Заставка экрана ВКЛ | 命令词 |
| 120 | 关闭屏保 | Screen saver OFF | Заставка экрана ВЫКЛ | 命令词 |
| 121 | 打开检测 | Detection ON | Обнаружение ВКЛ | 命令词 |
| 122 | 关闭检测 | Detection OFF | Обнаружение ВЫКЛ | 命令词 |
| 123 | 打开安全保护 | Security ON | Безопасность ВКЛ | 命令词 |
| 124 | 关闭安全保护 | Security OFF | Безопасность ВЫКЛ | 命令词 |
| 125 | 还原温度 | Reset temperature | Сбросить температуру | 命令词 |
| 126 | 还原语言 | Reset language | Сбросить язык | 命令词 |
| 130 | 打开DC输出 | DC output ON | Выход постоянного тока ВКЛ | 命令词 |
| 131 | 启动DC输出 | Start DC output | Запуск выхода постоянного тока | 命令词 |
| 132 | 打开一键开机 | One key boot ON | Одна клавиша загрузки ВКЛ | 命令词 |
| 133 | 启动一键开机 | Start one key boot | Запуск одной клавиши загрузки | 命令词 |
| 134 | 预览界面 | Preview interface | Предварительный просмотр | 命令词 |
| 135 | 快充界面 | Fast charge interface | Быстрая зарядка | 命令词 |
| 136 | 打开短路修复 | Short circuit ON | Короткое замыкание ВКЛ | 命令词 |
| 137 | 启动短路修复 | Start short circuit | Начать короткое замыкание | 命令词 |
| 138 | 恒流模式 | Constant current mode | Режим постоянного тока | 命令词 |
| 139 | 恒压模式 | Constant voltage mode | Режим постоянного напряжения | 命令词 |
| 140 | C口曲线 | C port curve | Кривая порта C | 命令词 |
| 141 | A口曲线 | A port curve | Кривая порта A | 命令词 |
| 142 | 量程三百毫安 | Range three hundred milli ampere | Диапазон триста миллиампер | 命令词 |
| 143 | 量程二安 | Range two ampere | Диапазон два ампера | 命令词 |
| 144 | 量程三安 | Range three ampere | Диапазон три ампера | 命令词 |
| 145 | 量程五安 | Range five ampere | Диапазон пять ампер | 命令词 |
| 146 | 量程八安 | Range eight ampere | Диапазон восемь ампер | 命令词 |
| 147 | 电流清零 | Current clear | Текущая очистка | 命令词 |
| 148 | 指针界面 | Pointer interface | Интерфейс указателя | 命令词 |
| 149 | 关闭输出 | Output OFF | Выход ВЫКЛ | 命令词 |
| 151 | 八十度 | Eighty degree | Восемьдесят градусов | 命令词 |
| 152 | 八十五度 | Eighty five degree | Восемьдесят пять градусов | 命令词 |
| 153 | 九十度 | Ninety degree | Девяносто градусов | 命令词 |
| 154 | 九十五度 | Ninety five degree | Девяносто пять градусов | 命令词 |
| 155 | 一百度 | One hundred degree | Сто градусов | 命令词 |
| 156 | 一百零五度 | One hundred and five degree | Сто пять градусов | 命令词 |
| 157 | 一百一十度 | One hundred and ten degree | Сто десять градусов | 命令词 |
| 158 | 一百一十五度 | One hundred and fifteen degree | Сто пятнадцать градусов | 命令词 |
| 159 | 一百二十度 | One hundred and twenty degree | Сто двадцать градусов | 命令词 |
| 160 | 一百二十五度 | One hundred and twenty five degree | Сто двадцать пять градусов | 命令词 |
| 161 | 一百三十度 | One hundred and thirty degree | Сто тридцать градусов | 命令词 |
| 162 | 一百三十五度 | One hundred and thirty five degree | Сто тридцать пять градусов | 命令词 |
| 163 | 一百四十度 | One hundred and fourty degree | Сто сорок градусов | 命令词 |
| 164 | 一百四十五度 | One hundred and fourty five degree | Сто сорок пять градусов | 命令词 |
| 165 | 一百五十度 | One hundred and fifty degree | Сто пятьдесят градусов | 命令词 |
| 166 | 一百五十五度 | One hundred and fifty five degree | Сто пятьдесят пять градусов | 命令词 |
| 167 | 一百六十度 | One hundred and sixty degree | Сто шестьдесят градусов | 命令词 |
| 168 | 一百六十五度 | One hundred and sixty five degree | Сто шестьдесят пять градусов | 命令词 |
| 169 | 一百七十度 | One hundred and seventy degree | Сто семьдесят градусов | 命令词 |
| 170 | 一百七十五度 | One hundred and seventy five degree | Сто семьдесят пять градусов | 命令词 |
| 171 | 一百八十度 | One hundred and eighty degree | Сто восемьдесят градусов | 命令词 |
| 172 | 一百八十五度 | One hundred and eighty five degree | Сто восемьдесят пять градусов | 命令词 |
| 173 | 一百九十度 | One hundred and ninety degree | Сто девяносто градусов | 命令词 |
| 174 | 一百九十五度 | One hundred and ninety five degree | Сто девяносто пять градусов | 命令词 |
| 175 | 两百度 | Two hundred degree | Двести градусов | 命令词 |
| 176 | 二百零五度 | Two hundred and five degree | Двести пять градусов | 命令词 |
| 177 | 二百一十度 | Two hundred and ten degree | Двести десять градусов | 命令词 |
| 178 | 二百一十五度 | Two hundred and fifteen degree | Двести пятнадцать градусов | 命令词 |
| 179 | 二百二十度 | Two hundred and twenty degree | Двести двадцать градусов | 命令词 |
| 180 | 二百二十五度 | Two hundred and twenty five degree | Двести двадцать пять градусов | 命令词 |
| 181 | 二百三十度 | Two hundred and thirty degree | Двести тридцать градусов | 命令词 |
| 182 | 二百三十五度 | Two hundred and thirty five degree | Двести тридцать пять градусов | 命令词 |
| 183 | 二百四十度 | Two hundred and fourty degree | Двести сорок градусов | 命令词 |
| 184 | 二百四十五度 | Two hundred and fourty five degree | Двести сорок пять градусов | 命令词 |
| 185 | 二百五十度 | Two hundred and fifty degree | Двести пятьдесят градусов | 命令词 |
| 186 | 二百五十五度 | Two hundred and fifty five degree | Двести пятьдесят пять градусов | 命令词 |
| 187 | 二百六十度 | Two hundred and sixty degree | Двести шестьдесят градусов | 命令词 |
| 188 | 二百六十五度 | Two hundred and sixty five degree | Двести шестьдесят пять градусов | 命令词 |
| 189 | 二百七十度 | Two hundred and seventy degree | Двести семьдесят градусов | 命令词 |
| 190 | 二百七十五度 | Two hundred and seventy five degree | Двести семьдесят пять градусов | 命令词 |
| 191 | 二百八十度 | Two hundred and eighty degree | Двести восемьдесят градусов | 命令词 |
| 192 | 二百八十五度 | Two hundred and eighty five degree | Двести восемьдесят пять градусов | 命令词 |
| 193 | 二百九十度 | Two hundred and ninety degree | Двести девяносто градусов | 命令词 |
| 194 | 二百九十五度 | Two hundred and ninety five degree | Двести девяносто пять градусов | 命令词 |
| 195 | 三百度 | Three hundred degree | Триста градусов | 命令词 |
| 196 | 三百零五度 | Three hundred and five degree | Триста пять градусов | 命令词 |
| 197 | 三百一十度 | Three hundred and ten degree | Триста десять градусов | 命令词 |
| 198 | 三百一十五度 | Three hundred and fifteen degree | Триста пятнадцать градусов | 命令词 |
| 199 | 三百二十度 | Three hundred and twenty degree | Триста двадцать градусов | 命令词 |
| 200 | 三百二十五度 | Three hundred and twenty five degree | Триста двадцать пять градусов | 命令词 |
| 201 | 三百三十度 | Three hundred and thirty degree | Триста тридцать градусов | 命令词 |
| 202 | 三百三十五度 | Three hundred and thirty five degree | Триста тридцать пять градусов | 命令词 |
| 203 | 三百四十度 | Three hundred and fourty degree | Триста сорок градус | 命令词 |
| 204 | 三百四十五度 | Three hundred and fourty five degree | Триста сорок пять градус | 命令词 |
| 205 | 三百五十度 | Three hundred and fifty degree | Триста пятьдесят градус | 命令词 |
| 206 | 三百五十五度 | Three hundred and fifty five degree | Триста пятьдесят пять градус | 命令词 |
| 207 | 三百六十度 | Three hundred and sixty degree | Триста шестьдесят градус | 命令词 |
| 208 | 三百六十五度 | Three hundred and sixty five degree | Триста шестьдесят пять градус | 命令词 |
| 209 | 三百七十度 | Three hundred and seventy degree | Триста семьдесят градус | 命令词 |
| 210 | 三百七十五度 | Three hundred and seventy five degree | Триста семьдесят пять градус | 命令词 |
| 211 | 三百八十度 | Three hundred and eighty degree | Триста восемьдесят градус | 命令词 |
| 212 | 三百八十五度 | Three hundred and eighty five degree | Триста восемьдесят пять градус | 命令词 |
| 213 | 三百九十度 | Three hundred and ninety degree | Триста девяносто градус | 命令词 |
| 214 | 三百九十五度 | Three hundred and ninety five degree | Триста девяносто пять градус | 命令词 |
| 215 | 四百度 | Four hundred degree | Четыреста градус | 命令词 |
| 216 | 四百零五度 | Four hundred and five degree | Четыреста пять градус | 命令词 |
| 217 | 四百一十度 | Four hundred and ten degree | Четыреста десять градус | 命令词 |
| 218 | 四百一十五度 | Four hundred and fifteen degree | Четыреста пятнадцать градус | 命令词 |
| 219 | 四百二十度 | Four hundred and twenty degree | Четыреста двадцать градус | 命令词 |
| 220 | 四百二十五度 | Four hundred and twenty five degree | Четыреста двадцать пять градус | 命令词 |
| 221 | 四百三十度 | Four hundred and thirty degree | Четыреста тридцать градус | 命令词 |
| 222 | 四百三十五度 | Four hundred and thirty five degree | Четыреста тридцать пять градус | 命令词 |
| 223 | 四百四十度 | Four hundred and fourty degree | Четыреста сорок градус | 命令词 |
| 224 | 四百四十五度 | Four hundred and fourty five degree | Четыреста сорок пять градус | 命令词 |
| 225 | 四百五十度 | Four hundred and fifty degree | Четыреста пятьдесят градус | 命令词 |
| 351 | 提高一度 | Add one degree | Добавьте один градус | 命令词 |
| 352 | 提高两度 | Add two degree | Добавьте два градуса | 命令词 |
| 353 | 提高五度 | Add five degree | Добавьте пять градусов | 命令词 |
| 354 | 提高十度 | Add ten degree | Добавьте десять градусов | 命令词 |
| 355 | 提高二十度 | Add twenty degree | Добавьте двадцать градусов | 命令词 |
| 356 | 提高五十度 | Add fifty degree | Добавьте пятьдесят градусов | 命令词 |
| 357 | 降低一度 | Minus one degree | Минус один градус | 命令词 |
| 358 | 降低两度 | Minus two degree | Минус два градуса | 命令词 |
| 359 | 降低五度 | Minus five degree | Минус пяти градусов | 命令词 |
| 360 | 降低十度 | Minus ten degree | Минус десяти градусов | 命令词 |
| 361 | 降低二十度 | Minus twenty degree | Минус двадцать градусов | 命令词 |
| 362 | 降低五十度 | Minus fifty degree | Минус пятьдесят градусов | 命令词 |
| 401 | 风速十五 | Wind speed fifteen | Скорость ветра пятнадцать | 命令词 |
| 402 | 风速二十 | Wind speed twenty | Скорость ветра двадцать | 命令词 |
| 403 | 风速二十五 | Wind speed twenty five | Скорость ветра двадцать пять. | 命令词 |
| 404 | 风速三十 | Wind speed thirty | Скорость ветра тридцать | 命令词 |
| 405 | 风速三十五 | Wind speed thirty five | Скорость ветра тридцать пять. | 命令词 |
| 406 | 风速四十 | Wind speed fourty | Скорость ветра сорок | 命令词 |
| 407 | 风速四十五 | Wind speed fourty five | Скорость ветра сорок пять. | 命令词 |
| 408 | 风速五十 | Wind speed fifty | Скорость ветра пятьдесят | 命令词 |
| 409 | 风速五十五 | Wind speed fifty five | Скорость ветра пятьдесят пять. | 命令词 |
| 410 | 风速六十 | Wind speed sixty | Скорость ветра шестьдесят | 命令词 |
| 411 | 风速六十五 | Wind speed sixty five | Скорость ветра шестьдесят пять. | 命令词 |
| 412 | 风速七十 | Wind speed seventy | Скорость ветра семьдесят | 命令词 |
| 413 | 风速七十五 | Wind speed seventy five | Скорость ветра семьдесят пять. | 命令词 |
| 414 | 风速八十 | Wind speed eighty | Скорость ветра восемьдесят | 命令词 |
| 415 | 风速八十五 | Wind speed eighty five | Скорость ветра восемьдесят пять | 命令词 |
| 416 | 风速九十 | Wind speed ninety | Скорость ветра девяносто | 命令词 |
| 417 | 风速九十五 | Wind speed ninety five | Скорость ветра девяносто пять. | 命令词 |
| 418 | 风速一百 | Wind speed one hundred | Скорость ветра сто | 命令词 |
| 419 | 风速一百零五 | Wind speed one hundred and five | Скорость ветра сто пять | 命令词 |
| 420 | 风速一百一十 | Wind speed one hundred and ten | Скорость ветра сто десять | 命令词 |
| 421 | 风速一百一十五 | Wind speed one hundred and fifteen | Скорость ветра сто пятнадцать | 命令词 |
| 422 | 风速一百二十 | Wind speed one hundred and twenty | Скорость ветра сто двадцать | 命令词 |
| 423 | 风速一百二十五 | Wind speed one hundred and twenty five | Скорость ветра сто двадцать пять | 命令词 |
| 424 | 风速一百三十 | Wind speed one hundred and thirty | Скорость ветра сто тридцать | 命令词 |
| 425 | 风速一百三十五 | Wind speed one hundred and thirty five | Скорость ветра сто тридцать пять. | 命令词 |
| 426 | 风速一百四十 | Wind speed one hundred and fourty | Скорость ветра сто сорок | 命令词 |
| 427 | 风速一百四十五 | Wind speed one hundred and fourty five | Скорость ветра сто сорок пять. | 命令词 |
| 428 | 风速一百五十 | Wind speed one hundred and fifty | Скорость ветра сто пятьдесят | 命令词 |
| 429 | 风速十 | Wind speed ten | Скорость ветра десять | 命令词 |
| 501 | 风速加一 | Wind speed add one | Скорость ветра плюс один | 命令词 |
| 502 | 风速加二 | Wind speed add two | Скорость ветра плюс два | 命令词 |
| 503 | 风速加五 | Wind speed add five | Скорость ветра плюс пять. | 命令词 |
| 504 | 风速加十 | Wind speed add ten | Скорость ветра плюс десять | 命令词 |
| 505 | 风速减一 | Wind speed minus one | Скорость ветра минус один | 命令词 |
| 506 | 风速减二 | Wind speed minus two | Скорость ветра минус два | 命令词 |
| 507 | 风速减五 | Wind speed minus five | Скорость ветра минус пять | 命令词 |
| 508 | 风速减十 | Wind speed minus ten | Скорость ветра минус десять | 命令词 |
| 700 | 四点二伏 | Four point two volt | Четыре целых две десятых вольта | 命令词 |
| 701 | 四点五伏 | Four point five volt | Четыре целых пять десятых вольта | 命令词 |
| 702 | 一伏 | One volt | Один вольт | 命令词 |
| 703 | 二伏 | Two volt | Два вольта | 命令词 |
| 704 | 三伏 | Three volt | Три вольта | 命令词 |
| 705 | 四伏 | Four volt | Четыре вольта | 命令词 |
| 706 | 五伏 | Five volt | Пять вольт | 命令词 |
| 707 | 六伏 | Six volt | Шесть вольт | 命令词 |
| 708 | 七伏 | Seven volt | Семь вольт | 命令词 |
| 709 | 八伏 | Eight volt | Восемь вольт | 命令词 |
| 710 | 九伏 | Nine volt | Девять вольт | 命令词 |
| 711 | 十伏 | Ten volt | Десять вольт | 命令词 |
| 712 | 十一伏 | Eleven volt | Одиннадцать вольт | 命令词 |
| 713 | 十二伏 | Twelve volt | Двенадцать вольт | 命令词 |
| 714 | 十三伏 | Thirteen volt | Тринадцать вольт | 命令词 |
| 715 | 十四伏 | Fourteen volt | Четырнадцать вольт | 命令词 |
| 716 | 十五伏 | Fifteen volt | Пятнадцать вольт | 命令词 |
| 717 | 十六伏 | Sixteen volt | Шестнадцать вольт | 命令词 |
| 718 | 十七伏 | Seventeen volt | Семнадцать вольт | 命令词 |
| 719 | 十八伏 | Eighteen volt | Восемнадцать вольт | 命令词 |
| 720 | 十九伏 | Nineteen volt | Девятнадцать вольт | 命令词 |
| 721 | 二十伏 | Twenty volt | Двадцать вольт | 命令词 |
| 722 | 二十一伏 | Twenty one volt | Двадцать один вольт | 命令词 |
| 723 | 二十二伏 | Twenty two volt | Двадцать два вольта | 命令词 |
| 724 | 二十三伏 | Twenty three volt | Двадцать три вольта | 命令词 |
| 725 | 二十四伏 | Twenty four volt | Двадцать четыре вольта | 命令词 |
| 726 | 二十五伏 | Twenty five volt | Двадцать пять вольт | 命令词 |
| 727 | 二十六伏 | Twenty six volt | Двадцать шесть вольт | 命令词 |
| 728 | 二十七伏 | Twenty seven volt | Двадцать семь вольт | 命令词 |
| 729 | 二十八伏 | Twenty eight volt | Двадцать восемь вольт | 命令词 |
| 730 | 二十九伏 | Twenty nine volt | Двадцать девять вольт | 命令词 |
| 731 | 三十伏 | Thirty volt | Тридцать вольт | 命令词 |
| 732 | 三十一伏 | Thirty one volt | Тридцать один вольт | 命令词 |
| 733 | 三十二伏 | Thirty two volt | Тридцать два вольта | 命令词 |
| 850 | 四点一安 | Four point one ampere | Четыре целых одна десятая ампера | 命令词 |
| 851 | 两安 | Two ampere | Два ампера | 命令词 |
| 852 | 一安 | One ampere | Один ампер | 命令词 |
| 853 | 二安 | Two ampere | Два ампера | 命令词 |
| 854 | 三安 | Three ampere | Три ампера | 命令词 |
| 855 | 四安 | Four ampere | Четыре ампера | 命令词 |
| 856 | 五安 | Five ampere | Пять ампер | 命令词 |
| 857 | 六安 | Six ampere | Шесть ампер | 命令词 |
| 858 | 七安 | Seven ampere | Семь ампер | 命令词 |
| 859 | 八安 | Eight ampere | Восемь ампер | 命令词 |
| 900 | 加零点一伏 | Add zero point one volt | Добавьте ноль целых одна десятая вольта | 命令词 |
| 901 | 加零点二伏 | Add zero point two volt | Добавьте ноль целых две десятых вольта | 命令词 |
| 902 | 加零点五伏 | Add zero point five volt | Добавьте ноль целых пять десятых вольта | 命令词 |
| 903 | 减零点一伏 | Minus zero point one volt | Минус ноль целых одна десятая вольта | 命令词 |
| 904 | 减零点二伏 | Minus zero point two volt | Минус ноль целых две десятые вольта | 命令词 |
| 905 | 减零点五伏 | Minus zero point five volt | Минус ноль целых пять десятых вольта | 命令词 |
| 906 | 加零点一安 | Add zero point one ampere | Добавьте ноль целых одна десятая ампера | 命令词 |
| 907 | 加零点二安 | Add zero point two ampere | Добавьте ноль целых две десятых ампера | 命令词 |
| 908 | 加零点五安 | Add zero point five ampere | Добавьте ноль целых пять десятых ампера | 命令词 |
| 909 | 减零点一安 | Minus zero point one ampere | Минус ноль целых одна десятая ампера | 命令词 |
| 910 | 减零点二安 | Minus zero point two ampere | Минус ноль целых две десятых ампера | 命令词 |
| 911 | 减零点五安 | Minus zero point five ampere | Минус ноль целых пять десятых ампера | 命令词 |
| 950 | 工作十秒 | Working ten seconds | Работает десять секунд | 命令词 |
| 951 | 工作三十秒 | Working thirty seconds | Работает тридцать секунд | 命令词 |
| 952 | 工作一分钟 | Working one minute | Работает одну минуту | 命令词 |
| 1000 | 测量界面 | Detection interface | Интерфейс измерения | 命令词 |
| 1001 | 量程五十毫安 | Range fifty milli ampere | Диапазон пятьдесят миллиампер | 命令词 |
| 1002 | 量程二点五安 | Range two point five ampere | Диапазон два с половиной ампера | 命令词 |
| 1003 | 曲线低速 | Curve low speed | Кривая, низкая скорость | 命令词 |
| 1004 | 曲线中速 | Curve medium speed | Кривая средней скорости | 命令词 |
| 1005 | 曲线高速 | Curve high speed | Кривая, высокая скорость | 命令词 |
| 1100 | 亮度十 | Brightness ten | Яркость десять | 命令词 |
| 1101 | 亮度二十 | Brightness twenty | яркость двадцать | 命令词 |
| 1102 | 亮度三十 | Brightness thirty | Яркость тридцать | 命令词 |
| 1103 | 亮度四十 | Brightness fourty | яркость сорок | 命令词 |
| 1104 | 亮度五十 | Brightness fifty | Яркость пятьдесят | 命令词 |
| 1105 | 亮度六十 | Brightness sixty | Яркость шестьдесят | 命令词 |
| 1106 | 亮度七十 | Brightness seventy | Яркость семьдесят | 命令词 |
| 1107 | 亮度八十 | Brightness eighty | Яркость восемьдесят | 命令词 |
| 1108 | 亮度九十 | Brightness ninety | Яркость девяносто | 命令词 |
| 1109 | 亮度一百 | Brightness one hundred | Яркость сто | 命令词 |
| 1110 | 亮度加一 | Brightness add one | Яркость плюс один | 命令词 |
| 1111 | 亮度加二 | Brightness add two | Яркость плюс два | 命令词 |
| 1112 | 亮度加五 | Brightness add five | Яркость плюс пять | 命令词 |
| 1113 | 亮度加十 | Brightness add ten | Яркость плюс десять | 命令词 |
| 1114 | 打开联动 | Interconnection ON | Взаимосвязь ВКЛ | 命令词 |
| 1115 | 关闭联动 | Interconnection OFF | Взаимосвязь ВЫКЛ | 命令词 |
|  | 中文命令词 |  |  |  |
|  | 1、一般为4-6个字，4个字最佳，过短容误识高，过长不便用户呼叫和记忆； |  |  |  |
|  | 2、命令词中相邻汉字的声韵母区分度越大越好； |  |  |  |
|  | 3、符合用户的语言习惯，是常用的说法，内容具体直接； |  |  |  |
|  | 4、应避免使用日常用语，如：“吃饭啦”; |  |  |  |
|  | 5、生僻字和零声母字应尽量避免，如“语音识别”中“语音”两个字均为零声母字; |  |  |  |
|  | 6、命令词中的字最好不要有语气词，如“啊”、“呢”等; |  |  |  |
|  | 7、应避免使用叠词，如：“你好你好”; |  |  |  |
|  | 8、中文命令词中只能由纯汉字组成,不允许有空格,逗号等其他字符; |  |  |  |
|  | 9、命令词中的数字需要以汉字表示，如“调高一度”、“二十六度” |  |  |  |
|  | 10、若您还未确定命令词，建议您从平台的“命令词推荐”中选择。 |  |  |  |
| 命令词推荐【https://document.chipintelli.com/%E8%BD%AF%E4%BB%B6%E5%BC%80%E5%8F%91/%E5%91%BD%E4%BB%A4%E8%AF%8D%E6%8E%A8%E8%8D%90/】 |  |  |  |  |
| 唤醒词推荐【https://document.chipintelli.com/%E8%BD%AF%E4%BB%B6%E5%BC%80%E5%8F%91/%E5%94%A4%E9%86%92%E8%AF%8D%E6%8E%A8%E8%8D%90/】 |  |  |  |  |

Slugs de comando (`allcmdword_sort.tsv`, coluna 6) — forma canônica para paridade:

```text
hello-aisha, connect-power, disconnect-power, connect-hot-air-gun, disconnect-hot-air-gun, connect-soldering-station, disconnect-soldering-station, open-sesame, sesame-air, sesame-solder, sesame-power, system-settings, dark-mode, light-mode, sound-on, sound-off, switch-to-chinese, switch-to-english, switch-to-russian, check-update, download-update, yes, no, reset, m-one-channel, m-two-channel, m-three-channel, save, curve-interface, digital-interface, unlock, network-on, network-off, home, next, rapid-mode, standard-mode, soft-mode, force-heating, continuous-heating, cold-air-mode, continuous-cold-air, stop-heating, segment-dismantle, curve-dismantle, standby-wind-speed, switch-to-user-one, switch-to-user-two, switch-to-user-three, remove-central-processing-unit, install-central-processing-unit, remove-android-hard-disk, iphone-glue-cleaning, remove-main-board-socket, left-channel, right-channel, temperature-compensation, compensation-on, compensation-off, standby-temperature, standby-on, standby-off, standby-ten-seconds, standby-thirty-seconds, standby-one-minute, five-minutes, ten-minutes, thirty-minutes, sixty-minutes, standby-delay-on, standby-delay-off, fahrenheit, celsius, screen-saver-on, screen-saver-off, detection-on, detection-off, security-on, security-off, reset-temperature, reset-language, dc-output-on, start-dc-output, one-key-boot-on, start-one-key-boot, preview-interface, fast-charge-interface, short-circuit-on, start-short-circuit, constant-current-mode, constant-voltage-mode, c-port-curve, a-port-curve, range-three-hundred-milli-ampere, range-two-ampere, range-three-ampere, range-five-ampere, range-eight-ampere, current-clear, pointer-interface, output-off, eighty-degree, eighty-five-degree, ninety-degree, ninety-five-degree, one-hundred-degree, one-hundred-and-ten-degree, one-hundred-and-fifteen-degree, one-hundred-and-twenty-degree, one-hundred-and-thirty-degree, one-hundred-and-fourty-degree, one-hundred-and-fifty-degree, one-hundred-and-sixty-degree, one-hundred-and-seventy-degree, one-hundred-and-eighty-degree, one-hundred-and-ninety-degree, two-hundred-degree, two-hundred-and-ten-degree, two-hundred-and-fifteen-degree, two-hundred-and-twenty-degree, two-hundred-and-thirty-degree, two-hundred-and-fourty-degree, two-hundred-and-fifty-degree, two-hundred-and-sixty-degree, two-hundred-and-seventy-degree, two-hundred-and-eighty-degree, two-hundred-and-ninety-degree, three-hundred-degree, three-hundred-and-ten-degree, three-hundred-and-fifteen-degree, three-hundred-and-twenty-degree, three-hundred-and-thirty-degree, three-hundred-and-fourty-degree, three-hundred-and-fifty-degree, three-hundred-and-sixty-degree, three-hundred-and-seventy-degree, three-hundred-and-eighty-degree, three-hundred-and-ninety-degree, four-hundred-degree, four-hundred-and-ten-degree, four-hundred-and-fifteen-degree, four-hundred-and-twenty-degree, four-hundred-and-thirty-degree, four-hundred-and-fourty-degree, four-hundred-and-fifty-degree, increase-one-degree, increase-two-degree, increase-five-degree, increase-ten-degree, increase-twenty-degree, increase-fifty-degree, reduce-one-degree, reduce-two-degree, reduce-five-degree, reduce-ten-degree, reduce-twenty-degree, reduce-fifty-degree, wind-speed-fifteen, wind-speed-twenty, wind-speed-twenty-five, wind-speed-thirty, wind-speed-thirty-five, wind-speed-fourty, wind-speed-fourty-five, wind-speed-fifty, wind-speed-fifty-five, wind-speed-sixty, wind-speed-sixty-five, wind-speed-seventy, wind-speed-seventy-five, wind-speed-eighty, wind-speed-eighty-five, wind-speed-ninety, wind-speed-ninety-five, wind-speed-one-hundred, wind-speed-one-hundred-and-five, wind-speed-one-hundred-and-ten, wind-speed-one-hundred-and-fifteen, wind-speed-one-hundred-and-twenty, wind-speed-one-hundred-and-twenty-five, wind-speed-one-hundred-and-thirty, wind-speed-one-hundred-and-thirty-five, wind-speed-one-hundred-and-fourty, wind-speed-one-hundred-and-fourty-five, wind-speed-one-hundred-and-fifty, wind-speed-increase-one, wind-speed-increase-two, wind-speed-increase-five, wind-speed-increase-ten, wind-speed-reduce-one, wind-speed-reduce-two, wind-speed-reduce-five, wind-speed-reduce-ten, four-point-two-volt, four-point-five-volt, one-volt, two-volt, three-volt, four-volt, five-volt, six-volt, seven-volt, eight-volt, nine-volt, ten-volt, eleven-volt, twelve-volt, thirteen-volt, fourteen-volt, fifteen-volt, sixteen-volt, seventeen-volt, eighteen-volt, nineteen-volt, twenty-volt, twenty-one-volt, twenty-two-volt, twenty-three-volt, twenty-four-volt, twenty-five-volt, twenty-six-volt, twenty-seven-volt, twenty-eight-volt, twenty-nine-volt, thirty-volt, thirty-one-volt, thirty-two-volt, four-point-one-ampere, one-ampere, two-ampere, three-ampere, four-ampere, five-ampere, six-ampere, seven-ampere, eight-ampere, add-zero-point-one-volt, add-zero-point-two-volt, add-zero-point-five-volt, minus-zero-point-one-volt, minus-zero-point-two-volt, minus-zero-point-five-volt, add-zero-point-one-ampere, add-zero-point-two-ampere, add-zero-point-five-ampere, minus-zero-point-one-ampere, minus-zero-point-two-ampere, minus-zero-point-five-ampere, working-ten-seconds, working-thirty-seconds, working-one-minute
```

## 5. Funções deduzidas

A partir dos changelogs, nomes de recursos, endpoints e formatos:

- **Esquemas de motherboard** — visualização de wiring diagrams por modelo; adicionados continuamente (ex.: iPhxne18 Duo, A2485_820-02100-A, OPP A6/A6Pro/Realme 14 Pro, DJ Mini5Pro).
- **Imagens físicas e mapas de posição** — galeria por modelo (ex.: MZ 22, SX A15 A156U1, Xiaomi 17, Red MI K90 Pro Max).
- **Tabela de resistências** — valores por modelo, com medição e análise de protocolo.
- **Cadeia de sinais** — dados de signal chain por modelo (Xiaomi Mix Flip/Fold/Fold2).
- **Detecção de corrente /charging** — “充电检测” com análise de resistência e protocolo; download de dados de corrente.
- **Consulta de número de série da Apple** — serial number query com validação e feedback de erro.
- **Fault Remark / Fault Tickets** — anotações de falhas com imagem (picMD5), CRUD via API.
- **Voice control (“Aisha”)** — wake word `Hello, Aisha` / `小爱小爱`; comandos para ligar/desligar fontes, estação de ar quente, estação de solda, exaustor, volume, standby, idioma, tema, atualização; comandos por dispositivo (BS08, H312, T420DS etc.).
- **Conta e sistema** — login/signup, reset de senha, perfil, nick, termos, feedback, promoção, ranking/pontos, pagamentos (`trade/account/charge`), mall.
- **Atualização automática** — verificação de versão por `fileName`, download via CDN `updates.cdn.jcidtech.com`.
- **Área automotiva** — diagramas e peças de carro (`*car.log`, `car2MM4.jar`, `carHelp2MM4.jar`, `pinRcar.jar`).
- **Área EagleTeam** — seção专项 (zone) adicionada em 2024-10.
- **Integração com loja** — `shop.jcdrawing.com` com token de login; links Taobao por modelo.
- **Firmware / dispositivos JCID** — flashing via USB serial (CH341SER driver incluído), loops `stty -F /dev/ttyS1 speed 230400`.

## 6. URLs e endpoints

```text
https://api.jcidtech.com/
https://api.jcidtech.com/api/v1/aixun_config_file_new_controller/query
https://api.jcidtech.com/api/v1/aixun_option_controller/query
https://api.jcidtech.com/api/v1/anti_counterfeit_controller/query
https://api.jcidtech.com/api/v1/drawing_current_analysis_controller/add
https://api.jcidtech.com/api/v1/drawing_current_analysis_controller/query_list
https://api.jcidtech.com/api/v1/drawing_device_specs_controller/query_specs_list
https://api.jcidtech.com/api/v1/drawing_fault_remark_controller/add
https://api.jcidtech.com/api/v1/drawing_fault_remark_controller/delete
https://api.jcidtech.com/api/v1/drawing_fault_remark_controller/feedback_add
https://api.jcidtech.com/api/v1/drawing_fault_remark_controller/modify
https://api.jcidtech.com/api/v1/drawing_fault_remark_controller/query_list
https://api.jcidtech.com/api/v1/drawing_function_note_controller/add
https://api.jcidtech.com/api/v1/drawing_function_note_controller/query_byparams
https://api.jcidtech.com/api/v1/drawing_raffle_recharge_controller/query
https://api.jcidtech.com/api/v1/drawing_raffle_recharge_controller/recharge
https://api.jcidtech.com/api/v1/drawing_usage_log_controller/add
https://apis.jcidtech.com/api/v1/drawing_external_links_controller/taobaoUrl1..4
https://apis.jcidtech.com/uploads/drawingCurrentData/%1
https://drawing.jcidtech.com/api/v1/auth/login?username=%1&password=%2&platform=%3
https://drawing.jcidtech.com/api/v1/auth/password/reset
https://drawing.jcidtech.com/api/v1/auth/register/verify/code
https://drawing.jcidtech.com/api/v1/auth/resetpwd/verify/code
https://drawing.jcidtech.com/api/v1/auth/signup
https://drawing.jcidtech.com/api/v1/file/version?fileName=%1
https://drawing.jcidtech.com/api/v1/icar/menu?path=%1
https://drawing.jcidtech.com/api/v1/mall/commodity/getDrawingItemAll
https://drawing.jcidtech.com/api/v1/mall/commodity/list?category=%1
https://drawing.jcidtech.com/api/v1/mall/order/create
https://drawing.jcidtech.com/api/v1/trade/account/charge
https://drawing.jcidtech.com/api/v1/trade/integral/charge
https://drawing.jcidtech.com/api/v1/trade/records/list?recordType=car
https://drawing.jcidtech.com/api/v1/translate
https://drawing.jcidtech.com/api/v1/universal/file/common/%1
https://drawing.jcidtech.com/api/v1/user/agreement/modify
https://drawing.jcidtech.com/api/v1/user/behavior/report
https://drawing.jcidtech.com/api/v1/user/feedback/list?status=%1&platform=0/1
https://drawing.jcidtech.com/api/v1/user/feedback/solved/list?keyword=%1&page=%2&size=%3&platform=0/1
https://drawing.jcidtech.com/api/v1/user/feedback/submit
https://drawing.jcidtech.com/api/v1/user/nickname/modify
https://drawing.jcidtech.com/api/v1/user/password/modify
https://drawing.jcidtech.com/api/v1/user/pin/createPinRBatch
https://drawing.jcidtech.com/api/v1/user/pin/createPinVBatch
https://drawing.jcidtech.com/api/v1/user/pin/queryPinRList?createAccount=%1&accountType=%2
https://drawing.jcidtech.com/api/v1/user/profile
https://drawing.jcidtech.com/api/v1/user/promotion/info
https://drawing.jcidtech.com/api/v1/user/promotion/link
https://drawing.jcidtech.com/api/v1/user/promotion/records?index=%1&size=%2
https://drawing.jcidtech.com/api/v1/word/bank/list
https://drawing.jcidtech.com/api/v1/word/bank/query
https://shop.jcdrawing.com/pc/account/login?token=%1&from=jcid
https://updates.cdn.jcidtech.com/api/v1/drawing_updates_cdn_controller/download?filename=%1&v=
https://drawing.jcidtech.com%1
cn.proxy.jcidtech.com
```

Chave de crash report presente: `crashReporterKey = f38183db44f1c6f2a7585b787dd34fc5bc3434d5`.

## 7. Formatos e decodificação

- **`.log` zlib**: `78 9C` + zlib → UTF-8. 6 arquivos decodificados.
- **`Chinese_SimplifiedSoft.log`**: magic `78 02 00 00` + `[u32 LE length][UTF-8]`; 631 registros.
- **`localVer.dat`**: magic `8C 4D 19 11` + registros `[u32 LE length][payload]`; payload 0 = JSON `{"userId": "hfihtdxx@tyzziz.qzz.io"}`, payload 1 = `23:44:30`, payload 2 = `carHelp2MM4.jar`.
- **QResource (Qt6)**: tabela de nomes com `[u16 BE chars][u32 hash][UTF-16BE name]` em `0xA35CF0..0xA3EA34`; 442 nomes. Struct表格 de 24 bytes com magic 2 detectada em várias regiões.
- **`.xlsx`**: lido via `zipfile` + `sharedStrings.xml` (openpyxl não instalado); 16 planilhas em TSV.
- **`JCID_*.bin`**: cabeçalho `JCID` + nome/versão em ASCII padded com `FF`; firmware Linux embarcado com comandos `syscfg encode`, `stty 230400`.
- **`device_temporary_config.xml`**: base64 → 26.816 bytes de blob criptografado (sem zlib/gzip).
- **`.jcvf`, `.jmps`, `.jmsg`, `.jmpf`, `*.jar`**: entropia ~7.99 — criptografados (QAESEncryption está linkado no EXE).

## 8. JARs e classes Java

Os oito JARs em `jcf/` **não são ZIPs válidos** — estão criptografados:

```text
BUS2MM4.jar          76.450 B
CD012MM4.jar          4.901 B
MBC2MM4.jar          18.423 B
carHelp2MM4.jar     411.028 B
hdmq2MM4.jar          7.447 B
lang2MM4.jar        800.704 B
mp2MM4.jar              249 B
pinR.jar            210.270 B
```

Testes realizados: zlib/gzip em offsets, XOR de 1 a 4 bytes derivado de `PK\x03\x04`,
XOR com MD5/SHA1/SHA256 de nomes de arquivo, AES-128/192/256 ECB/CBC com 739 chaves candidatas
extraídas do EXE (incluindo `jcidkey`, `TopSecret`, `crashReporterKey`) — nenhum produced `PK`.
O EXE contém `QAESEncryption` e `QuaGzipFile`, confirmando AES + gzip no pipeline.
Não há Java/javap instalado; CFR não foi baixado. Nenhuma classe Java recuperada até aqui.
Nomes de JAR adicionais referenciados no EXE: `JCBDC2MM4.jar`, `car2MM4.jar`, `pinRcar.jar`, `LangCar2MM4Jar`, `Car2MM4Jar`.

## 9. Mapeamento arquivo → função

```text
JCI Drawing.exe                 EXE Qt6 principal; contém QResource (PNG/SVG) e QAESEncryption
JCI Drawing Update.exe          atualizador
QtClient.exe / QtWebEngineProcess.exe / Snip.exe   componentes auxiliares
Qt6*.dll                        runtime Qt6 (Widgets, Qml, Quick, WebEngine, SerialPort, TextToSpeech...)
D3Dcompiler_47.dll, opengl32sw.dll   renderização
libimobiledevice / libplist / libusbmuxd / libusb0 / libcrypto / libssl   suporte a iOS e USB
jcf/*.jar                       módulos de modelo/dados (criptografados)
jcf/serverFile2MM4.jcvf         arquivo de serviço criptografado (~620 KB)
jcf/FaultRemark.jmps            banco de anotações de falhas criptografado
jcf/PSpecs0..6.jmps             specs de dispositivos por faixa (criptografado)
jcf/FaultTickets.jmsg           tickets de falha (criptografado)
jcf/IDS_*_Duo_*.jmpf            diagrama/tipo de falha iPhxne18 Duo (19,8 MB / 55 KB)
jcf/*.bin                       firmware JCID para programadores
jcf/jcPcb{EN,CN,TR}{,car}.log   changelogs por idioma e linha de produto
lan/Chinese_SimplifiedSoft.log  changelog chinês em formato de registros length-prefixed
jcf/localVer.dat                metadata local: userId, hora, jar ativo
temporary/device_temporary_config.xml  config temporária do dispositivo (base64+AES)
downdata/JCID_D11_offical_standard.json  árvore de modelos padrão D11
downdata/img/*.png              ícones de 45 modelos de dispositivo
downdata/voiceEntries/*.xlsx    tabelas de comandos de voz por modelo
downdata/JC_M_P2408/*.bin       firmware do programador P2408 v1.26/1.27
translations/qt_*.qm            traduções do runtime Qt (29 idiomas)
resources/*                     ICU, WebEngine PAK, V8 snapshot
```

## 10. Ferramentas entregues

- `extract_all.py` — logs, JARs, localVer, JSON, XML, XLSX e análise de blobs.
- `extract_qt_resources.py` — extrator QResource Qt6 funcional (árvore de nomes + varredura de blobs).
- `fix_chinese_log.py` — decodificador do formato `78 02`.
- `probe*.py` — sondagens de formatos (documentação técnica do processo).
