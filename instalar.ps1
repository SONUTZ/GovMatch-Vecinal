param([switch]$DescargarModelo)
$ErrorActionPreference='Stop'
$repositoryPath=$PSScriptRoot
foreach ($moduleName in @('reclamos-vecinales','govmatch_vecinal')) {
 $modulePath=Join-Path $repositoryPath $moduleName
 Push-Location -LiteralPath $modulePath
 try {
  if (-not (Test-Path -LiteralPath '.venv\Scripts\python.exe')) { & py -3 -m venv .venv; if ($LASTEXITCODE -ne 0) { throw 'No se pudo crear el entorno Python.' } }
  & '.\.venv\Scripts\python.exe' -m pip install -r requirements.txt
  if ($LASTEXITCODE -ne 0) { throw ('No se instalaron las dependencias de '+$moduleName) }
  Push-Location web
  try {
   & npm.cmd ci
   if ($LASTEXITCODE -ne 0) { throw ('Falló npm ci en '+$moduleName) }
   & npm.cmd run build
   if ($LASTEXITCODE -ne 0) { throw ('Falló la compilación en '+$moduleName) }
  } finally { Pop-Location }
 } finally { Pop-Location }
}
if ($DescargarModelo) {
 Push-Location (Join-Path $repositoryPath 'reclamos-vecinales')
 try { & '.\.venv\Scripts\python.exe' scripts\prepare_model.py; if ($LASTEXITCODE -ne 0) { throw 'No se descargó el modelo.' } } finally { Pop-Location }
}
Write-Host 'Instalación terminada. Ejecuta .\iniciar.ps1.'
