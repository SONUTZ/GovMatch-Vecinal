# Dos modos en el espacio municipal

El selector **¿Con qué quieres trabajar?** ofrece dos fuentes. La selección queda en la URL, por lo que se conserva al recargar y permite compartir cada vista local.

## Prototipo de reclamos

**http://localhost:8570/#atencion**

Registra desde la web ciudadana y gestiona desde el espacio municipal: revisión de duplicados, asignación, estados y cierre con respuesta/foto. Resumen y tabla usan exclusivamente los ingresos guardados por el prototipo, identificados como ficticios. La base operativa y sus códigos permanecen intactos al cambiar de modo.

## Datos de Kaggle

**http://localhost:8570/#kaggle/atencion**

Las copias originales están en `data/`:

| Archivo | Filas de datos | Columnas |
|---|---:|---:|
| `vw_Desafios_01.csv` | 12 | 14 |
| `vw_Directorio_Startups_GovTech.csv` | 352 | 17 |

El menú adapta los rótulos al contenido: **Reto multicanal**, **Resumen de Kaggle**, **Retos del dataset**, **Asistente GOVTECH** y **Directorio y fuentes**. No asigna estados de atención a respuestas de encuestas o empresas.

- El reto «El mismo reclamo ingresado por distintos canales» se identifica por su descripción. En esta versión está en el registro lógico 7. La posición cuenta el encabezado y no equivale a una línea física ni a un ID oficial; no se encontró ID oficial en esa fila.
- Las tablas muestran los valores y encabezados originales, búsqueda sobre todos los campos, paginación y detalle por registro. **Analizar reto** o **Buscar soluciones para este reto** lleva el texto al Asistente GOVTECH.
- El resumen muestra conteos de respuestas/soluciones y gráficos de sectores y etapas declaradas. Se separan las declaraciones por comas; una solución puede contar en varias categorías. No se infieren países o departamentos de texto libre ni se presentan estos conteos como municipios únicos.
- Las fuentes incluyen SHA256 y descarga del CSV original por la API. No se reconstruyen ni modifican los archivos al descargarlos.
- **Actualizar CSV** vuelve a leer los archivos locales mediante la API. Si se sustituyen los CSV de entrada, reinicia la API para que el motor GovTech descarte su catálogo en caché. No actualiza datos desde una cuenta de Kaggle ni sube entregables a esa plataforma.
- Si la API no está accesible, puede verse una copia de referencia de los dos CSV en `web/public/kaggle-snapshot.json`, claramente rotulada. La búsqueda y gráficos de referencia siguen disponibles; la descarga original y el motor de recomendaciones requieren la API. No se simula una respuesta del motor.

Las encuestas anónimas no se enlazan por posición. Los otros CSV aportan contexto opcional. Los 12 registros son respuestas del archivo, no necesariamente 12 municipios distintos; las 352 filas son registros del directorio, no empresas únicas certificadas.

## Procedencia

Las copias se tomaron de los archivos proporcionados previamente en:
`C:\Users\HP\Downloads\ARCHIVOS\proyectos\gov-tech-match-ai-hackaton\GovTech_Match_AI_dataset_v3`.
No se modificaron esos originales externos.

- Desafíos: `d175049b066891703a68607cbae44ea21f8750c85b7f90d9042ed7f71a7f19a0`.
- Directorio: `6eab3ef78724083587eac4637c4bd7a5f7d267f0ca9a17005d0250d02f0b8eca`.

La carga encuentra `data/` al ejecutar desde la carpeta del proyecto. Si hay varias copias, configura `GOVMATCH_DATA` con una carpeta explícita que contenga los dos archivos. No cambies la carpeta de SQLite para cargar estas fuentes: son procesos separados.

## Regenerar y comprobar desde PowerShell

Desde `reclamos-vecinales`:

```powershell
.\.venv\Scripts\python.exe scripts\build_kaggle_snapshot.py
.\.venv\Scripts\python.exe -m pytest tests\test_kaggle_data.py tests\test_api.py -q -p no:cacheprovider
Push-Location web
npm.cmd test
npm.cmd run build
Pop-Location
.\scripts\start_web.ps1
```

Después de modificar la API, reinicia su proceso local para activar las rutas nuevas. No hace falta borrar bases ni reiniciar el portal ciudadano.

Rutas nuevas: `GET /api/kaggle-data` y `GET /api/kaggle-files/{filename}`. La descarga admite solo los dos nombres de archivo de referencia, no rutas arbitrarias.

## Verificación de esta actualización

**14 pruebas Python y 14 pruebas JavaScript aprobadas**, compilación Vite terminada. Se verificaron filas/columnas y hashes contra los CSV, descarga byte por byte, búsqueda, gráficos multivalor, separación de modos por URL y ausencia de escrituras de la consulta Kaggle en la base estadística. También se reordenaron las filas en una copia temporal: el reto se encontró por descripción en su nueva posición, sin asumir siempre la fila 7.

La revisión automática cubre datos, API y compilación. No certifica inspección visual en celular ni publicación en Vercel. La configuración de Vercel ahora conserva `kaggle-snapshot.json` como archivo estático y no lo reescribe al HTML de la aplicación.
