# Verificación de GovMatch Vecinal

Ejecutada el 14 de diciembre de 2026, en Windows con PowerShell. La instalación final tiene su propio `.venv`; no necesita otro proyecto. Las pruebas usan carpetas temporales y no borran los reclamos de la aplicación.

## Comandos ejecutados

Desde `govmatch_vecinal`:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt --disable-pip-version-check
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python.exe scripts\evaluate.py
.\.venv\Scripts\python.exe scripts\execute_notebook.py
```

Resultado: **12 pruebas aprobadas**. En este entorno restringido, pytest requirió ejecución con permisos para el directorio temporal de Windows y la creación de un proceso local. El primer intento restringido produjo errores de permisos; al ejecutarlo con esos permisos, aprobó toda la batería. No fue una falla funcional de los reclamos.

El notebook se ejecutó con un kernel limpio del entorno independiente: **7 celdas de código, 0 errores**. La prueba de equivalencia verifica el contenido exacto y SHA256 del módulo compartido incrustado en el notebook. La lógica de detección y clasificación usa únicamente la biblioteca estándar, sin interfaz ni SQLite.

Para compilar el frontend se ejecutó:

```powershell
Push-Location web
npm.cmd install --offline=false --no-audit --no-fund
npm.cmd run build
Pop-Location
```

Compilación Vite terminada sin errores. El lockfile permite repetir la instalación con `npm.cmd ci`, como indica el README.

Se inició la aplicación local con el equivalente a:

```powershell
.\.venv\Scripts\python.exe -m uvicorn govmatch.api:app --host 127.0.0.1 --port 8580
Invoke-RestMethod http://127.0.0.1:8580/api/health
(Invoke-WebRequest http://127.0.0.1:8580 -UseBasicParsing).StatusCode
```

Se deja un proceso oculto del servidor local, con registros en `.runtime/server.stdout.log` y `.runtime/server.stderr.log`. Esta instancia comienza sin cargar los reclamos de las pruebas; el recorrido se puede repetir desde la interfaz.

## Recorrido funcional comprobado

`tests/scenario.py` registra dos reclamos por el endpoint web real y carga los otros dos por canales simulados. Verifica cuatro códigos distintos, señales de duplicidad, confirmación manual de los dos reportes del mismo bache, asignación, En atención y resolución con una foto JPEG cargada y respuesta de cierre. Comprueba que los tres códigos vinculados muestran Resuelto y el cuarto permanece Recibido.

`tests/test_restart_process.py` ejecuta ese recorrido mediante HTTP contra un proceso Uvicorn real, detiene exclusivamente ese proceso de prueba, inicia otro con la misma carpeta de datos y consulta nuevamente los cuatro códigos. Verifica estados, respuesta, disponibilidad HTTP de la foto y dos casos independientes. Esto comprueba persistencia entre procesos, no solo una reconexión a SQLite.

También se comprueban rechazo persistente de vínculos, revisión con evidencia insuficiente, prohibición de vinculación automática, canales simulados e idempotencia de la carga, fotografías inválidas, coordenadas, códigos inexistentes, protección opcional del operador y equivalencia de la lógica del notebook.

## Evaluación ficticia

| Medida | Resultado |
|---|---:|
| Pares evaluados | 21 |
| Verdaderos positivos / falsos positivos | 6 / 0 |
| Falsos negativos / verdaderos negativos | 2 / 13 |
| Precisión de duplicados | 100 % |
| Exhaustividad de duplicados | 75 % |
| F1 de duplicados | 85,71 % |
| Pares enviados a revisión | 4 |
| Área sugerida correcta | 15 de 15 (100 %) |

Las revisiones cuentan como predicción no duplicada en estas métricas. Los dos duplicados omitidos no se excluyen. Es una muestra pequeña, ficticia y etiquetada manualmente para comprobar regresiones; no demuestra precisión municipal real ni constituye una prueba externa independiente. Resultados completos en `outputs/metricas_govmatch.json`; versiones usadas en `outputs/environment.json`.

## Fuente y limitaciones pendientes

- No se encontró `GovMatch_Vecinal_Entrega.zip` dentro del workspace. Se inspeccionó la copia externa previamente disponible: 39 entradas y ningún `vw_Desafios_01.csv` dentro. Se encontró el CSV original externo y se conservó una copia en `data/reference/`. El reto coincide por descripción: **El mismo reclamo ingresado por distintos canales**, registro lógico 7. No existe identificador oficial en esa fila; el localizador de registro no se presenta como ID oficial. Rutas, hash y metadatos están en `data/challenge_reference.json` y README.
- No hay conexión real con WhatsApp ni telefonía. Los canales simulados y las fotos ilustrativas llevan etiquetas visibles. El formulario web sí guarda reportes reales de esta aplicación local.
- Se intentó abrir el navegador integrado para inspección visual, pero el proveedor devolvió **The browser access host is unavailable**. Por ello no se certifica una prueba visual manual en celular ni una interacción completa por clics. Se verificaron el frontend compilado, la respuesta HTTP y el recorrido funcional por API. Falta revisar visualmente la aplicación en un teléfono real.
- El notebook está preparado para Kaggle y ejecutado localmente; no se subió ni ejecutó dentro de una sesión de Kaggle. No requiere descargas de modelos ni acceso a internet para la lógica.
- Advertencias no bloqueantes del entorno: deprecación de TestClient/httpx y selector adicional de ZMQ en Windows. La ejecución local del kernel también avisa que su transporte TCP no está cifrado; no se publica como servicio externo.
- Para producción faltan cuentas individuales, permisos institucionales, auditoría operativa, copias de seguridad, HTTPS, protección contra abuso y validación con reclamos reales autorizados. El token compartido opcional no sustituye ese trabajo.
