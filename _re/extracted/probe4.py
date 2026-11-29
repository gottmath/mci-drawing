import struct, sys, re
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe4.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()

print('--- scan for Qt struct magic patterns ---')
for pat in (b'\x02\x00\x00\x00\x02\x00\x00\x00', b'\x02\x00\x00\x00\x03\x00\x00\x00',
            b'\x01\x00\x00\x00\x03\x00\x00\x00', b'\x02\x00\x00\x00\x00\x00\x00\x00'):
    idxs = [m.start() for m in re.finditer(re.escape(pat), b)]
    print(pat.hex(' '), 'count', len(idxs), 'first', [hex(i) for i in idxs[:12]])

print()
print('--- UTF-16 .png name region: list consecutive name starts around 0xa35000-0xa37000 ---')
# Find every 4-byte-value + following UTF-16 printable run; heuristic: runs of UTF-16 chars with even pattern
def u16run(at, maxlen=120):
    out = []
    off = at
    while off + 2 <= len(b) and len(out) < maxlen:
        lo, hi = b[off], b[off+1]
        if hi != 0 or not (32 <= lo < 127):
            break
        out.append(chr(lo))
        off += 2
    return ''.join(out), off

# collect runs in window and find where they start
win_start, win_end = 0xa35000, 0xa38000
runs = []
off = win_start
while off < win_end:
    if b[off+1] == 0 and 32 <= b[off] < 127:
        s, end = u16run(off)
        if len(s) >= 4:
            runs.append((off, s, end))
            off = end
            continue
    off += 2
print('runs:', len(runs))
for off, s, end in runs[:60]:
    pre = b[max(0,off-8):off]
    print(f'{off:#010x} .. {end:#010x} len={len(s):3d} pre={pre.hex(" "):23} name={s!r}')
