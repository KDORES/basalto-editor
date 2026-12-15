"""Regressão sem internet. Rodar com o Python instalado neste projeto."""
from basalto import *
import unittest

class EditorTest(unittest.TestCase):
    def test_edl(self):
        self.assertEqual(select_ranges('0:3,5:7',10),[(0,3),(5,7)])
        for invalid in ['0:400','4:3','-1:2','NaN:3']:
            with self.assertRaises(ValueError): select_ranges(invalid,12)
        self.assertEqual(remap([(1,2,'oi'),(3,4,'fora'),(5,6,'fim')],[(1,3),(5,8)]),
                         [(0,1,'oi'),(2,3,'fim')])
    def test_texto(self):
        self.assertEqual(clock(63.29),'00:01:03,290')
        with tempfile.TemporaryDirectory() as folder:
            f=Path(folder)/'ação 01.srt'
            f.write_text('1\n00:00:01,000 --> 00:00:03,000\nOlá, mundo!\n',encoding='utf-8')
            self.assertEqual(read_srt(f),[(1,3,'Olá, mundo!')])
            f.write_text('sem tempo',encoding='utf-8')
            with self.assertRaises(ValueError): read_srt(f)
    def test_preto(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'amostra preta.mp4'
            ff('-f','lavfi','-i','color=black:s=320x240:r=30:d=2','-c:v','libx264',path)
            self.assertFalse(validate(path,(320,240),2,False))
            self.assertTrue(json.loads(path.with_suffix('.json').read_text(encoding='utf-8'))['trechos_pretos'])
    def test_arquivo(self):
        dur,sound,_,_=inspect(ROOT/'paisagem.mp4')
        self.assertAlmostEqual(dur,12,delta=.1)
        self.assertTrue(sound)
        with self.assertRaises(ValueError): inspect(ROOT/'inexistente.mp4')

if __name__=='__main__': unittest.main()
