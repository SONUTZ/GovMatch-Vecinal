# Validación técnica realizada

**Registro histórico de una versión anterior.** La actualización del servicio compartido se documenta en [ASISTENTE_COMPARTIDO.md](ASISTENTE_COMPARTIDO.md). En su nueva ejecución, el perfil A validó Qwen, pero B agotó 600 segundos en CPU; no se completó Run All. Las salidas actuales están etiquetadas como parciales en `reclamos_vecinales_ejecucion_parcial.ipynb` y `outputs/notebook_execution.json`. Los resultados completos descritos más abajo corresponden a la ejecución anterior y no certifican la versión actual.

## Datos originales

Se leyó el directorio original de **352 registros** y los **35 desafíos** de los tres CSV, incluidos los encabezados en portugués. Se consultó el diccionario y los índices agregados. El caso base es `vw_Desafios_01.csv`, registro lógico 7. Los archivos originales se preservan sin cambios.

## Pruebas automatizadas

**10 pruebas aprobadas**, 0 fallos, con los CSV reales. Incluyen carga y procedencia, extractos idénticos al original, cambio por perfil, abstención por requisito no verificable, consultas fuera del dominio, entradas inválidas, ausencia de empresas duplicadas por nombre normalizado, determinismo de la recuperación, rechazo de evidencia inventada, bloqueo de URLs locales y funcionamiento de la interfaz con comparación A/B/C.

## Notebook desde sesión limpia

`reclamos_vecinales.ipynb` se ejecutó localmente con nbclient e ipykernel: **12 celdas de código, 0 errores**. El resultado se conserva en `reclamos_vecinales_ejecutado.ipynb`.

- Modelo: `Qwen/Qwen2.5-0.5B-Instruct`, pesos abiertos, licencia Apache-2.0.
- Revisión: `7ae557604adf67be50417f59c2c2f167def9a775`.
- Dispositivo de esta prueba: CPU.
- Perfil A: selección del modelo **validada**, 3 alternativas, 2 fuentes web con extractos públicos. Generación: aproximadamente 30 segundos en este equipo.
- Perfil B: selección del modelo **validada**, 3 alternativas, 2 fuentes web con extractos públicos. Generación: aproximadamente 26 segundos en este equipo.
- Perfil C: **abstención**, sin alternativa con evidencia indispensable de certificación offline.
- Celda final del jurado: ejecutada con un perfil editable y el mismo motor real.

La generación emplea un trie para restringir los tokens a permutaciones de candidatos reales con citas asociadas. El modelo elige dentro de ese espacio; el sistema no acepta empresas ni referencias nuevas. Una primera prueba sin restricción omitió citas y fue rechazada; la versión entregada incorpora la corrección y superó Run All.

## Cambio observado entre perfiles

| Orden | A: Excel y equipo limitado | B: equipo de integración |
| --- | --- | --- |
| 1 | Abka Colombia / Filedesk | EMME ASSISTANCE |
| 2 | EMME ASSISTANCE | H2LAT CHILE SPA |
| 3 | H2LAT CHILE SPA | Qrcity |

H2LAT quedó con verificación web pendiente en la ejecución. No se presenta como fuente pública confirmada. Los detalles, extractos, ajustes y fechas están en `outputs/caso_A.json`, `caso_B.json` y `caso_C.json`. Dos fuentes web no significan dos certificaciones independientes: son páginas públicas de proveedores.

## Límites de esta validación

Esta es una **ejecución local**, no una validación en los servidores de Kaggle ni una evaluación del jurado. Es necesario importar el notebook, adjuntar la competencia y ejecutar Run All en Kaggle antes de presentar. Tampoco demuestra precisión estadística, adopción municipal ni reducción de tiempos reales. Esas afirmaciones requieren una evaluación experta y un piloto.

No se han publicado un notebook, video ni Writeup en la cuenta del participante. Se entregan los archivos y borradores para completar esos pasos. No se ha enviado una participación al concurso.
