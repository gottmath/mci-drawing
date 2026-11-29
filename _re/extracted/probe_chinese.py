import struct, sys
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe_chinese.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\lan\Chinese_SimplifiedSoft.log').read_bytes()
print('head 64:', b[:64].hex(' '))
for off in range(0, 200):
    n = struct.unpack_from('<I', b, off)[0]
    if 2 <= n <= 200 and off + 4 + n <= len(b):
        raw = b[off+4:off+4+n]
        try:
            t = raw.decode('utf-8')
        except Exception:
            continue
        if t and all(ch.isprintable() or ch in '\r\n\t' for ch in t):
            print(f'off={off} n={n} text={ascii(t[:100])}')
print('--- scan all valid length-prefixed records ---')
recs = []
off = 0
while off + 4 <= len(b):
    n = struct.unpack_from('<I', b, off)[0]
    if 2 <= n <= 500 and off + 4 + n <= len(b):
        raw = b[off+4:off+4+n]
        try:
            t = raw.decode('utf-8')
            if t and all(ch.isprintable() or ch in '\r\n\t' for ch in t):
                recs.append((off, n, t))
                off += 4 + n
                continue
        except Exception:
            pass
    off += 1
print('records found:', len(recs))
for o, n, t in recs[:12]:
    print(f'  {o:#x} n={n} {ascii(t[:110])}')
