# GovMatch Vecinal

Dos webs enlazadas para registrar, atender y consultar reclamos municipales, junto con un agente que relaciona necesidades municipales con soluciones del directorio GovTech.

| Web o modo | Funciones |
|---|---|
| GOVMATCH VECINAL - CIUDADANO | Registrar reclamo, foto opcional y código; consultar estado y respuesta de cierre |
| GOVMATCH VECINAL - ESPACIO MUNICIPAL | Atención municipal, resumen, reclamos, Asistente GOVTECH y directorio |
| Prototipo de reclamos | Ingresos ficticios guardados, duplicados explicados, asignación, estados y cierre con foto |
| Datos de Kaggle | 12 respuestas de desafíos y 352 registros del directorio, tablas, fuentes y recomendaciones |

Los reportes del prototipo son ficticios y se identifican como tales. WhatsApp y teléfono son simulados; el formulario web sí registra en la aplicación. Los CSV de referencia no se convierten en reclamos ni se enlazan por identidad municipal.

## Estructura

```text
reclamos-vecinales/       Web municipal React, API GovTech y agente Python
govmatch_vecinal/         Portal ciudadano, atención, SQLite y API de casos
instalar.ps1             Instala los dos entornos y compila las webs
iniciar.ps1              Inicia las webs y APIs locales
THIRD_PARTY_NOTICES.md   Procedencia y condiciones de datos/modelo
```

Las carpetas deben permanecer juntas. Cada módulo tiene su propio entorno Python porque sus paquetes internos usan el mismo nombre `govmatch` con responsabilidades distintas.

## Instalar y ejecutar en Windows con PowerShell

Requisitos: Git, Python 3.11 o superior y Node.js 22 o superior.

```powershell
git clone https://github.com/SONUTZ/GovMatch-Vecinal.git
cd GovMatch-Vecinal
.\instalar.ps1
.\iniciar.ps1
```

El repositorio inicialmente es privado: para clonarlo necesitas acceso a SONUTZ y autenticar Git cuando corresponda. Si PowerShell restringe scripts, revisa la configuración autorizada de tu equipo; los README de cada módulo incluyen comandos manuales de instalación y ejecución.

Enlaces locales tras iniciar:

- Espacio municipal: http://localhost:8570/#atencion.
- Ciudadano: http://localhost:8570/vecinal/#registrar.
- Datos de Kaggle: http://localhost:8570/#kaggle/atencion.
- Asistente: http://localhost:8570/#kaggle/asistente.

El iniciador levanta la web municipal en 8570, la API GovTech en 8571 y el servicio de reclamos en 8580. Los códigos, vínculos, estados y fotografías se conservan localmente dentro de `govmatch_vecinal/.runtime/`; esta base de uso manual no se sube al repositorio.

Para descargar los pesos abiertos de Qwen, de forma opcional:

```powershell
.\instalar.ps1 -DescargarModelo
```

También puedes ejecutar `reclamos-vecinales/scripts/prepare_model.py` con el Python de ese módulo. El modelo descarga aproximadamente 1 GB; sus pesos no están incluidos en Git. Sin pesos locales, la web identifica explícitamente el ranking base y sigue mostrando fuentes y pendientes.

## Recorrido de demostración

1. Abre la web ciudadana, completa país, región, problemática, título, ubicación y descripción; guarda el código recibido.
2. En la atención municipal, revisa el mismo ingreso y las señales de posibles duplicados. Asigna el área y avanza Recibido → Asignado → En atención.
3. Resuelve con respuesta y una foto de evidencia; consulta el mismo código desde la web ciudadana.
4. Para el recorrido multicanal, usa los dos ejemplos web y prepara los dos canales simulados desde Atención. Vincula los tres reportes del mismo bache; el cuarto conserva su caso independiente.
5. Cambia a Datos de Kaggle, revisa el reto multicanal del registro lógico 7 y envíalo al Asistente GOVTECH. Completa el perfil y compara A/B; C permite exigir certificación offline para comprobar abstención.

## Notebooks y estado de entrega

- Agente del evento: [reclamos_vecinales.ipynb](reclamos-vecinales/reclamos_vecinales.ipynb).
- Detección de duplicados del portal: [govmatch_vecinal_kaggle.ipynb](govmatch_vecinal/govmatch_vecinal_kaggle.ipynb).
- Notebook cargado en Kaggle: https://www.kaggle.com/code/sobrino30/govmatch-vecinal-agente-govtech-con-evidencia.

Se observó la versión 1 de Kaggle guardada mediante Save & Run All con GPU T4 x2, Internet y datos de la competencia. Su última lectura fue Running; **no se certifica aún su resultado final**. La visibilidad observada fue privada. Subir este repositorio no publica el notebook ni presenta una participación al evento.

La ejecución local más reciente del agente validó A con Qwen, pero B excedió 600 segundos en CPU. Las salidas parciales están rotuladas como incompletas. El notebook fuente comprueba GPU dentro de Kaggle y conserva A/B/C y la celda editable para el jurado.

## Verificación disponible

- Agente: 26 pruebas Python y 16 JavaScript aprobadas en la actualización del servicio compartido.
- Portal: 17 pruebas Python, incluyendo cuatro reportes, vinculación, evidencia, proxy y reinicio real; dos pruebas JavaScript de navegación/rutas.
- Ambos frontends compilaron. La API con ranking base y fuentes públicas completó A/B/C y conservó los casos ciudadanos.
- Estas son comprobaciones locales, no una calificación del jurado ni validación con una municipalidad real.

Comandos desde las carpetas indicadas:

```powershell
Push-Location reclamos-vecinales
.\.venv\Scripts\python.exe -m pytest tests\test_engine.py tests\test_recommendation_service.py tests\test_api.py tests\test_kaggle_data.py -q -p no:cacheprovider
Pop-Location
Push-Location govmatch_vecinal
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
Pop-Location
Push-Location reclamos-vecinales\web
npm.cmd test
npm.cmd run build
Pop-Location
```

## Documentación

- [Dos webs y datos compartidos](reclamos-vecinales/DOS_WEBS.md).
- [Prototipo y datos de Kaggle](reclamos-vecinales/MODOS_DATOS.md).
- [Asistente compartido, fuentes y límites](reclamos-vecinales/ASISTENTE_COMPARTIDO.md).
- [Guía del primer entregable](reclamos-vecinales/entrega/LEEME_PRIMER_ENTREGABLE.md).
- [Estado observado de la carga en Kaggle](reclamos-vecinales/entrega/ESTADO_CARGA_KAGGLE.md).
- [Publicación del frontend en Vercel](reclamos-vecinales/WEB_VERCEL.md).

El frontend municipal puede alojarse en Vercel, pero necesita APIs HTTPS y almacenamiento persistente externos para registrar y atender. Los puertos locales no son direcciones públicas. Para operación institucional faltan autenticación por usuario/rol, copias de seguridad y validación del proceso con personal municipal. Los tokens compartidos opcionales son controles de prototipo.
