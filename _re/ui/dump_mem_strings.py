# language: Python 3.12, file: dump_mem_strings.py, target: Windows 11, PID 5864
# Enumerate committed readable regions of JCI Drawing and extract ASCII/UTF-16 strings.
import ctypes
import ctypes.wintypes as wt
import os
import re
import sys
from collections import Counter

PID = 5864
OUT = r"C:\Users\mateos\Desktop\mic drawing\_re\ui\memory_strings.txt"

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
psapi = ctypes.WinDLL("psapi", use_last_error=True)
k32.OpenProcess.restype = ctypes.c_void_p
k32.OpenProcess.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.c_uint]
k32.CloseHandle.argtypes = [ctypes.c_void_p]
k32.VirtualQueryEx.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
k32.ReadProcessMemory.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.IsWow64Process.argtypes = [ctypes.c_void_p, ctypes.POINTER(wt.BOOL)]
psapi.EnumProcessModules.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint, ctypes.POINTER(wt.DWORD)]
psapi.GetModuleFileNameExW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_wchar_p, wt.DWORD]

PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010
MEM_COMMIT = 0x1000
READABLE = {0x02, 0x04, 0x08, 0x20, 0x40, 0x80}


class MEMORY_BASIC_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", ctypes.c_void_p),
        ("AllocationBase", ctypes.c_void_p),
        ("AllocationProtect", wt.DWORD),
        ("RegionSize", ctypes.c_size_t),
        ("State", wt.DWORD),
        ("Protect", wt.DWORD),
        ("Type", wt.DWORD),
    ]


kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
ntdll = ctypes.WinDLL("ntdll")
kernel32.OpenProcess.restype = ctypes.c_void_p
kernel32.OpenProcess.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.c_uint]
kernel32.DuplicateHandle.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
                                     ctypes.POINTER(ctypes.c_void_p), ctypes.c_uint, ctypes.c_int, ctypes.c_uint]


class SH_ENTRY(ctypes.Structure):
    _fields_ = [
        ("UniqueProcessId", ctypes.c_ushort), ("CreatorBackTraceIndex", ctypes.c_ushort),
        ("ObjectTypeIndex", ctypes.c_ubyte), ("HandleAttributes", ctypes.c_ubyte),
        ("HandleValue", ctypes.c_ushort), ("Object", ctypes.c_void_p),
        ("GrantedAccess", ctypes.c_uint), ("Reserved", ctypes.c_uint),
    ]


def system_handles():
    ntdll.NtQuerySystemInformation.argtypes = [ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint,
                                                ctypes.POINTER(ctypes.c_uint)]
    size = 1 << 20
    for _ in range(12):
        buf = ctypes.create_string_buffer(size)
        ret = ctypes.c_uint()
        st = ntdll.NtQuerySystemInformation(16, buf, size, ctypes.byref(ret))
        if st == 0:
            count = int.from_bytes(buf.raw[:8], "little")
            out = []
            off = 8
            for _ in range(count):
                e = ctypes.cast(ctypes.byref(buf, off), ctypes.POINTER(SH_ENTRY)).contents
                out.append((e.UniqueProcessId, e.HandleValue, e.Object, e.GrantedAccess))
                off += ctypes.sizeof(SH_ENTRY)
            return out
        if (st & 0xFFFFFFFF) == 0xC0000004:
            size = max(size * 2, ret.value + 4096)
            continue
        break
    return []


method = "OpenProcess(QUERY_INFORMATION|VM_READ)"
h = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, PID)
if not h:
    # find the process object via a query-limited handle already opened
    hq = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION, False, PID)
    obj = None
    if hq:
        for pid_, hv_, ob_, acc_ in system_handles():
            if pid_ == os.getpid() and hv_ == hq:
                obj = ob_
                break
    for pid_, hv_, ob_, acc_ in system_handles():
        if obj is None or ob_ != obj or not (acc_ & 0x10):
            continue
        src = kernel32.OpenProcess(0x0040, False, pid_)  # PROCESS_DUP_HANDLE
        if not src:
            continue
        dup = ctypes.c_void_p()
        ok = kernel32.DuplicateHandle(ctypes.c_void_p(src), ctypes.c_void_p(hv_),
                                      kernel32.GetCurrentProcess(), ctypes.byref(dup),
                                      0, False, 0x0002)  # DUPLICATE_SAME_ACCESS
        kernel32.CloseHandle(ctypes.c_void_p(src))
        if ok:
            h = dup.value
            method = f"duplicated handle from PID {pid_} (0x{hv_:X})"
            break
    if not h:
        print("VM_READ unavailable (OpenProcess failed; handle duplication failed)", ctypes.get_last_error())
        sys.exit(1)

