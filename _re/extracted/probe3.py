import struct, sys
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe3.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()

idx = 10706597  # a .png UTF-16LE occurrence
print('dump around .png at', hex(idx), '---')
start = idx - 40
for off in range(start, idx + 40, 2):
    seg = b[off:off+2]
    hx = ' '.join(format(x, '02x') for x in seg)
    u16 = seg.decode('utf-16le', errors='replace')
    print(f'{off:#010x}  {hx:6}  u16={u16!r}')

print()
print('--- 4-byte aligned view ---')
for off in range(start & ~3, idx + 40, 4):
    seg = b[off:off+4]
    hx = ' '.join(format(x, '02x') for x in seg)
    u32 = struct.unpack('<I', seg)[0]
    print(f'{off:#010x}  {hx:12}  u32={u32:11d} (0x{u32:08x})')
