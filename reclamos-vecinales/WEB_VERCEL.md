# Frontend y backend · fase 2

## Datos del caso central

Para la demo de búsqueda se necesitan **dos archivos** adjuntos en la pestaña **Data de Kaggle**:

1. `vw_Desafios_01.csv`, **registro lógico 7**, sobre el mismo reclamo ingresado por varios canales.
2. `vw_Directorio_Startups_GovTech.csv`, para recuperar alternativas mediante contenido y perfil institucional. No es un JOIN por identidad del municipio.

Diccionario, índices de madurez y desafíos 02/03 son opcionales. Se conserva el caso central aunque esos archivos no estén adjuntos. El notebook de esta carpeta se regeneró con esta configuración. El notebook ejecutado anteriormente conserva la evidencia de la versión inicial; no debe confundirse con una ejecución nueva en Kaggle.

## Qué muestra el resumen

Se generaron **480 reclamos ficticios**, semilla reproducible, entre septiembre y diciembre de 2026. Países: Perú, Argentina, Chile y Uruguay. Los departamentos, regiones y provincias de la demo no se deducen de los CSV anónimos. Fecha de corte de la simulación: **14 de diciembre de 2026**. Estas fechas no representan actividad actual ni reportes municipales reales.

Cada gráfico, tabla y descarga conserva la fuente. Los **352 registros del directorio** y los **35 retos** del paquete completo pertenecen a fuentes oficiales distintas y no se suman al total de reclamos. Con los dos archivos básicos se cargan los 12 retos del archivo 01 y se selecciona el registro 7.

El frontend incluye:

- Resumen con filtros combinables de país, departamento/región, problemática, estado y fecha de ingreso.
- Cantidades por país y territorio; distribución por problemática; ingresos y resoluciones por semana.
- Casos abiertos, resueltos y fuera de plazo; mediana de primera respuesta y resolución dentro del plazo.
- Tabla de atención prioritaria: casos abiertos con prioridad alta o plazo vencido. En la demo se simula un plazo de siete días calendario.
- Registro, edición y eliminación con revisión de versión, ficha de detalle, CSV filtrado e importación con vista previa.
- Asistente conectado al motor Python y directorio con procedencia.

Los porcentajes usan los denominadores de la selección. El porcentaje dentro del plazo considera solo los registros cuyo plazo ya venció. Los casos sin primera respuesta no se convierten en cero horas. El filtro temporal selecciona por ingreso; las resoluciones de esa cohorte aparecen en su propia fecha.

## Abrir localmente

Ejecuta **INICIAR_WEB.cmd**. Necesita Node.js 22 y las dependencias del backend instaladas. La interfaz abre en **http://localhost:8570**, la API en **http://127.0.0.1:8571** y su documentación en `/docs`. La versión Streamlit anterior permanece en `app.py`; el notebook de Kaggle no depende de React ni de FastAPI.

Instalación manual:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd web
npm ci
```

En terminales separadas, desde la raíz del proyecto:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8571
```

```powershell
cd web
npm run dev
```

La API crea `.runtime/vecinal.sqlite3` al iniciar las consultas. La demo se inicializa una vez y conserva las modificaciones. Los registros aportados usan otra fuente y empiezan vacíos. No se sobrescriben los CSV del concurso.

## Publicar el frontend en Vercel

La carpeta raíz del proyecto de Vercel es **`web`**. Framework: **Vite**. Build: **`npm run build`**. Output: **`dist`**. `web/vercel.json` contiene la configuración. El snapshot estático incluye únicamente datos oficiales públicos seleccionados y los 480 registros ficticios. No incluye la base de registros aportados, pesos de Qwen, credenciales ni entorno Python.

La vista pública estática permite explorar la demo y descargar los filtros incluso sin API. En ese estado informa **solo lectura** y deshabilita guardar, importar y ejecutar el motor. No muestra respuestas de IA prefabricadas como si fueran consultas nuevas. Para publicarla se requiere acceso a una cuenta de Vercel; los archivos locales no constituyen un despliegue confirmado.

Para conectar el backend en internet:

1. Aloja FastAPI en un servidor con almacenamiento persistente y HTTPS. SQLite es apropiado para la demo de una sola instancia; varias instancias requieren una base compartida, como PostgreSQL, y migraciones.
2. Configura `VITE_API_URL=https://tu-api.example` en Vercel y vuelve a compilar. Una página HTTPS pública no puede depender del `localhost` de este equipo.
3. Define `GOVMATCH_CORS` con los orígenes de frontend permitidos, separados por comas.
4. Para exponer datos aportados, define `GOVMATCH_ENV=production` y `GOVMATCH_WRITE_TOKEN`. El backend impide escritura y lectura de registros aportados si no existe una credencial configurada. La interfaz permite introducirla en memoria para la sesión; no se debe incluir en variables `VITE_` ni en el repositorio.

Esta protección de instancia es para el prototipo; no implementa usuarios, roles municipales ni autenticación multiinstitucional. Qwen continúa en el entorno Python probado. No se promete que sus pesos estén desplegados en Vercel. El asistente HTTP permite elegir el ranking base o el modelo local; la verificación web completa permanece disponible en el notebook.

## API

`GET /api/health`, `/api/dashboard`, `/api/complaints`, `/api/official`; `POST /api/complaints`, `/api/import/preview`, `/api/import`, `/api/recommendations`; `PUT/DELETE /api/complaints/{id}`. Los filtros de dashboard y tabla usan el mismo contrato. La importación es transaccional, rechaza errores y evita importar dos veces el mismo archivo. Un CSV marcado `source=demo` no se admite como real. Los cambios de versión incompatibles devuelven 409 para evitar perder ediciones.

## Verificación

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests\test_api.py tests\test_engine.py
cd web
npm test
npm run build
```

Los tests del frontend contrastan los totales JavaScript con los calculados por Python a partir de la misma demo. La prueba de carga mínima copia únicamente los dos CSV básicos a una carpeta aislada y verifica que el caso 7 genere alternativas. Estas comprobaciones no sustituyen una evaluación del jurado ni una validación de producción.
