"""Versioned, explicit-assumption BTC spot sizing for PAPER. No orders or network."""
from decimal import Decimal, DecimalException, ROUND_FLOOR, ROUND_CEILING, localcontext
from budget_preview import number

MODEL = 'btc-spot-eur-costs-1'


def size(data, now):
    result = {'model_version': MODEL, 'mode': 'PAPER_SCENARIO_ONLY', 'decision': 'BLOCKED',
              'quantity_btc': '0', 'execution_eligible': False, 'live_orders_enabled': False,
              'assumptions_verified': False,
              'note': 'Supuestos suministrados, no condiciones verificadas de cuenta. Sin apalancamiento. '
                      'La pérdida modelada no garantiza el resultado de un stop ante gaps o fallos. '
                      'No conectado al ejecutor ni a un registro persistente de riesgo.'}
    try:
        if not isinstance(data, dict) or type(now) is not int or now < 0:
            raise ValueError('Escenario u hora inválidos')
        market, costs, fx, account = (data[k] for k in ('market', 'costs', 'fx', 'account'))
        evidence = {}
        for name, block, ttl in (('market', market, 90000), ('fx', fx, 90000), ('costs', costs, 86400000)):
            if not isinstance(block, dict): raise ValueError('Bloque inválido: ' + name)
            stamp = block['as_of_ms']
            if type(stamp) is not int or stamp < 0 or not 0 <= now - stamp <= ttl:
                raise ValueError('Supuesto caducado o futuro: ' + name)
            ref = block['source_ref']
            if not isinstance(ref, str) or not ref.strip() or len(ref) > 500:
                raise ValueError('Procedencia requerida: ' + name)
            evidence[name] = {'as_of_ms': stamp, 'source_ref': ref}
        if market['instrument'] != 'BINANCE:SPOT:BTCUSDT:1m:UTC':
            raise ValueError('Instrumento no compatible')
        if fx['unit'] != 'EUR_PER_USDT': raise ValueError('Unidad FX requerida: EUR_PER_USDT')
        def values(block, names):
            out = {k: number(block[k], k) for k in names.split()}
            if any(v < 0 for v in out.values()): raise ValueError('Valores negativos')
            return out
        m = values(market, 'entry stop tick min_qty max_qty qty_step min_notional max_notional')
        c = values(costs, 'entry_fee exit_fee half_spread slippage entry_fixed_eur exit_fixed_eur')
        f = values(fx, 'debit credit')
        a = values(account, 'cash_eur reserved_loss_eur risk_request_eur')
        history = account['equity_history_eur']
        if not isinstance(history, list) or not 1 <= len(history) <= 1000:
            raise ValueError('Historial de equity requerido')
        curve = [number(v, 'equity') for v in history]
        if curve[0] != 50 or any(v < 0 for v in curve): raise ValueError('Capital inicial requerido: 50 EUR')
        if any(v <= 45 for v in curve): raise ValueError('Límite total de 5 EUR alcanzado en el historial')
        equity = curve[-1]
        if a['cash_eur'] > equity: raise ValueError('Efectivo superior a equity')
        if not 0 < m['stop'] < m['entry'] or min(m['tick'], m['qty_step'], m['max_qty'], m['max_notional']) <= 0:
            raise ValueError('Precios, pasos o máximos inválidos')
        if m['min_qty'] > m['max_qty'] or m['min_notional'] > m['max_notional']:
            raise ValueError('Límites contradictorios')
        if not 0 < f['credit'] <= f['debit']: raise ValueError('FX requiere 0 < crédito <= débito')
        if max(c['entry_fee'], c['exit_fee']) >= 1 or c['half_spread'] + c['slippage'] >= 1:
            raise ValueError('Costes fuera de rango')
        if a['risk_request_eur'] <= 0: raise ValueError('Riesgo solicitado debe ser positivo')
        with localcontext() as ctx:
            ctx.prec = 50
            remaining = Decimal(5) - max(Decimal(0), Decimal(50) - equity) - a['reserved_loss_eur']
            cap = min(Decimal(50), equity) * Decimal('.01')
            risk = min(cap, remaining, a['risk_request_eur'])
            fixed = c['entry_fixed_eur'] + c['exit_fixed_eur']
            if risk <= fixed: raise ValueError('Costes fijos o riesgo reservado agotan el límite')
            adverse = c['half_spread'] + c['slippage']
            entry = ((m['entry'] * (1 + adverse) / m['tick']).to_integral_value(rounding=ROUND_CEILING) * m['tick'])
            stop = ((m['stop'] * (1 - adverse) / m['tick']).to_integral_value(rounding=ROUND_FLOOR) * m['tick'])
            if stop <= 0: raise ValueError('Stop redondeado no positivo')
            debit = entry * (1 + c['entry_fee']) * f['debit']
            credit = stop * (1 - c['exit_fee']) * f['credit']
            loss = debit - credit
            if loss <= 0: raise ValueError('Pérdida no positiva tras cálculo decimal')
            cash = a['cash_eur'] - c['entry_fixed_eur']
            if cash <= 0: raise ValueError('Sin efectivo tras costes fijos')
            raw = min((risk - fixed) / loss, cash / debit, m['max_qty'], m['max_notional'] / entry)
            qty = (raw / m['qty_step']).to_integral_value(rounding=ROUND_FLOOR) * m['qty_step']
            # Both legs must fit explicit limits; never round upward to reach a minimum.
            if qty <= 0 or qty < m['min_qty'] or qty * stop < m['min_notional']:
                raise ValueError('Tamaño seguro inferior a mínimos de entrada/salida')
            modeled_loss = qty * loss + fixed
            cash_debit = qty * debit + c['entry_fixed_eur']
            if modeled_loss > risk or cash_debit > a['cash_eur']:
                raise ValueError('Inconsistencia de redondeo')
            return {**result, 'decision': 'FITS_EXPLICIT_SCENARIO', 'reason': 'Cabe solo en los supuestos indicados',
                    'evidence': evidence, 'quantity_btc': str(qty), 'entry_fill_usdt': str(entry),
                    'stop_fill_usdt': str(stop), 'cash_debit_eur': str(cash_debit),
                    'stop_credit_eur': str(qty * credit - c['exit_fixed_eur']),
                    'modeled_loss_eur': str(modeled_loss), 'risk_limit_eur': str(risk),
                    'per_trade_cap_eur': str(cap), 'remaining_total_risk_eur': str(remaining)}
    except (KeyError, TypeError, ValueError, DecimalException) as exc:
        return {**result, 'reason': 'Dato ausente: ' + str(exc) if isinstance(exc, KeyError) else str(exc)}
