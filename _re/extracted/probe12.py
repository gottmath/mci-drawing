import struct, sys
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe12.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()

print('--- 24-byte entries at 0xc78464 (92-run) ---')
for i in range(12):
    off = 0xc78464 + i*24
    v = struct.unpack_from('<6I', b, off)
    print(f'{off:#010x} {[hex(x) for x in v]}')

print()
print('--- raw bytes 0xa3aed0-0xa3af40 ---')
for i in range(0xa3aed0, 0xa3af40, 16):
    seg = b[i:i+16]
    print(f'{i:08x}  {" ".join(format(x,"02x") for x in seg)}')
