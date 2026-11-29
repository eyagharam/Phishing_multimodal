param([Parameter(Mandatory=$true)][string]$Python,[Parameter(Mandatory=$true)][string]$Dataset,[Parameter(Mandatory=$true)][string]$IdentityMap)
$ErrorActionPreference='Stop'
if (-not (Test-Path -LiteralPath $IdentityMap -PathType Leaf)) { throw 'Contrat privé des familles requis : ne pas entraîner sans celui-ci.' }
$extensionRoot=$PSScriptRoot
$stamp=Get-Date -Format 'yyyyMMddTHHmmss'
$env:PHISHARK_IDENTITY_MAP=(Resolve-Path -LiteralPath $IdentityMap).Path
$env:PHISHARK_V2_WORK=Join-Path $extensionRoot "data/processed/replay_$stamp"
$env:PHISHARK_V2_OUT=Join-Path $extensionRoot "resultats_a_renvoyer/replay_$stamp"
$env:HF_HOME=Join-Path $extensionRoot 'data/model_cache/huggingface'
$env:TORCH_HOME=Join-Path $extensionRoot 'data/model_cache/torch'
$env:OMP_NUM_THREADS='2'
$env:OPENBLAS_NUM_THREADS='2'
Push-Location -LiteralPath $extensionRoot
try { & $Python scripts/v2/run_pack.py all --data $Dataset --workers 2 --batch 4 --spark-memory 1g --repeats 3; if ($LASTEXITCODE -ne 0) { throw 'Échec : inspecter status.json et les journaux.' } } finally { Pop-Location }
