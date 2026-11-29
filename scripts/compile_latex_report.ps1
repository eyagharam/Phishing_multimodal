param([string]$Engine = 'tectonic')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$sourceFolder = Join-Path $projectRoot 'reports/latex'
$buildFolder = Join-Path $projectRoot 'artifacts/latex_build/compiled'
$portableEngine = Join-Path $projectRoot 'artifacts/latex_build/tools/tectonic.exe'
$command = Get-Command $Engine -ErrorAction SilentlyContinue
if ($command) { $enginePath = $command.Source }
elseif ($Engine -eq 'tectonic' -and (Test-Path -LiteralPath $portableEngine)) { $enginePath = $portableEngine }
elseif (Test-Path -LiteralPath $Engine) { $enginePath = (Resolve-Path -LiteralPath $Engine).Path }
else { throw 'Tectonic introuvable. Installer Tectonic ou compiler main.tex avec XeLaTeX dans Overleaf/TeX Live/MiKTeX. Voir reports/latex/README.md.' }
New-Item -ItemType Directory -Force -Path $buildFolder | Out-Null
$env:TECTONIC_CACHE_DIR = Join-Path $projectRoot 'artifacts/latex_build/cache'
if (-not $env:FONTCONFIG_FILE) {
    # All document fonts are loaded by OpenType filename from TeX packages.
    # Supply an explicit local Fontconfig configuration for portable Windows builds.
    $fontConfig = Join-Path $projectRoot 'artifacts/latex_build/fontconfig.xml'
    $fontCache = [Security.SecurityElement]::Escape((Join-Path $projectRoot 'artifacts/latex_build/font-cache').Replace('\','/'))
    [IO.File]::WriteAllText($fontConfig, '<?xml version="1.0"?><fontconfig><cachedir>' + $fontCache + '</cachedir></fontconfig>', [Text.UTF8Encoding]::new($false))
    $env:FONTCONFIG_FILE = $fontConfig
}
Push-Location -LiteralPath $sourceFolder
try {
    $previousPreference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue' # Native LaTeX warnings on stderr are not compilation failures.
        & $enginePath --keep-logs --keep-intermediates --outdir $buildFolder main.tex
        $compilationExit = $LASTEXITCODE
    } finally { $ErrorActionPreference = $previousPreference }
    if ($compilationExit -ne 0) { throw 'La compilation LaTeX a échoué : le PDF précédent est conservé.' }
    $compiled = Join-Path $buildFolder 'main.pdf'
    if (-not (Test-Path -LiteralPath $compiled)) { throw 'Aucun PDF produit.' }
    $publishedPdf = Join-Path $projectRoot 'reports/PHISHARK2026_RAPPORT_FINAL.pdf'
    if (Test-Path -LiteralPath $publishedPdf) {
        $historyFolder = Join-Path $projectRoot ('artifacts/latex_build/history/' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssffffZ'))
        New-Item -ItemType Directory -Path $historyFolder -Force | Out-Null
        Copy-Item -LiteralPath $publishedPdf -Destination (Join-Path $historyFolder 'previous_report.pdf')
    }
    Copy-Item -LiteralPath $compiled -Destination $publishedPdf
    Write-Output 'Mémoire LaTeX compilé : reports/PHISHARK2026_RAPPORT_FINAL.pdf'
} finally { Pop-Location }
