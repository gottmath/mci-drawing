Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint flags);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
}
"@

$dir = 'C:\Users\mateos\Desktop\mic drawing\_re\ui'
$p = Get-Process -Id 5864
$h = $p.MainWindowHandle
$r = New-Object W+RECT
[void][W]::GetWindowRect($h, [ref]$r)
$w = $r.Right - $r.Left
$ht = $r.Bottom - $r.Top
"window rect: $($r.Left),$($r.Top) ${w}x${ht}; hwnd=$h" | Set-Content "$dir\capture_log.txt"

# PrintWindow with PW_RENDERFULLCONTENT (flag 2) captures even if partly occluded
$bmp = New-Object System.Drawing.Bitmap($w, $ht)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$hdc = $g.GetHdc()
$ok = [W]::PrintWindow($h, $hdc, 2)
$g.ReleaseHdc($hdc)
$g.Dispose()
Add-Content "$dir\capture_log.txt" "PrintWindow result: $ok"
if ($ok) {
    $bmp.Save("$dir\window_full_printwindow.png", [System.Drawing.Imaging.ImageFormat]::Png)
}

# bring to front for an on-screen capture
[void][W]::SetForegroundWindow($h)
Start-Sleep -Milliseconds 400

# full window via CopyFromScreen
$bmp2 = New-Object System.Drawing.Bitmap($w, $ht)
$g2 = [System.Drawing.Graphics]::FromImage($bmp2)
$g2.CopyFromScreen($r.Left, $r.Top, 0, 0, (New-Object System.Drawing.Size($w, $ht)))
$g2.Dispose()
$bmp2.Save("$dir\window_full_screen.png", [System.Drawing.Imaging.ImageFormat]::Png)

# whole screen
$sw = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Width
$sh = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Height
$bmpS = New-Object System.Drawing.Bitmap($sw, $sh)
$gS = [System.Drawing.Graphics]::FromImage($bmpS)
$gS.CopyFromScreen(0, 0, 0, 0, (New-Object System.Drawing.Size($sw, $sh)))
$gS.Dispose()
$bmpS.Save("$dir\desktop_full.png", [System.Drawing.Imaging.ImageFormat]::Png)

# region crops from the window bitmap (screen capture variant)
$regions = @(
    @{ n='region_top_menu';    x=0;  y=0;   w=$w;   h=70 },
    @{ n='region_left_tools';  x=0;  y=0;   w=90;   h=($ht-40) },
    @{ n='region_canvas';      x=90; y=70;  w=($w-360); h=($ht-160) },
    @{ n='region_right_panel'; x=($w-270); y=60; w=270; h=($ht-100) },
    @{ n='region_bottom_bar';  x=0;  y=($ht-45); w=$w; h=45 }
)
foreach ($reg in $regions) {
    $rw = [Math]::Max(1, [Math]::Min($reg.w, $w - $reg.x))
    $rh = [Math]::Max(1, [Math]::Min($reg.h, $ht - $reg.y))
    $rb = New-Object System.Drawing.Bitmap($rw, $rh)
    $rg = [System.Drawing.Graphics]::FromImage($rb)
    $rg.DrawImage($bmp2, (New-Object System.Drawing.Rectangle(0,0,$rw,$rh)), (New-Object System.Drawing.Rectangle($reg.x,$reg.y,$rw,$rh)), [System.Drawing.GraphicsUnit]::Pixel)
    $rg.Dispose()
    $rb.Save("$dir\$($reg.n).png", [System.Drawing.Imaging.ImageFormat]::Png)
}
Get-ChildItem "$dir\*.png" | Select-Object Name, Length | Format-Table -AutoSize | Out-String | Add-Content "$dir\capture_log.txt"
Get-Content "$dir\capture_log.txt"
