# Mrfresh Trading Floor v0.11 — Red de Memoria Colectiva

## Objetivo

v0.11 añade una memoria persistente y colaborativa a los 10 agentes de Mrfresh sin romper el flujo de decisión de v0.10. Cada agente conserva una vista local de la memoria, todos recuerdan los vacíos abiertos y cualquier hallazgo puede abrir una reunión de validación antes de entrar en la memoria común.

La ejecución sigue en `PAPER_ONLY` y `live_orders_enabled=false`.

## Flujo de memoria

```text
Agente detecta un dato faltante
        ↓
Gap Registry crea un vacío
        ↓
El vacío se transmite a los 10 agentes
        ↓
Cualquier agente encuentra un candidato durante otro proceso
        ↓
Se guarda en memoria privada del descubridor
        ↓
Memory Network abre una reunión grupal
        ↓
Otros agentes votan ACCEPT / REJECT / ABSTAIN
        ↓
Quórum + porcentaje de aceptación
        ↓
  ┌───────────────┬────────────────┬──────────────────┐
  │ ACEPTADO      │ RECHAZADO      │ CONFLICTO        │
  │ memoria común │ gap sigue vivo │ no sobrescribir  │
  └───────────────┴────────────────┴──────────────────┘
        ↓
Si se acepta, el recuerdo se propaga a los 10 agentes
```

## Reglas de seguridad de la memoria

- Nunca se inventa un dato para rellenar un vacío.
- Un hallazgo necesita `source` y `confidence`.
- Confianza candidata mínima por defecto: `0.55`.
- Quórum de reunión por defecto: 4 revisores independientes.
- Aceptación mínima por defecto: 75% de votos direccionales.
- El agente que propone un dato no puede validar su propio candidato.
- Un dato contradictorio no sobrescribe silenciosamente la memoria validada: queda como `CONFLICT`.
- Todos los cambios relevantes quedan en un event log auditable.
- La base SQLite persiste entre reinicios.

## Nuevos campos que puede emitir cada departamento

Todos son opcionales, por lo que los informes antiguos siguen funcionando.

### 1. Registrar datos que faltan

```python
{
  "missing_data": [
    "fundamentals.wacc",
    {
      "key": "asset.sector",
      "description": "Sector principal del activo",
      "priority": "high",
      "context": {"symbol": "DEMO"}
    }
  ]
}
```

### 2. Comunicar un hallazgo

```python
{
  "memory_findings": [
    {
      "key": "asset.sector",
      "value": "Tecnología",
      "source": "proveedor_o_dataset",
      "confidence": 0.93,
      "evidence": {"id": "fuente-123"}
    }
  ]
}
```

### 3. Participar en una reunión

```python
{
  "memory_reviews": [
    {
      "key": "asset.sector",
      "vote": "ACCEPT",
      "confidence": 0.90,
      "reason": "La evidencia coincide con mi análisis."
    }
  ]
}
```

También se puede usar `meeting_id` en vez de `key` si el coordinador ya conoce el identificador de la reunión.

## Arquitectura v0.11

```text
                         ┌────────────────────────┐
                         │  RED DE MEMORIA v0.11  │
                         ├────────────────────────┤
10 agentes ──vacíos────► │ Gap Registry           │
10 agentes ──hallazgos─► │ Candidate Proposals    │
10 agentes ──revisiones► │ Group Meetings         │
                         │ Shared Memory (SQLite)  │
                         │ Conflict Guard          │
                         │ Audit Event Log         │
                         └───────────┬────────────┘
                                     │ contexto validado
                                     ▼
10 Departamentos → Decision Council → Risk Gate → Trade Intent → PAPER_ONLY
```

## Archivos principales

- `memory_network.py`: base de datos, vacíos, propuestas, reuniones, propagación y auditoría.
- `integration_v010_to_v011.py`: conecta Decision Council + Memory Network.
- `oficina_v011.html`: panel visual de la oficina y la memoria.
- `demo_server.py`: servidor local de demostración.
- `demo_reports.json`: ejemplo sintético con un vacío resuelto mediante reunión y otro todavía abierto.
- `data/mrfresh_memory.db`: se crea automáticamente cuando se ejecuta la app.

## Ejecutar

En Windows, haz doble clic en:

```text
ABRIR_MRFRESH_V011.bat
```

O manualmente:

```bash
python -m unittest discover -s tests -v
python demo_server.py
```

Después abre:

```text
http://127.0.0.1:8765
```

## Integración con los informes reales

```python
from integration_v010_to_v011 import MrfreshV011

mrfresh = MrfreshV011("data/mrfresh_memory.db")
state = mrfresh.build_state(department_reports)
```

Los informes v0.10 sin campos de memoria siguen siendo válidos. Se pueden añadir `missing_data`, `memory_findings` y `memory_reviews` progresivamente agente por agente.

## Pruebas incluidas

La suite cubre el Council anterior y la nueva red de memoria, incluyendo:

- deduplicación de vacíos;
- broadcast del vacío a los 10 agentes;
- reunión automática al encontrar el dato;
- rechazo del auto-voto del proponente;
- quórum y aceptación;
- propagación a los 10 agentes;
- persistencia tras reinicio;
- rechazo de candidatos débiles;
- conflictos sin sobrescritura;
- compatibilidad con Decision Council y Risk Gate.
