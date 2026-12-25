param([int]$Port = 8765)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath (Join-Path $here "web")
Write-Host "SkyScout dashboard: http://127.0.0.1:$Port/"
Write-Host "Press Ctrl+C to stop."
& python -m http.server $Port --bind 127.0.0.1
