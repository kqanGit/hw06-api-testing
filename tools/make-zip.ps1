# Tao file nop bai: <StudentID>_HW06_AI_API_<SelfAssessedGrade>.zip (dat o thu muc cha cua repo)
# Dung: powershell -ExecutionPolicy Bypass -File tools\make-zip.ps1 -Grade 090
param(
    [Parameter(Mandatory = $true)][ValidatePattern('^\d{3}$')][string]$Grade,
    [string]$StudentId = '23120337'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$name = "${StudentId}_HW06_AI_API_${Grade}.zip"
$dest = Join-Path (Split-Path -Parent $root) $name

# Kiem tra cac file bat buoc truoc khi zip
$required = @(
    'README.md', 'report\main-report.md', 'report\main-report.pdf',
    'ai\audit-report.md', 'ai\audit-report.pdf', 'ai\critique.md', 'ai\critique.pdf',
    'postman\HW06-EShop.postman_collection.json', 'testcases\HW06_TestCases.xlsx',
    'reports\ci-cd-report.md', 'git-commit-log.txt', 'agent-skill\pseudocode.md'
)
$missing = $required | Where-Object { -not (Test-Path (Join-Path $root $_)) }
if (-not (Get-ChildItem (Join-Path $root 'reports\newman') -Filter *.html -ErrorAction SilentlyContinue)) { $missing += 'reports\newman\*.html' }
if (-not (Get-ChildItem (Join-Path $root 'agent-skill') -Include diagram.* -Recurse -ErrorAction SilentlyContinue)) { $missing += 'agent-skill\diagram.(png|mmd)' }
if ($missing) {
    Write-Warning "Thieu file bat buoc (thieu tai lieu = 0 diem):"
    $missing | ForEach-Object { Write-Warning "  $_" }
    $answer = Read-Host 'Van zip? (y/N)'
    if ($answer -ne 'y') { exit 1 }
}

# Bo qua cac thu muc khong nop
$exclude = @('node_modules', 'sut', '.git')
$staging = Join-Path ([IO.Path]::GetTempPath()) ("hw06zip_" + [guid]::NewGuid())
$target = Join-Path $staging ([IO.Path]::GetFileNameWithoutExtension($name))
New-Item -ItemType Directory -Force $target | Out-Null
Get-ChildItem $root -Force | Where-Object { $exclude -notcontains $_.Name -and $_.Extension -ne '.zip' } |
    ForEach-Object { Copy-Item $_.FullName -Destination $target -Recurse -Force }
Remove-Item (Join-Path $target '.claude\settings.local.json') -ErrorAction SilentlyContinue
if (Test-Path $dest) { Remove-Item $dest }
Compress-Archive -Path $target -DestinationPath $dest
Remove-Item $staging -Recurse -Force
Write-Host "Da tao: $dest"
