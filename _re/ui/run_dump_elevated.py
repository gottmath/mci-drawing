import ctypes
import sys
import time

script = r"C:\Users\mateos\Desktop\mic drawing\_re\ui\dump_mem_strings.py"
log = r"C:\Users\mateos\Desktop\mic drawing\_re\ui\dump_run_log.txt"
cmd = f'/c ""{sys.executable}" "{script}" > "{log}" 2>&1"'
s = ctypes.WinDLL("shell32")
r = s.ShellExecuteW(None, "runas", "cmd.exe", cmd, None, 0)
print("ShellExecuteW:", r)
for _ in range(30):
    time.sleep(1)
    try:
        data = open(log, encoding="utf-8", errors="replace").read()
    except OSError:
        continue
    if "PID=" in data or "Traceback" in data:
        print(data)
        break
else:
    print("no completion yet")
