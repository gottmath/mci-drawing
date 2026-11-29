import struct, sys
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe9.txt'), 'w', encoding='utf-8')
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()

def is_valid_entry(off):
    if off + 6 > len(b): return None
    nlen = struct.unpack_from('>H', b, off)[0]
    if not (2 <= nlen <= 120): return None
    raw = b[off+6:off+6+2*nlen]
    if len(raw) != 2*nlen: return None
    try: name = raw.decode('utf-16-be')
    except Exception: return None
    if not name or '\x00' in name: return None
    if not all(c.isprintable() for c in name): return None
    return off + 6 + 2*nlen, name

# find the end: last valid entry before struct magic at 0xa3aed5
for cand in range(0xa3ae40, 0xa3aee0):
    r = is_valid_entry(cand)
    if r and r[0] <= 0xa3aed5:
        print('candidate last entry', hex(cand), r)

# chain backwards from 0xa3aed5
cur = 0xa3aed5
chain = []
for _ in range(2000):
    found = None
    for off in range(max(0, cur - 260), cur):
        r = is_valid_entry(off)
        if r and r[0] == cur:
            found = (off, r[1]); break
    if not found:
        break
    chain.append(found)
    cur = found[0]
chain.reverse()
print('chained backwards entries:', len(chain), 'start', hex(cur), 'end', hex(0xa3aed5))
for off, name in chain[:15]: print(' ', hex(off), name)
print(' ...')
for off, name in chain[-10:]: print(' ', hex(off), name)

# look at bytes just before chain start and after table end
print('before start:', b[cur-32:cur].hex(' '))
print('after end  :', b[0xa3aed5:0xa3aed5+80].hex(' '))
