import copy
import unittest
from decimal import Decimal
from public_quotes import normalize,liquidate


def rows():
    return [{'symbol':'BTCUSDT','bidPrice':'100','askPrice':'101','bidQty':'2','askQty':'3'},
            {'symbol':'EURUSDT','bidPrice':'1.1','askPrice':'1.2','bidQty':'100','askQty':'100'}]


class QuoteTests(unittest.TestCase):
    def setUp(self):
        self.quote=normalize(rows(),1000,1100)
        self.position={'instrument':'BINANCE:SPOT:BTCUSDT:1m:UTC','quantity_btc':'.1','cost_basis_eur':'10'}
        self.costs={'exit_fee':'.01','slippage':'0','exit_fixed_eur':'.05','as_of_ms':1000,'source_ref':'TEST_ONLY'}

    def test_direction_and_net_liquidation(self):
        self.assertGreater(Decimal(self.quote['fx_indicative']['debit']),Decimal(self.quote['fx_indicative']['credit']))
        r=liquidate(self.position,self.quote,self.costs,1200)
        self.assertEqual(r['status'],'INDICATIVE')
        self.assertEqual(Decimal(r['liquidation_eur']),Decimal('8.2'))
        self.assertEqual(Decimal(r['unrealized_pnl_eur']),Decimal('-1.8'))
        self.assertFalse(r['execution_eligible']);self.assertIsNone(r['provider_quote_time'])

    def test_bad_book_and_duplicate_rejected(self):
        for key,value in [('bidPrice','102'),('bidPrice','NaN'),('bidQty','0'),('askPrice',True)]:
            data=rows();data[0][key]=value
            with self.assertRaises(ValueError):normalize(data,1000,1100)
        with self.assertRaises(ValueError):normalize([rows()[0],rows()[0]],1000,1100)

    def test_stale_future_and_slow_observations(self):
        for now in (999,6001):self.assertEqual(liquidate(self.position,self.quote,self.costs,now)['status'],'BLOCKED')
        with self.assertRaises(ValueError):normalize(rows(),1000,6001)

    def test_missing_costs_never_default_to_zero(self):
        for key in self.costs:
            costs=dict(self.costs);del costs[key]
            self.assertEqual(liquidate(self.position,self.quote,costs,1200)['status'],'BLOCKED')

    def test_insufficient_depth_both_legs(self):
        for symbol in ('BTCUSDT','EURUSDT'):
            quote=copy.deepcopy(self.quote)
            quote['quotes'][symbol]['bidQty' if symbol=='BTCUSDT' else 'askQty']='.01'
            self.assertEqual(liquidate(self.position,quote,self.costs,1200)['status'],'BLOCKED')

    def test_tampered_derived_fx_is_not_used(self):
        self.quote['fx_indicative']['credit']='999999'
        self.assertEqual(Decimal(liquidate(self.position,self.quote,self.costs,1200)['liquidation_eur']),Decimal('8.2'))
