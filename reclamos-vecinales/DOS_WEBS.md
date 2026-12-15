# Dos webs enlazadas · GovMatch Vecinal

Actualización del 15 de diciembre de 2026. Esta organización sustituye la navegación anterior de tres pantallas mezcladas y el resumen de 480 registros precargados.

## GOVMATCH VECINAL - ESPACIO MUNICIPAL

Abre **http://localhost:8570/#atencion**. El menú contiene exactamente:

1. **Atención municipal**: revisar ingresos, confirmar/rechazar duplicados, asignar área, pasar a En atención y resolver con respuesta y foto.
2. **Resumen general**: cantidades y gráficos por país, departamento / región, problemática y estado, con filtros.
3. **Reclamos vecinales**: tabla de los mismos ingresos, búsqueda, filtros, seguimiento por código y botón Atender que selecciona el caso en la bandeja.
4. **Asistente GOVTECH**: recuperación de alternativas del directorio para el reto municipal, conservando la evidencia de origen.
5. **Directorio y fuentes**: `vw_Desafios_01.csv`, registro lógico 7, y `vw_Directorio_Startups_GovTech.csv`. El resto de los CSV aporta contexto opcional. Las encuestas anónimas no se enlazan por posición.

La configuración de despliegue queda en la documentación; ya no ocupa una sexta entrada del menú.

## GOVMATCH VECINAL - CIUDADANO

Abre **http://localhost:8570/vecinal/#registrar** o directamente **http://127.0.0.1:8580/#registrar**. Su menú contiene únicamente:

1. **Registrar un reclamo**: país, departamento / región, problemática, canal Web, título, ubicación, descripción y foto opcional; genera un código individual.
2. **Consultar seguimiento**: código, estado, área, última actualización y cierre con evidencia.

No muestra botones para asignar, vincular o resolver. Incluye un enlace al espacio municipal; el espacio municipal tiene un enlace de regreso a la web ciudadana. La vista técnica `municipal.html` aloja solo la atención, dentro del espacio municipal, sin navegación ciudadana. Separar interfaces no sustituye la autenticación: se mantiene el token de operador opcional del prototipo.

## Los mismos datos en ambas webs

La base operativa es `govmatch_vecinal/.runtime/govmatch.sqlite3`, con las fotografías en su carpeta `media`. Registro, tabla municipal, gráficos, atención y consulta leen estos mismos reportes. No se replica la información en la antigua tabla estadística.

Los gráficos y la tabla municipal se actualizan cada 15 segundos. Sus filtros usan los campos registrados, sin inferir una región de una dirección libre. Los registros anteriores sin metadatos aparecen como **No registrado**.

**Reporte** significa un código individual; **caso** significa el conjunto atendido. Si tres reportes se vinculan y existe un cuarto independiente, hay cuatro códigos y dos casos. Cuando se resuelve el caso vinculado, tres reportes figuran resueltos y el otro conserva su estado. Los gráficos están rotulados por reportes y la métrica de casos se muestra separadamente.

Los 480 ejemplos de la fase anterior se conservan como archivos de prueba y en la API estadística antigua, pero no se suman ni se presentan en las pantallas nuevas. Los ingresos actuales y los canales WhatsApp/teléfono simulados siguen identificados como ficticios.

## Instalar e iniciar desde PowerShell

Mantén las carpetas `reclamos-vecinales` y `govmatch_vecinal` como vecinas. Instala sus entornos Python según sus README. Compila ambos frontends desde la carpeta que contiene los dos proyectos:

```powershell
Push-Location govmatch_vecinal\web
npm.cmd ci
npm.cmd run build
Pop-Location
Push-Location reclamos-vecinales\web
npm.cmd ci
npm.cmd run build
Pop-Location
Push-Location reclamos-vecinales
.\scripts\start_web.ps1
Pop-Location
```

El iniciador conserva los datos y levanta el espacio municipal en 8570, la API GovTech en 8571 y el servicio compartido de reclamos en 8580. El proxy local `/vecinal/` conserva las rutas de API, fotos y ambas entradas HTML. También puedes abrir `reclamos-vecinales/INICIAR_WEB.cmd`.

Para publicación futura, configura `VITE_VECINAL_URL` en el frontend municipal con la URL HTTPS del servicio ciudadano/operativo y `VITE_MUNICIPAL_URL` en el frontend ciudadano con la URL HTTPS de la web municipal. La API GovTech sigue configurándose mediante `VITE_API_URL`. El servicio compartido requiere autorizar el origen municipal en `GOVMATCH_PORTAL_ORIGINS` para las lecturas del resumen y tabla; la clave de operador se envía como Bearer, nunca en la URL. No se publicaron estos servicios en internet en esta actualización.

## Repetir la demo

1. Abre ambas webs en pestañas separadas. Registra un reclamo ciudadano y guarda su código.
2. Revisa el mismo código en Reclamos vecinales y los totales del Resumen general. Espera hasta 15 segundos si estaban abiertos.
3. Pulsa Atender en su fila. Confirma el área y sigue Recibido → Asignado → En atención.
4. Resuelve con respuesta y fotografía. Consulta el código en la web ciudadana: muestra el cierre registrado por la municipalidad.
5. Para la demo multicanal, crea los dos reportes web de ejemplo y prepara los dos canales simulados desde Atención municipal. Confirma los dos vínculos del bache en Los Pinos; el otro bache permanece independiente. Compara el total de cuatro reportes con los dos casos.

## Comprobaciones

Desde `reclamos-vecinales/web`: `npm.cmd test` y `npm.cmd run build`.
Desde `govmatch_vecinal/web`: `npm.cmd run build` y `node --test paths.test.mjs portal.test.mjs`.
Desde `govmatch_vecinal`: `.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider`.

Las pruebas comprueban menús exactos y diferentes, enlaces a códigos desde la vista municipal, entradas HTML con títulos propios, cuatro reportes/dos casos, agregación y filtros sin inventar geografía, resolución con evidencia y persistencia después de reiniciar. No certifican una inspección visual en un teléfono real; esa comprobación sigue pendiente.

Resultado de esta actualización: **17 pruebas Python**, **10 pruebas JavaScript municipales** y **2 pruebas JavaScript del portal** aprobadas; ambos frontends compilaron. La batería Python incluye una lectura municipal protegida y la restricción a orígenes configurados. Se conserva una advertencia de deprecación de TestClient/httpx; no impide las pruebas.
