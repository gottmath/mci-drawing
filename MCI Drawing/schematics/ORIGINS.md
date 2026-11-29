# ORIGINS — esquemáticos e PDFs de reparo iPhone

Fonte: `https://www.applintrnl.app/schematics/iPhone/` (listagem HTTP pública, sem login e sem pagamento).
Total validado: 43 PDFs, 105.81 MB.

## Critério de seleção

- Prioridade: schematic completo > component marking/explain > circuito de microfone > power-on pin/boot point > image/location > diode value > repair case.
- Cobertura: 6–7 PDFs por geração (11, 12, 13, 14, 15), todos os PDFs disponíveis na 16, mais 6 PDFs gerais de reparo.
- Quando havia muitos candidatos (ex.: Block Diagram com 31 arquivos), escolhi os menores e mais relevantes para o projeto MCI Drawing (foco em microfone/placa).
- Arquivos `.pcb` (AP/BB PCB layer, YiDianTong) foram ignorados: o escopo pede somente PDFs.
- Validação: assinatura `%PDF` nos 4 primeiros bytes; qualquer HTML/página de erro foi descartado.

## de_fontes_bloqueadas

- Nenhuma fonte com login/pagamento foi usada.
- A listagem respondeu HTTP 429 (rate limit) intermitente durante o crawl; todas as requisições foram recuperadas com backoff exponencial e delay de ~0,9 s. Nenhum arquivo descartado por isso.
- `iPhone13Pro`, `iPhone13mini` e `iPhone13ProMAX` não expõem arquivo `Schematic` próprio na fonte; cobertura feita via `Component explain`, `image`, `startup short contact` e esquemas de referência da geração.
- `iPhone16_16Plus` e `iPhone16Pro_ProMax` só publicam PDFs de componente/imagem/bloco no diretório raiz; o restante são arquivos `.pcb`, fora do escopo.

## Inventário

