import struct, sys
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe6.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()

# Test hypothesis: entry = [u32 hash whose low byte == length of following UTF-16 name][UTF-16 name]
start, end = 0xa00000, 0xa40000
good = 0
samples = []
off = start
while off < end - 8:
    low = b[off]
    if 3 <= low <= 80:
        # name follows immediately as UTF-16LE of `low` chars
        raw = b[off+4:off+4+2*low]
        if len(raw) == 2*low:
            try:
                name = raw.decode('utf-16le')
            except Exception:
                off += 1; continue
            if name and all(32 <= ord(c) < 127 or ord(c) >= 0x80 for c in name) and '\x00' not in name:
                h = struct.unpack_from('<I', b, off)[0]
                good += 1
                if len(samples) < 40:
                    samples.append((off, h, name))
    off += 1
print('entries where low(hash)==name len:', good)
for off, h, name in samples:
    print(f'{off:#010x} hash=0x{h:08x} len={len(name):2d} name={name!r}')

print()
print('--- dump backwards around first sample region 0xa35d80-0xa35e10 ---')
for i in range(0xa35d80, 0xa35e10, 16):
    seg = b[i:i+16]
    hx = ' '.join(format(x, '02x') for x in seg)
    txt = ''.join(chr(x) if 32 <= x < 127 else '.' for x in seg)
    print(f'{i:08x}  {hx:47}  {txt}')
