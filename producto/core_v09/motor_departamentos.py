"""Cálculos auditables para puestos de research; requiere datos aportados y fechados."""
from __future__ import annotations

import math
from collections import defaultdict
from datetime import date
from statistics import mean, pstdev


def number(data, key, *, minimum=None):
    value = data.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"Falta un número válido: {key}")
    if minimum is not None and value < minimum:
        raise ValueError(f"{key} debe ser al menos {minimum}")
    return float(value)


def dcf(data):
    """FCFF por márgenes y tasas explícitas; todos los valores son supuestos."""
    revenue = number(data, "ingresos_actuales", minimum=0.01)
    margin = number(data, "margen_operativo")
    tax = number(data, "tasa_impositiva")
    dep = number(data, "depreciacion_pct_ingresos", minimum=0)
    capex = number(data, "capex_pct_ingresos", minimum=0)
    nwc = number(data, "cambio_capital_trabajo_pct_ingresos")
    wacc = number(data, "wacc")
    terminal = number(data, "crecimiento_perpetuo")
    debt = number(data, "deuda", minimum=0)
    cash = number(data, "efectivo", minimum=0)
    shares = number(data, "acciones_en_circulacion", minimum=0.01)
    price = number(data, "precio_actual", minimum=0.01)
    growth = data.get("crecimientos_5_anos")
    if (not isinstance(growth, list) or len(growth) != 5
            or any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in growth)):
        raise ValueError("crecimientos_5_anos debe tener cinco tasas numéricas")
    if not (0 <= tax < 1 and -1 < margin < 1 and -1 < terminal < wacc < 1
            and all(-1 < g < 2 for g in growth)):
        raise ValueError("Supuestos incompatibles: revisar impuestos, márgenes, crecimiento y WACC > g")
    rows = []
    for year, g in enumerate(growth, start=1):
        revenue *= 1+g
        ebit = revenue*margin
        fcf = ebit*(1-tax) + revenue*(dep-capex-nwc)
        rows.append({"ano":year,"ingresos":round(revenue,2),"ebit":round(ebit,2),
                     "fcff":round(fcf,2),"fcff_exacto":fcf})
    if rows[-1]["fcff_exacto"] <= 0:
        raise ValueError("FCFF final no positivo; el método perpetuo simple no es aplicable")
    def value(discount, perpetual):
        if discount <= perpetual:
            return None
        pv = sum(r["fcff_exacto"] / (1+discount)**r["ano"] for r in rows)
        tv = rows[-1]["fcff_exacto"]*(1+perpetual)/(discount-perpetual)
        enterprise = pv + tv/(1+discount)**5
        return (enterprise-debt+cash)/shares
    fair = value(wacc,terminal)
    sensitivity = [{"wacc":round(w,4),"g":round(g,4),
                    "valor_por_accion":round(value(w,g),2) if value(w,g) is not None else None}
                   for w in (wacc-.01,wacc,wacc+.01)
                   for g in (terminal-.005,terminal,terminal+.005)]
    terminal_pv = (rows[-1]["fcff_exacto"]*(1+terminal)/(wacc-terminal))/(1+wacc)**5
    enterprise = sum(r["fcff_exacto"]/(1+wacc)**r["ano"] for r in rows)+terminal_pv
    return {"modelo":"FCFF cinco años + perpetuidad","valor_por_accion":round(fair,2),
            "precio":round(price,2),"margen_valoracion_pct":round((fair/price-1)*100,2),
            "peso_terminal_pct":round(terminal_pv/enterprise*100,2),
            "flujos":[{k:v for k,v in r.items() if k!="fcff_exacto"} for r in rows],
            "sensibilidad":sensitivity,
            "limite":"El valor depende de los supuestos; comparar con el precio no demuestra infravaloración."}


