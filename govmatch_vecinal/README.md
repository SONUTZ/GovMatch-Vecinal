# GovMatch Vecinal · prototipo operativo

**Actualización: GOVMATCH VECINAL - CIUDADANO** tiene únicamente registro y consulta; la atención se abre dentro de **GOVMATCH VECINAL - ESPACIO MUNICIPAL**. Ambas webs comparten los reclamos y códigos. La organización vigente, incluidos resumen y tabla municipal sobre la misma base, se documenta en [DOS_WEBS.md](../reclamos-vecinales/DOS_WEBS.md); sustituye la navegación anterior descrita más abajo.

Web municipal en español, adaptable a celular, con **tres pantallas**: registro vecinal, bandeja municipal y consulta por código. Todos los datos de esta entrega son **ficticios**. No es un servicio municipal real ni se integra con WhatsApp o telefonía.

## Instalar y ejecutar en Windows con PowerShell

Requisitos: Python **3.11 o superior** y Node.js **22 o superior**. Desde la carpeta `govmatch_vecinal`:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Push-Location web
npm.cmd ci
npm.cmd run build
Pop-Location
.\.venv\Scripts\python.exe -m uvicorn govmatch.api:app --host 127.0.0.1 --port 8580
```

Abre **http://127.0.0.1:8580**. La misma API sirve el frontend compilado: no necesitas un segundo servidor ni servicios externos. `Ctrl+C` detiene el servidor. Al repetir el último comando, se conservan los reportes, vinculaciones, decisiones, estados y fotos en `.runtime/`.

Para revisar el diseño desde un teléfono en la misma red de confianza, configura primero una clave de operación y arranca con `--host 0.0.0.0`; abre la IP local del equipo, puerto 8580, desde el teléfono. Esto no configura el firewall ni publica la app en internet. La interfaz es responsive también con un ancho de 360 px.

```powershell
$env:GOVMATCH_OPERATOR_TOKEN='elige-una-clave-de-demo'
.\.venv\Scripts\python.exe -m uvicorn govmatch.api:app --host 0.0.0.0 --port 8580
```

Introduce esa clave en la bandeja municipal. Sin variable configurada, la demo local no pide clave. Este control compartido es para el prototipo; no implementa cuentas ni roles de una institución real.

## Recorrido breve para el jurado

1. En **Registrar un reclamo**, pulsa **Bache en Los Pinos 120**. El botón solo rellena los campos. Envía el formulario: este es el **canal web real** y produce el **código 1**. Foto inicial opcional: puedes elegir `data/foto_reporte.jpg`.
2. En **Bandeja municipal**, pulsa **Preparar 2 canales simulados**. Crea un reporte de **WhatsApp SIMULADO** y otro de **Teléfono SIMULADO**, con textos distintos sobre Los Pinos 120. Conserva los códigos 2 y 3 que muestra. El botón es idempotente: no vuelve a crear esas dos entradas si lo pulsas otra vez.
3. Vuelve al registro y pulsa **Otro bache: El Sol 850**. Envía el formulario para crear el **código 4**, en otra calle. No debe aparecer como duplicado de Los Pinos.
4. En la bandeja, selecciona el caso del **código 1**. Revisa las sugerencias, sus señales de texto, ubicación y tiempo. Pulsa **Confirmar vinculación** para cada uno de los dos reportes simulados. Se mantienen **cuatro códigos**, pero quedan **dos casos independientes**. Ninguna vinculación ocurre automáticamente.
5. Confirma el área **Obras públicas** con **Asignar área y guardar**. Después pulsa **Pasar a En atención**.
6. Para **Resuelto**, escribe una respuesta de cierre de al menos 10 caracteres. Adjunta una foto real del ejercicio o pulsa **Adjuntar imagen ficticia incluida**. Esa imagen está claramente rotulada como simulación, no prueba una reparación real. Pulsa **Resolver con evidencia**. El servidor impide resolver sin foto y respuesta, y no permite saltar estados.
7. En **Consultar seguimiento**, introduce cada código. Los códigos **1, 2 y 3 muestran Resuelto**, la misma respuesta y evidencia; el **4 sigue en Recibido** con su propio caso. También se muestran el área, última actualización e historial.
8. Detén el servidor con `Ctrl+C`, arráncalo con el mismo comando y consulta otra vez los cuatro códigos. La información y la foto continúan disponibles.

Para repetir una demo limpia **sin borrar** una anterior, elige otra carpeta de datos antes de arrancar:

```powershell
$env:GOVMATCH_DATA_DIR='.runtime/jurado_02'
.\.venv\Scripts\python.exe -m uvicorn govmatch.api:app --host 127.0.0.1 --port 8580
```

Para volver a la carpeta predeterminada, elimina únicamente la variable de esa sesión:

```powershell
Remove-Item Env:GOVMATCH_DATA_DIR -ErrorAction SilentlyContinue
```

### Rechazar e identificar evidencia insuficiente

- Prueba **Rechazar vinculación** en un ejercicio separado: los casos quedan independientes y no se repite la misma sugerencia. La decisión persiste. La demo no ofrece deshacer un rechazo desde la interfaz.
- Una ubicación genérica, por ejemplo «Cerca del parque», no se interpreta como dirección precisa. Puede producir **Revisión requerida**. Si el operador decide vincular tras revisar evidencia adicional, debe escribir un motivo de al menos diez caracteres.
- Ubicaciones claramente incompatibles conservan casos independientes; no se permite confirmarlas desde la sugerencia. Los reportes pueden seguir clasificándose y atendiéndose por separado.

## Cómo se sugieren duplicados

La lógica única está en **`govmatch/logic.py`**, usada por servidor, pruebas y notebook. No depende de FastAPI, SQLite, modelos descargados ni internet.

| Señal | Cálculo | Peso |
| --- | --- | --- |
| Texto | Coseno de frecuencias de términos normalizados, sin tildes y con equivalencias como hueco/hoyo → bache y pista/asfalto → vía | 40 % |
| Ubicación | Coordenadas aportadas: distancia Haversine; sin ellas se comparan nombre de calle y numeración declarada | 45 % |
| Tiempo | Diferencia absoluta entre fechas válidas; ventanas heurísticas de 72 horas y 7 días | 15 % |

Una sugerencia requiere score ≥ 0,62, texto ≥ 0,17 y ubicación ≥ 0,70. Las reglas no se calibraron con datos municipales. Las coordenadas separadas por más de 250 m, direcciones precisas incompatibles o temáticas dominantes distintas se mantienen independientes. No se geocodifica una dirección ni se supone que su contenido fue verificado en terreno. Las fechas o coordenadas ausentes no se rellenan.

El score ordena una revisión: **no es una probabilidad**. La ubicación y el texto deben aportar evidencia suficiente; una coincidencia textual por sí sola no fusiona nada. La decisión final es humana y queda registrada. Antes de asignar, se vinculan los reportes recibidos al caso elegido; un caso resuelto no admite nuevas vinculaciones mediante esta operación.

## Sugerencia de área y flujo de estados

Las palabras reconocidas generan una sugerencia explicable de Obras públicas, Alumbrado público, Limpieza y residuos, Agua y saneamiento o Convivencia vecinal. Si hay empate o falta una temática dominante, se devuelve **Revisión municipal**. El operador debe confirmar el área; no se asigna automáticamente.

Flujo: **Recibido → Asignado → En atención → Resuelto**. Cada actualización comprueba la versión del caso para evitar perder cambios concurrentes. Los reportes vinculados consultan el mismo caso; cada código conserva su identidad individual.

Las fotos se comprueban con Pillow, se normalizan a JPEG, se limitan a 4 MB/20 megapíxeles y se eliminan metadatos EXIF. La evidencia de cierre es obligatoria y se guarda separada de la foto inicial. No se envían notificaciones, mensajes ni fotos a servicios de terceros.

## Referencia del reto y ZIP

No se encontró `GovMatch_Vecinal_Entrega.zip` dentro del workspace al comenzar. Se inspeccionó además la copia externa que ya había sido indicada en la conversación: contenía 39 archivos, **sin el CSV**. Se pudo leer el CSV desde la carpeta de datos facilitada anteriormente, y se conserva una copia de referencia en `data/reference/`.

Se identificó por descripción **«El mismo reclamo ingresado por distintos canales»**, en **`vw_Desafios_01.csv`, registro lógico 7**. No existe un campo de identificador oficial en esa fila. `vw_Desafios_01.csv#registro=7` es un localizador, no un ID oficial inventado. Archivo, campo, hash SHA256 y descripción quedan en **`data/challenge_reference.json`**.

