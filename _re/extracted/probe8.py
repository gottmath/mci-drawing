import struct, sys, re
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe8.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()

for ext in ('.qml', '.json', '.js', '.png', '.svg', '.qrc'):
    pat = ext.encode('utf-16-be')
    idxs = [m.start() for m in re.finditer(re.escape(pat), b)]
    print(f'UTF-16BE {ext}: {len(idxs)} hits, first {[hex(i) for i in idxs[:12]]}')

print()
# Find contiguous resource-name table(s) by walking greedily from each plausible entry start.
allowed = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-/ ')
def walk(start, limit=0xb0000):
    out = []
    off = start
    while off + 6 <= limit and len(out) < 5000:
        nlen = struct.unpack_from('>H', b, off)[0]
        if not (2 <= nlen <= 120):
            break
        raw = b[off+6:off+6+2*nlen]
        if len(raw) != 2*nlen:
            break
        try:
            name = raw.decode('utf-16-be')
        except Exception:
            break
        if not name or any(c not in allowed for c in name):
            break
        out.append((off, nlen, name))
        off += 6 + 2*nlen
    return out

# seed candidates: every occurrence of a plausible .png/.svg/.qml name length prefix
seeds = []
for m in re.finditer(re.escape(b'\x00\x03'), b):
    pass
# brute force starts in a window, keep longest walks
best = []
for start in range(0xa00000, 0xa40000):
    if b[start] == 0 and 2 <= b[start+1] <= 60:
        w = walk(start)
        if len(w) >= 20:
            best.append(w)
            if len(w) > 100:
                break
best.sort(key=len, reverse=True)
print('longest walks:', [(hex(w[0][0]), hex(w[-1][0]), len(w)) for w in best[:10]])
if best:
    w = best[0]
    print('table start', hex(w[0][0]), 'count', len(w))
    for off, nlen, name in w[:30]:
        print(f'  {off:#010x} len={nlen:3d} {name!r}')
    print(' ...')
    for off, nlen, name in w[-20:]:
        print(f'  {off:#010x} len={nlen:3d} {name!r}')
