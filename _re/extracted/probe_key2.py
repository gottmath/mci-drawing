import hashlib, glob, os, sys
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('probe_key2.txt'), 'w', encoding='utf-8')
target = b'PK\x03\x04'
for f in sorted(glob.glob(r'C:\Program Files (x86)\JCI Drawing\jcf\*.jar')):
    b = open(f, 'rb').read(32)
    name = os.path.basename(f)
    trials = {}
    for s in (name, name[:-4], name.lower(), name[:-4].lower(), 'jcid', 'Aisha', '2MM4'):
        for h in (hashlib.md5, hashlib.sha1, hashlib.sha256):
            d = h(s.encode()).digest()
            trials[f'{h.__name__}({s})'] = d
    hits = []
    for label, key in trials.items():
        dec = bytes(b[i] ^ key[i % len(key)] for i in range(len(b)))
        if dec[:4] == target:
            hits.append(label)
    print(name, 'hits:', hits)
