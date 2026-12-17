# LIL Lab Kit installer for Windows 10 and 11. No administrator rights needed; installs for the current user only.
# Run by double-clicking install.cmd, or: powershell -ExecutionPolicy Bypass -File install.ps1
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$dest = Join-Path $env:LOCALAPPDATA 'LIL\labkit'

Write-Host 'Checking kit files...'
foreach ($line in Get-Content (Join-Path $here 'SHA256SUMS')) {
    if (-not $line.Trim()) { continue }
    $hash, $name = $line -split '\s+\*?', 2
    $actual = (Get-FileHash (Join-Path $here $name) -Algorithm SHA256).Hash.ToLower()
    if ($actual -ne $hash.ToLower()) { throw "Kit file $name does not match SHA256SUMS. Download the kit again from LIL." }
}

if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -Recurse (Join-Path $here 'python') $dest
Copy-Item (Join-Path $here 'lil-check.cmd'), (Join-Path $here 'kit.json') $dest

$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if (-not ($userPath -split ';' | Where-Object { $_ -eq $dest })) {
    [Environment]::SetEnvironmentVariable('Path', ($userPath.TrimEnd(';') + ";$dest").TrimStart(';'), 'User')
}
$env:Path = "$env:Path;$dest"

& (Join-Path $dest 'lil-check.cmd') setup
Write-Host "Installed to $dest"
Write-Host 'Next: open a new terminal and run:  lil-check doctor'
