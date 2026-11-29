from pathlib import Path
p = Path(__file__).with_name('make_inventario.py')
lines = p.read_text(encoding='utf-8').splitlines()
out = []
for line in lines:
    if line.startswith("w'") and line.endswith("')"):
        line = "w(" + line[1:]  # w'...')  ->  w('...')
    out.append(line)
p.write_text('\n'.join(out), encoding='utf-8')
print('fixed lines:', sum(1 for a, b in zip(lines, out) if a != b))
