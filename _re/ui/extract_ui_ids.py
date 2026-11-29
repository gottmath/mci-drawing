import re

p = r"C:\Users\mateos\Desktop\mic drawing\_re\ui\memory_strings.txt"
out = r"C:\Users\mateos\Desktop\mic drawing\_re\ui\ui_ids.txt"
lines = open(p, encoding="utf-8", errors="replace").read().splitlines()

ids = []
labels = []
api = []
for line in lines:
    m = re.search(r":\s*(.*)$", line)
    if not m:
        continue
    s = m.group(1).strip()
    if re.fullmatch(r"IDS_[A-Z0-9_]+", s):
        ids.append(s)
    elif re.fullmatch(r"[A-Za-z][A-Za-z0-9 _:/.-]{3,80}", s) and any(
        k in s.lower() for k in ("zoom", "pan", "select", "schematic", "board", "pcb",
                                 "layer", "drawing", "model", "login", "user", "note",
                                 "print", "export", "search", "full screen", "split",
                                 "tool", "view", "page", "signal", "device")):
        labels.append(s)
    if any(k in s for k in ("/api/", "jcidtech.com", "jcdrawing.com", "aliyuncs.com")):
        api.append(s)

def uniq(seq):
    seen = set()
    r = []
    for x in seq:
        if x not in seen:
            seen.add(x)
            r.append(x)
    return r

with open(out, "w", encoding="utf-8") as f:
    f.write("=== IDS_* RESOURCE IDS ===\n")
    f.write("\n".join(uniq(ids)) + "\n")
    f.write("\n=== UI LABELS / FEATURE STRINGS ===\n")
    f.write("\n".join(uniq(labels)) + "\n")
    f.write("\n=== API / ENDPOINT STRINGS ===\n")
    f.write("\n".join(uniq(api)) + "\n")

print("ids", len(uniq(ids)), "labels", len(uniq(labels)), "api", len(uniq(api)))
print(open(out, encoding="utf-8").read()[:8000])
