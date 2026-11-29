import ctypes

u = ctypes.windll.user32
WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
found = []


def cb(h, lp):
    pid = ctypes.c_uint()
    u.GetWindowThreadProcessId(h, ctypes.byref(pid))
    if pid.value == 11716:
        found.append(h)
    return True


u.EnumWindows(WNDENUMPROC(cb), 0)
for h in found:
    u.ShowWindow(h, 9)  # SW_RESTORE
    u.SetForegroundWindow(h)
print("restored host windows:", [hex(h) for h in found])
