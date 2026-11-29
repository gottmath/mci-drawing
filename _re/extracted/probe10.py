import struct, sys, re, zlib
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe10.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()

png = b'\x89PNG\r\n\x1a\n'
idxs = [m.start() for m in re.finditer(re.escape(png), b)]
print('PNG magic count:', len(idxs))
print('first 20:', [hex(i) for i in idxs[:20]])
print('last 10:', [hex(i) for i in idxs[-10:]])

jf = b'\xff\xd8\xff\xe0'
jidx = [m.start() for m in re.finditer(re.escape(jf), b)]
print('JPEG magic count:', len(jidx), 'first', [hex(i) for i in jidx[:10]])

# zlib streams with 78 9c, decompress and classify
zs = [m.start() for m in re.finditer(b'\x78\x9c', b)]
print('78 9c candidates:', len(zs))
ok = []
for i in zs:
    try:
        d = zlib.decompress(b[i:])
        if len(d) > 64:
            head = d[:16]
            ok.append((i, len(d), head))
    except Exception:
        pass
print('decompressible zlib streams:', len(ok))
for i, l, h in ok[:30]:
    print(f'  {i:#010x} -> {l:8d} bytes head={h.hex(" ")} {h[:12]!r}')

# BE u32 dump of struct candidate region
print()
print('--- BE u32 dump 0xa3aed5..0xa3af60 ---')
for off in range(0xa3aed5, 0xa3af60, 4):
    v = struct.unpack_from('>I', b, off)[0]
    vl = struct.unpack_from('<I', b, off)[0]
    print(f'{off:#010x}  BE={v:11d} (0x{v:08x})  LE={vl:11d} (0x{vl:08x})')
