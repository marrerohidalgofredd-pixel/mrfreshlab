"""Procesa entradas locales; conserva faltantes y registra cada cambio de estado."""
import argparse
import hashlib
import json
import time
from datetime import date, datetime, timezone
from pathlib import Path

import oficina_departamentos as office
from analista_acciones import metric, read_bars, render
from motor_departamentos import seasonality

VERSION = "0.9"
HERE = Path(__file__).resolve().parent


def write_json(path, data):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    temporary.replace(path)


def metadata(meta, today):
    if not isinstance(meta, dict):
        raise ValueError("Falta metadato de fuente")
    for key in ("fuente", "fecha_datos"):
        if not isinstance(meta.get(key), str) or not meta[key].strip():
            raise ValueError(f"Falta {key}; no se completa por inferencia")
    if date.fromisoformat(meta["fecha_datos"]) > today:
        raise ValueError("La fecha de datos está en el futuro")


def process(role, inbox, today):
    if role in ("technical", "patterns"):
        path = inbox / f"{role}.csv"
        meta_path = inbox / f"{role}.meta.json"
        if not path.exists() or not meta_path.exists():
            raise ValueError(f"Faltan {path.name} y/o {meta_path.name}")
        raw, meta_raw = path.read_bytes(), meta_path.read_bytes()
        meta = json.loads(meta_raw)
        metadata(meta, today)
        for key in ("ticker", "moneda"):
            if not isinstance(meta.get(key), str) or not meta[key].strip():
                raise ValueError(f"Falta {key}")
        bars = read_bars(raw.decode("utf-8-sig"), today=today)
        if bars[-1]["date"].isoformat() != meta["fecha_datos"]:
            raise ValueError("fecha_datos no coincide con la última sesión cerrada del CSV")
        payload = bars
    else:
        path = inbox / f"{role}.json"
        if not path.exists():
            raise ValueError(f"Falta {path.name}")
        raw = path.read_bytes()
        envelope = json.loads(raw)
        if not isinstance(envelope, dict) or not isinstance(envelope.get("datos"), dict):
            raise ValueError("El archivo necesita metadatos y un objeto datos")
        meta = envelope.get("metadatos")
        metadata(meta, today)
        meta_raw = b""
        payload = envelope["datos"]
    # Cambia también por fecha: una ficha antigua debe volver a evaluar su vigencia.
    digest = hashlib.sha256(raw + meta_raw + str(today).encode() + VERSION.encode()).hexdigest()
    return payload, meta, digest


def cycle(root=HERE, *, today=None):
    today = today or datetime.now(timezone.utc).date()
    root = Path(root)
    inbox = root / "entradas"
    inbox.mkdir(parents=True, exist_ok=True)
    state_path = root / "estado_departamentos.json"
    state = json.loads(state_path.read_text(encoding="utf-8")) if state_path.exists() else {}
    if not isinstance(state, dict):
        raise ValueError("Estado inválido: se conserva el archivo para revisión")
    reports = root / "informes_departamentos"
    old_reports = office.REPORTS
    office.REPORTS = reports
    events = []
    try:
        for role, spec in office.ROLES.items():
            prior = state.get(role, {})
            try:
                payload, meta, digest = process(role, inbox, today)
                if prior.get("huella") == digest and (reports / f"{role}.html").is_file():
                    continue
                if role == "technical":
                    output = metric(payload, today=today)
                elif role == "patterns":
                    output = seasonality(payload)
                else:
                    output = spec[4](payload)
                # No se permite publicar NaN/Infinity como resultados financieros.
                json.dumps(output, allow_nan=False)
                office.save_report(role, output, source=f"Declarada: {meta['fuente']} · fecha {meta['fecha_datos']}")
                if role == "technical":
                    (reports / "technical_ficha.html").write_text(
                        render(meta["ticker"], meta["moneda"], meta["fuente"], output), encoding="utf-8")
                new = {"estado": "analizado parcial", "detalle": f"Informe generado con datos de {meta['fecha_datos']}; fuente declarada por el aportante.",
                       "faltan": office.FOLLOWUPS[role], "fuente": meta["fuente"],
                       "fecha_datos": meta["fecha_datos"], "huella": digest,
                       "actualizado_utc": datetime.now(timezone.utc).isoformat()}
            except (ValueError, OSError, KeyError, TypeError, ZeroDivisionError, OverflowError) as exc:
                new = {"estado": "pendiente", "detalle": str(exc), "faltan": spec[3]}
                if prior.get("ultimo_informe") or prior.get("actualizado_utc"):
                    new["ultimo_informe"] = prior.get("ultimo_informe", prior.get("actualizado_utc"))
            if new != prior:
                events.append({"fecha_utc": datetime.now(timezone.utc).isoformat(), "puesto": role,
                               "estado": new["estado"], "detalle": new["detalle"]})
            state[role] = new
        write_json(state_path, state)
        if events:
            with (root / "registro_coordinador.jsonl").open("a", encoding="utf-8") as f:
                for event in events:
                    f.write(json.dumps(event, ensure_ascii=False) + "\n")
        (root / "oficina_departamentos.html").write_text(office.dashboard(state), encoding="utf-8")
    finally:
        office.REPORTS = old_reports
    return state, events


def main():
    parser = argparse.ArgumentParser(description="Coordina los diez puestos al recibir archivos locales")
    parser.add_argument("--watch", action="store_true", help="Revisa entradas cada 30 segundos hasta Ctrl+C")
    args = parser.parse_args()
    print("Coordinador local: entradas/ → informes_departamentos/. Ctrl+C para detener.", flush=True)
    try:
        while True:
            state, events = cycle()
            if events or not args.watch:
                ready = sum(v.get("estado", "").startswith("analizado") for v in state.values())
                print(f"Informes parciales: {ready}/10. Cambios registrados: {len(events)}.", flush=True)
            if not args.watch:
                break
            time.sleep(30)
    except KeyboardInterrupt:
        print("Coordinador detenido; pendientes conservados.")


if __name__ == "__main__":
    main()
