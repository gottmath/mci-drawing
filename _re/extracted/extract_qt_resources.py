# language: Python 3.12, file: extract_qt_resources.py, target: JCI Drawing.exe (Qt6 resource recovery)
# Recovers embedded Qt6 resources: parses the QResource name tree (u16 BE char-count +
# u32 hash + UTF-16BE name), the 24-byte Qt6 struct entries, and scans for raw PNG/JPEG
# blobs, SVG text and zlib streams. Writes every recovered file with its original name.
# Usage: python extract_qt_resources.py [optional path to JCI Drawing.exe]

import os, sys, struct, zlib, re, hashlib
from pathlib import Path

DEFAULT_EXE = Path(r"C:\Program Files (x86)\JCI Drawing\JCI Drawing.exe")
OUT = Path(__file__).resolve().parent / "qt_resources"
OUT.mkdir(parents=True, exist_ok=True)

allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-/ +()[]{}@#$%&!,;:'\"=?")

def log(msg):
    print(msg)

def parse_name_entries(data, start, end):
    """Qt6 rcc name table: [u16 BE name length in UTF-16 chars][u32 hash][UTF-16BE name]."""
    entries = []
    off = start
    while off + 6 <= end:
        nlen = struct.unpack_from(">H", data, off)[0]
        if not (2 <= nlen <= 160):
            off += 1
            continue
        raw = data[off+6:off+6+2*nlen]
        if len(raw) != 2*nlen:
            break
        try:
            name = raw.decode("utf-16-be")
        except Exception:
            off += 1
            continue
        if not name or "\x00" in name or any(c not in allowed for c in name):
            off += 1
            continue
        h = data[off+2:off+6]
        entries.append({"offset": off, "name": name, "hash": h.hex(), "end": off+6+2*nlen})
        off += 6 + 2*nlen
    return entries

def find_longest_name_tables(data):
    """Scan the binary for contiguous chains of name entries."""
    best = []
    # Seed on any plausible length prefix followed by a hash and 2+ ASCII UTF-16BE chars.
    for start in range(0x8e0000, min(0xc00000, len(data)-32), 1):
        if data[start] != 0 or not (3 <= data[start+1] <= 60):
            continue
        nlen = struct.unpack_from(">H", data, start)[0]
        if not (3 <= nlen <= 60):
            continue
        raw = data[start+6:start+6+2*nlen]
        if len(raw) != 2*nlen:
            continue
        try:
            nm = raw.decode("utf-16-be")
        except Exception:
            continue
        if not nm or any(c not in allowed for c in nm):
            continue
        entries = parse_name_entries(data, start, min(len(data), start + 200000))
        if len(entries) >= 20:
            best.append(entries)
            if len(entries) >= 300:
                break
    best.sort(key=len, reverse=True)
    return best

def extract_png_blobs(data):
    """Parse PNG chunks to obtain exact blob boundaries."""
    sig = b"\x89PNG\r\n\x1a\n"
    out = []
    for m in re.finditer(re.escape(sig), data):
        p = m.start()
        q = p + 8
        ok = True
        while q + 12 <= len(data):
            length = struct.unpack_from(">I", data, q)[0]
            ctype = data[q+4:q+8]
            if length > 20_000_000 or q + 12 + length > len(data):
                ok = False
                break
            q += 12 + length
            if ctype == b"IEND":
                out.append((p, data[p:q]))
                break
        if not ok:
            continue
    return out

def extract_jpeg_blobs(data):
    out = []
    for m in re.finditer(b"\xff\xd8\xff", data):
        p = m.start()
        q = data.find(b"\xff\xd9", p+3)
        if 0 < q - p < 20_000_000:
            out.append((p, data[p:q+2]))
    return out

def extract_svg_blobs(data):
    out = []
    for m in re.finditer(b"<svg", data):
        p = m.start()
        q = data.find(b"</svg>", p)
        if 0 < q - p < 2_000_000:
            blob = data[p:q+6]
            if b"<" in blob and b">" in blob:
                out.append((p, blob))
    return out

