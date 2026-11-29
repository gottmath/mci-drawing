# language: Python 3.12, file: enum_win32.py, target: Windows 11
# Enumerate top-level and child HWNDs of JCI Drawing (PID 5864).
import ctypes
from ctypes import wintypes

u = ctypes.windll.user32
k = ctypes.windll.kernel32

WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
u.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
u.EnumChildWindows.argtypes = [wintypes.HWND, WNDENUMPROC, wintypes.LPARAM]
u.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
u.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
u.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
u.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]

OUT = r"C:\Users\mateos\Desktop\mic drawing\_re\ui\win32_windows.txt"


def info(hwnd):
    txt = ctypes.create_unicode_buffer(1024)
    cls = ctypes.create_unicode_buffer(256)
    u.GetWindowTextW(hwnd, txt, 1024)
    u.GetClassNameW(hwnd, cls, 256)
    r = wintypes.RECT()
    u.GetWindowRect(hwnd, ctypes.byref(r))
    pid = wintypes.DWORD()
    u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return (f"hwnd=0x{hwnd:X} pid={pid.value} class='{cls.value}' "
            f"text='{txt.value}' rect=({r.left},{r.top})-({r.right},{r.bottom}) visible={bool(u.IsWindowVisible(hwnd))}")


lines = ["=== TOP-LEVEL WINDOWS (JCI PID 5864) ==="]

def top_cb(hwnd, lparam):
    pid = wintypes.DWORD()
    u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if pid.value == 5864:
        lines.append(info(hwnd))
        lines.append("  --- children ---")
        def child_cb(hc, lp):
            lines.append("  " + info(hc))
            return True
        u.EnumChildWindows(hwnd, WNDENUMPROC(child_cb), 0)
    return True

u.EnumWindows(WNDENUMPROC(top_cb), 0)

lines.append("")
lines.append("=== ALL VISIBLE TOP-LEVEL WINDOWS ===")
def all_cb(hwnd, lparam):
    if u.IsWindowVisible(hwnd):
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        txt = ctypes.create_unicode_buffer(512)
        u.GetWindowTextW(hwnd, txt, 512)
        if txt.value:
            lines.append(f"pid={pid.value} hwnd=0x{hwnd:X} title='{txt.value}'")
    return True
u.EnumWindows(WNDENUMPROC(all_cb), 0)

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(OUT)
print("\n".join(lines[:20]))
