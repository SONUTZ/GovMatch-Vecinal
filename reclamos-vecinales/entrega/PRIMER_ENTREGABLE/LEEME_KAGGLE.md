# Primer entregable técnico: notebook de GovMatch Vecinal

Archivo a importar: **reclamos_vecinales.ipynb**. Es el agente recomendador del evento, distinto del notebook de detección de duplicados del portal ciudadano.

## Estado real

El archivo está preparado y revisado localmente. **No tiene todavía una ejecución completa ni publicación en Kaggle.** La última ejecución local de la versión anterior completó A con Qwen, pero B excedió 600 segundos en CPU; sus salidas se conservan como parciales y no se incluyen como resultados aprobados.

Esta versión verifica las dependencias y, dentro de Kaggle, exige una GPU realmente disponible antes de cargar el modelo. No asume que los metadatos de un archivo activen un acelerador.

## Cargar y ejecutar

1. Abre la competencia: https://www.kaggle.com/competitions/gov-tech-match-ai-hackaton/code.
2. Crea o importa un notebook desde `reclamos_vecinales.ipynb`.
3. En **Add Input / Data**, adjunta los datos oficiales de la competencia. Deben estar `vw_Desafios_01.csv` y `vw_Directorio_Startups_GovTech.csv`. El código los busca en `/kaggle/input`; no usa rutas de tu equipo. Los índices y el diccionario son contexto opcional.
4. En **Settings**, activa Internet y selecciona una GPU disponible. Si Kaggle exige verificación de cuenta o no ofrece cuota de GPU, completa esa gestión desde tu cuenta antes de continuar. No uses credenciales dentro del código.
5. Ejecuta **Run All** desde una sesión limpia. La primera celda debe indicar GPU; los datos deben mostrar 352 filas del directorio y el reto multicanal del registro lógico 7.
6. Comprueba: A y B con modelo `validado`; C con `abstencion`; citas y referencias del catálogo existentes; páginas públicas consultadas o pendientes claramente señaladas.
7. Prueba la última celda editando consulta, canal, herramientas, capacidad técnica, presupuesto o requisito indispensable. Ejecuta esa celda y revisa el nuevo resultado.
8. Guarda una versión con las salidas completas. Comprueba que no haya errores ni celdas pendientes y que los archivos de `govmatch_outputs` estén disponibles.
9. Publica el notebook cuando esa versión esté comprobada. Guarda su URL para adjuntarla después al Writeup. Importar, ejecutar o guardar un borrador no presenta una participación.

La entrega formal posterior requiere el Writeup con portada, notebook, video y enlace público; este paquete solo prepara el entregable técnico.

## Qué contiene el notebook

- Lectura de los CSV originales, procedencia y auditoría.
- Perfil municipal editable y recuperación de soluciones.
- Qwen abierto con revisión identificada, ejecutado en el propio kernel.
- Verificación web sin claves, evidencia del catálogo, fuentes y pendientes.
- Ejemplos A/B/C, costo, mantenimiento y celda editable para el jurado.
- El mismo código del servicio que utiliza la API municipal.

El archivo de validación previa revisa formato, sintaxis, explicaciones, equivalencia del código y datos de origen. **No certifica Run All en Kaggle.**
