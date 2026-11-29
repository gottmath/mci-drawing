import ctypes, os
out = r"C:\Users\mateos\Desktop\mic drawing\_re\ui\elevated_ok.txt"
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.OpenProcess.restype = ctypes.c_void_p
k.OpenProcess.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.c_uint]
a = ctypes.WinDLL("advapi32", use_last_error=True)
a.OpenProcessToken.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.POINTER(ctypes.c_void_p)]
t = ctypes.c_void_p()
ok = a.OpenProcessToken(k.GetCurrentProcess(), 8, ctypes.byref(t))
elev = ctypes.c_uint(); ln = ctypes.c_uint()
a.GetTokenInformation(t, 22, ctypes.byref(elev), 4, ctypes.byref(ln))
h = k.OpenProcess(0x10, False, 5864)
with open(out, "w") as f:
    f.write(f"elevated={elev.value} vmread_handle={h} error={ctypes.get_last_error()}\n")
