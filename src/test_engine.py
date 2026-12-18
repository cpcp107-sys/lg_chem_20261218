"""Run 'python -m unittest -v' after build.py."""
import unittest,csv
from collections import Counter
from build import ROOT, read
from engine import evaluate,urgent
from priority100 import evaluate as score100,grade,location
class Cases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=read()
        cls.db={r['TAG']:r for r in cls.rows}
    def check(self,tag='V-101',**changes):
        return evaluate(dict(self.db[tag],**changes))
    def test_distribution(self):
        self.assertEqual(len(self.db),100)
        self.assertEqual(list(Counter(r['유형'] for r in self.rows).values()),[10]*10)
        self.assertEqual(len(set(r['금회ID'] for r in self.rows)),100)
        self.assertEqual(len(set(r['금회소견'] for r in self.rows)),100)
    def test_examples(self):
        for tag,expected in [('IP-103',1),('SB-103',2),('E-104',2),('IP-105',3),('V-102',3),('V-101',4)]:
            self.assertEqual(self.check(tag)['확정점수'],expected)
    def test_repeat_cutoff(self):
        self.assertEqual(self.check(전회일='2024-12-01')['B'],1)
        self.assertEqual(self.check(전회일='2024-11-30')['B'],'?')
        self.assertEqual(self.check(전회일='2027-01-01')['상태'],'자료 보완')
    def test_missing(self):
        self.assertEqual(self.check('IP-101')['최소점수'],2)
        self.assertEqual(self.check('V-103')['최소점수'],3)
        self.assertEqual(self.check('V-103')['자료보완'],'예')
        self.assertEqual(self.check('V-103')['상태'],'우선 검토')
        self.assertEqual(self.check('EL-106')['B'],'?')
        self.assertEqual(self.check(비교검토='미확인')['C'],'?')
        self.assertEqual(self.check(전회ID='')['B'],'?')
    def test_unscored(self):
        for key in ('IP-106','IP-108','IP-109','IP-110','DL-107'):
            self.assertEqual(self.check(key)['확정점수'],'')
            self.assertEqual(self.check(key)['최소점수'],'')
        self.assertEqual(self.check(검토자='')['상태'],'승인 대기')
        self.assertEqual(self.check(전회ID='SIM-V-101-B')['상태'],'자료 보완')
    def test_negation(self):
        self.assertFalse(urgent('누설 흔적 없음. 보온 내부 미확인.'))
        self.assertTrue(urgent('누설 흔적 없음. 균열 의심.'))
        self.assertEqual(self.check(금회소견='N2 노즐 외면 외면 부식 확인 불가')['상태'],'자료 보완')
        self.assertEqual(self.check(금회소견='N2 노즐 외면 외면 부식 확인. 표면 피팅 확인.')['상태'],'자료 보완')
    def test_math(self):
        for r in self.rows:
            if r['S']:
                self.assertEqual(r['하한'],sum(r[k] for k in 'SPLR' if r[k]!='?'))
                self.assertTrue(0<=r['하한']<=r['상한']<=100)
                self.assertEqual(r['하한']>=60,r['상태']=='우선 검토')
                self.assertEqual(r['확정점수']=='',r['상한']!=r['하한'])
            else:
                self.assertEqual([r[k] for k in ['하한','상한','확정점수']],['']*3)
    def test_bands(self):
        self.assertEqual([grade(v) for v in [0,19,20,39,40,59,60,79,80,100]],list('EEDDCCBBAA'))
        self.assertEqual(location('미식별')[0],'?')
    def test_mechanism(self):
        for tag,result in [('IP-101',(35,45)),('IN-105',(55,85)),('EL-101',(85,85)),('V-101',(70,70)),('V-103',(60,90)),('V-108',(40,40))]:
            row=self.db[tag]
            self.assertEqual((row['하한'],row['상한']),result)
        self.assertEqual(self.db['IP-106']['상태'],'현장 확인')
        self.assertEqual(self.db['EL-101']['자료보완'],'예')
        self.assertEqual(self.db['IN-105']['잠재우선'],'예')
        self.assertEqual(self.db['V-108']['등급변경'],'기존 우선 재검토')
    def test_highest_only(self):
        row=dict(self.db['R-101'])
        row['금회소견']+=' 피트 군집 확인. 동일 피트 최대 깊이 증가 확인.'
        self.assertEqual(score100(row)['확정점수'],100)
        row['비교검토']='미확인'
        self.assertEqual(score100(row)['P'],'?')
        row['금회소견']+=' 균열 의심.'
        self.assertEqual(score100(row)['확정점수'],'')
    def test_status_and_overlap(self):
        self.assertEqual(sum(r['잠재우선']=='예' for r in self.rows),12)
        self.assertEqual(sum(r['상태']=='우선 검토' for r in self.rows),17)
        self.assertEqual(sum(r['확정점수']!='' for r in self.rows),42)
    def test_outputs(self):
        with (ROOT/'02_평가결과.csv').open(encoding='utf-8-sig') as f:
            output=list(csv.DictReader(f))
        self.assertEqual(len(output),len(self.rows))
        for r,actual in zip(self.rows,output):
            self.assertEqual({k:str(v) for k,v in r.items()},actual)
            html=(ROOT/'reports'/(r['TAG']+'.html')).read_text(encoding='utf8')
            for k in ('금회ID','TAG','부위','금회소견','검토코드','기술검토','FFS후보'):
                self.assertIn(r[k],html)
if __name__=='__main__':unittest.main()
