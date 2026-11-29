import re
from collections import Counter

p = r"C:\Users\mateos\Desktop\mic drawing\_re\ui\memory_strings.txt"
text = open(p, encoding="utf-8", errors="replace").read().splitlines()

bad = ("microsoft", "wikipedia", "monotype", "sajatypeworks", "lucasfonts",
       "w3.org", "chromium", "gstatic", "google.com", "apache.org", "openssl.org",
       "qt.io", "freedesktop", "unicode.org")

urls = []
for line in text:
    for u in re.findall(r"https?://[^\s\"'<>`]+", line):
        if any(b in u.lower() for b in bad):
            continue
        urls.append(u.rstrip(".,;)"))

print("=== NON-BOILERPLATE URLS ===")
for u, c in Counter(urls).most_common(150):
    print(f"{c:5d} {u[:260]}")

print("\n=== QML / WEB ENGINE PATHS ===")
for line in text:
    if "[qml]" in line or "[js]" in line:
        s = line.strip()
        if any(k in s.lower() for k in (".qml", ".js", "qrc:", ":/", "chrome", "webengine", "jci")):
            print(s[:320])

print("\n=== KEYWORD LINES (login/vip/zoom/board/pcb) ===")
keys = ("[vip]", "[zoom]", "[login]", "[board]", "[pcb]")
shown = Counter()
for line in text:
    for k in keys:
        if k in line:
            s = line.strip()
            # skip huge binary-ish noise
            if len(s) < 240 and shown[s] < 2:
                shown[s] += 1
                print(s)
            break
    if sum(shown.values()) > 800:
        break
