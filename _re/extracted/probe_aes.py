import re, sys, hashlib, glob, os
from pathlib import Path
from Crypto.Cipher import AES
sys.stdout = open(Path(__file__).with_name('probe_aes.txt'), 'w', encoding='utf-8')

exe = Path(r'C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe').read_bytes()
strs = [s.decode('latin-1') for s in re.findall(rb'[ -~]{6,}', exe)]

# Candidate keys: exact 16/24/32-char printable strings, plus hashes of notable strings.
cands = set()
for s in strs:
    if len(s) in (16, 24, 32) and re.fullmatch(r'[A-Za-z0-9_+/\-=]{16,32}', s):
        cands.add(s.encode())
for s in ('jcidkey', 'TopSecret', 'JCID', 'jcid', 'JCI Drawing', 'jcidtech', 'drawing', 'Aisha',
          'crashReporterKey', 'f38183db44f1c6f2a7585b787dd34fc5bc3434d5'):
    for h in (hashlib.md5, hashlib.sha1, hashlib.sha256):
        d = h(s.encode()).digest()
        if len(d) in (16, 24, 32):
            cands.add(d)
    cands.add((s + '\0' * (32-len(s))).encode()[:32])
    cands.add((s + ' ' * (32-len(s))).encode()[:32])
print('candidate keys:', len(cands))

jar = open(r'C:\Program Files (x86)\JCI Drawing\jcf\CD012MM4.jar', 'rb').read()
target = b'PK\x03\x04'
found = []
for key in cands:
    if len(key) not in (16, 24, 32):
        continue
    try:
        for mode in ('ECB', 'CBC0', 'CBCiv'):
            if mode == 'ECB':
                p = AES.new(key, AES.MODE_ECB).decrypt(jar[:16])
            elif mode == 'CBC0':
                p = AES.new(key, AES.MODE_CBC, b'\0'*16).decrypt(jar[:32])[:16]
            else:
                p = AES.new(key, AES.MODE_CBC, jar[:16]).decrypt(jar[16:32])[:16]
            if p[:4] == target:
                found.append((key, mode, p))
    except Exception:
        pass
print('hits:', len(found))
for key, mode, p in found[:10]:
    print(' KEY', ascii(key), 'MODE', mode, 'PLAIN', p.hex(' '))

# Also try XOR with all repeating keys up to 32 bytes derived from known plaintext on each jar.
print()
print('--- repeating-XOR derived-key check on all jars ---')
for f in sorted(glob.glob(r'C:\Program Files (x86)\JCI Drawing\jcf\*.jar')):
    b = open(f, 'rb').read(64)
    key = bytes(b[i] ^ target[i] for i in range(4))
    dec = bytes(b[i] ^ key[i % 4] for i in range(len(b)))
    print(os.path.basename(f), 'key4', key.hex(), 'decoded16', dec[:16].hex(' '))
