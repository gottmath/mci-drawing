import struct, sys
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe2.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()

def parse_name_entry(off):
    if off + 6 > len(b):
        return None
    hashv = struct.unpack_from('<I', b, off)[0]
    nlen = struct.unpack_from('<H', b, off + 4)[0]
    if not (4 <= nlen <= 512 and nlen % 2 == 0):
        return None
    raw = b[off + 6: off + 6 + nlen]
    if len(raw) != nlen:
        return None
    try:
        name = raw.decode('utf-16le')
    except Exception:
        return None
    if not name.endswith('\x00') or len(name) < 2:
        return None
    core = name[:-1]
    if not all(32 <= ord(c) < 0x7f or ord(c) >= 0x80 for c in core):
        return None
    if not all(c not in core for c in ('\n', '\r', '\t')):
        return None
    total = 6 + nlen
    pad = (-total) % 4
    return hashv, core, off, total + pad

# Scan whole exe for valid entries, report clusters
found = []
for off in range(0, len(b) - 32, 2):
    r = parse_name_entry(off)
    if r:
        found.append(r)
print('valid name entries:', len(found))
# Cluster by proximity (< 64 bytes apart)
clusters = []
cur = []
for r in found:
    if cur and r[2] - cur[-1][2] > 256:
        clusters.append(cur)
        cur = []
    cur.append(r)
if cur:
    clusters.append(cur)
clusters.sort(key=lambda c: len(c), reverse=True)
for c in clusters[:12]:
    print(f'cluster @{c[0][2]:#x} .. @{c[-1][2]:#x}, entries={len(c)}')
    for r in c[:8]:
        print(f'   {r[2]:#x} hash={r[0]:#010x} len/name={r[1]!r}')