En otra instalación, coloca el ZIP o `vw_Desafios_01.csv` en **`data/reference/`** y ejecuta:

```powershell
.\.venv\Scripts\python.exe scripts\inspect_reference.py
```

También admite `--archive 'ruta.zip'` y `--csv 'ruta.csv'`. La extracción está acotada al CSV esperado, sin descomprimir rutas arbitrarias. Si no se encuentra el reto, se documenta la ausencia y la demo continúa. El directorio de startups no es necesario para este prototipo operativo: aquí se gestiona el reclamo, no se recomiendan proveedores.

## Notebook de Kaggle

Importa **`govmatch_vecinal_kaggle.ipynb`**. Es autocontenido y solo usa la biblioteca estándar: no requiere interfaz, DB, GPU, internet ni API keys. Si adjuntas `vw_Desafios_01.csv` en **Data**, identifica la referencia por su descripción; si no, continúa con los datos ficticios incluidos.

Incluye el código exacto de `logic.py`, su SHA256, los cuatro reportes de demo, once reportes adicionales y **21 pares etiquetados manualmente**. Calcula precisión, exhaustividad, F1, matriz de confusión y porcentaje de áreas correctas. Los casos en revisión cuentan como no duplicados al calcular métricas, no se ocultan. La muestra no es independiente del diseño de las reglas y no valida rendimiento real.

