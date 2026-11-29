# Re-decode lan\Chinese_SimplifiedSoft.log: 4-byte magic 78 02 00 00,
# then repeated [u32 LE byte-length][UTF-8 text] records (631 changelog lines).
import struct
from pathlib import Path
src = Path(r'C:\Program Files (x86)\JCI Drawing\lan\Chinese_SimplifiedSoft.log')
out = Path(__file__).parent / 'logs' / 'Chinese_SimplifiedSoft.txt'
b = src.read_bytes()
off = 4
lines = []
while off + 4 <= len(b):
    n = struct.unpack_from('<I', b, off)[0]
    if not (0 < n <= len(b) - off - 4):
        break
    lines.append(b[off+4:off+4+n].decode('utf-8', errors='replace'))
    off += 4 + n
out.write_text('\n'.join(lines), encoding='utf-8')
print('records:', len(lines), 'consumed:', off, 'of', len(b))
