import struct, sys
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe7.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()

def parse_names(start, end):
    out = []
    off = start
    while off + 6 <= end:
        nlen = struct.unpack_from('>H', b, off)[0]
        if 2 <= nlen <= 120:
            raw = b[off+6:off+6+2*nlen]
            if len(raw) == 2*nlen:
                try:
                    name = raw.decode('utf-16-be')
                except Exception:
                    off += 1; continue
                if name and all(32 <= ord(c) < 127 or ord(c) >= 0x80 for c in name) and '\x00' not in name:
                    h = b[off+2:off+6].hex()
                    out.append((off, nlen, h, name))
                    off += 6 + 2*nlen
                    continue
        off += 1
    return out

regions = [(0xa30000, 0xa3b000), (0x9f0000, 0xa30000), (0xa3b000, 0xa60000)]
for s, e in regions:
    names = parse_names(s, e)
    print(f'=== region {s:#x}-{e:#x}: {len(names)} entries ===')
    if names:
        print('first:', [(hex(o), n) for o, l, h, n in names[:8]])
        print('last :', [(hex(o), n) for o, l, h, n in names[-8:]])
    exts = {}
    for _, _, _, n in names:
        ext = n.rsplit('.', 1)[-1].lower() if '.' in n else '(none)'
        exts[ext] = exts.get(ext, 0) + 1
    print('extensions:', sorted(exts.items(), key=lambda x: -x[1])[:20])
