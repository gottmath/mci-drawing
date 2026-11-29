import sys, zlib, re, struct
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe_more.txt'), 'w', encoding='utf-8')
d = Path(__file__).parent / 'data'
print('=== JCID_D11_offical_standard.json ===')
print((d / 'JCID_D11_offical_standard.json').read_text(encoding='utf-8'))
print()
print('=== localVer chunks ===')
for p in sorted(d.glob('localVer_chunk*.txt')):
    print(p.name, ascii(p.read_text(encoding='utf-8')[:200]))
print()
print('=== device_temporary_config decoded analysis ===')
b = (d / 'device_temporary_config.decoded.bin').read_bytes()
print('len', len(b), 'head', b[:64].hex(' '))
for w in (15, -15, 31, 47):
    try:
        x = zlib.decompress(b, w)
        print('zlib wbits', w, 'OK', len(x), ascii(x[:200]))
    except Exception as e:
        print('zlib wbits', w, 'fail', str(e)[:50])
for off in range(0, 64):
    for w in (15, -15):
        try:
            x = zlib.decompress(b[off:], w)
            if len(x) > 64:
                print('zlib off', off, 'wbits', w, 'OK', len(x))
        except Exception:
            pass
print('strings:', [s.decode('latin-1')[:100] for s in re.findall(rb'[ -~]{10,}', b[:20000])[:20]])
