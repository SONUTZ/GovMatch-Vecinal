# Gestión con evidencia conectada al portal ciudadano

El enlace **Espacio municipal / Gestión con evidencia** y el menú **Atención municipal** abren ahora la bandeja operativa dentro del espacio de gestión. Es el mismo servicio que recibe los formularios ciudadanos; no se copian reclamos a otra base ni se pierden sus códigos al gestionarlos.

## Iniciar en Windows

Las dos carpetas deben ser vecinas:

```text
carpeta_de_trabajo/
  reclamos-vecinales/
  govmatch_vecinal/
```

Instala los entornos según los README de cada proyecto. Compila ambos frontends después de actualizar el código:

```powershell
Push-Location ..\govmatch_vecinal\web
npm.cmd ci
npm.cmd run build
Pop-Location
Push-Location web
npm.cmd ci
npm.cmd run build
Pop-Location
.\scripts\start_web.ps1
```

Ejecuta esos comandos desde `reclamos-vecinales`. También puedes abrir `INICIAR_WEB.cmd`. El iniciador arranca los tres servicios si no están activos:

- Espacio municipal: `http://localhost:8570/#atencion`.
- API estadística y recomendador: `http://127.0.0.1:8571`.
- Portal y API operativa: `http://127.0.0.1:8580`.

El servidor municipal reenvía `/vecinal/` al servicio operativo local, incluyendo API, fotografías y frontend. En desarrollo, Vite dispone del mismo proxy. La web no intenta enviar estos reclamos a la API estadística, cuyos estados y campos son diferentes.

## Recorrido

1. En Atención municipal, abre **Portal ciudadano**. Registra un reporte y conserva el código.
2. Regresa al espacio municipal. La lista de la bandeja consulta nuevas entradas cada 15 segundos; también puedes pulsar **Actualizar bandeja**. El sondeo solo actualiza la lista: no elimina borradores ni cambia el caso que estás editando.
3. Selecciona el reporte. Confirma o rechaza vinculaciones propuestas con sus señales visibles. Guarda el área responsable, pasa a En atención y resuelve con respuesta y fotografía.
4. Abre **Consultar un código**: el vecino ve el mismo estado y la evidencia, incluso si su reporte se vinculó a otros códigos.

Si dos operadores trabajan a la vez, selecciona el caso o actualiza la bandeja para cargar su última versión antes de guardar. El servidor rechaza cambios basados en una versión anterior.

Los **480 casos ficticios del resumen estadístico** permanecen separados y no se convierten en reclamos recibidos por el portal. Los ingresos operativos de este prototipo también se marcan ficticios, pero se generan usando el formulario funcional. El resumen territorial no agrega estos ingresos: no tienen país/departamento estructurados y no se infieren esos datos de una dirección libre.

## Publicación futura en Vercel

La configuración local funciona con el servidor Node o Vite. Una publicación estática en Vercel necesita un servicio operativo persistente accesible por HTTPS. Configura `VITE_VECINAL_URL=https://tu-servicio-operativo/` antes de compilar el espacio municipal. El servicio operativo debe incluir el origen público exacto en `GOVMATCH_PORTAL_ORIGINS` para la comprobación GET de conexión. La web muestra un mensaje de configuración si falta esa dirección; no intenta conectar al localhost del ciudadano.

El servicio debe permitir que el origen municipal lo muestre en un iframe. Si el alojamiento impide incrustarlo, usa **Abrir bandeja completa**. La clave de operador se introduce dentro de la bandeja y no se transmite mediante la URL. Mantén las restricciones de producción documentadas en ambos README; esta integración local no equivale a una publicación ni agrega cuentas institucionales.

## Verificación ejecutada

```powershell
# Desde reclamos-vecinales\web:
npm.cmd test
npm.cmd run build
# Desde govmatch_vecinal\web:
npm.cmd run build
node --test paths.test.mjs
# Desde govmatch_vecinal:
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```

Resultados: **7 pruebas JavaScript del espacio municipal**, **1 prueba de rutas del portal** y **13 pruebas Python aprobadas**. Ambos frontends compilaron. Node, Vite y pytest requirieron permisos de creación de procesos y directorio temporal en este entorno restringido; los primeros intentos sin esos permisos fallaron con EPERM.

La prueba nueva `tests/test_municipal_proxy.py` inicia servidores locales en puertos temporales y usa la ruta `/vecinal/`: carga HTML y archivos compilados, registra cuatro reportes, vincula tres, asigna área, cambia estados, sube la foto y verifica la respuesta de cierre. Compara los seguimientos por proxy con los del servicio directo: son idénticos. El cuarto caso permanece Recibido. La prueba existente conserva además la comprobación de persistencia tras reinicio real.

No se certifica inspección visual en un celular real ni despliegue en Vercel; esas validaciones siguen pendientes. Las pruebas no alteran las bases de uso manual.
