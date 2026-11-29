Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

$out = 'C:\Users\mateos\Desktop\mic drawing\_re\ui\webview_uia.txt'
$sb = New-Object System.Text.StringBuilder

function RectStr($r) { return ('x={0} y={1} w={2} h={3}' -f [int]$r.X, [int]$r.Y, [int]$r.Width, [int]$r.Height) }

function Walk($el, $depth, $sb, $maxDepth) {
    if ($null -eq $el -or $depth -gt $maxDepth) { return }
    $indent = ' ' * ($depth * 2)
    try {
        $c = $el.Current
        [void]$sb.AppendLine(('{0}[{1}] name="{2}" aid="{3}" class="{4}" fw="{5}" rect=({6}) en={7} off={8}' -f `
            $indent, $c.ControlType.ProgrammaticName, $c.Name, $c.AutomationId, $c.ClassName, $c.FrameworkId, (RectStr $c.BoundingRectangle), $c.IsEnabled, $c.IsOffscreen))
    } catch { return }
    $walker = [System.Windows.Automation.TreeWalker]::RawViewWalker
    $child = $walker.GetFirstChild($el)
    while ($null -ne $child) {
        Walk $child ($depth + 1) $sb $maxDepth
        $child = $walker.GetNextSibling($child)
    }
}

$handles = @(0xE60438, 0x6A02E8, 0x2B01C4, 0x210496, 0x2103D2)
foreach ($hv in $handles) {
    [void]$sb.AppendLine("=== HWND 0x$('{0:X}' -f $hv) ===")
    try {
        $el = [System.Windows.Automation.AutomationElement]::FromHandle([IntPtr]$hv)
        if ($null -eq $el) { [void]$sb.AppendLine('null'); continue }
        Walk $el 0 $sb 25
    } catch { [void]$sb.AppendLine('ERR ' + $_.Exception.Message) }
}

Set-Content -Path $out -Value $sb.ToString() -Encoding UTF8
Write-Output $out
Write-Output ('lines: ' + ($sb.ToString().Split("`n").Count))
