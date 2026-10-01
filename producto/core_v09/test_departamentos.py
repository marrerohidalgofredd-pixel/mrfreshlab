"""Pruebas de cálculos y de la distinción entre pendiente y analizado."""
import tempfile
import unittest
import threading
from datetime import date, timedelta
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

import oficina_departamentos as office
from app import Simulation, demo_candles, make_handler
from motor_departamentos import dcf, dividends, risk, seasonality


class DepartmentTests(unittest.TestCase):
    def test_dcf_with_constant_cash_flow_and_invalid_terminal(self):
        data={"ingresos_actuales":1000,"margen_operativo":.1,"tasa_impositiva":0,
              "depreciacion_pct_ingresos":0,"capex_pct_ingresos":0,
              "cambio_capital_trabajo_pct_ingresos":0,"wacc":.1,
              "crecimiento_perpetuo":0,"deuda":0,"efectivo":0,
              "acciones_en_circulacion":10,"precio_actual":100,
              "crecimientos_5_anos":[0]*5}
        self.assertAlmostEqual(dcf(data)["valor_por_accion"],100)
        data["crecimiento_perpetuo"]=.1
        with self.assertRaisesRegex(ValueError,"WACC"):
            dcf(data)

    def test_risk_uses_aligned_returns_and_requires_dates(self):
        dates=[(date(2025,1,1)+timedelta(days=i)).isoformat() for i in range(250)]
        positions=[{"simbolo":s,"valor":100,"sector":sect,"region":"US","moneda":"USD",
                    "retornos_diarios":returns} for s,sect,returns in
                   (("A","tech",[.01]*250),("B","health",[-.01]*250))]
        data={"posiciones":positions,"fechas":dates}
        result=risk(data)
        self.assertEqual(result["concentracion_hhi"],.5)
        self.assertEqual(result["caida_maxima_historica_pct"],0)
        del data["fechas"]
        with self.assertRaisesRegex(ValueError,"fechas"):
            risk(data)

    def test_dividend_weights_and_income(self):
        data={"capital":10000,"empresas":[{"ticker":str(i),"sector":"test","peso_pct":100/20,
              "rendimiento_pct":4,"payout_pct":50,"anos_crecimiento":5,
              "crecimiento_estimado_pct":0} for i in range(20)]}
        result=dividends(data)
        self.assertAlmostEqual(result["ingreso_anual_bruto"],400)
        data["empresas"][0]["peso_pct"]=1
        with self.assertRaisesRegex(ValueError,"100"):
            dividends(data)

    def test_seasonality_rejects_too_small_sample(self):
        with self.assertRaisesRegex(ValueError,"500"):
            seasonality([{"close":100,"date":date(2025,1,1)}]*100)

    def test_missing_role_data_is_recorded_without_inventing_a_report(self):
        with tempfile.TemporaryDirectory() as temp:
            old_state,old_reports=office.STATE,office.REPORTS
            try:
                office.STATE=Path(temp)/"estado.json"
                office.REPORTS=Path(temp)/"informes"
                with self.assertRaisesRegex(ValueError,"Falta archivo"):
                    office.run_role("dcf")
                self.assertFalse(office.REPORTS.exists())
                html=office.dashboard({"dcf":{"estado":"pendiente","detalle":"Falta archivo","faltan":["ingresos"]}})
                self.assertIn("Falta archivo",html)
                self.assertNotIn("informes_departamentos/dcf.html",html)
            finally:
                office.STATE,office.REPORTS=old_state,old_reports

    def test_department_dashboard_is_available_from_the_trading_floor(self):
        sim=Simulation(demo_candles(80),"DEMO")
        server=ThreadingHTTPServer(("127.0.0.1",0),make_handler(sim))
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            with urlopen(f"http://127.0.0.1:{server.server_port}/departamentos") as response:
                page=response.read().decode("utf-8")
            self.assertIn("Oficina de investigación",page)
            self.assertIn("Valoración DCF",page)
            self.assertIn("Impacto macro",page)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__=="__main__":
    unittest.main()
