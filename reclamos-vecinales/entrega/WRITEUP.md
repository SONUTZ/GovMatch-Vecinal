# GovMatch Vecinal: del reclamo a un piloto con evidencia

**Subtítulo:** Un agente reproducible que relaciona necesidades municipales con alternativas GovTech y muestra qué falta confirmar antes de adoptarlas.

## Problema y usuario

Un funcionario necesita mejorar la gestión de reclamos, pero no sabe qué solución del directorio puede adoptar con sus recursos. El caso inicial se lee de una respuesta municipal real: el mismo reclamo ingresa por distintos canales. La fragmentación dificulta seguimiento y respuesta. La propuesta orienta la evaluación de alternativas; no reemplaza al equipo municipal ni toma decisiones de contratación.

## Recorrido completo

El agente solicita canal actual, herramientas, capacidad técnica y presupuesto. Cada dato admite desconocido. Recupera candidatos de los CSV oficiales con TF-IDF y ajusta el orden únicamente mediante criterios explícitos ligados a extractos del catálogo. Consulta índices agregados como contexto y evita atribuir a un municipio anónimo la media de un país.

Después consulta páginas públicas de los proveedores y realiza búsquedas sin claves API. Guarda URL, fecha, hash y extractos, distingue fuentes inaccesibles y no trata una web activa como garantía de calidad. El material recuperado se considera información no confiable, nunca instrucciones.

Qwen2.5-0.5B-Instruct se ejecuta en el kernel con pesos abiertos. Recibe el problema, perfil y un conjunto acotado de fichas. Selecciona IDs y cita evidencia. Un validador rechaza empresas o referencias inexistentes y alternativas sin citas. Si falla, se informa y se conserva el ranking base, sin fingir una decisión válida de IA. Las respuestas usan una estructura controlada con hasta tres opciones, encaje, extractos, requisitos pendientes y un siguiente paso concreto.

## Fuentes y límites

El directorio tiene 352 registros y 284 no indican modelo de contratación. No se completa una tarifa ni una integración concreta por inferencia. Las declaraciones comerciales del catálogo y de páginas del proveedor no son certificaciones independientes. Los datos originales se conservan y cada recomendación cita archivo, campo y registro lógico del CSV.

La recuperación léxica y los ajustes son heurísticos: no están calibrados con resultados de compras reales. El modelo pequeño favorece reproducibilidad con recursos limitados, pero puede fallar en selección o formato. Hace falta evaluación experta independiente para medir precisión y utilidad. La conectividad y las restricciones web pueden limitar la evidencia; esos casos se marcan pendientes.

## Demostración y validación

El notebook incluye el código y prueba el mismo reto con A: Excel y equipo sin integración; B: equipo capaz de integrar y herramientas técnicas. Expone qué ajustes modifican el orden. C exige una certificación offline no verificable en este catálogo y produce abstención, señalando qué falta comprobar. La última celda permite al jurado cambiar libremente consulta y perfil.

Se comprueban IDs, extractos, límite de tres alternativas, rechazo de evidencia inventada y abstención. Los resultados reales y su estado de ejecución deben revisarse en `outputs/` y `VALIDACION.md`. No se presenta una prueba local como ejecución validada en Kaggle.

## Adopción y piloto

El siguiente paso es una demostración con 20 reclamos ficticios que ingresan por dos canales: comprobar duplicados, trazabilidad, derivación y cierre. Antes de pilotar se deben confirmar licencia, costos, seguridad, accesibilidad, condiciones de datos y contratación.

Proponemos 30 días en un canal, con responsables y plazo definidos. Dos indicadores: mediana de primera respuesta y porcentaje resuelto dentro del plazo entre los reclamos cuyo plazo ya venció. Se comparan con dos semanas de línea base, informando denominadores y casos sin respuesta. Un cambio antes/después no prueba causalidad.

## Costo y mantenimiento

Escenario ilustrativo: hosting 20 USD/mes y cuatro horas de mantenimiento a 15 USD/hora, total 80 USD/mes. No es cotización y no incluye licencias ni integración de proveedores. La inferencia no requiere APIs facturadas; consume hardware y energía. El mantenimiento contempla actualizar datos, revisar fuentes y evaluar errores con personal municipal.

## Recursos de la entrega

- Notebook: **pendiente de publicar desde la cuenta participante**.
- Proyecto público: **pendiente de publicar; puede usarse el notebook público**.
- Video público de hasta 5 minutos: **pendiente de grabación y publicación**.
- Portada: archivo SVG incluido en esta carpeta.

No presentar este borrador sin reemplazar los enlaces pendientes y verificar Run All en Kaggle.
