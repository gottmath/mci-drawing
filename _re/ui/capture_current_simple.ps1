Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class W4 { [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L,T,R,B; }
 [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r); }
"@
$dir='C:\Users\mateos\Desktop\mic drawing\_re\ui'
$h=(Get-Process -Id 5864).MainWindowHandle
$r=New-Object W4+RECT
[void][W4]::GetWindowRect($h,[ref]$r)
$w=$r.R-$r.L; $ht=$r.B-$r.T
$b=New-Object System.Drawing.Bitmap($w,$ht)
$g=[System.Drawing.Graphics]::FromImage($b)
$g.CopyFromScreen($r.L,$r.T,0,0,(New-Object System.Drawing.Size($w,$ht)))
$g.Dispose()
$b.Save("$dir\jci_current_state.png",[System.Drawing.Imaging.ImageFormat]::Png)
$sw=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Width
$sh=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Height
$ds=New-Object System.Drawing.Bitmap($sw,$sh)
$dg=[System.Drawing.Graphics]::FromImage($ds)
$dg.CopyFromScreen(0,0,0,0,(New-Object System.Drawing.Size($sw,$sh)))
$dg.Dispose()
$ds.Save("$dir\jci_current_desktop.png",[System.Drawing.Imaging.ImageFormat]::Png)
Write-Output "rect $($r.L),$($r.T) ${w}x${ht}"
