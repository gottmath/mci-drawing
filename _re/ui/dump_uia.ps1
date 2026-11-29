Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

$out = 'C:\Users\mateos\Desktop\mic drawing\_re\ui\uia_hierarchy.txt'
$sb = New-Object System.Text.StringBuilder

function RectStr($r) {
    return ('x={0} y={1} w={2} h={3}' -f [int]$r.X, [int]$r.Y, [int]$r.Width, [int]$r.Height)
}

function Dump-Element($el, $depth, $sb) {
    $indent = ' ' * ($depth * 2)
    try {
        $name = $el.Current.Name
        $aid  = $el.Current.AutomationId
        $cls  = $el.Current.ClassName
        $ct   = $el.Current.ControlType.ProgrammaticName
        $rect = RectStr $el.Current.BoundingRectangle
        $en   = $el.Current.IsEnabled
        $off  = $el.Current.IsOffscreen
        $line = ('{0}[{1}] name="{2}" aid="{3}" class="{4}" rect=({5}) enabled={6} offscreen={7}' -f $indent, $ct, $name, $aid, $cls, $rect, $en, $off)
        [void]$sb.AppendLine($line)
    } catch {
        [void]$sb.AppendLine(($indent + '[unreadable element]'))
        return
    }
    if ($depth -gt 40) { return }
    try {
        $children = $el.FindAll([System.Windows.Automation.TreeScope]::Children, [System.Windows.Automation.Condition]::TrueCondition)
        foreach ($c in $children) { Dump-Element $c ($depth + 1) $sb }
    } catch {}
}

[void]$sb.AppendLine('=== TOP-LEVEL WINDOWS ===')
$root = [System.Windows.Automation.AutomationElement]::RootElement
$wins = $root.FindAll([System.Windows.Automation.TreeScope]::Children, [System.Windows.Automation.Condition]::TrueCondition)
[void]$sb.AppendLine(('window count: ' + $wins.Count))
foreach ($w in $wins) {
    try {
        $n = $w.Current.Name
        $c = $w.Current.ClassName
        $p = $w.Current.ProcessId
        $r = RectStr $w.Current.BoundingRectangle
        [void]$sb.AppendLine(('WIN name="{0}" class="{1}" pid={2} rect=({3})' -f $n, $c, $p, $r))
    } catch {}
}

[void]$sb.AppendLine('')
[void]$sb.AppendLine('=== TARGET JCI WINDOW FULL TREE ===')
$cond = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, 'JCI Drawing')
$target = $root.FindFirst([System.Windows.Automation.TreeScope]::Children, $cond)
if ($null -eq $target) {
    [void]$sb.AppendLine('target not found by exact name; trying PID 5864')
    $cond2 = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ProcessIdProperty, 5864)
    $target = $root.FindFirst([System.Windows.Automation.TreeScope]::Children, $cond2)
}
if ($null -ne $target) {
    [void]$sb.AppendLine(('TARGET pid=' + $target.Current.ProcessId + ' rect=' + (RectStr $target.Current.BoundingRectangle)))
    Dump-Element $target 0 $sb
} else {
    [void]$sb.AppendLine('TARGET WINDOW NOT FOUND')
}

Set-Content -Path $out -Value $sb.ToString() -Encoding UTF8
Write-Output $out
Write-Output ('lines: ' + ($sb.ToString().Split("`n").Count))