# architecture / module list for context
is_wow = wt.BOOL()
k32.IsWow64Process(h, ctypes.byref(is_wow))
mods = (ctypes.c_void_p * 512)()
needed = wt.DWORD()
module_lines = []
if psapi.EnumProcessModules(h, mods, ctypes.sizeof(mods), ctypes.byref(needed)):
    for i in range(needed.value // ctypes.sizeof(ctypes.c_void_p)):
        base = mods[i]
        name = ctypes.create_unicode_buffer(1024)
        if psapi.GetModuleFileNameExW(h, base, name, 1024):
            module_lines.append(f"0x{base:016X} {name.value}")

PATTERNS = [
    "qml", "js", "http", "login", "vip", "board", "pcb", "zoom",
    "jci", "jcid", "schematic", "drawing", "model", "account", "token",
    "api", "websocket", "socket", "electron", "cef", "webview", "sqlite",
    "user", "password", "auth", "url", "update", "version", "php", "json",
    "atualizar", "conta", "senha", "pontos", "recarga", "dispositivo",
    "addnew", "mainboard", "folder", " Repair", "系列", "图纸", "登录",
]

ascii_re = re.compile(rb"[\x20-\x7e]{5,}")
utf16_re = re.compile(rb"(?:[\x20-\x7e]\x00){5,}")

hits = []          # (pattern, text, where)
samples = []       # notable strings regardless of pattern
pattern_counts = Counter()
scanned_regions = 0
scanned_bytes = 0
failed_reads = 0

addr = 0
max_addr = 0x7FFFFFFFFFFF if ctypes.sizeof(ctypes.c_void_p) == 8 else 0x7FFFFFFF
mbi = MEMORY_BASIC_INFORMATION()
while addr < max_addr:
    ret = k32.VirtualQueryEx(h, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi))
    if not ret:
        break
    base = mbi.BaseAddress or 0
    size = mbi.RegionSize or 0
    if size == 0:
        break
    if mbi.State == MEM_COMMIT and mbi.Protect in READABLE:
        to_read = min(size, 16 * 1024 * 1024)
        buf = ctypes.create_string_buffer(to_read)
        read = ctypes.c_size_t(0)
        if k32.ReadProcessMemory(h, ctypes.c_void_p(base), buf, to_read, ctypes.byref(read)):
            scanned_regions += 1
            scanned_bytes += read.value
            data = buf.raw[: read.value]
            strings = []
            for m in ascii_re.finditer(data):
                strings.append((m.start(), m.group().decode("ascii", "replace")))
            for m in utf16_re.finditer(data):
                raw = m.group()
                strings.append((m.start(), raw.decode("utf-16le", "replace")))
            for off, s in strings:
                low = s.lower()
                matched = [p for p in PATTERNS if p.lower() in low]
                for p in matched:
                    pattern_counts[p] += 1
                if matched:
                    tag = ",".join(matched)
                    where = f"0x{base + off:016X}"
                    clean = s[:400]
                    if len(hits) < 40000:
                        hits.append((tag, where, clean))
                elif 12 <= len(s) <= 160 and ("/" in s or "." in s or " " in s) and len(samples) < 4000:
                    samples.append((f"0x{base + off:016X}", s[:200]))
        else:
            failed_reads += 1
    nxt = base + size
    if nxt <= addr:
        break
    addr = nxt

k32.CloseHandle(h)

with open(OUT, "w", encoding="utf-8", errors="replace") as f:
    f.write(f"# Memory strings — PID {PID} (JCI Drawing)\n")
    f.write(f"# access_method={method} wow64={bool(is_wow.value)} scanned_regions={scanned_regions} scanned_bytes={scanned_bytes} failed_reads={failed_reads}\n")
    f.write("# MODULES\n")
    f.write("\n".join(module_lines) + "\n")
    f.write("\n# PATTERN COUNTS\n")
    for p, c in pattern_counts.most_common():
        f.write(f"{c:7d}  {p}\n")
    f.write("\n# MATCHED STRINGS (pattern @ address: text)\n")
    for tag, where, s in hits:
        f.write(f"[{tag}] {where}: {s}\n")
    f.write("\n# OTHER LIKELY-RELEVANT STRINGS\n")
    for where, s in samples:
        f.write(f"{where}: {s}\n")

print(f"PID={PID} method={method} wow64={bool(is_wow.value)} regions={scanned_regions} bytes={scanned_bytes} hits={len(hits)} samples={len(samples)}")
print("top patterns:", pattern_counts.most_common(20))
print(OUT)
