Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$bmp = New-Object System.Drawing.Bitmap($b.Width, $b.Height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen(0,0,0,0,(New-Object System.Drawing.Size($b.Width,$b.Height)))
$g.Dispose()
$bmp.Save('C:\Users\mateos\Desktop\mic drawing\_re\ui\desktop_now.png',[System.Drawing.Imaging.ImageFormat]::Png)
