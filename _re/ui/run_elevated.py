import ctypes
import subprocess
import sys
import time

script = r"C:\Users\mateos\Desktop\mic drawing\_re\ui\elevated_probe.py"
log = r"C:\Users\mateos\Desktop\mic drawing\_re\ui\elevated_probe_log.txt"
cmd = f'/c ""{sys.executable}" "{script}" > "{log}" 2>&1"'
s = ctypes.WinDLL("shell32")
r = s.ShellExecuteW(None, "runas", "cmd.exe", cmd, None, 0)
print("ShellExecuteW:", r)
time.sleep(3)
import os
print("log exists:", os.path.exists(log))
if os.path.exists(log):
    print(open(log, encoding="utf-8", errors="replace").read())