| URL exata | Nome salvo | Tamanho | SHA-256 | Modelo |
|---|---|---:|---|---|
| https://www.applintrnl.app/schematics/iPhone/6~11ProMax%20Hard%20Disk%20Capacity%20Identification.pdf | General_HDD_Capacity_ID_6-to-11ProMax.pdf | 1,58 MB | 3dc8894b2356422df31cd8ee1439198a7c6955729e667c9e44eb89de1ce59302 | Geral / multi-modelo |
| https://www.applintrnl.app/schematics/iPhone/6~14ProMAX%20Power-on%20pin.pdf | General_PowerOn_Pin_6-to-14ProMAX.pdf | 2,24 MB | 1e7c43495a340aba4290dd9b3be79cd3a708497c17e35abfe8dd62bb90342f6a | Geral / multi-modelo |
| https://www.applintrnl.app/schematics/iPhone/IOS%20restart%20analysis.pdf | General_iOS_Restart_Analysis.pdf | 0,72 MB | 2df58100c15a1462693b098e5a85fefddaabc8f291b7dc3cfd0011ec0909d693 | Geral / multi-modelo |
| https://www.applintrnl.app/schematics/iPhone/iPhone%20NAND%20flash%20capacity%20identification.pdf | General_NAND_Flash_Capacity_ID.pdf | 1,56 MB | 0792f6dff36b9edb13a2b36feb656a77a186b3d0917e678fd0d47eb4be2f6271 | Geral / multi-modelo |
| https://www.applintrnl.app/schematics/iPhone/iPhone&iPad%20Component%20substitution%20table.pdf | General_iPhone_iPad_Component_Substitution.pdf | 1,29 MB | 192e6659474915ae177190336f411285467d55d7270281fa6e737a8d5c99ab58 | Geral / multi-modelo |
| https://www.applintrnl.app/schematics/iPhone/iphone%20Fault%20maintenance%20ideas.pdf | General_Fault_Maintenance_Ideas.pdf | 1,83 MB | c62a4416d8711e094a56405992d16ad51f0f27d70f8fefe4302192b81dabd20a | Geral / multi-modelo |
| https://www.applintrnl.app/schematics/iPhone/iPhone11/Schematic%20and%20boardview/iPhone11%20Schematic.pdf | iPhone11_Schematic.pdf | 5,96 MB | f3a37a6c355887743be30df5f21551dfdd0fc249be8bc3323897c7238b8a342d | iPhone11 |
| https://www.applintrnl.app/schematics/iPhone/iPhone11/Schematic%20and%20boardview/iPhone11%20Component%20marking.pdf | iPhone11_Component_Marking.pdf | 0,86 MB | b6fec83fb6fa6bfc53e96c44ffd31b7fd7b645ad93f07439bbd0caea89f61b35 | iPhone11 |
| https://www.applintrnl.app/schematics/iPhone/iPhone11Pro_ProMax/Schematic%20and%20boardview/iPhone11Pro&ProMAX-Schematic%20820-01682+820-01508.pdf | iPhone11Pro_ProMAX_Schematic_820-01682_820-01508.pdf | 1,97 MB | fb5dcf5fcdc61df0b8561feadb3b5ce23a9e110c7510854631bdffd6a8b34d55 | iPhone11Pro_ProMax |
| https://www.applintrnl.app/schematics/iPhone/iPhone11Pro_ProMax/Schematic%20and%20boardview/iPhone11Pro&ProMAX-Component%20comment.pdf | iPhone11Pro_ProMAX_Component_Comment.pdf | 0,92 MB | 28af6095447d24e17f103a918c25e1ea39dca27736d8f31982fe7f27478c88ef | iPhone11Pro_ProMax |
| https://www.applintrnl.app/schematics/iPhone/iPhone11/Block%20Diagram/1%E3%80%81iPhone%2011%20Power%20on%20principle.pdf | iPhone11_Block_PowerOn_Principle.pdf | 0,48 MB | c47270e4ff697edf83eb6ee6d55cf4991f6017e7593b4a86d0dd136f47d9ff22 | iPhone11 |
| https://www.applintrnl.app/schematics/iPhone/iPhone11/Block%20Diagram/14%E3%80%81iPhone%2011%20Microphone.pdf | iPhone11_Block_Microphone.pdf | 0,73 MB | c89bead0935f54cdcb0fe07c734fb031813f7770482058d6f282a64d4716373c | iPhone11 |
| https://www.applintrnl.app/schematics/iPhone/iPhone12_12Pro/Schematic%20and%20boardview/iPhone12&12Pro%20Schematic%20820-01970+820-01955.pdf | iPhone12_12Pro_Schematic_820-01970_820-01955.pdf | 3,33 MB | 68acfe01e2170f0e1e2da387a442ddd28b26b7a4d8265a43dce37f25611613fe | iPhone12_12Pro |
| https://www.applintrnl.app/schematics/iPhone/iPhone12mini/Schematic%20and%20boardview/iPhone12mini%20Schematic%20(Self%20drawn%20version).pdf | iPhone12mini_Schematic_SelfDrawn.pdf | 3,17 MB | 0261830d8e0cd73174b6db5c5fe8a87746be27e5ae8b12aab586fba6b0ac87f9 | iPhone12mini |
| https://www.applintrnl.app/schematics/iPhone/iPhone12ProMax/Schematic%20and%20boardview/iPhone12ProMax%20schematic%20820-01940+820-01971.pdf | iPhone12ProMax_Schematic_820-01940_820-01971.pdf | 4,98 MB | 45b024745b1fa7e5c4b2f9dc308eb1d2112906f7d7665f5eedefe07c1f7689be | iPhone12ProMax |
| https://www.applintrnl.app/schematics/iPhone/iPhone12ProMax/Schematic%20and%20boardview/iphone12ProMax%20Component%20explain.pdf | iPhone12ProMax_Component_Explain.pdf | 0,2 MB | a1969ccbcad3a89cdece668131ade0a5733c2bb2feafa40bd41e46650d93bc3d | iPhone12ProMax |
| https://www.applintrnl.app/schematics/iPhone/iPhone12_12Pro/Block%20Diagram/16.iPhone12&.iPhone12Pro%20Microphone%20circuit.pdf | iPhone12_12Pro_Block_Microphone_Circuit.pdf | 0,63 MB | 95628a48973d78997b6f7403c14041b8de1044697b2362fd58968b5815b8a00e | iPhone12_12Pro |
| https://www.applintrnl.app/schematics/iPhone/iPhone12ProMax/Block%20Diagram/16%E3%80%81iPhone%2012ProMax%20mic.pdf | iPhone12ProMax_Block_Microphone.pdf | 0,96 MB | 5c72eb028b5e5eeb74d9a6d90058ffc4f773b66cdc7e3591c0bbb1bb57109766 | iPhone12ProMax |
| https://www.applintrnl.app/schematics/iPhone/iPhone12_12Pro/Maintenance%20ways/IPhone%2012%20Component%20Label%20Fig.1.pdf | iPhone12_Component_Label_Fig1.pdf | 0,72 MB | aabd17b7160d2e82ad00f8e928802b7eef255b54919229d3ca63ae475302d300 | iPhone12_12Pro |
| https://www.applintrnl.app/schematics/iPhone/iPhone13/Schematic%20and%20boardview/iPhone13%20Schematic.pdf | iPhone13_Schematic.pdf | 4,1 MB | dd0ae83f535896700638f36d0fa899ed96ec6b2c36ae39961dcdaeeed4f9769e | iPhone13 |
| https://www.applintrnl.app/schematics/iPhone/iPhone13/Schematic%20and%20boardview/iPhone13%20Component%20explain.pdf | iPhone13_Component_Explain.pdf | 3,36 MB | 660bfc507e5f976b0a0570983e76d14d14b53aa49b8ff1ae8f68d366c32725cd | iPhone13 |
| https://www.applintrnl.app/schematics/iPhone/iPhone13mini/Schematic%20and%20boardview/iPhone13mini%20Component%20explain.pdf | iPhone13mini_Component_Explain.pdf | 3,66 MB | 839383d456842d67b5830ec9a7db5cc500ed47e7f1c75c1a7204f4988f0d502c | iPhone13mini |
| https://www.applintrnl.app/schematics/iPhone/iPhone13Pro/Schematic%20and%20boardview/iPhone13Pro%20Component%20explain.pdf | iPhone13Pro_Component_Explain.pdf | 3,79 MB | dc2809fd8986d736f022c762b61f5af7693c4af252197c15a9b0902d600c94ca | iPhone13Pro |
| https://www.applintrnl.app/schematics/iPhone/iPhone13ProMAX/Schematic%20and%20boardview/iPhone13ProMax%20Component%20explain.pdf | iPhone13ProMax_Component_Explain.pdf | 2,88 MB | 8b6e9b09cba65cffbaa83748acd58bea63571bfbdc0a14464e4bcf832e52b58d | iPhone13ProMAX |
| https://www.applintrnl.app/schematics/iPhone/iPhone13/Block%20Diagram/14.%20IPhone%2013%20microphone.pdf | iPhone13_Block_Microphone.pdf | 8,35 MB | ab63c8141654c811ecc8ea18ee94374fc0977d8f101fdbae914c936e7699d49e | iPhone13 |
| https://www.applintrnl.app/schematics/iPhone/iPhone13/Diode%20value/iPhone13%20BTB%20connector%20Diode%20value.pdf | iPhone13_BTB_Connector_Diode_Value.pdf | 1,71 MB | 5a9a6e415c483ae349512af788f758bed632f3b7a9c59f25296805841b97e477 | iPhone13 |
| https://www.applintrnl.app/schematics/iPhone/iPhone14_14Plus/Schematic%20and%20boardview/iPhone14_14Plus%20Schematic.pdf | iPhone14_14Plus_Schematic.pdf | 2,01 MB | 7754228021243d2a531431a78827e89fa05a475d03f5916f7120afae1b1abbb4 | iPhone14_14Plus |
| https://www.applintrnl.app/schematics/iPhone/iPhone14Pro_ProMAX/Schematic%20and%20boardview/iPhone%2014Pro%20Schematic.pdf | iPhone14Pro_Schematic.pdf | 4,89 MB | c6e0ead6ba556ebd9846976a0a6b3858731aae9a107498393bb377b9361e3293 | iPhone14Pro_ProMAX |
| https://www.applintrnl.app/schematics/iPhone/iPhone14Pro_ProMAX/Schematic%20and%20boardview/iPhone%2014ProMAX%20Schematic.pdf | iPhone14ProMAX_Schematic.pdf | 4,71 MB | 04701ff765474bd713ffcaf55c2e334cea90a5b4d01c3eb606c32f24e3a45e6c | iPhone14Pro_ProMAX |
| https://www.applintrnl.app/schematics/iPhone/iPhone14_14Plus/Schematic%20and%20boardview/iPhone14_14Plus%20Component%20explain.pdf | iPhone14_14Plus_Component_Explain.pdf | 3,42 MB | dd1684c0ba397208a7b9a523e012552cc4f89b2e870064e64f773a4810d16a98 | iPhone14_14Plus |
| https://www.applintrnl.app/schematics/iPhone/iPhone14Pro_ProMAX/Schematic%20and%20boardview/iPhone14%20Pro_ProMAX%20Component%20explain.pdf | iPhone14Pro_ProMAX_Component_Explain.pdf | 3,83 MB | cd06b41f04cda9905ea50f863e18d35c1851cd0265bdba0d388510a67cad6632 | iPhone14Pro_ProMAX |
| https://www.applintrnl.app/schematics/iPhone/iPhone14Pro_ProMAX/Schematic%20and%20boardview/iPhone14%20Pro_ProMAX%20power%20on%20pin.pdf | iPhone14Pro_ProMAX_PowerOn_Pin.pdf | 0,51 MB | 5fdac96c50b449b10e3123e86d03806622117fe5834ab5c6e476bbf6e006f50b | iPhone14Pro_ProMAX |
| https://www.applintrnl.app/schematics/iPhone/iPhone15_15%20Plus/Schematic%20and%20boardview/iPhone15_15%20Plus%20Schematic.PDF | iPhone15_15Plus_Schematic.pdf | 5,14 MB | 237e9ca3e8b7c49fc17700bf83b1f96523f7f8602e0feb8ce76f5d3bbd9c1665 | iPhone15_15 Plus |
| https://www.applintrnl.app/schematics/iPhone/iPhone15Pro_ProMax/Schematic%20and%20boardview/iPhone15Pro_ProMax%20Schematic.pdf | iPhone15Pro_ProMax_Schematic.pdf | 2,4 MB | 50ac2b543a3d5fefbca7916c84a918dd538c884abe02b5cbe1301e63659a1c9c | iPhone15Pro_ProMax |
| https://www.applintrnl.app/schematics/iPhone/iPhone15ProMax(USA)/Schematic%20and%20boardview/iPhone15ProMax(USA)%20Schematic.pdf | iPhone15ProMax_USA_Schematic.pdf | 2,55 MB | 952df3d91bdf686f8489abf471c6d23e53ea280e8e3aff5c51e5b3c64fec6a2c | iPhone15ProMax(USA) |
| https://www.applintrnl.app/schematics/iPhone/iPhone15_15%20Plus/Schematic%20and%20boardview/iPhone15_15%20Plus%20Component%20explain.pdf | iPhone15_15Plus_Component_Explain.pdf | 1,82 MB | 4d3804cdaf458b38de6aeaf86b96d0cbbfee2359a65abdbd35d8553e77d50ac1 | iPhone15_15 Plus |
| https://www.applintrnl.app/schematics/iPhone/iPhone15Pro_ProMax/Schematic%20and%20boardview/iPhone15Pro_ProMax%20Component%20explain.pdf | iPhone15Pro_ProMax_Component_Explain.pdf | 1,84 MB | b4166cb6fb53cf40f0ae99bdd3ecb25330cb76b859cad26a9011982a057e5d84 | iPhone15Pro_ProMax |
| https://www.applintrnl.app/schematics/iPhone/iPhone15_15%20Plus/Schematic%20and%20boardview/iPhone15_15%20Plus%20image.pdf | iPhone15_15Plus_Image.pdf | 1,65 MB | 0a395d5e92cdf17ca9e7ee84b7ab220d634aba8b596238289da534a6cc430518 | iPhone15_15 Plus |
| https://www.applintrnl.app/schematics/iPhone/iPhone16_16Plus/iPhone16_16Plus%20Component%20explain.pdf | iPhone16_16Plus_Component_Explain.pdf | 3,06 MB | a9fef95a030a0522840d0c25446d9a4f9a9faad74245ad2b88f278f42fe2c6d7 | iPhone16_16Plus |
| https://www.applintrnl.app/schematics/iPhone/iPhone16_16Plus/iPhone16_16Plus%20image.pdf | iPhone16_16Plus_Image.pdf | 1,58 MB | 2660aac673b338367f7f6cdf5aa479df98b85d60bac467648dba58694bc846ed | iPhone16_16Plus |
| https://www.applintrnl.app/schematics/iPhone/iPhone16Pro_ProMax/iPhone16Pro_ProMax-820-03424-14%20Component%20explain.pdf | iPhone16Pro_ProMAX_Component_Explain_820-03424-14.pdf | 2,78 MB | b1780fadffad7f7d406400e6dd2aa14d055e2921d18c578bb545f1b294ef7f8a | iPhone16Pro_ProMax |
| https://www.applintrnl.app/schematics/iPhone/iPhone16Pro_ProMax/iPhone16Pro_ProMax-820-03424-14%20image.pdf | iPhone16Pro_ProMAX_Image_820-03424-14.pdf | 1,38 MB | a3cc888adce7e27e48160fa1ad5b2bc3ff5e48eca72632d21aa5b584e6dfbc2e | iPhone16Pro_ProMax |
| https://www.applintrnl.app/schematics/iPhone/iPhone16Pro_ProMax/iPhone16Pro_ProMax%20BB%20Block.pdf | iPhone16Pro_ProMAX_BB_Block.pdf | 0,26 MB | 2cc8a5cce84089351a42f550929fb377cbd999d9c21e529b1af48c45d7ea0403 | iPhone16Pro_ProMax |


