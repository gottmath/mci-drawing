import sys, glob, os, struct
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe_jar.txt'), 'w', encoding='utf-8')

files = sorted(glob.glob(r'C:\Program Files (x86)\JCI Drawing\jcf\*.jar'))
print('--- single-byte XOR to PK\\x03\\x04 ---')
for f in files:
    b = open(f, 'rb').read(16)
    keys = []
    for k in range(256):
        if bytes(x ^ k for x in b[:4]) == b'PK\x03\x04':
            keys.append(k)
    print(os.path.basename(f), 'keys', keys)

print()
print('--- repeating-key XOR assuming plaintext starts PK\\x03\\x04\\x14\\x00\\x08\\x00 ---')
plain = b'PK\x03\x04\x14\x00\x08\x00'
for f in files:
    b = open(f, 'rb').read(32)
    key = bytes(b[i] ^ plain[i] for i in range(8))
    dec = bytes(b[i] ^ key[i % 8] for i in range(len(b)))
    print(os.path.basename(f), 'key', key.hex(), '->', dec.hex(' '))

print()
print('--- check for embedded ZIP after offsets / XOR single byte everywhere ---')
for f in files:
    b = open(f, 'rb').read()
    hits = []
    for k in range(256):
        p = bytes(x ^ k for x in b[:4])
        if p == b'PK\x03\x04':
            hits.append(k)
    # search for zip central directory marker in raw or XORed
    raw_hits = [i for i in range(len(b)-4) if b[i:i+4] == b'PK\x01\x02'][:5]
    print(os.path.basename(f), 'xor-k hits', hits, 'CD raw', [hex(i) for i in raw_hits])
