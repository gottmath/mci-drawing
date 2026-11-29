# language: PowerShell 5.1+, file: tools/publish_release.ps1
# Creates the v1.0.0 GitHub release and uploads the standalone Windows executable.

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$credentialFile = 'C:\Users\mateos\AppData\Local\Temp\opencode\git_credential_fill.txt'
$executable = 'C:\Users\mateos\Desktop\mic drawing\MCI Drawing.exe'
$repository = 'gottmath/mci-drawing'
$tag = 'v1.0.0'

$lines = Get-Content $credentialFile
$token = (($lines | Where-Object { $_ -like 'password=*' } | Select-Object -First 1) -replace '^password=', '')
if (-not $token) { throw 'GitHub token missing from credential file' }

$headers = @{
    Authorization = "Bearer $token"
    Accept = 'application/vnd.github+json'
    'X-GitHub-Api-Version' = '2022-11-28'
}

$notes = "MCI Drawing 1.0.0 - single-file Windows executable.`n`n" +
         "Run MCI Drawing.exe from any folder. The repository is not required: all 99 board files, the gzip parse cache, icons, voice tables and the Qt runtime are embedded.`n`n" +
         "Constraints: Windows 10/11 x86_64. First launch extracts to a temporary _MEI* folder. No login, account, VIP check or update check. iPhone 17/18 board files are not included because no public XZZPCB binary was found.`n`n" +
         "Details: docs/RELEASE.md in the repository."

$payload = @{
    tag_name = $tag
    name = 'MCI Drawing 1.0.0'
    body = $notes
    draft = $false
    prerelease = $false
} | ConvertTo-Json

try {
    $release = Invoke-RestMethod -Method Post `
        -Uri "https://api.github.com/repos/$repository/releases" `
        -Headers $headers -Body $payload -ContentType 'application/json' -TimeoutSec 120
} catch {
    $status = $_.Exception.Response.StatusCode.value__
    Write-Output "RELEASE_POST_STATUS=$status"
    $release = Invoke-RestMethod -Method Get `
        -Uri "https://api.github.com/repos/$repository/releases/tags/$tag" `
        -Headers $headers -TimeoutSec 120
}

Write-Output "RELEASE_URL=$($release.html_url)"

$uploadUrl = ($release.upload_url -replace '\{.*\}$', '') + '?name=' + [uri]::EscapeDataString('MCI Drawing.exe')
$bytes = [IO.File]::ReadAllBytes($executable)
$asset = Invoke-RestMethod -Method Post -Uri $uploadUrl -Headers $headers `
    -ContentType 'application/octet-stream' -Body $bytes -TimeoutSec 900

Write-Output "ASSET_NAME=$($asset.name)"
Write-Output "ASSET_BYTES=$($asset.size)"
Write-Output "DOWNLOAD_URL=$($asset.browser_download_url)"
