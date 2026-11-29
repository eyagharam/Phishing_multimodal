param([string]$RunName = ('spark_linux_' + (Get-Date).ToUniversalTime().ToString('yyyyMMddTHHmmssfffZ')))
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
if ($RunName -notmatch '^spark_linux_[A-Za-z0-9_]+$') { throw 'Utiliser un nom spark_linux_ suivi de lettres, chiffres ou underscores.' }
$taskOutput = Join-Path $projectRoot ('artifacts/soutenance_readiness/' + $RunName)
if (Test-Path -LiteralPath $taskOutput) { throw 'Choisir un nouveau nom : les expériences existantes sont conservées.' }
New-Item -ItemType Directory -Path $taskOutput | Out-Null
docker build -t phishark-spark-audit:4.0.1 (Join-Path $PSScriptRoot 'spark_linux')
if ($LASTEXITCODE -ne 0) { throw 'Échec de la construction Docker.' }
# Le corpus et le code restent en lecture seule ; seul le nouveau répertoire est inscriptible.
docker run --rm --name $RunName --memory 2g --cpus 1 `
    --mount "type=bind,source=$projectRoot,target=/workspace,readonly" `
    --mount "type=bind,source=$taskOutput,target=/workspace/artifacts/soutenance_readiness/$RunName" `
    phishark-spark-audit:4.0.1 --outdir "/workspace/artifacts/soutenance_readiness/$RunName" --minimum-available-ram-gb 1.2
if ($LASTEXITCODE -ne 0) { throw 'Le processus benchmark a échoué ; conserver ses journaux.' }
$taskStatus = Get-Content -LiteralPath (Join-Path $taskOutput 'status.json') -Raw | ConvertFrom-Json
if ($taskStatus.status -ne 'PASS') { throw ('Benchmark incomplet : ' + $taskStatus.status + '. Voir measurements.csv.') }
Write-Output ('Benchmark complet : ' + $taskOutput)
