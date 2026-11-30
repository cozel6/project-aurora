# scripts/sync_to_pi.ps1 - impinge proiectul PC -> Pi peste reteaua izolata (FARA internet).
# Ruleaza in PowerShell (Windows 11 are tar/scp/ssh native; nu trebuie WSL/Git Bash):
#   powershell -ExecutionPolicy Bypass -File scripts\sync_to_pi.ps1 cozel@192.168.50.2
#
# Transfer = tar + scp. Exclude .venv si config/lab.yaml => extragerea peste repo-ul
# existent de pe Pi PASTREAZA venv-ul (nereconstruibil offline) si configul masinii.
# tar doar adauga/suprascrie: nu sterge fisiere sterse ulterior pe PC.
param([Parameter(Mandatory=$true)][string]$Dest)
$ErrorActionPreference = 'Stop'

$src     = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$tarball = Join-Path $env:TEMP 'aurora_sync.tgz'   # in afara repo-ului, ca tar sa nu se arhiveze pe sine

$excludes = @(
    '--exclude=.git', '--exclude=.venv', '--exclude=plugins', '--exclude=.claude',
    '--exclude=*__pycache__*', '--exclude=*.pyc', '--exclude=*.sync-conflict-*',
    '--exclude=config/lab.yaml',
    '--exclude=data/datasets/*', '--exclude=data/pcap/*', '--exclude=data/logs/*',
    '--exclude=ml/models/*.joblib'
)

Write-Host ">> Construiesc arhiva din: $src"
tar -czf $tarball -C $src @excludes .
if ($LASTEXITCODE -ne 0) { throw "tar a esuat (cod $LASTEXITCODE)" }

$size = '{0:N1} MB' -f ((Get-Item $tarball).Length / 1MB)
Write-Host ">> Arhiva: $tarball ($size)"

Write-Host ">> Copiez pe ${Dest}:/tmp/ ..."
scp $tarball "${Dest}:/tmp/aurora_sync.tgz"
if ($LASTEXITCODE -ne 0) { throw "scp a esuat (cod $LASTEXITCODE)" }

Write-Host ""
Write-Host ">> Gata. ACUM, pe Pi (SSH), extrage PESTE repo-ul existent (pune calea ta reala):"
Write-Host "     tar xzf /tmp/aurora_sync.tgz -C ~/project-aurora"
Write-Host "   .venv si config/lab.yaml raman neatinse (nu sunt in arhiva)."
