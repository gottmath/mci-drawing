import struct, sys
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe11.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()
n = len(b)

# For each stride, find longest run of consecutive u32 LE == 2 (Qt struct magic)
for stride in (16, 20, 24, 28, 32):
    best = (0, 0)
    for start in range(0x8e0000, 0xc80000, 4):
        if struct.unpack_from('<I', b, start)[0] != 2:
            continue
        cnt = 0
        off = start
        while off + 4 <= n and struct.unpack_from('<I', b, off)[0] == 2 and cnt < 2000:
            cnt += 1
            off += stride
        if cnt > best[0]:
            best = (cnt, start)
    print(f'stride {stride}: longest run {best[0]} entries starting {hex(best[1])}')

print()
print('--- inspect around 0xa3ae00 .. 0xa3af00 as 16-byte LE words ---')
for off in range(0xa3ae00, 0xa3af00, 16):
    vals = struct.unpack_from('<4I', b, off)
    print(f'{off:#010x} {[hex(v) for v in vals]}')
