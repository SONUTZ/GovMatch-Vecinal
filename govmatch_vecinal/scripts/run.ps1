$ErrorActionPreference='Stop'
$projectPath=Split-Path -Parent $PSScriptRoot
$pythonPath=Join-Path $projectPath '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) { throw 'Primero instala las dependencias siguiendo README.md.' }
if (-not (Test-Path -LiteralPath (Join-Path $projectPath 'web\dist\index.html'))) { throw 'Compila el frontend: cd web; npm.cmd ci; npm.cmd run build.' }
Set-Location -LiteralPath $projectPath
& $pythonPath -m uvicorn govmatch.api:app --host 127.0.0.1 --port 8580
