import unittest
from decimal import Decimal
from budget_preview import preview

class PercentTests(unittest.TestCase):
    def setUp(self):self.d=dict(cash='50',reserved_loss='0',risk_request='5',entry='100',stop='98',fee='.001',slippage='.001',min_quantity='.001',quantity_step='.001',min_notional='1',exposure_fraction='1',equity_history=['50'])
    def test_large_request_capped(self):
        r=preview(self.d);self.assertEqual(Decimal(r['per_trade_limit_eur']),Decimal('.5'));self.assertTrue(r['request_capped']);self.assertLessEqual(Decimal(r['loss_at_modeled_stop_eur']),Decimal('.5'))
    def test_capital_loss_reduces_limit(self):
        r=preview({**self.d,'cash':'47','equity_history':['50','47']});self.assertEqual(Decimal(r['risk_used_limit_eur']),Decimal('.47'))
    def test_profit_does_not_raise_limit(self):
        r=preview({**self.d,'equity_history':['50','60']});self.assertEqual(Decimal(r['risk_used_limit_eur']),Decimal('.50'))
    def test_aggregate_remaining_wins(self):
        r=preview({**self.d,'cash':'46','equity_history':['50','46'],'reserved_loss':'.9'});self.assertEqual(Decimal(r['risk_used_limit_eur']),Decimal('.1'))
    def test_smaller_request_preserved(self):
        r=preview({**self.d,'risk_request':'.1'});self.assertFalse(r['request_capped']);self.assertEqual(Decimal(r['risk_used_limit_eur']),Decimal('.1'))
