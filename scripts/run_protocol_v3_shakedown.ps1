param(
    [int]$PollSeconds = 45,
    [int]$TimeoutSeconds = 30
)

$ErrorActionPreference = "Stop"

$Repo = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $Repo

$dirty = git status --porcelain
if ($dirty) {
    throw "Protocol v3 shakedown start requires a clean working tree."
}

git fetch origin | Out-Null
$head = (git rev-parse HEAD).Trim()
$origin = (git rev-parse origin/main).Trim()
if ($head -ne $origin) {
    throw "Local main must equal origin/main before shakedown start."
}

$decisionText = Get-Content -Raw -LiteralPath (Join-Path $Repo "DECISIONS.md")
if ($decisionText -notmatch "## D-037") {
    throw "D-037 implementation checkpoint is missing."
}

$env:PYTHONPATH = (Join-Path $Repo "src")

$statusJson = python -m labflybain.poc_cli_v3 status
if ($LASTEXITCODE -ne 0) {
    throw "Protocol v3 status check failed."
}
$status = $statusJson | ConvertFrom-Json

if (-not $status.hn.initialized) {
    Write-Host "Initializing prospective Hacker News cursor with zero backfill..."
    python -m labflybain.poc_cli_v3 hn-init --timeout $TimeoutSeconds
    if ($LASTEXITCODE -ne 0) {
        throw "Hacker News cursor initialization failed."
    }
}

Write-Host "Starting/resuming the foreground Protocol v3 24-hour shakedown supervisor."
Write-Host "If this terminal/process stops, rerun this same script. The original start marker/cursor is preserved."
python -m labflybain.shakedown_supervisor_v3 run --poll-seconds $PollSeconds --timeout $TimeoutSeconds
exit $LASTEXITCODE
