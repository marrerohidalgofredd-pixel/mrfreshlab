import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from coordinador import cycle


class CoordinatorTests(unittest.TestCase):
    def test_missing_then_available_then_invalid_preserves_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            state, events=cycle(root,today=date(2026,9,28))
            self.assertEqual(len(state),10)
            self.assertTrue(all(v['estado']=='pendiente' for v in state.values()))
            data={'metadatos':{'fuente':'fixture de prueba','fecha_datos':'2026-09-25'},
                  'datos':{'indicadores':[{'nombre':'fixture','fecha':'2026-09-25','fuente':'fixture',
                                          'unidad':'puntos','valor':1}]}}
            path=root/'entradas'/'macro.json'
            path.write_text(json.dumps(data))
            state,events=cycle(root,today=date(2026,9,28))
            self.assertEqual(state['macro']['estado'],'analizado parcial')
            report=root/'informes_departamentos'/'macro.html'
            before=report.read_bytes()
            state,events=cycle(root,today=date(2026,9,28))
            self.assertEqual(events,[])
            path.write_text('{invalid')
            state,events=cycle(root,today=date(2026,9,28))
            self.assertEqual(state['macro']['estado'],'pendiente')
            self.assertEqual(report.read_bytes(),before)
            self.assertNotIn('href="informes_departamentos/macro.html"', (root/'oficina_departamentos.html').read_text())

    def test_future_metadata_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'entradas').mkdir()
            path=root/'entradas'/'macro.json'
            path.write_text(json.dumps({'metadatos':{'fuente':'fixture','fecha_datos':'2030-01-01'},'datos':{}}))
            state,_=cycle(root,today=date(2026,9,28))
            self.assertIn('futuro',state['macro']['detalle'])
            self.assertFalse((root/'informes_departamentos'/'macro.html').exists())

if __name__=='__main__':
    unittest.main()