def risk(data):
    positions = data.get("posiciones")
    if not isinstance(positions,list) or len(positions)<2:
        raise ValueError("Se necesitan al menos dos posiciones")
    symbols = [p.get("simbolo") for p in positions]
    if any(not isinstance(s,str) or not s for s in symbols) or len(set(symbols))!=len(symbols):
        raise ValueError("Símbolos duplicados o ausentes")
    values = [number(p,"valor",minimum=0) for p in positions]
    total = sum(values)
    if total<=0:
        raise ValueError("Valor de cartera cero")
    weights = [v/total for v in values]
    sectors = defaultdict(float)
    regions = defaultdict(float)
    currencies = defaultdict(float)
    for p,w in zip(positions,weights):
        for key,target in (("sector",sectors),("region",regions),("moneda",currencies)):
            if not p.get(key):
                raise ValueError(f"Falta {key} para {p['simbolo']}")
            target[p[key]] += w
    series = [p.get("retornos_diarios") for p in positions]
    if any(not isinstance(s,list) or len(s)<250 for s in series):
        raise ValueError("Cada posición necesita 250 retornos diarios alineados por fecha")
    n = len(series[0])
    dates=data.get("fechas")
    if (not isinstance(dates,list) or len(dates)!=n
            or any(not isinstance(d,str) for d in dates) or dates!=sorted(set(dates))):
        raise ValueError("Faltan fechas diarias únicas y ordenadas para alinear los retornos")
    try:
        for day in dates:
            date.fromisoformat(day)
    except ValueError as exc:
        raise ValueError("Las fechas de los retornos deben tener formato AAAA-MM-DD") from exc
    if any(len(s)!=n or any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<=-1 for x in s) for s in series):
        raise ValueError("Retornos diarios inválidos o desalineados")
    portfolio = [sum(w*series[j][i] for j,w in enumerate(weights)) for i in range(n)]
    equity=peak=1.0
    worst=0.0
    for ret in portfolio:
        equity *= 1+ret
        peak=max(peak,equity)
        worst=min(worst,equity/peak-1)
    correlations = []
    for i,a in enumerate(series):
        row=[]
        for b in series:
            sa,sb=pstdev(a),pstdev(b)
            row.append(round(mean((x-mean(a))*(y-mean(b)) for x,y in zip(a,b))/(sa*sb),3) if sa*sb else None)
        correlations.append(row)
    scenarios = {}
    for name,shocks in data.get("escenarios",{}).items():
        if set(shocks)!=set(symbols):
            raise ValueError(f"Escenario {name}: faltan símbolos")
        scenarios[name]=round(sum(w*number(shocks,s) for w,s in zip(weights,symbols))*100,2)
    sorted_daily=sorted(portfolio)
    return {"total":round(total,2),"pesos":dict(zip(symbols,[round(w*100,2) for w in weights])),
            "sector_pct":{k:round(v*100,2) for k,v in sectors.items()},
            "region_pct":{k:round(v*100,2) for k,v in regions.items()},
            "moneda_pct":{k:round(v*100,2) for k,v in currencies.items()},
            "concentracion_hhi":round(sum(w*w for w in weights),4),
            "correlaciones":{"simbolos":symbols,"matriz":correlations},
            "caida_maxima_historica_pct":round(worst*100,2),
            "percentil_5_retorno_diario_pct":round(sorted_daily[int(.05*(n-1))]*100,2),
            "estreses_pct":scenarios,
            "limite":"Retornos alineados y sobrevivencia condicionan el cálculo. El percentil histórico no es una probabilidad futura."}


def seasonality(bars):
    """Describe muestras históricas; no llama edge a una media positiva."""
    if len(bars)<500:
        raise ValueError("La estacionalidad necesita al menos 500 sesiones diarias")
    months=defaultdict(list)
    weekdays=defaultdict(list)
    closes=[b["close"] for b in bars]
    for previous,current in zip(bars,bars[1:]):
        weekdays[current["date"].strftime("%A")].append(current["close"]/previous["close"]-1)
    month_closes={}
    for bar in bars:
        key=(bar["date"].year,bar["date"].month)
        month_closes[key]=bar["close"]
    month_keys=list(month_closes)
    # El último mes puede estar incompleto: no se usa como patrón histórico.
    for prev,current in zip(month_keys[:-2],month_keys[1:-1]):
        months[current[1]].append(month_closes[current]/month_closes[prev]-1)
    def describe(groups):
        return {str(k):{"muestras":len(v),"media_pct":round(mean(v)*100,2),
                        "positivas_pct":round(sum(x>0 for x in v)/len(v)*100,1)}
                for k,v in sorted(groups.items()) if v}
    return {"meses":describe(months),"dias_semana":describe(weekdays),
            "limite":"Múltiples comparaciones y pocos años producen falsos patrones. No hay edge validado fuera de muestra. Eventos, insiders, opciones y rotación requieren fuentes separadas."}


