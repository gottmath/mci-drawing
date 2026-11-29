import sys
from pathlib import Path
sys.stdout = open(Path(__file__).with_name('voice_preview.txt'), 'w', encoding='utf-8')
d = Path(__file__).parent / 'voice'
for n in ('allcmdword.tsv', 'allcmdword_sort.tsv', 'T420DS.tsv', 'BS08.tsv', 'H312.tsv'):
    p = d / n
    lines = p.read_text(encoding='utf-8').splitlines()
    print(f'=== {n} ({len(lines)} rows) ===')
    for l in lines[:15]:
        print(' ', l[:220])
    print()
