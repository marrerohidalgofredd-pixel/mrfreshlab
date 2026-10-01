"""Diez puestos con entradas verificables y registro persistente de pendientes."""
from __future__ import annotations

import argparse
import html
import json
from datetime import datetime, timezone
from pathlib import Path

from analista_acciones import download_stooq, metric, read_bars, render as render_technical
from motor_departamentos import (competitive, dcf, dividends, earnings, macro,
                                  portfolio, risk, screener, seasonality)

HERE=Path(__file__).resolve().parent
STATE=HERE/"estado_departamentos.json"
REPORTS=HERE/"informes_departamentos"

FOLLOWUPS={
 "screener":["Perfil personal, ventaja competitiva y valoración con fuentes para decisión final"],
 "dcf":["Contrastar supuestos con estados financieros fechados y valorar método de múltiplo de salida"],
 "risk":["Escenarios externos de recesión y liquidez verificable, si faltan"],
 "earnings":["Guía de la empresa, segmentos, transcripción y opciones fechadas"],
 "portfolio":["Histórico de los activos, benchmark, costes y fiscalidad aplicable"],
 "technical":["Confirmar moneda, ajustes corporativos y datos de mercado actuales"],
 "dividends":["Calendario real de pagos, recortes, impuestos y tipo de cuenta"],
 "competitive":["Cuota de mercado de tres años, moat y trayectoria de asignación de capital"],
 "patterns":["Eventos Fed/CPI, insiders, opciones, propiedad institucional y prueba fuera de muestra"],
 "macro":["Exposición real de cartera, sensibilidades y nuevas publicaciones oficiales"],
}

ROLES={
 "screener":("🔎","Selección de acciones","Tabla Top 10 del universo aportado",
             ["Perfil de inversión","Diez o más empresas con P/E, P/E sector, ingresos 5 años, deuda y payout"],screener),
 "dcf":("🧮","Valoración DCF","Modelo a 5 años y sensibilidad",
        ["Empresa y precio fechados","Ingresos, margen y tasas de FCF","Crecimientos 5 años, WACC, g, deuda, caja y acciones"],dcf),
 "risk":("🛡️","Riesgo de cartera","Concentraciones, correlaciones y estrés",
         ["Posiciones, valores, sectores, región y moneda","250 retornos diarios alineados por posición","Escenarios de estrés, si se desean"],risk),
 "earnings":("📑","Resultados empresariales","Sorpresas y previa del próximo reporte",
             ["Últimos cuatro trimestres reales y consensos","Fecha y consenso próximo","Datos de opciones y guía para ampliar"],earnings),
 "portfolio":("⚖️","Construcción de cartera","Política de asignación propuesta",
              ["Horizonte, tolerancia de pérdida, moneda y tipo de cuenta","Activos candidatos y pesos que sumen 100 %"],portfolio),
 "technical":("📈","Análisis técnico","Ficha de tendencia, indicadores y plan condicional",
              ["Ticker y 260 velas diarias cerradas","Moneda y ajustes de datos verificados"],None),
 "dividends":("💰","Dividendos","Ingreso bruto y proyección con supuestos",
              ["Capital y 15–20 acciones","Pesos, yield, payout, años de crecimiento y sectores","Tipo de cuenta y jurisdicción para fiscalidad"],dividends),
 "competitive":("🏁","Competencia sectorial","Comparativa de 5–7 empresas",
                ["Sector y competidores","Capitalización, ingresos, margen e I+D","Evidencia de moat y cuota de mercado para elegir ganadora"],competitive),
 "patterns":("🔬","Patrones cuantitativos","Memo de estacionalidad y tamaño de muestra",
             ["Ticker y 500 velas diarias cerradas","Eventos, insiders, opciones y fondos para análisis ampliado"],None),
 "macro":("🌍","Impacto macro","Briefing de indicadores fechados y escenarios",
         ["Indicadores con fuente y fecha","Cartera y sensibilidades para recomendar ajustes"],macro),
}


def read_state():
    if not STATE.exists():
        return {}
    obj=json.loads(STATE.read_text(encoding="utf-8"))
    if not isinstance(obj,dict):
        raise ValueError("estado_departamentos.json debe ser un objeto")
    return obj


def write_state(state):
    # Mantiene las claves no reconocidas, incluidas futuras ampliaciones.
    temp=STATE.with_suffix(".tmp")
    temp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding="utf-8")
    temp.replace(STATE)


def _table(obj):
    if isinstance(obj,list):
        if not obj:
            return "<p>Sin filas verificables.</p>"
        if all(isinstance(row,dict) for row in obj):
            keys=list(dict.fromkeys(key for row in obj for key in row))
            head="".join(f"<th>{html.escape(str(k))}</th>" for k in keys)
            body="".join("<tr>"+"".join(f"<td>{html.escape(str(row.get(k,'')))}</td>" for k in keys)+"</tr>" for row in obj)
            return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"
    return f"<pre>{html.escape(json.dumps(obj,ensure_ascii=False,indent=2))}</pre>"