def extract_zlib_streams(data):
    out = []
    for m in re.finditer(b"\x78\x9c", data):
        p = m.start()
        try:
            d = zlib.decompress(data[p:])
        except Exception:
            continue
        if len(d) > 32:
            out.append((p, d))
    return out

def sanitize(name):
    name = name.replace("/", os.sep)
    return name

def main():
    exe = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_EXE
    data = exe.read_bytes()
    log(f"Source: {exe} ({len(data)} bytes)")
    log("Scanning QResource name tables ...")
    tables = find_longest_name_tables(data)
    names = []
    used = set()
    for tbl in tables:
        for e in tbl:
            if e["name"] not in used:
                used.add(e["name"])
                names.append(e)
    log(f"Recovered {len(names)} unique resource names from {len(tables)} table(s)")
    if tables:
        log(f"  main table: {hex(tables[0][0]['offset'])} .. {hex(tables[0][-1]['end'])} ({len(tables[0])} entries)")
        log(f"  examples: {[e['name'] for e in tables[0][:8]]}")

    # Save the full name inventory.
    (OUT / "resource_names.txt").write_text(
        "\n".join(f"{e['offset']:#010x}\t{e['hash']}\t{e['name']}" for e in names), encoding="utf-8")

    # Extract raw blobs.
    pngs = extract_png_blobs(data)
    jpgs = extract_jpeg_blobs(data)
    svgs = extract_svg_blobs(data)
    zlibs = extract_zlib_streams(data)
    log(f"Raw blobs: {len(pngs)} PNG, {len(jpgs)} JPEG, {len(svgs)} SVG, {len(zlibs)} zlib streams")

    # Match by extension + binary order (rcc stores resources in tree order).
    by_ext = {}
    for e in names:
        ext = e["name"].rsplit(".", 1)[-1].lower() if "." in e["name"] else ""
        by_ext.setdefault(ext, []).append(e)

    def match_and_save(blobs, ext, subdir):
        candidates = by_ext.get(ext, [])
        dest_dir = OUT / subdir
        dest_dir.mkdir(parents=True, exist_ok=True)
        saved = 0
        for i, (off, blob) in enumerate(blobs):
            if i < len(candidates):
                nm = candidates[i]["name"]
            else:
                nm = f"unnamed_{ext}_{i:04d}.{ext}"
            path = dest_dir / sanitize(nm)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(blob)
            saved += 1
        log(f"  saved {saved} .{ext} files into {subdir}/")
        return saved

    total = 0
    total += match_and_save(pngs, "png", "png")
    total += match_and_save(jpgs, "jpg", "jpeg")
    total += match_and_save(svgs, "svg", "svg")
    total += match_and_save(zlibs, "bin", "zlib")

    # Save extensionless names (QWidget form names etc.) as an inventory with hashes.
    noext = [e for e in names if "." not in e["name"]]
    if noext:
        (OUT / "resource_names_no_extension.txt").write_text(
            "\n".join(f"{e['name']}\t{e['hash']}" for e in noext), encoding="utf-8")
        log(f"  {len(noext)} extensionless resource names saved")

    # Generic Qt6 v2 struct walker (24-byte entries) — used when a struct table is present.
    struct_hits = 0
    for stride, minrun in ((24, 20), (16, 20)):
        i = 0
        while i < len(data) - stride*minrun:
            if struct.unpack_from("<I", data, i)[0] != 2:
                i += 4
                continue
            run = 0
            j = i
            while j + stride <= len(data) and struct.unpack_from("<I", data, j)[0] == 2 and run < minrun:
                run += 1
                j += stride
            if run >= minrun:
                entries = []
                for k in range(run):
                    vals = struct.unpack_from("<6I" if stride == 24 else "<4I", data, i + k*stride)
                    entries.append(vals)
                (OUT / f"qt_struct_stride{stride}_{i:#x}.txt").write_text(
                    "\n".join(" ".join(hex(v) for v in e) for e in entries), encoding="utf-8")
                log(f"  struct table @ {i:#x}, stride {stride}, {run} entries saved")
                struct_hits += 1
                i = j
            else:
                i += 4
    log(f"Struct tables found: {struct_hits}")
    log(f"TOTAL FILES WRITTEN: {total}")

if __name__ == "__main__":
    main()
