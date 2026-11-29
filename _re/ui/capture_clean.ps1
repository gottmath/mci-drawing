Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W3 {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
  [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
}
"@

$dir = 'C:\Users\mateos\Desktop\mic drawing\_re\ui'
$log = "$dir\capture_clean_log.txt"
$lines = New-Object System.Collections.Generic.List[string]
$jci = (Get-Process -Id 5864).MainWindowHandle
$hostW = (Get-Process -Id 11716).MainWindowHandle
# app was minimized to background by the parent session; restore it for capture only
[void][W3]::ShowWindow($jci, 9)
Start-Sleep -Milliseconds 500
$r = New-Object W3+RECT
[void][W3]::GetWindowRect($jci, [ref]$r)
$w = $r.Right-$r.Left; $ht=$r.Bottom-$r.Top
$lines.Add("jci=$jci host=$hostW rect=$($r.Left),$($r.Top) ${w}x${ht}")

try {
  # minimize only the host window (not JCI), capture JCI unobstructed, then restore host
  [void][W3]::ShowWindow($hostW, 6)
  Start-Sleep -Milliseconds 500
  [void][W3]::ShowWindow($jci, 9)
  [void][W3]::BringWindowToTop($jci)
  [void][W3]::SetWindowPos($jci, [IntPtr](-1), 0,0,0,0, 0x0003)
  [void][W3]::SetForegroundWindow($jci)
  Start-Sleep -Milliseconds 700
  $lines.Add("foregroundAfter=" + [W3]::GetForegroundWindow())

  $bmp = New-Object System.Drawing.Bitmap($w,$ht)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($r.Left,$r.Top,0,0,(New-Object System.Drawing.Size($w,$ht)))
  $g.Dispose()
  $bmp.Save("$dir\jci_window.png",[System.Drawing.Imaging.ImageFormat]::Png)

  $sw=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Width
  $sh=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Height
  $bs=New-Object System.Drawing.Bitmap($sw,$sh)
  $gs=[System.Drawing.Graphics]::FromImage($bs)
  $gs.CopyFromScreen(0,0,0,0,(New-Object System.Drawing.Size($sw,$sh)))
  $gs.Dispose()
  $bs.Save("$dir\jci_desktop.png",[System.Drawing.Imaging.ImageFormat]::Png)

  $regions=@(
    @{n='jci_top';   x=0;y=0;w=$w;h=90},
    @{n='jci_left';  x=0;y=0;w=110;h=($ht-50)},
    @{n='jci_center';x=110;y=90;w=($w-420);h=($ht-180)},
    @{n='jci_right'; x=($w-310);y=80;w=310;h=($ht-120)},
    @{n='jci_bottom';x=0;y=($ht-55);w=$w;h=55}
  )
  foreach($reg in $regions){
    $rw=[Math]::Max(1,[Math]::Min($reg.w,$w-$reg.x)); $rh=[Math]::Max(1,[Math]::Min($reg.h,$ht-$reg.y))
    $rb=New-Object System.Drawing.Bitmap($rw,$rh)
    $rg=[System.Drawing.Graphics]::FromImage($rb)
    $rg.DrawImage($bmp,(New-Object System.Drawing.Rectangle(0,0,$rw,$rh)),(New-Object System.Drawing.Rectangle($reg.x,$reg.y,$rw,$rh)),[System.Drawing.GraphicsUnit]::Pixel)
    $rg.Dispose()
    $rb.Save("$dir\$($reg.n).png",[System.Drawing.Imaging.ImageFormat]::Png)
  }
  # sample pixels for diagnostics
  foreach($pt in @(@(5,5),@(800,450),@(1500,850),@(400,300))){
    if ($pt[0] -lt $w -and $pt[1] -lt $ht) {
      $c=$bmp.GetPixel($pt[0],$pt[1])
      $lines.Add("pixel $($pt[0]),$($pt[1]) = $($c.R),$($c.G),$($c.B)")
    }
  }
} finally {
  [void][W3]::SetWindowPos($jci,[IntPtr]::Zero,0,0,0,0,0x0003)
  [void][W3]::ShowWindow($hostW,9)
  [void][W3]::SetWindowPos($hostW,[IntPtr](-1),0,0,0,0,0x0003)
  [void][W3]::SetForegroundWindow($hostW)
  $lines.Add("restored host foreground=" + [W3]::GetForegroundWindow())
}
Set-Content -Path $log -Value ($lines -join "`n") -Encoding UTF8
Get-Content $log
