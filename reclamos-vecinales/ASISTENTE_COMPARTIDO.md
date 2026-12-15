# Asistente GOVTECH con verificación web y perfil editable

La API, el notebook y el evaluador invocan `govmatch/service.py`, clase `RecommendationService`. Este servicio usa el mismo motor de recuperación y ajustes, el mismo verificador de páginas públicas y el mismo modelo Qwen. La API reutiliza el modelo local entre solicitudes y serializa su ejecución.

## Usar desde la web

Abre **http://localhost:8570/#kaggle/asistente**. También se mantiene disponible en el modo Prototipo.

1. Describe la necesidad o selecciona un reto del dataset. El texto es editable.
2. Completa canal actual, herramientas, capacidad técnica, presupuesto y país de contexto. Se admite desconocido. El país no altera el ranking por sí solo.
3. Revisa los requisitos indispensables opcionales: offline certificado, código abierto declarado o instalación en servidores propios declarada.
4. Evalúa. El servicio consulta el directorio y contrasta fuentes públicas. Inicialmente se usa el ranking base, identificado como tal; si existen los pesos puedes activar Qwen. En esta CPU el perfil B excedió el límite de 600 segundos, por lo que no se presenta una validación completa de Qwen para la versión actual.
5. Cada alternativa muestra motivo del encaje, ajustes respaldados por citas, campos/registro del CSV, fuentes web y fecha, pendientes y siguiente paso. Una web inaccesible o una falla de búsqueda deja la evidencia pendiente; no se inventa una confirmación.
6. Cambia el perfil y vuelve a evaluar la misma consulta. La comparación muestra qué atributos cambiaron y qué alternativas entraron, salieron o cambiaron de orden. Los motivos de los ajustes siguen junto a la evidencia. No se fuerza un cambio de orden si los datos no lo justifican.

Si editas sin recalcular, un aviso indica que el resultado corresponde a una evaluación anterior. Los botones A/B/C solo completan el perfil; debes pulsar Evaluar para ejecutar el motor real. C exige una certificación offline que este catálogo no respalda y permite comprobar la abstención.

Las búsquedas son pistas separadas de las páginas consultadas. Los extractos públicos incluyen URL y fecha; la caché de hasta 24 horas se identifica y conserva su fecha original. La disponibilidad de un sitio no certifica una solución ni confirma precios o integraciones. Una falla de red no transforma automáticamente la ausencia de evidencia en una capacidad imposible.

## Reproducir en PowerShell

Desde `reclamos-vecinales`:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\build_notebook.py
.\.venv\Scripts\python.exe -m pytest tests\test_recommendation_service.py tests\test_api.py tests\test_kaggle_data.py -q -p no:cacheprovider
.\.venv\Scripts\python.exe -m pytest tests\test_engine.py -q -p no:cacheprovider
Push-Location web
npm.cmd test
npm.cmd run build
Pop-Location
.\scripts\start_web.ps1
```

Reinicia la API de 8571 si ya estaba activa con la versión anterior. La base y el servicio de reclamos ciudadanos no necesitan borrarse ni reiniciarse.

Para comprobar la ejecución completa:

```powershell
.\.venv\Scripts\python.exe scripts\execute_notebook.py
.\.venv\Scripts\python.exe scripts\verify_assistant_api.py --model
```

El primer comando materializa el código compartido incluido, carga Qwen y ejecuta el notebook en un kernel nuevo. El segundo prueba A/B/C mediante HTTP con el modelo y páginas públicas, conserva evidencias en `outputs/assistant_api/` y verifica que no cambien los casos ciudadanos. Son ejecuciones locales, no una ejecución en los servidores de Kaggle.

El notebook resultante mantiene explicaciones antes de las celdas, ejemplos A/B/C y la celda final editable para el jurado. Los pesos, las dependencias de modelos y la conexión a internet pueden demorar la primera ejecución. Los resultados de los sitios pueden variar; las fuentes inaccesibles se documentan como pendientes.

## Artefactos

- `reclamos_vecinales.ipynb`: fuente autocontenida actualizada.
- `reclamos_vecinales_ejecutado.ipynb`: se genera únicamente al completar la ejecución local actual.
- `reclamos_vecinales_ejecucion_parcial.ipynb`: intento actual que agotó el tiempo en B, identificado como incompleto. No adjuntarlo como Run All aprobado.
- `outputs/caso_A.json`, `caso_B.json`, `caso_C.json`: casos del notebook.
- `outputs/assistant_api/A.json`, `B.json`, `C.json`, `verification.json`: casos HTTP y su comprobación.
- Las pruebas comparan el texto de `service.py` y `web.py` incrustado en el notebook con el código que importa la API.

Publicar el notebook, ejecutar Run All en Kaggle, preparar el video/Writeup y enviar la participación siguen siendo pasos posteriores. La verificación automática no certifica la utilidad municipal ni una contratación; esas afirmaciones necesitan revisión experta y piloto.

## Resultados de esta actualización

- 17 pruebas de API/servicio/datos y 9 pruebas adicionales del motor aprobadas: **26 pruebas Python**.
- **16 pruebas JavaScript aprobadas** y compilación Vite terminada.
- API real, ranking base y verificación pública: A y B devolvieron tres alternativas con listas distintas, cada una con dos alternativas con extractos públicos y una pendiente. C se abstuvo por certificación offline no respaldada. Se comprobaron los casos operativos antes y después: sin cambios. Evidencias en `outputs/assistant_api/`.
- Primer intento de API con Qwen interrumpido al detectar dos instancias de modelo simultáneas; se reinició solo la API para liberar memoria. Ese intento no se contabiliza como validación del modelo.
- Notebook actualizado: A superó la validación de Qwen (83,51 segundos totales en esa celda), pero B excedió el límite por celda de 600 segundos. Se conserva como **ejecución parcial**, no como Run All aprobado. C y la celda del jurado de ese intento no se ejecutaron. El driver distingue ejecuciones parciales y completas para evitar presentar como válido un notebook interrumpido.
- Queda pendiente completar Run All con Qwen en Kaggle, preferentemente con GPU, y la revisión visual en celular. El acceso automatizado al navegador no estuvo disponible; el intento nativo de enfocar VS Code también agotó su tiempo de espera.
