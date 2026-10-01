"""Hypothetical EUR spot sizing. No orders, broker data or account mutation."""
from decimal import Decimal,InvalidOperation,ROUND_FLOOR,localcontext

def number(value,name):
    if isinstance(value,bool) or not isinstance(value,(str,int,float)):raise ValueError('Número inválido: '+name)
    try:n=Decimal(str(value))
    except InvalidOperation:raise ValueError('Número inválido: '+name)
    if not n.is_finite() or abs(n)>Decimal('1000000000') or (n and n.adjusted() < -12):raise ValueError('Número fuera de rango: '+name)
    return n

def preview(data):
    if not isinstance(data,dict):raise ValueError('Escenario inválido')
    keys=('cash','reserved_loss','risk_request','entry','stop','fee','slippage','min_quantity','quantity_step','min_notional','exposure_fraction')
    if any(k not in data for k in keys):raise ValueError('Faltan costes, límites o especificaciones; no se asumen cero')
    v={k:number(data[k],k) for k in keys};history=data.get('equity_history')
    if not isinstance(history,list) or not 1<=len(history)<=1000:raise ValueError('Historial hipotético requerido (1–1000 puntos)')
    curve=[number(x,'equity') for x in history]
    if curve[0]!=50 or any(x<0 for x in curve):raise ValueError('El escenario comienza en 50 EUR y no admite equity negativa')
    if any(v[k]<0 for k in keys):raise ValueError('No se admiten cantidades negativas')
    if not 0<v['stop']<v['entry'] or not 0<v['exposure_fraction']<=1:raise ValueError('Compra spot: 0 < stop < entrada y exposición entre 0 y 1')
    if not 0<=v['fee']<1 or not 0<=v['slippage']<1 or v['quantity_step']<=0 or v['risk_request']<=0:raise ValueError('Costes, paso o riesgo inválidos')
    equity=curve[-1]
    if v['cash']>equity:raise ValueError('Efectivo no puede exceder equity en este modelo spot sin deuda')
    result={'mode':'HYPOTHETICAL_ONLY','initial_eur':'50','total_loss_limit_eur':'5','capital_floor_eur':'45','live_enabled':False,'decision':'BLOCKED','quantity':'0',
      'note':'Hipótesis manuales, no cotizaciones ni condiciones verificadas de un proveedor. Equity neta de liquidación; reserva = pérdida adicional de posiciones existentes hasta sus stops. No garantiza pérdida máxima por gaps/fallos. No conectado al ejecutor. El bloqueo solo aplica al historial suministrado, no persiste entre escenarios independientes.'}
    if any(x<=45 for x in curve):return {**result,'reason':'Límite total alcanzado en el historial: no se reanuda aunque el saldo se recupere.'}
    with localcontext() as ctx:
        ctx.prec=40
        remaining=Decimal(5)-max(Decimal(0),Decimal(50)-equity)-v['reserved_loss']
        result['remaining_risk_eur']=str(max(Decimal(0),remaining))
        if remaining<=0:return {**result,'reason':'Pérdida y riesgo ya reservado agotan los 5 EUR.'}
        entry_fill=v['entry']*(1+v['slippage']);exit_fill=v['stop']*(1-v['slippage'])
        debit_per_unit=entry_fill*(1+v['fee']);stop_net=exit_fill*(1-v['fee']);loss_per_unit=debit_per_unit-stop_net
        per_trade=min(Decimal(50),equity)*Decimal('.01')
        result.update(per_trade_limit_eur=str(per_trade),risk_basis='1% of min(initial equity, current equity)',request_capped=v['risk_request']>min(per_trade,remaining))
        risk=min(v['risk_request'],remaining,per_trade);capital=min(v['cash'],equity*v['exposure_fraction'])
        raw=min(risk/loss_per_unit,capital/debit_per_unit)
        qty=(raw/v['quantity_step']).to_integral_value(rounding=ROUND_FLOOR)*v['quantity_step']
        if qty<=0 or qty<v['min_quantity'] or qty*entry_fill<v['min_notional']:return {**result,'reason':'El tamaño compatible con el riesgo/capital no alcanza los mínimos. No se redondea hacia arriba.'}
        debit=qty*debit_per_unit;loss=qty*loss_per_unit
        if loss>risk or debit>capital:raise ValueError('Inconsistencia de redondeo; operación bloqueada')
        return {**result,'decision':'FITS_HYPOTHESIS','reason':'Cabe en estas hipótesis; no es una aprobación de inversión ni de estrategia.','quantity':str(qty),'entry_cash_eur':str(debit),'loss_at_modeled_stop_eur':str(loss),'risk_used_limit_eur':str(risk),'entry_fee_eur':str(qty*entry_fill*v['fee']),'exit_fee_eur':str(qty*exit_fill*v['fee'])}
