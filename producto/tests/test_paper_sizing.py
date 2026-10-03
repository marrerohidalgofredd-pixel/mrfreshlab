import copy
import unittest
from decimal import Decimal
from paper_sizing import size


def scenario():
    stamp={'as_of_ms':100000,'source_ref':'TEST_ONLY, datos sintéticos'}
    return {'market':{**stamp,'instrument':'BINANCE:SPOT:BTCUSDT:1m:UTC','entry':'100','stop':'99',
                      'tick':'.01','min_qty':'.001','max_qty':'10','qty_step':'.001','min_notional':'1','max_notional':'1000'},
            'costs':{**stamp,'entry_fee':'.001','exit_fee':'.002','half_spread':'.001','slippage':'.001',
                     'entry_fixed_eur':'.01','exit_fixed_eur':'.01'},
            'fx':{**stamp,'unit':'EUR_PER_USDT','debit':'.93','credit':'.92'},
            'account':{'cash_eur':'50','reserved_loss_eur':'0','risk_request_eur':'1','equity_history_eur':['50']}}


class SizingTests(unittest.TestCase):
    def test_negative_epoch_is_rejected_even_within_ttl(self):
        for field in ('market', 'costs', 'fx'):
            s = scenario()
            for block in ('market', 'costs', 'fx'):
                s[block]['as_of_ms'] = 0
            s[field]['as_of_ms'] = -1
            self.assertEqual(size(s, 0)['decision'], 'BLOCKED')

    def test_partial_reservation_and_requested_risk_limit(self):
        s = scenario()
        s['account']['reserved_loss_eur'] = '4.9'
        r = size(s, 100001)
        self.assertEqual(r['decision'], 'FITS_EXPLICIT_SCENARIO')
        self.assertEqual(Decimal(r['risk_limit_eur']), Decimal('.1'))
        self.assertLessEqual(Decimal(r['modeled_loss_eur']), Decimal('.1'))
        s['account']['reserved_loss_eur'] = '0'
        s['account']['risk_request_eur'] = '.08'
        self.assertLessEqual(Decimal(size(s, 100001)['modeled_loss_eur']), Decimal('.08'))

    def test_profit_does_not_raise_original_cap(self):
        s = scenario()
        s['account'].update(cash_eur='250', equity_history_eur=['50', '250'])
        r = size(s, 100001)
        self.assertEqual(Decimal(r['per_trade_cap_eur']), Decimal('.5'))

    def test_fixed_costs_can_exhaust_budget(self):
        s = scenario()
        s['costs'].update(entry_fixed_eur='.25', exit_fixed_eur='.25')
        self.assertEqual(size(s, 100001)['decision'], 'BLOCKED')

    def test_costs_fx_and_rounding_reconcile_cash_and_loss(self):
        r=size(scenario(),100001)
        self.assertEqual(r['decision'],'FITS_EXPLICIT_SCENARIO')
        debit,credit,loss=map(Decimal,(r['cash_debit_eur'],r['stop_credit_eur'],r['modeled_loss_eur']))
        self.assertEqual(debit-credit,loss)
        self.assertLessEqual(loss,Decimal('.5'));self.assertLessEqual(debit,50)
        self.assertEqual(Decimal(r['quantity_btc'])%Decimal('.001'),0)
        self.assertFalse(r['execution_eligible']);self.assertFalse(r['assumptions_verified'])

    def test_each_missing_cost_is_blocked_instead_of_zero(self):
        for key in scenario()['costs']:
            s=scenario();del s['costs'][key]
            self.assertEqual(size(s,100001)['decision'],'BLOCKED',key)

    def test_unknown_fx_future_and_stale_inputs_block(self):
        for field in ('market','costs','fx'):
            for stamp in (-100000000,100002):
                s=scenario();s[field]['as_of_ms']=stamp
                self.assertEqual(size(s,100001)['decision'],'BLOCKED')
        for key,value in (('unit','USDT_PER_EUR'),('debit',0),('credit','1.1')):
            s=scenario();s['fx'][key]=value
            self.assertEqual(size(s,100001)['decision'],'BLOCKED')

    def test_loss_floor_latches_on_supplied_history_and_reservations_count(self):
        for history,reserved in ((['50','45','50'],'0'),(['50'],'5'),(['50','46'],'1')):
            s=scenario();s['account'].update(equity_history_eur=history,cash_eur=history[-1],reserved_loss_eur=reserved)
            self.assertEqual(size(s,100001)['decision'],'BLOCKED')

    def test_limits_cap_quantity_and_never_round_up(self):
        s=scenario();s['market']['max_qty']='.003'
        s['market']['min_notional']='0'
        self.assertEqual(Decimal(size(s,100001)['quantity_btc']),Decimal('.003'))
        s['market']['min_notional']='100'
        self.assertEqual(size(s,100001)['decision'],'BLOCKED')

    def test_invalid_numbers_and_zero_steps_block(self):
        for key,value in (('tick','0'),('qty_step','0'),('entry','NaN'),('stop',True),('max_qty','-1')):
            s=scenario();s['market'][key]=value
            self.assertEqual(size(s,100001)['decision'],'BLOCKED')

    def test_cost_and_fx_stress_cannot_increase_size(self):
        original=size(scenario(),100001)
        for block,key,value in (('costs','entry_fee','.01'),('costs','slippage','.02'),('fx','credit','.90'),('fx','debit','.96')):
            s=scenario();s[block][key]=value
            r=size(s,100001)
            self.assertLessEqual(Decimal(r['quantity_btc']),Decimal(original['quantity_btc']))

    def test_input_is_not_mutated_and_risk_scales_down_with_equity(self):
        s=scenario();s['account'].update(cash_eur='46',equity_history_eur=['50','46'])
        before=copy.deepcopy(s);r=size(s,100001)
        self.assertEqual(s,before)
        self.assertEqual(Decimal(r['per_trade_cap_eur']),Decimal('.46'))
