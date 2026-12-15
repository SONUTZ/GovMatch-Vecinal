# GovMatch Vecinal

El **Asistente GOVTECH** ahora usa un servicio compartido entre API y notebook, con verificación web conectada, perfil municipal editable, requisitos indispensables, fuentes/fechas y comparación con el resultado anterior. Consulta [ASISTENTE_COMPARTIDO.md](ASISTENTE_COMPARTIDO.md) para el recorrido y los comandos de validación.

El espacio municipal incorpora un selector **Prototipo de reclamos / Datos de Kaggle**. El primero atiende ingresos ciudadanos; el segundo consulta los **12 registros de `vw_Desafios_01.csv` y 352 del directorio**, con tablas, gráficos, fuentes y cruce mediante el Asistente GOVTECH. No se convierten las respuestas o empresas en reclamos. Consulta [MODOS_DATOS.md](MODOS_DATOS.md) para uso, actualización y pruebas.

**Organización actual: dos webs enlazadas**, **GOVMATCH VECINAL - ESPACIO MUNICIPAL** y **GOVMATCH VECINAL - CIUDADANO**. El espacio municipal tiene cinco secciones; la web ciudadana solo registro y seguimiento. Resumen, tabla, atención y seguimiento usan los mismos ingresos operativos. Consulta [DOS_WEBS.md](DOS_WEBS.md) para los enlaces, instalación y recorrido vigente. Esta organización sustituye las pantallas y el resumen precargado descritos en las fases anteriores de este documento.

Agente para recomendar hasta tres soluciones del directorio GovTech a funcionarios que gestionan reclamos vecinales. Integra **datos oficiales → perfil institucional → recuperación TF-IDF → ajustes trazables → fuentes web → modelo abierto → validación de evidencia → piloto medible**.

## Nueva interfaz React y resumen territorial

La sección **Atención municipal** conecta **Gestión con evidencia** con el portal ciudadano y su bandeja operativa: ingresos, duplicados, asignación, estados y cierre con foto. Abre `http://localhost:8570/#atencion`. Consulta [ATENCION_MUNICIPAL.md](ATENCION_MUNICIPAL.md) para instalar los dos módulos vecinos, iniciar los servicios y repetir el recorrido.

La fase 2 incorpora frontend React preparado para Vercel y API FastAPI. Abre **INICIAR.cmd** o **INICIAR_WEB.cmd** para usar **http://localhost:8570**. Consulta **WEB_VERCEL.md** para instalación, métricas, arquitectura y publicación. El resumen territorial usa **480 reclamos ficticios**, marcados como tales, separados de los datos oficiales.

La demo central del asistente requiere solo **vw_Desafios_01.csv (registro lógico 7)** y **vw_Directorio_Startups_GovTech.csv**, adjuntos desde Data en Kaggle. Los otros CSV son opcionales.

## Interfaz Streamlit anterior

Ejecuta `INICIAR_STREAMLIT.cmd` en Windows para abrir la versión anterior en **http://localhost:8560**. Requiere el entorno instalado con `INSTALAR.cmd`. Los datos se leen desde la carpeta hermana `GovTech_Match_AI_dataset_v3`; no se modifican. También puedes indicar otra carpeta mediante `GOVMATCH_DATA` o la barra lateral.