def save_report(role, output, *, source):
    REPORTS.mkdir(exist_ok=True)
    name=ROLES[role][1]
    sections="".join(f"<section><h2>{html.escape(k.replace('_',' ').title())}</h2>{_table(v)}</section>"
                     for k,v in output.items())
    page=f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(name)}</title><style>body{{font:16px system-ui;background:#0d1729;color:#e9f1ff;max-width:1200px;margin:40px auto;padding:0 20px}}h1,h2{{color:#85e1db}}section{{background:#172740;border:1px solid #354d6a;border-radius:12px;padding:16px;margin:16px 0}}table{{border-collapse:collapse;display:block;overflow:auto}}th,td{{border:1px solid #39506a;padding:8px;white-space:nowrap}}pre{{overflow:auto;white-space:pre-wrap}}p{{line-height:1.6}}</style><h1>{html.escape(name)}</h1><p>Bot responsable: {html.escape(name)} · fuente aportada: {html.escape(source)} · generado {datetime.now(timezone.utc).isoformat()} · análisis sin órdenes reales.</p>{sections}</html>"""
    path=REPORTS/f"{role}.html"
    path.write_text(page,encoding="utf-8")
    (REPORTS/f"{role}.json").write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding="utf-8")
    return path


def run_role(role, input_path=None, symbol=None):
    if role not in ROLES:
        raise ValueError("Puesto desconocido")
    if role in ("technical","patterns"):
        if input_path:
            bars=read_bars(input_path.read_text(encoding="utf-8-sig"))
            source=input_path.name
        elif symbol:
            bars=read_bars(download_stooq(symbol))
            source=f"Stooq {symbol}"
        else:
            raise ValueError("Falta ticker o CSV de velas diarias")
        if role=="patterns":
            output=seasonality(bars)
        else:
            output=metric(bars)
            # La ficha completa se guarda también con el formato profesional.
            REPORTS.mkdir(exist_ok=True)
            (REPORTS/"technical_ficha.html").write_text(
                render_technical(symbol or "TICKER NO DECLARADO", "MONEDA NO VERIFICADA", source, output),encoding="utf-8")
    else:
        if input_path is None:
            raise ValueError("Falta archivo JSON con los datos de este puesto")
        data=json.loads(input_path.read_text(encoding="utf-8-sig"))
        if not isinstance(data,dict):
            raise ValueError("La entrada debe ser un objeto JSON")
        output=ROLES[role][4](data)
        source=input_path.name
    path=save_report(role,output,source=source)
    return path


def dashboard(state):
    cards=[]
    for code,(icon,name,deliverable,required,_) in ROLES.items():
        item=state.get(code,{})
        status=item.get("estado","pendiente")
        detail=item.get("detalle", "Esperando datos para este puesto")
        missing=item.get("faltan",required)
        checklist="".join(f"<li>{html.escape(str(x))}</li>" for x in missing)
        report=f'<a href="informes_departamentos/{code}.html">Abrir informe</a>' if status.startswith("analizado") else ""
        cards.append(f'<article><h2>{icon} {html.escape(name)}</h2><p class="status">{html.escape(status.upper())}</p><p>{html.escape(deliverable)}</p><p>{html.escape(detail)}</p><ul>{checklist}</ul>{report}</article>')
    return """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mrfresh · Departamentos</title><style>body{font:16px system-ui;background:#0d1729;color:#e9f1ff;max-width:1300px;margin:40px auto;padding:0 20px}h1{color:#85e1db}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:15px}article{background:#172740;border:1px solid #354d6a;border-radius:12px;padding:18px}article h2{font-size:20px}.status{color:#efc874;font-weight:800}li{margin:6px 0}a{color:#85e1db}p{line-height:1.4}</style><h1>Mrfresh · Oficina de investigación</h1><p>Diez puestos con tareas y datos pendientes guardados. «Pendiente» no es una recomendación. Los informes se generan únicamente cuando se aportan datos suficientes, verificados y fechados.</p><div class="grid">"""+"".join(cards)+"""</div><p>Sin órdenes reales ni afiliación a las firmas citadas en los prompts. Los resultados numéricos no validan por sí solos una estrategia rentable.</p></html>"""


def main():
    parser=argparse.ArgumentParser(description="Oficina de investigación con diez puestos")
    parser.add_argument("--role",choices=ROLES,help="Puesto a ejecutar")
    parser.add_argument("--input",type=Path,help="CSV para técnico/patrones o JSON para los otros puestos")
    parser.add_argument("--symbol",help="Símbolo de Stooq para técnico o patrones")
    args=parser.parse_args()
    state=read_state()
    for code,(_,_,_,required,_) in ROLES.items():
        state.setdefault(code,{"estado":"pendiente","detalle":"Esperando datos para este puesto","faltan":required})
    if args.role:
        try:
            path=run_role(args.role,args.input,args.symbol)
            state[args.role]={"estado":"analizado parcial","detalle":f"Informe: {path.name}. Las ampliaciones siguen pendientes.",
                              "faltan":FOLLOWUPS[args.role],
                              "actualizado_utc":datetime.now(timezone.utc).isoformat()}
            print(f"Informe guardado: {path}")
        except (ValueError,OSError,KeyError) as exc:
            state[args.role]={"estado":"pendiente","detalle":str(exc),"faltan":ROLES[args.role][3]}
            print(f"{ROLES[args.role][1]} pendiente: {exc}")
    write_state(state)
    page=HERE/"oficina_departamentos.html"
    page.write_text(dashboard(state),encoding="utf-8")
    print(f"Oficina: {page}")
    return page


if __name__=="__main__":
    import webbrowser
    page=main()
    webbrowser.open(page.resolve().as_uri())
