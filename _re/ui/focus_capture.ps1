Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W2 {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
  [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint a, uint b, bool attach);
  [DllImport("gdi32.dll")] public static extern IntPtr CreateCompatibleDC(IntPtr dc);
  [DllImport("gdi32.dll")] public static extern IntPtr CreateCompatibleBitmap(IntPtr dc, int w, int h);
  [DllImport("gdi32.dll")] public static extern IntPtr SelectObject(IntPtr dc, IntPtr obj);
  [DllImport("gdi32.dll")] public static extern bool DeleteDC(IntPtr dc);
  [DllImport("gdi32.dll")] public static extern bool DeleteObject(IntPtr obj);
  [DllImport("user32.dll")] public static extern IntPtr GetDC(IntPtr h);
  [DllImport("user32.dll")] public static extern int ReleaseDC(IntPtr h, IntPtr dc);
}
"@

$dir = 'C:\Users\mateos\Desktop\mic drawing\_re\ui'
$log = "$dir\focus_capture_log.txt"
"start" | Set-Content $log
$p = Get-Process -Id 5864
$h = $p.MainWindowHandle
$r = New-Object W2+RECT
[void][W2]::GetWindowRect($h, [ref]$r)
$w = $r.Right - $r.Left; $ht = $r.Bottom - $r.Top

# native GDI PrintWindow attempts
foreach ($flag in 0,1,2,3) {
    $screenDC = [W2]::GetDC([IntPtr]::Zero)
    $memDC = [W2]::CreateCompatibleDC($screenDC)
    $bmpH = [W2]::CreateCompatibleBitmap($screenDC, $w, $ht)
    $old = [W2]::SelectObject($memDC, $bmpH)
    $ok = [W2]::PrintWindow($h, $memDC, [uint32]$flag)
    $img = [System.Drawing.Image]::FromHbitmap($bmpH)
    $img.Save("$dir\pw_flag$flag.png", [System.Drawing.Imaging.ImageFormat]::Png)
    Add-Content $log "PrintWindow flag=$flag result=$ok size=$($img.Width)x$($img.Height)"
    $img.Dispose()
    [void][W2]::SelectObject($memDC, $old)
    [void][W2]::DeleteObject($bmpH)
    [void][W2]::DeleteDC($memDC)
    [void][W2]::ReleaseDC([IntPtr]::Zero, $screenDC)
}

# force foreground via thread input attach
$pidOut = [uint32]0
$tid = [W2]::GetWindowThreadProcessId($h, [ref]$pidOut)
$myTid = [W2]::GetCurrentThreadId()
Add-Content $log "target tid=$tid pid=$pidOut myTid=$myTid"
$attached = [W2]::AttachThreadInput($myTid, $tid, $true)
Add-Content $log "attach=$attached"
[void][W2]::ShowWindow($h, 9)
[void][W2]::BringWindowToTop($h)
[void][W2]::SetWindowPos($h, [IntPtr](-1), 0,0,0,0, 0x0003)
$fg = [W2]::SetForegroundWindow($h)
Start-Sleep -Milliseconds 600
$cur = [W2]::GetForegroundWindow()
Add-Content $log "setfg=$fg foregroundNow=$cur expected=$h match=$($cur -eq $h)"
[void][W2]::AttachThreadInput($myTid, $tid, $false)

# capture window + desktop after focus
$bmp = New-Object System.Drawing.Bitmap($w, $ht)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($r.Left, $r.Top, 0, 0, (New-Object System.Drawing.Size($w,$ht)))
$g.Dispose()
$bmp.Save("$dir\window_full_focused.png", [System.Drawing.Imaging.ImageFormat]::Png)

$sw = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Width
$sh = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Height
$bmpS = New-Object System.Drawing.Bitmap($sw, $sh)
$gS = [System.Drawing.Graphics]::FromImage($bmpS)
$gS.CopyFromScreen(0,0,0,0,(New-Object System.Drawing.Size($sw,$sh)))
$gS.Dispose()
$bmpS.Save("$dir\desktop_focused.png", [System.Drawing.Imaging.ImageFormat]::Png)

$regions = @(
    @{ n='f_region_top_menu';    x=0;  y=0;   w=$w;   h=80 },
    @{ n='f_region_left_tools';  x=0;  y=0;   w=100;  h=($ht-40) },
    @{ n='f_region_center';      x=100;y=80;  w=($w-400); h=($ht-160) },
    @{ n='f_region_right';       x=($w-300); y=70; w=300; h=($ht-110) },
    @{ n='f_region_bottom';      x=0;  y=($ht-50); w=$w; h=50 }
)
foreach ($reg in $regions) {
    $rw = [Math]::Max(1,[Math]::Min($reg.w, $w-$reg.x)); $rh = [Math]::Max(1,[Math]::Min($reg.h, $ht-$reg.y))
    $rb = New-Object System.Drawing.Bitmap($rw,$rh)
    $rg = [System.Drawing.Graphics]::FromImage($rb)
    $rg.DrawImage($bmp,(New-Object System.Drawing.Rectangle(0,0,$rw,$rh)),(New-Object System.Drawing.Rectangle($reg.x,$reg.y,$rw,$rh)),[System.Drawing.GraphicsUnit]::Pixel)
    $rg.Dispose()
    $rb.Save("$dir\$($reg.n).png",[System.Drawing.Imaging.ImageFormat]::Png)
}
Add-Content $log "done"
Get-Content $log
