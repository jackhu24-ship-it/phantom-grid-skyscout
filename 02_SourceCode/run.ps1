param(
    [string]$DataDir = "",
    [string]$Scope = "gc_na_2026",
    [int]$Limit = 0
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $here
if (-not $DataDir) {
    if ($env:STL_DATA_DIR) { $DataDir = $env:STL_DATA_DIR } else { $DataDir = "C:\Users\user\stl-grid-data" }
}
$pyArgs = @(
    "-X", "utf8", "-m", "skyscout",
    "--data-dir", $DataDir,
    "--scope", $Scope,
    "--out", "web/data",
    "--audit-out", "../08_AuditReceipts"
)
if ($Limit -gt 0) { $pyArgs += @("--limit", "$Limit") }
Write-Host "Running: python $($pyArgs -join ' ')"
& python @pyArgs
exit $LASTEXITCODE
