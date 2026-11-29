import struct, sys, re
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe5.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()

def dump(off, length=256):
    print(f'=== dump {off:#x} .. {off+length:#x} ===')
    for i in range(off, off+length, 16):
        seg = b[i:i+16]
        hx = ' '.join(format(x, '02x') for x in seg)
        txt = ''.join(chr(x) if 32 <= x < 127 else '.' for x in seg)
        print(f'{i:08x}  {hx:47}  {txt}')

for base in (0xc4ddf0, 0xc4f330, 0xc51480, 0xa3aed0, 0xa35e00):
    dump(base, 128)
    print()

print('--- struct-like entries around 0xc4ddfc (16-byte stride) ---')
for off in range(0xc4ddf0, 0xc4dea0, 16):
    v = struct.unpack_from('<4I', b, off)
    print(f'{off:#010x}: {[hex(x) for x in v]}')