def screener(data):
    companies=data.get("empresas")
    if not isinstance(companies,list) or len(companies)<10:
        raise ValueError("El screener necesita al menos diez empresas comparables")
    results=[]
    for company in companies:
        ticker=company.get("ticker")
        revenue=company.get("ingresos_5_anos")
        if not ticker or not isinstance(revenue,list) or len(revenue)!=5 or any(not isinstance(x,(int,float)) or x<=0 for x in revenue):
            raise ValueError("Falta ticker o serie de ingresos de cinco años")
        pe=number(company,"pe",minimum=0)
        sector_pe=number(company,"pe_sector",minimum=.01)
        debt=number(company,"deuda_patrimonio",minimum=0)
        payout=number(company,"payout_pct",minimum=0)
        growth=(revenue[-1]/revenue[0])**.25-1
        score=sum((pe<sector_pe, growth>.05, debt<1, payout<80))
        results.append({"ticker":ticker,"crecimiento_anual_ingresos_pct":round(growth*100,2),
                        "pe":pe,"pe_sector":sector_pe,"deuda_patrimonio":debt,
                        "payout_pct":payout,"puntaje_filtros_0_4":score})
    results.sort(key=lambda r:(-r["puntaje_filtros_0_4"],-r["crecimiento_anual_ingresos_pct"],r["ticker"]))
    return {"top_10":results[:10],"universo":len(results),
            "limite":"Ranking mecánico solo del universo aportado, no las diez mejores acciones del mercado. Moat, objetivos de precio y riesgos cualitativos requieren evidencia aparte."}


def earnings(data):
    quarters=data.get("ultimos_4_trimestres")
    if not isinstance(quarters,list) or len(quarters)!=4:
        raise ValueError("Se requieren los cuatro trimestres con resultados y consenso")
    rows=[]
    for q in quarters:
        period=q.get("periodo")
        eps=number(q,"eps_real")
        consensus=number(q,"eps_consenso")
        revenues=number(q,"ingresos_reales",minimum=0)
        rev_consensus=number(q,"ingresos_consenso",minimum=.01)
        rows.append({"periodo":period,"sorpresa_eps_pct":round((eps/abs(consensus)-1)*100,2) if consensus>0 else None,
                     "sorpresa_ingresos_pct":round((revenues/rev_consensus-1)*100,2),
                     "reaccion_precio_pct":q.get("reaccion_precio_pct")})
    next_est=data.get("proximo_consenso")
    if not isinstance(next_est,dict) or not next_est.get("fecha"):
        raise ValueError("Falta fecha y consenso del próximo reporte")
    return {"ultimos":rows,"proximo":{"fecha":next_est["fecha"],
            "eps":number(next_est,"eps"),"ingresos":number(next_est,"ingresos",minimum=0)},
            "movimiento_implicito_pct":data.get("movimiento_implicito_pct"),
            "decision":"esperar o investigar más; no hay ventaja demostrada por cuatro sorpresas",
            "limite":"El movimiento implícito exige datos de opciones fechados; guía, segmentos y transcripciones requieren fuentes separadas."}


def dividends(data):
    capital=number(data,"capital",minimum=.01)
    companies=data.get("empresas")
    if not isinstance(companies,list) or not 15<=len(companies)<=20:
        raise ValueError("La cartera de dividendos necesita entre 15 y 20 empresas")
    rows=[]
    for c in companies:
        weight=number(c,"peso_pct",minimum=0)
        yield_pct=number(c,"rendimiento_pct",minimum=0)
        payout=number(c,"payout_pct",minimum=0)
        years=number(c,"anos_crecimiento",minimum=0)
        growth=number(c,"crecimiento_estimado_pct")
        if not c.get("ticker") or not c.get("sector"):
            raise ValueError("Falta ticker o sector")
        invested=capital*weight/100
        annual=invested*yield_pct/100
        score=max(1,min(10,round(10 - max(0,payout-60)/15 + min(years,20)/10)))
        rows.append({"ticker":c["ticker"],"sector":c["sector"],"peso_pct":weight,
                     "rendimiento_pct":yield_pct,"payout_pct":payout,"anos_crecimiento":years,
                     "puntaje_heuristico_1_10":score,"ingreso_anual_bruto":round(annual,2),
                     "crecimiento_supuesto_pct":growth})
    if abs(sum(r["peso_pct"] for r in rows)-100)>0.01:
        raise ValueError("Los pesos deben sumar 100 %")
    yearly=sum(r["ingreso_anual_bruto"] for r in rows)
    reinvested=capital
    projections=[]
    average_growth=sum(r["peso_pct"]*r["crecimiento_supuesto_pct"] for r in rows)/10000
    starting_yield=yearly/capital
    for year in range(1,11):
        income=reinvested*starting_yield*(1+average_growth)**(year-1)
        reinvested+=income
        projections.append({"ano":year,"ingreso_bruto_ilustrativo":round(income,2),
                            "capital_teorico_con_drip":round(reinvested,2)})
    return {"posiciones":rows,"ingreso_anual_bruto":round(yearly,2),
            "equivalente_mensual_bruto":round(yearly/12,2),"proyeccion_drip":projections,
            "limite":"Puntaje heurístico, no seguridad real. Rendimientos y crecimiento son supuestos; DRIP ignora precio, recortes, comisiones e impuestos. Ingreso mensual es promedio, no calendario de pagos."}


