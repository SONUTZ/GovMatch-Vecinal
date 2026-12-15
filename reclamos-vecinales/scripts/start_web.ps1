$ErrorActionPreference='Stop'
$projectPath=Split-Path -Parent $PSScriptRoot
$runPath=Join-Path $projectPath '.runtime'
$pythonPath=Join-Path $projectPath '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) { throw 'Instala el entorno Python del proyecto antes de iniciar.' }
if (-not (Test-Path -LiteralPath (Join-Path $projectPath 'web\dist\index.html'))) { throw 'Compila el frontend: cd web y npm ci, npm run build.' }
New-Item -ItemType Directory -Path $runPath -Force | Out-Null
$vecinalPath=Join-Path (Split-Path -Parent $projectPath) 'govmatch_vecinal'
$vecinalPython=Join-Path $vecinalPath '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $vecinalPython)) { throw 'Instala govmatch_vecinal siguiendo su README: se necesita el servicio operativo para atender reclamos.' }
if (-not (Test-Path -LiteralPath (Join-Path $vecinalPath 'web\dist\index.html'))) { throw 'Compila también govmatch_vecinal\web con npm.cmd ci y npm.cmd run build.' }
$vecinalReady=$false
try { $vecinalHealth=Invoke-RestMethod 'http://127.0.0.1:8580/api/health' -TimeoutSec 2; $vecinalReady=$vecinalHealth.app -eq 'govmatch-vecinal-operativo' } catch {}
if (-not $vecinalReady) {
 $vecinalProcess=Start-Process -FilePath $vecinalPython -ArgumentList @('-m','uvicorn','govmatch.api:app','--host','127.0.0.1','--port','8580') -WorkingDirectory $vecinalPath -WindowStyle Hidden -RedirectStandardOutput (Join-Path $runPath 'vecinal.log') -RedirectStandardError (Join-Path $runPath 'vecinal-error.log') -PassThru
 $vecinalProcess.Id | Set-Content (Join-Path $runPath 'vecinal.pid')
}
for ($attempt=0; $attempt -lt 15; $attempt++) {
 try { $vecinalHealth=Invoke-RestMethod 'http://127.0.0.1:8580/api/health' -TimeoutSec 2; if ($vecinalHealth.app -eq 'govmatch-vecinal-operativo') { $vecinalReady=$true; break } } catch {}
 Start-Sleep -Seconds 1
}
if (-not $vecinalReady) { throw 'El servicio de atención no responde. Revisa .runtime\vecinal-error.log.' }
$ready=$false
try { $health=Invoke-RestMethod 'http://127.0.0.1:8571/api/health' -TimeoutSec 3; $ready=$health.app -eq 'govmatch-vecinal' } catch {}
if (-not $ready) {
 $backendProcess=Start-Process -FilePath $pythonPath -ArgumentList @('-m','uvicorn','backend.app:app','--host','127.0.0.1','--port','8571') -WorkingDirectory $projectPath -WindowStyle Hidden -RedirectStandardOutput (Join-Path $runPath 'api.log') -RedirectStandardError (Join-Path $runPath 'api-error.log') -PassThru
 $backendProcess.Id | Set-Content (Join-Path $runPath 'api.pid')
}
for ($attempt=0; $attempt -lt 20; $attempt++) {
 try { $health=Invoke-RestMethod 'http://127.0.0.1:8571/api/health' -TimeoutSec 2; if ($health.app -eq 'govmatch-vecinal') { $ready=$true; break } } catch {}
 Start-Sleep -Seconds 1
}
if (-not $ready) { throw 'La API no responde. Revisa .runtime\api-error.log.' }
$frontendReady=$false
try { $response=Invoke-WebRequest 'http://127.0.0.1:8570' -UseBasicParsing -TimeoutSec 2; $frontendReady=$response.Content -match 'GovMatch Vecinal' } catch {}
if (-not $frontendReady) {
 $scriptPath=Join-Path $projectPath 'scripts\serve_web.mjs'
 $frontendProcess=Start-Process -FilePath (Get-Command node).Source -ArgumentList @('"'+$scriptPath+'"') -WorkingDirectory $projectPath -WindowStyle Hidden -RedirectStandardOutput (Join-Path $runPath 'web.log') -RedirectStandardError (Join-Path $runPath 'web-error.log') -PassThru
 $frontendProcess.Id | Set-Content (Join-Path $runPath 'web.pid')
}
Start-Process 'http://localhost:8570/#atencion'
Write-Host 'GovMatch React: http://localhost:8570 | API: http://127.0.0.1:8571'
