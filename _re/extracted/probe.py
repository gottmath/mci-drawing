import re, struct
from pathlib import Path
b = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()
for off in (9279458-48, 10706597-48):
    print('=== around', off, '===')
    chunk = b[off:off+192]
    for i in range(0, len(chunk), 16):
        seg = chunk[i:i+16]
        hx = ' '.join(f'{x:02x}' for x in seg)
        txt = ''.join(chr(x) if 32 <= x < 127 else '.' for x in seg)
        print(f'{off+i:08x}  {hx:47}  {txt}')
