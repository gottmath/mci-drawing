# Find any live handle to PID 5864 that grants VM_READ, using the system handle table.
import ctypes, os

ntdll = ctypes.WinDLL("ntdll")
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.OpenProcess.restype = ctypes.c_void_p
k32.OpenProcess.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.c_uint]
ntdll.NtQuerySystemInformation.argtypes = [ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint, ctypes.POINTER(ctypes.c_uint)]
ntdll.NtQueryInformationProcess.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint, ctypes.POINTER(ctypes.c_uint)]

SystemHandleInformation = 16


class SH_ENTRY(ctypes.Structure):
    _fields_ = [
        ("UniqueProcessId", ctypes.c_ushort),
        ("CreatorBackTraceIndex", ctypes.c_ushort),
        ("ObjectTypeIndex", ctypes.c_ubyte),
        ("HandleAttributes", ctypes.c_ubyte),
        ("HandleValue", ctypes.c_ushort),
        ("Object", ctypes.c_void_p),
        ("GrantedAccess", ctypes.c_uint),
        ("Reserved", ctypes.c_uint),
    ]


h = k32.OpenProcess(0x1000, False, 5864)
print("our handle:", hex(h), "our pid:", os.getpid())
size = 1 << 20
for attempt in range(12):
    buf = ctypes.create_string_buffer(size)
    ret = ctypes.c_uint()
    st = ntdll.NtQuerySystemInformation(SystemHandleInformation, buf, size, ctypes.byref(ret))
    print("attempt", attempt, "size", size, "status", hex(st & 0xffffffff), "needed", ret.value)
    if st == 0:
        break
    if (st & 0xFFFFFFFF) == 0xC0000004:
        size = max(size * 2, ret.value + 4096)
        continue
    print("query failed", hex(st & 0xffffffff))
    raise SystemExit(1)

count = int.from_bytes(buf.raw[:8], "little")
print("handle entries:", count, "buffer:", size)
entries = []
off = 8
for _ in range(count):
    e = ctypes.cast(ctypes.byref(buf, off), ctypes.POINTER(SH_ENTRY)).contents
    entries.append((e.UniqueProcessId, e.ObjectTypeIndex, e.HandleValue, e.Object, e.GrantedAccess))
    off += ctypes.sizeof(SH_ENTRY)

# identify object pointer of target process via our own query-limited handle
img = ctypes.create_string_buffer(1024)
ret2 = ctypes.c_uint()
ntdll.NtQueryInformationProcess(ctypes.c_void_p(h), 27, img, 1024, ctypes.byref(ret2))
ln = ctypes.cast(img, ctypes.POINTER(ctypes.c_ushort)).contents.value
ptr = ctypes.cast(ctypes.byref(img, ctypes.sizeof(ctypes.c_void_p)), ctypes.POINTER(ctypes.c_void_p)).contents.value
path = ctypes.wstring_at(ptr, ln // 2)
print("target image path:", path)

# locate our own handle entry to get the kernel object pointer
obj = None
for pid, typ, hv, o, acc in entries:
    if pid == os.getpid() and hv == h:
        obj = o
        print("own handle entry:", hex(hv), hex(o), hex(acc))

same = [c for c in entries if obj is not None and c[3] == obj]
print("all handles to target process object:", len(same))
for c in same[:80]:
    print(f"  pid={c[0]} handle=0x{c[2]:X} access=0x{c[4]:08X}")
vm = [c for c in same if c[4] & 0x10]
print("VM_READ handles:", [(c[0], hex(c[2]), hex(c[4])) for c in vm])
