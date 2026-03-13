$ErrorActionPreference = "Stop"

Write-Host "== Python gates =="

Push-Location "$PSScriptRoot\..\api"
if (-not (Test-Path ".\.venv\Scripts\Activate.ps1")) { throw "Missing venv at api\.venv" }
.\.venv\Scripts\Activate.ps1 | Out-Null

pip-audit

try {
  safety check
}
catch {
  Write-Host "safety check failed or is unavailable; trying safety scan..."
  safety scan
}

flake8 .
python manage.py test

Pop-Location

Write-Host "== Frontend gates =="

Push-Location "$PSScriptRoot\..\client"
npm install
npx ng lint
Pop-Location

Write-Host "All gates passed."
