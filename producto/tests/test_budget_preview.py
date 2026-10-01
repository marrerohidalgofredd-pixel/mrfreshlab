import unittest
from decimal import Decimal
from budget_preview import preview

class BudgetTests(unittest.TestCase):
    def setUp(self):self.d=dict(cash='50',reserved_loss='0',risk_request='.25',entry='100',stop='98',fee='.001',slippage='.001',min_quantity='.001',quantity_step='.001',min_notional='1',exposure_fraction='1',equity_history=['50'])
    def test_costs_and_risk(self):
        r=preview(self.d);self.assertEqual(r['decision'],'FITS_HYPOTHESIS');q=Decimal(r['quantity']);self.assertLessEqual(Decimal(r['loss_at_modeled_stop_eur']),Decimal('.25'));self.assertGreater(Decimal(r['loss_at_modeled_stop_eur']),q*2);self.assertFalse(r['live_enabled'])
    def test_loss_boundary(self):
        r=preview({**self.d,'cash':'45','equity_history':['50','45']});self.assertEqual(r['decision'],'BLOCKED')
    def test_latch_with_recovery(self):self.assertEqual(preview({**self.d,'equity_history':['50','44','51']})['decision'],'BLOCKED')
    def test_gain_does_not_expand_budget(self):self.assertEqual(preview({**self.d,'equity_history':['50','100']})['remaining_risk_eur'],'5')
    def test_reserved_risk(self):self.assertEqual(preview({**self.d,'cash':'46','reserved_loss':'1','equity_history':['50','46']})['decision'],'BLOCKED')
    def test_remaining_caps_request(self):
        r=preview({**self.d,'cash':'45.10','equity_history':['50','45.10']});self.assertLessEqual(Decimal(r['loss_at_modeled_stop_eur']),Decimal('.10'))
    def test_minimum_not_rounded_up(self):self.assertEqual(preview({**self.d,'min_quantity':'1'})['decision'],'BLOCKED')
    def test_notional_minimum(self):self.assertEqual(preview({**self.d,'min_notional':'49'})['decision'],'BLOCKED')
    def test_cash_includes_entry_fee(self):
        r=preview({**self.d,'cash':'1','min_notional':'0'});self.assertLessEqual(Decimal(r['entry_cash_eur']),1)
    def test_invalid_numbers(self):
        for value in ('NaN','Infinity',True,'1e-99999',-1):
            with self.assertRaises(ValueError):preview({**self.d,'fee':value})
    def test_missing_cost(self):
        del self.d['fee']
        with self.assertRaises(ValueError):preview(self.d)
    def test_no_leverage_or_history_reset(self):
        for change in ({'exposure_fraction':'2'},{'equity_history':['49']},{'cash':'51'},{'stop':'101'},{'quantity_step':'0'}):
            with self.assertRaises(ValueError):preview({**self.d,**change})
