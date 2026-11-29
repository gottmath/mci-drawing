# language: Python 3.12, file: extract_all.py, target: JCI Drawing reverse-engineering clone
# Extracts: zlib logs, JAR contents, localVer.dat, JSON, XML, XLSX, encrypted-file recon.
# Read-only against C:\Program Files (x86)\JCI Drawing; writes only into this folder.

import os, re, sys, zlib, gzip, struct, zipfile, shutil, binascii, xml.etree.ElementTree as ET
from pathlib import Path

SRC = Path(r"C:\Program Files (x86)\JCI Drawing")
OUT = Path(r"C:\Users\mateos\Desktop\mic drawing\_re\extracted")
LOGDIR = OUT / "logs"
JARDIR = OUT / "jars"
DATADIR = OUT / "data"
VOICEDIR = OUT / "voice"
for d in (LOGDIR, JARDIR, DATADIR, VOICEDIR):
    d.mkdir(parents=True, exist_ok=True)

report = []

def log(msg):
    print(msg)
    report.append(msg)

def decompress_any(data):
    """Try zlib/gzip at offset 0, then a bounded offset scan, then raw deflate."""
    attempts = []
    for wbits in (15, -15, 31, 47):
        try:
            d = zlib.decompress(data, wbits)
            if len(d) > 32:
                return d, f"wbits={wbits},off=0"
        except Exception:
            pass
    # Offset scan: find a valid stream anywhere in the first 4096 bytes.
    for off in range(0, min(4096, len(data) - 16)):
        for wbits in (15, -15, 31):
            try:
                d = zlib.decompress(data[off:], wbits)
                if len(d) > 64:
                    return d, f"wbits={wbits},off={off}"
            except Exception:
                pass
    return None, None

def safe_decode_text(b):
    for enc in ("utf-8-sig", "utf-8", "utf-16", "gb18030", "cp1254", "latin-1"):
        try:
            return b.decode(enc)
        except Exception:
            continue
    return b.decode("utf-8", errors="replace")

# ---------------------------------------------------------------- 1. LOGS
log("=== 1) LOG DECOMPRESSION ===")
log_files = sorted(list((SRC / "lan").glob("*.log")) + list((SRC / "jcf").glob("*.log")))
for f in log_files:
    b = f.read_bytes()
    out_name = f.stem + ".txt"
    dest = LOGDIR / out_name
    if b[:2] == b"\x78\x9c":
        d, how = decompress_any(b)
        if d is not None:
            dest.write_text(safe_decode_text(d), encoding="utf-8", errors="replace")
            log(f"  {f.parent.name}\\{f.name}: zlib -> {out_name} ({len(d)} bytes, {how})")
            continue
    if b[:2] == b"\x78\x02":
        # Custom Qt language-pack: 8-byte header then UTF-8 text payload.
        payload = b[8:]
        txt = safe_decode_text(payload)
        dest.write_text(txt, encoding="utf-8", errors="replace")
        log(f"  {f.parent.name}\\{f.name}: custom 78 02 header -> {out_name} ({len(payload)} bytes text)")
        continue
    # Fallback: try generic scan.
    d, how = decompress_any(b)
    if d is not None:
        dest.write_text(safe_decode_text(d), encoding="utf-8", errors="replace")
        log(f"  {f.parent.name}\\{f.name}: scan -> {out_name} ({len(d)} bytes, {how})")
    else:
        dest.write_text(safe_decode_text(b), encoding="utf-8", errors="replace")
        log(f"  {f.parent.name}\\{f.name}: raw decode fallback -> {out_name}")

# ---------------------------------------------------------------- 3. JARS
log("=== 3) JAR EXTRACTION ===")
jar_src = sorted((SRC / "jcf").glob("*.jar"))
jar_manifest = []
for j in jar_src:
    dest = JARDIR / j.stem
    dest.mkdir(parents=True, exist_ok=True)
    try:
        with zipfile.ZipFile(j) as z:
            names = z.namelist()
            z.extractall(dest)
            classes = [n for n in names if n.endswith(".class")]
            dex = [n for n in names if n.endswith(".dex")]
            jar_manifest.append((j.name, len(names), len(classes), dex))
            log(f"  {j.name}: {len(names)} entries, {len(classes)} .class, dex={dex[:3]}")
            (JARDIR / (j.stem + "_classes.txt")).write_text("\n".join(classes), encoding="utf-8")
    except Exception as e:
        log(f"  {j.name}: FAILED {e}")

# ---------------------------------------------------------------- 4. DATA
log("=== 4) DATA DECODING ===")
# localVer.dat: magic(4) + u32 length + payload
lv = (SRC / "jcf" / "localVer.dat").read_bytes()
log(f"  localVer.dat header: {lv[:12].hex(' ')}")
pos = 4
chunks = []
while pos + 4 <= len(lv):
    n = struct.unpack_from("<I", lv, pos)[0]
    if 0 < n <= len(lv) - pos - 4:
        chunks.append(lv[pos+4:pos+4+n])
        pos += 4 + n
    else:
        break
for i, ch in enumerate(chunks):
    txt = safe_decode_text(ch)
    (DATADIR / f"localVer_chunk{i}.txt").write_text(txt, encoding="utf-8")
    log(f"  localVer chunk {i}: {len(ch)} bytes -> {txt[:160]!r}")

