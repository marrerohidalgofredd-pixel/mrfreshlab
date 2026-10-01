# Verificación de la entrega v0.13

- 39/39 pruebas de tests/: incluye las 23 originales v0.11, las 5 v0.12 y 11 de integración/respaldo.
- 30/30 pruebas del núcleo recuperado core_v09.
- Edge: diez puestos, origen local, archivo válido → cálculo visible → archivo inválido → resultado retirado; desplegables conservados al actualizar, selección de agente, texto escapado y móvil 390 px sin desbordamiento. Sin errores JavaScript.
- Sintaxis JavaScript verificada.
- 14 archivos v0.11 comparados byte por byte: idénticos.
- Copia consistente SQLite de la memoria del usuario; no se ha alterado el original.
- ZIP generado por respaldo.py y verificado con CRC y hashes de contenido.

Correcciones de portabilidad: cierre explícito de conexiones SQLite en core_v09/app.py y live.py, y en el setup de test_analytics.py. Ejecución con Python -X utf8 para compatibilidad de textos en Windows. Los originales permanecen dentro del ZIP v0.9 archivado.

No se hicieron consultas de mercado ni se revalidó rentabilidad. La prueba de interfaz usa un dato sintético aislado fuera del paquete; la bandeja entregada no lleva ese dato. La integración no inventa votos a partir de análisis. No se probó el doble clic del lanzador en otra instalación de Windows, pero sus pasos se ejecutaron por separado.

Los resultados válidos de cada análisis se conservan por huella en data/research/results. Si después llega un archivo inválido, el resultado anterior sigue archivado pero no se muestra como vigente. Se incluyen en todos los respaldos.
