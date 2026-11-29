import struct, sys, re, glob, os
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe_blobs.txt'), 'w', encoding='utf-8')
base = Path(r'C:\Program Files (x86)\JCI Drawing\jcf')
for f in list(base.glob('*.bin')) + list(base.glob('*.jcvf')) + list(base.glob('*.jmps')) + list(base.glob('*.jmsg')):
    b = f.read_bytes()
    print(f'=== {f.name} ({len(b)} bytes) ===')
    print(' head:', b[:64].hex(' '))
    if b[:4] == b'JCID':
        print(' JCID header u32s:', [hex(x) for x in struct.unpack_from('<16I', b, 0)])
    # find printable strings
    ss = [s.decode('latin-1') for s in re.findall(rb'[ -~]{8,}', b[:200000])]
    print(' strings:', [s[:80] for s in ss[:12]])
    print()