Resultado de esta entrega:

| Métrica | Resultado |
| --- | --- |
| Precisión de duplicados | 100 % (6 TP, 0 FP) |
| Exhaustividad | 75 % (2 FN) |
| F1 | 85,71 % |
| TN | 13 |
| Pares enviados a revisión | 4 |
| Sugerencias de área correctas | 15/15 = 100 % |

Los dos duplicados omitidos muestran límites reales de esta regla: vocabulario poco coincidente o falta de ubicación/fecha. Estas cifras son de **una muestra ficticia pequeña**, no de un municipio. Se conserva el notebook ejecutado localmente en **`govmatch_vecinal_kaggle_ejecutado.ipynb`**. No se ha ejecutado ni presentado desde una cuenta de Kaggle.

## Comprobaciones y comandos

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python.exe scripts\evaluate.py
.\.venv\Scripts\python.exe scripts\build_notebook.py
.\.venv\Scripts\python.exe scripts\execute_notebook.py
Push-Location web
npm.cmd run build
Pop-Location
```

Se ejecutaron **12 pruebas**, incluido un recorrido HTTP real que arranca Uvicorn en un puerto temporal, crea los cuatro reportes, confirma las vinculaciones, asigna el área, cambia estados, sube una imagen, detiene el proceso, lo arranca otra vez y comprueba los cuatro códigos y la foto. Otra prueba comprueba que el notebook contiene exactamente el módulo compartido. No se borra la base de la aplicación al ejecutar esas pruebas: usan directorios temporales aislados.

El notebook completó **7 celdas de código, 0 errores**, en un kernel limpio local. Las métricas están en **`outputs/metricas_govmatch.json`**. La compilación de producción de React pasó. Consulta `VERIFICACION.md` para los comandos efectivamente usados en este workspace y las versiones del entorno.

## Estructura

```text
govmatch/logic.py        detección, clasificación y evaluación puras
govmatch/storage.py      SQLite, eventos, códigos y vinculaciones
govmatch/api.py          API, fotos y frontend estático
web/src/                tres pantallas React responsive
data/                   reportes ficticios, pares y fotos ilustrativas
data/reference/         CSV/ZIP de referencia opcionales
scripts/                evaluación, notebook y procedencia
tests/                  lógica, API, flujo y reinicio real
.runtime/               DB y fotos persistidas, fuera de Git
```

## Conexión con Gestión con evidencia

El formulario actualizado muestra, en este orden: **País**, **Departamento / región**, **Problemática**, **Canal**, **Título**, **Ubicación o referencia de la vía**, **Descripción** y **Foto inicial (opcional)**. Ofrece Perú, Argentina, México, Uruguay y Bolivia. Inicialmente selecciona Perú, La Libertad y Limpieza urbana; el canal es Web y lo determina el servidor. Al cambiar el país se limpia el departamento para que se complete la región correcta. Las otras problemáticas disponibles permiten conservar el recorrido de baches de la demo.

País, región, problemática y título se guardan junto al reporte y se muestran tanto en seguimiento como en la ficha municipal. Al abrir una base anterior se agregan columnas sin modificar los códigos ni inventar datos faltantes: aparecen como No registrado. Por compatibilidad, clientes de la primera API pueden seguir enviando solo descripción y ubicación; si envían alguno de los cuatro campos nuevos deben completar todos. El formulario exige los cuatro. Los países o regiones explícitamente distintos impiden sugerir una vinculación aunque la calle tenga el mismo nombre. Se actualizó también la lógica incrustada del notebook.

Verificación posterior a estos campos: **16 pruebas Python aprobadas**, compilación React terminada y notebook ejecutado con **7 celdas de código y cero errores**. Incluye persistencia de los nuevos campos, validación de los cinco países, migración de la tabla anterior, conservación de los códigos y separación de territorios distintos. Comandos: `.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider`, `npm.cmd run build` desde `web` y `.\.venv\Scripts\python.exe scripts\execute_notebook.py`.

El espacio municipal del proyecto vecino `reclamos-vecinales` incluye la sección **Atención municipal**, que abre esta misma bandeja mediante `/vecinal/`. Los formularios, códigos, fotografías y avances usan la base operativa de este proyecto; no se copian al resumen estadístico. La lista de la bandeja busca nuevas entradas cada 15 segundos sin recargar el formulario en edición. Consulta [ATENCION_MUNICIPAL.md](../reclamos-vecinales/ATENCION_MUNICIPAL.md) para iniciar ambos módulos y repetir la prueba de integración.

Después de esta integración, la batería Python completa tiene **13 pruebas aprobadas** (incluye el recorrido por el proxy municipal), además de una prueba Node de rutas del portal y siete del espacio municipal. Se compilaron ambos frontends. El informe inicial `VERIFICACION.md` describe las 12 pruebas de la entrega anterior; la comprobación adicional está documentada en el informe de integración enlazado.

## Límites pendientes de producción

No hay integración real con WhatsApp/telefonía, identidad de vecinos, cuentas municipales, notificaciones, geocodificación, validación de obras en terreno ni publicación en internet. La base SQLite y el bloqueo local están pensados para una demo de una sola instancia. Para producción hacen falta evaluación experta con datos autorizados, controles de acceso por rol, gestión de retención de fotos, copias de seguridad y revisión de privacidad. La precisión de las reglas no está validada externamente. La prueba local de Kaggle no equivale a ejecución en sus servidores.
