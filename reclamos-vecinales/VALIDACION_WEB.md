# Validación de la interfaz React y la API

- **20 pruebas Python aprobadas**: motor previo, caso central con solo dos CSV, API de estadísticas, inicialización concurrente de SQLite, aislamiento de fuentes, persistencia, validación de fechas, edición con revisión, importación atómica y sin duplicados, rechazo de CSV ficticio como real y protección de la instancia en producción.
- **5 pruebas JavaScript aprobadas**: datos ficticios explícitos, igualdad de totales con Python, filtros combinados, ausencia de porcentajes inventados para selecciones vacías y exportación CSV con la fuente identificada.
- Compilación Vite de producción completada. Se conserva la configuración para publicar la carpeta `web` en Vercel.
- Revisión en Edge: demo completa de 480 registros y filtro de Perú con 208 casos ficticios; las métricas y tablas se actualizan. Se revisó la composición estrecha y en escritorio. El formulario permite desplazar sus campos inferiores y conserva visible Guardar; no se guardaron registros durante esa revisión.
- La prueba mínima aísla `vw_Desafios_01.csv` y `vw_Directorio_Startups_GovTech.csv`: se carga el registro lógico 7 y se recuperan opciones sin diccionario, índices ni archivos 02/03.

La actualización del notebook incorpora esa carga mínima. El archivo ejecutado de la fase anterior conserva la evidencia histórica del motor con el paquete completo; no se afirma que esta actualización se haya ejecutado en Kaggle.

Los gráficos de 480 reclamos se basan en una simulación reproducible con fecha de corte 2026-12-14. Los países y divisiones administrativas no se deducen del reto municipal anónimo ni se presentan como incidencia real. Las cantidades por proveedor o encuesta no se suman a los reclamos.

La configuración local, los tests y el build no equivalen a un despliegue público confirmado. El modelo continúa en Python; Vercel recibe el frontend y un snapshot explícitamente ficticio. El modo sin API es de solo lectura y no ejecuta consultas de IA.