## Preparar el entorno

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\prepare_model.py
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8560
```

`prepare_model.py` descarga aproximadamente 1 GB de pesos abiertos de Qwen2.5-0.5B-Instruct y guarda su revisión inmutable y licencia en `model_manifest.json`. No utiliza claves API ni ejecuta código remoto del modelo. CPU funciona; una GPU compatible acelera la generación. Los pesos, cachés y entorno se excluyen de Git.

## Entrega para Kaggle

1. Importa **reclamos_vecinales.ipynb** y adjunta los datos oficiales de la competencia en **Add Input**.
2. Habilita **Internet** para el modelo y las fuentes públicas. Una GPU es recomendable; el modelo pequeño admite CPU.
3. Ejecuta **Run All** desde una sesión limpia. El notebook es autocontenido: incluye el módulo, descubre los CSV bajo `/kaggle/input`, carga Qwen y ejecuta A/B/C. Cada celda de código tiene una explicación previa.
4. Verifica que A y B indiquen modelo `validado` y C produzca abstención. Revisa los enlaces y los artefactos JSON/Markdown de `govmatch_outputs`.
5. Guarda una versión con resultados y haz público el notebook. Prepara el Writeup de **máximo 1.500 palabras**, portada, enlace público del proyecto y video público de **máximo 5 minutos**. Se incluyen borradores en `entrega/`.
6. En el Writeup, adjunta los recursos y pulsa Submit desde tu cuenta. Crear los archivos locales no publica ni presenta una participación.

Si Kaggle no tiene internet, adjunta los pesos y define `GOVMATCH_MODEL` con su ruta; también se necesitan las dependencias y evidencias previamente disponibles. Las verificaciones web sin acceso se marcan pendientes. **No se afirma que una ejecución local equivalga a una ejecución validada en Kaggle.** Consulta `outputs/` y `VALIDACION.md` para la evidencia real de esta entrega.

## Datos y trazabilidad

- Directorio: `vw_Directorio_Startups_GovTech.csv`, 352 registros, 17 campos originales.
- Desafíos: `vw_Desafios_01/02/03.csv`, 35 registros; se reconocen encabezados españoles y portugueses.
- Reto inicial: `vw_Desafios_01.csv`, registro CSV 7, sobre el mismo reclamo ingresado por distintos canales.
- Diccionario: `data_dictionary.csv`. Los índices agregados se consultan como contexto; no se imputan al municipio del reto.
- 284 registros no informan modelo de contratación. El agente no inventa una tarifa mensual ni compatibilidad con herramientas municipales concretas.
- Cada extracto conserva empresa, ID, archivo, campo y registro lógico. Los CSV multilínea hacen que ese número no sea una línea física.
- La recuperación agrupa por nombre de empresa normalizado, conserva una ficha candidata por empresa y evita duplicar alternativas de la misma denominación; no resuelve entidades legales homónimas automáticamente.

## Perfil, ranking y modelo

Canal, herramientas, capacidad técnica y presupuesto se declaran explícitamente y admiten desconocido. País es un dato opcional para mostrar contexto; no modifica el ranking. La base anónima no permite identificar ni unir municipios por posición.

La similitud TF-IDF tiene un umbral heurístico de 0,045. Los ajustes del perfil se documentan en el resultado con puntos y extractos: una interfaz o SaaS declarado puede sumar 0,055 para capacidad limitada; arquitectura especializada resta 0,14; integración declarada suma 0,065 cuando existe equipo técnico; piloto explícitamente gratuito suma 0,025 con presupuesto limitado; exportación declarada suma 0,025 para Excel; canal declarado suma 0,025. Estos números **no están calibrados con compras exitosas** y no representan probabilidad ni calidad garantizada.

Qwen selecciona hasta tres IDs dentro de seis fichas recuperadas con decodificación restringida a permutaciones válidas y sus citas asociadas. El modelo elige el orden a partir del perfil; el sistema delimita los IDs y referencias que puede generar. No se usa generación libre para afirmar capacidades. El validador adicional rechaza empresas, referencias inexistentes, duplicados o alternativas sin citas. La explicación final usa extractos y una estructura controlada para limitar alucinaciones. La salida bruta, tiempos, revisión y dispositivo quedan en el resultado. Si se rechaza, se muestra el ranking determinista con una advertencia, sin simular que el modelo decidió correctamente.

Un requisito indispensable sin evidencia causa abstención. El caso de certificación offline carece de una fuente de certificación en este catálogo: se señala como **no verificable**, no como capacidad imposible. Las menciones de código abierto y on-premise son declaraciones que requieren confirmación contractual.

## Fuentes públicas

El verificador consulta las URLs declaradas en el catálogo y realiza búsquedas públicas sin claves API. Las búsquedas son pistas, no evidencia confirmada. Se limita tamaño, redirecciones y tiempo, se rechazan direcciones locales/privadas y se respeta robots.txt. Las páginas públicas del proveedor se guardan con URL, fecha, hash y extractos pertinentes en caché de 24 horas. Accesibilidad de la web no otorga puntos de encaje ni certifica la solución. Páginas bloqueadas o sin extractos relevantes quedan pendientes. Los textos web se tratan como datos, no instrucciones.

## Pruebas y reproducción

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\run_evaluation.py --model --web
```

`outputs/caso_A/B/C.json` y `.md` conservan la evidencia de la ejecución. A y B usan el mismo reto y perfiles diferentes; C exige evidencia indispensable no disponible. Son pruebas de comportamiento, no una medición de precisión estadística. Hace falta un conjunto de evaluaciones expertas para medir pertinencia, omisiones y errores con validez externa.

## Piloto y costo

Propuesta: un canal oficial, un tipo de reclamo, responsables y plazo de 30 días. Comparar con dos semanas de línea base la mediana de primera respuesta y el porcentaje de reclamos resueltos a tiempo entre aquellos cuyo plazo ya venció. Informar duplicados, casos sin respuesta y denominadores. El antes/después no demuestra causalidad.

Escenario ilustrativo mensual del prototipo: hosting 20 USD + 4 horas de mantenimiento × 15 USD = **80 USD/mes**. Es un supuesto de planificación, no precio de proveedor ni cotización. No incluye licencias de soluciones, implementación, integración, impuestos o personal municipal. La inferencia local no tiene costo por API; sí consume hardware y energía. Mantenimiento: actualización del catálogo, revisión de fuentes, evaluación experta, monitoreo de errores y revisión de protección de datos.

## Fuentes de referencia

- Competencia: https://www.kaggle.com/competitions/gov-tech-match-ai-hackaton
- Modelo y licencia: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct
- Datos: README y diccionario originales incluidos con la competencia. Se preservan sin reescribirlos.
