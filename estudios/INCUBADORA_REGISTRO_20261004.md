# Registro persistente de incubadora

2026-10-04 · v0.40 desarrollo · INC-05-REGISTRO

incubator_registry.py comparte la base del registro Campaigns mediante una tabla nueva incubator_revisions. No copia campañas históricas ni modifica sus intentos, eventos o accesos finales. La entrada todavía no crea campañas ejecutables: los modelos de oro/índices y los controles completos de evaluación siguen pendientes.

Cada estudio conserva mercado fijo, revisiones consecutivas, evidencia declarada, archivos y sus hashes comprobados, evaluación de entrada y siguiente acción. La huella de la revisión anterior encadena el historial. Un identificador repetido con el mismo contenido devuelve su resultado original; si cambia contenido se rechaza. La revisión esperada evita sobrescribir trabajo concurrente. Un archivo cambiado o una huella de registro inválida bloquea la operación. Esto detecta cambios accidentales; no es una firma criptográfica ni una frontera frente a un administrador de la base.

Las banderas de evidencia siguen siendo declaraciones: comprobar el hash de un archivo no certifica sus costes, calendario o modelo. Aunque todas las banderas sean verdaderas, runnable=false, campaign_id=null y PAPER/real siguen deshabilitados.

Herramienta reproducible: herramientas/registrar_inventario_incubadora.py con --database y --output explícitos. Lee solo originales locales, verifica hash normalizado BTC, agrupa los CSV originales de oro/índices, registra cuatro inventarios sin red ni órdenes. Las nuevas evidencias necesitan una revisión nueva mediante el registro; repetir este arranque conserva la revisión original.

Verificación:7 pruebas nuevas (persistencia, reintento, conflicto, actualización, concurrencia, corrupción y ausencia de habilitación); suite completa311 correctas en50.430s, producto/pruebas_incubadora_registro.log. Registro real local ejecutado dos veces:4estudios y4revisiones. Campañas, intentos, eventos y accesos finales anteriores idénticos al snapshot consistente previo. SQLite integrity_check=ok.

Estado real del inventario: estudios/INCUBADORA_ESTADO_20261004.json. BTC conserva huecos y final reutilizado; oro e índices no alcanzan60meses. Calendarios/costes/modelos no certificados. Ninguna campaña nueva ejecutada.

Antes de añadir la tabla se guardó snapshot consistente local en producto/data/diagnostics/campaigns_before_incubator_20261004.db. Bases y CSV originales permanecen locales, no se incorporan al commit. La interfaz de Claude y el servicio8809 no se reiniciaron ni modificaron; no hay endpoint nuevo. Próximo bloque: auditoría causal de huecos y calendarios para alimentar evidencias verificadas y posterior lanzamiento controlado de campañas.
