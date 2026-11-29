param([string]$Python = '', [int]$Port = 8504)
$ErrorActionPreference='Stop'
$projectRoot=Split-Path -Parent $PSScriptRoot
if (-not $Python) {
    $command=Get-Command python -ErrorAction Stop
    $Python=$command.Source
}
Push-Location -LiteralPath $projectRoot
try {
    & $Python -m streamlit run app.py --server.address 127.0.0.1 --server.port $Port
    if ($LASTEXITCODE -ne 0) { throw 'Le lancement a échoué ; vérifier les dépendances et le port.' }
} finally { Pop-Location }
