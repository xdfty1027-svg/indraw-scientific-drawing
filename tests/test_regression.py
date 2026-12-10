import json
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from openpyxl import Workbook

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from batch_drawing import records
from validate_structure import validate
from indraw_controller import convert
from task import execute
from export_files import render


class Regression(unittest.TestCase):
    def test_formats(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            for name,content in {
                'input.csv':'name,smiles\nethanol,CCO\n',
                'input.json':'[{"name":"ethanol","smiles":"CCO"}]',
                'input.smi':'CCO ethanol\n','input.txt':'CCO ethanol\n'
            }.items():
                p=d/name
                p.write_text(content,encoding='utf-8-sig')
                self.assertEqual(list(records(p)),[dict(smiles='CCO',name='ethanol')])
            for ext in ['mol','sdf']:
                src=ROOT/'examples'/('ethanol.mol' if ext=='mol' else 'formats/ethanol.sdf')
                self.assertEqual(next(records(src))['mol'].GetNumAtoms(),3)
            rows=list(records(ROOT/'examples/amino-demo.xlsx'))
            self.assertEqual([r['name'] for r in rows],['glycine','alanine'])

    def test_target(self):
        p=ROOT/'examples/v823/ethanol.mol'
        self.assertTrue(validate(p,'CCO','C2H6O',['[OX2H]'])['passed'])
        self.assertFalse(validate(p,'COC')['passed'])
        self.assertFalse(validate(p,'CCO',motifs=['C=O'])['passed'])

    def test_refuse_collision(self):
        p=ROOT/'examples/v823/ethanol.int'
        original=p.read_bytes()
        with self.assertRaises(ValueError):
            convert(p,p.parent,['int'])
        self.assertEqual(p.read_bytes(),original)

    def test_no_silent_style_loss(self):
        plan=json.loads((ROOT/'examples/task.json').read_text(encoding='utf-8-sig'))
        plan['style']='ACS'
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d)/'run'
            with self.assertRaises(ValueError):
                execute(plan,dest)
            self.assertFalse(dest.exists())

    def test_raster_dpi(self):
        for name,dpi in [('ethanol-600.png',600),('ethanol-1200.tiff',1200)]:
            with Image.open(ROOT/'examples/formats'/name) as im:
                self.assertAlmostEqual(im.info['dpi'][0],dpi,places=1)
                self.assertEqual(im.getpixel((0,0)),(255,255,255))


if __name__=='__main__':
    unittest.main()
