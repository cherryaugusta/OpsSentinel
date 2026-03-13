param(
  [string]$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
)

Get-ChildItem -Path $Root -Recurse -Force |
  Where-Object { $_.FullName -notmatch '\\node_modules\\|\\\.venv\\|\\dist\\|\\__pycache__\\|\\\.git\\' } |
  Sort-Object FullName |
  ForEach-Object {
    $rel = $_.FullName.Substring($Root.Length).TrimStart('\')
    if ($_.PSIsContainer) { "DIR  $rel" } else { "FILE $rel" }
  }