def competitive(data):
    peers=data.get("competidores")
    if not isinstance(peers,list) or not 5<=len(peers)<=7:
        raise ValueError("Se requieren entre cinco y siete competidores del mismo sector")
    rows=[]
    for p in peers:
        revenue=number(p,"ingresos",minimum=.01)
        rows.append({"ticker":p.get("ticker"),"capitalizacion":number(p,"capitalizacion",minimum=0),
                     "ingresos":revenue,"margen_pct":number(p,"margen_pct"),
                     "gasto_id_pct_ingresos":round(number(p,"gasto_id",minimum=0)/revenue*100,2),
                     "evidencia_ventaja":p.get("evidencia_ventaja") or "Sin evidencia documentada"})
    return {"sector":data.get("sector"),"comparacion":rows,
            "eleccion":None,"limite":"No se elige ganadora sin cuotas comparables de tres años, asignación de capital y evidencia verificable del foso competitivo."}


def portfolio(data):
    profile=data.get("perfil")
    positions=data.get("asignacion_propuesta")
    if not isinstance(profile,dict) or any(k not in profile for k in ("horizonte_anos","tolerancia_perdida_pct","moneda","tipo_cuenta")):
        raise ValueError("Falta horizonte, tolerancia de pérdidas, moneda o tipo de cuenta")
    if not isinstance(positions,list) or not positions:
        raise ValueError("Se necesita una asignación propuesta con activos y pesos")
    rows=[]
    for p in positions:
        if not p.get("ticker") or not p.get("categoria"):
            raise ValueError("Falta ticker o categoría")
        rows.append({"ticker":p["ticker"],"categoria":p["categoria"],
                     "peso_pct":number(p,"peso_pct",minimum=0),"rol":p.get("rol","sin definir")})
    if abs(sum(p["peso_pct"] for p in rows)-100)>.01:
        raise ValueError("Los pesos deben sumar 100 %")
    return {"perfil":profile,"objetivos":rows,"regla_rebalanceo":"revisar semestralmente o si un peso se desvía 5 puntos porcentuales",
            "autorizado_para_compra":False,
            "limite":"Propuesta aportada, no cartera recomendada. Retornos, drawdowns, impuestos y ETF específicos requieren datos históricos, jurisdicción y evaluación del perfil."}


def macro(data):
    indicators=data.get("indicadores")
    if not isinstance(indicators,list) or not indicators:
        raise ValueError("Aporta indicadores macro con fecha, fuente, unidad y valor")
    rows=[]
    for item in indicators:
        if any(not item.get(k) for k in ("nombre","fecha","fuente","unidad")):
            raise ValueError("Cada indicador requiere nombre, fecha, fuente y unidad")
        rows.append({"nombre":item["nombre"],"fecha":item["fecha"],
                     "fuente":item["fuente"],"unidad":item["unidad"],
                     "valor":number(item,"valor")})
    return {"indicadores":rows,"escenarios":data.get("escenarios",[]),
            "ajuste_cartera":None,
            "limite":"Sin cartera, sensibilidades estimadas y datos comparables no se recomiendan rotaciones ni se predice la Fed. Las series macro pueden revisarse después de publicarse."}
