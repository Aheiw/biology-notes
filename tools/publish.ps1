param([string]$Source)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
if (-not $Source) {
    $localConfig = Join-Path $projectRoot 'publish.local.json'
    if (-not (Test-Path -LiteralPath $localConfig)) { throw 'Pass -Source with the biology folder path.' }
    $Source = (Get-Content -LiteralPath $localConfig -Raw | ConvertFrom-Json).source
}
Push-Location $projectRoot
try {
    $localConfig = Join-Path $projectRoot 'publish.local.json'
    $pythonCommand = 'python'
    if (Test-Path -LiteralPath $localConfig) {
        $config = Get-Content -LiteralPath $localConfig -Raw | ConvertFrom-Json
        if ($config.python) { $pythonCommand = $config.python }
    }
    & $pythonCommand tools/export_notes.py --source $Source
    if ($LASTEXITCODE -ne 0) { throw 'Note export failed.' }
    & npx.cmd quartz build
    if ($LASTEXITCODE -ne 0) { throw 'Site build failed.' }
    git add -- content
    git diff --cached --quiet
    if ($LASTEXITCODE -eq 0) { Write-Host 'The published notes are already up to date.'; return }
    git commit -m 'Update biology knowledge base'
    if ($LASTEXITCODE -ne 0) { throw 'Commit failed.' }
    git push origin main
    if ($LASTEXITCODE -ne 0) { throw 'Push failed.' }
    Write-Host 'Pushed. GitHub Pages will publish this version after the deployment completes.'
} finally { Pop-Location }
