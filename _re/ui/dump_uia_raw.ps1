Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

$out = 'C:\Users\mateos\Desktop\mic drawing\_re\ui\uia_raw_tree.txt'
$sb = New-Object System.Text.StringBuilder

function RectStr($r) { return ('x={0} y={1} w={2} h={3}' -f [int]$r.X, [int]$r.Y, [int]$r.Width, [int]$r.Height) }

function WalkRaw($el, $depth, $sb) {
    if ($depth -gt 50) { return }
    $indent = ' ' * ($depth * 2)
    try {
        $c = $el.Current
        [void]$sb.AppendLine(('{0}[{1}] name="{2}" aid="{3}" class="{4}" framework="{5}" rect=({6}) en={7} off={8}' -f `
            $indent, $c.ControlType.ProgrammaticName, $c.Name, $c.AutomationId, $c.ClassName, $c.FrameworkId, (RectStr $c.BoundingRectangle), $c.IsEnabled, $c.IsOffscreen))
    } catch {
        [void]$sb.AppendLine($indent + '[unreadable]'); return
    }
    $walker = [System.Windows.Automation.TreeWalker]::RawViewWalker
    try {
        $child = $walker.GetFirstChild($el)
        while ($null -ne $child) {
            WalkRaw $child ($depth + 1) $sb
            $child = $walker.GetNextSibling($child)
        }
    } catch {}
}

$root = [System.Windows.Automation.AutomationElement]::RootElement
$cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, 5864)
$target = $root.FindFirst([System.Windows.Automation.TreeScope]::Children, $cond)
if ($null -eq $target) { [void]$sb.AppendLine('NOT FOUND'); Set-Content -Path $out -Value $sb.ToString() -Encoding UTF8; exit }
[void]$sb.AppendLine('=== RAW VIEW TREE pid 5864 ===')
WalkRaw $target 0 $sb

Set-Content -Path $out -Value $sb.ToString() -Encoding UTF8
Write-Output $out
Write-Output ('lines: ' + ($sb.ToString().Split("`n").Count))