# Plain JSON
js = SRC / "downdata" / "JCID_D11_offical_standard.json"
(DATADIR / js.name).write_bytes(js.read_bytes())
log(f"  {js.name}: {js.stat().st_size} bytes copied (plain JSON)")

# device_temporary_config.xml: inspect encoding
xmlp = SRC / "temporary" / "device_temporary_config.xml"
xb = xmlp.read_bytes()
(DATADIR / "device_temporary_config.raw.bin").write_bytes(xb)
log(f"  device_temporary_config.xml: {len(xb)} bytes, head={xb[:48].hex(' ')}")
try:
    import base64
    dec = base64.b64decode(xb.strip())
    (DATADIR / "device_temporary_config.decoded.bin").write_bytes(dec)
    log(f"    base64 decode -> {len(dec)} bytes, head={dec[:48].hex(' ')}")
except Exception as e:
    log(f"    base64 failed: {e}")

# Encrypted/blobby files: structural analysis
log("--- Binary blob analysis ---")
blobs = (list((SRC / "jcf").glob("*.jcvf")) + list((SRC / "jcf").glob("*.jmps")) +
         list((SRC / "jcf").glob("*.jmsg")) + list((SRC / "jcf").glob("*.jmpf")) +
         list((SRC / "jcf").glob("*.bin")) + list((SRC / "downdata" / "JC_M_P2408").glob("*.bin")))
for b in blobs:
    data = b.read_bytes()
    ent = 0.0
    if data:
        from collections import Counter
        c = Counter(data[:65536])
        n = min(len(data), 65536)
        ent = -sum((v/n) * __import__("math").log2(v/n) for v in c.values())
    scans = []
    for sig, name in ((b"PK\x03\x04", "zip"), (b"\x78\x9c", "zlib"), (b"\x1f\x8b", "gzip"),
                      (b"{", "json-brace"), (b"<?xml", "xml"), (b"\xff\xd8\xff", "jpeg"),
                      (b"\x89PNG", "png")):
        idx = data.find(sig)
        if idx >= 0:
            scans.append(f"{name}@{idx}")
    d, how = decompress_any(data[:200000])
    extra = f" | inner-decompress {len(d)}B ({how})" if d is not None else ""
    log(f"  {b.name}: {len(data)}B entropy={ent:.3f} head={data[:8].hex(' ')} hits={scans}{extra}")
    if d is not None:
        (DATADIR / (b.stem + ".inner.bin")).write_bytes(d)
    # Search for readable UTF-8/UTF-16 strings.
    strs = re.findall(rb"[ -~]{6,}", data[:400000])
    if strs:
        txt = "\n".join(s.decode("latin-1") for s in strs[:4000])
        (DATADIR / (b.stem + ".strings.txt")).write_text(txt, encoding="utf-8")

# XLSX via zipfile + XML (openpyxl not installed)
log("--- XLSX decoding (zipfile/XML) ---")
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

def col_to_idx(ref):
    letters = re.match(r"[A-Z]+", ref)
    if not letters:
        return 0
    s, n = letters.group(), 0
    for ch in s:
        n = n * 26 + (ord(ch) - 64)
    return n - 1

def read_xlsx(path):
    out = []
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", NS):
                shared.append("".join(t.text or "" for t in si.iterfind(".//m:t", NS)))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        relmap = {r.get("Id"): r.get("Target") for r in rels}
        sheets = []
        for sh in wb.findall(".//m:sheet", NS):
            rid = sh.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
            target = relmap.get(rid, "")
            if not target.startswith("xl/"):
                target = "xl/" + target.lstrip("/")
            sheets.append((sh.get("name"), target))
        for name, target in sheets:
            try:
                root = ET.fromstring(z.read(target))
            except KeyError:
                continue
            for row in root.findall(".//m:row", NS):
                cells = {}
                for c in row.findall("m:c", NS):
                    ref = c.get("r", "")
                    idx = col_to_idx(ref)
                    t = c.get("t")
                    v = c.find("m:v", NS)
                    isel = c.find("m:is", NS)
                    if t == "s" and v is not None:
                        val = shared[int(v.text)] if v.text and int(v.text) < len(shared) else ""
                    elif t == "inlineStr" and isel is not None:
                        val = "".join(x.text or "" for x in isel.iterfind(".//m:t", NS))
                    elif v is not None:
                        val = v.text or ""
                    else:
                        val = ""
                    cells[idx] = val
                if cells:
                    mx = max(cells)
                    out.append([cells.get(i, "") for i in range(mx + 1)])
    return out

for x in sorted((SRC / "downdata" / "voiceEntries").glob("*.xlsx")):
    try:
        rows = read_xlsx(x)
        dest = VOICEDIR / (x.stem + ".tsv")
        dest.write_text("\n".join("\t".join(str(c) for c in r) for r in rows), encoding="utf-8")
        log(f"  {x.name}: {len(rows)} rows -> {dest.name}")
    except Exception as e:
        log(f"  {x.name}: FAILED {e}")

(OUT / "extract_report.txt").write_text("\n".join(report), encoding="utf-8")
log("DONE")
