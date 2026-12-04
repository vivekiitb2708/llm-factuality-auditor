import json,unittest,tempfile,subprocess,sys
from pathlib import Path
from auditor import audit,evaluate,validate_fact,ROOT
from build_dataset import generate

class AuditorTests(unittest.TestCase):
    def setUp(self):
        self.sources,self.cases=generate()
        self.claim=self.cases[0]['claim'];self.sid='S01'
    def check(self,claim,citations,label,status,sources=None):
        r=audit(claim,citations,self.sources if sources is None else sources)
        self.assertEqual((r['label'],r['citation_status']),(label,status));return r
    def test_support(self): self.check(self.claim,[self.sid],'supported','supported')
    def test_contradiction(self): self.check(dict(self.claim,value=101),[self.sid],'contradicted','contradicted')
    def test_missing(self): self.check(self.claim,[],'insufficient','missing')
    def test_unknown(self): self.check(self.claim,['fake'],'insufficient','unknown')
    def test_irrelevant(self): self.check(self.claim,['S02'],'insufficient','irrelevant')
    def test_wrong_unit(self):
        for unit in ('K','°c'):
            with self.subTest(unit=unit):self.check(dict(self.claim,unit=unit),[self.sid],'insufficient','irrelevant')
    def test_wrong_attribute(self): self.check(dict(self.claim,attribute='mass'),[self.sid],'insufficient','irrelevant')
    def test_normalization(self): self.check(dict(self.claim,entity=' SAMPLE ALPHA '),[self.sid],'supported','supported')
    def test_duplicate_citations(self): self.assertEqual(len(self.check(self.claim,[self.sid,self.sid],'supported','supported')['citations']),1)
    def test_mixed_citations(self): self.check(self.claim,[self.sid,'fake'],'supported','mixed')
    def test_conflicting_sources(self):
        sources=self.sources+[dict(id='X',facts=[dict(self.claim,value=99)])]
        self.check(self.claim,[self.sid,'X'],'conflicting','mixed',sources)
    def test_conflict_within_source(self):
        self.check(self.claim,['X'],'conflicting','conflicting',[dict(id='X',facts=[self.claim,dict(self.claim,value=99)])])
    def test_duplicate_source_ids(self):
        with self.assertRaises(ValueError):audit(self.claim,[self.sid],self.sources+self.sources)
    def test_invalid_claim(self):
        with self.assertRaises(ValueError):validate_fact({})
    def test_invalid_numeric(self):
        for v in (True,'100',float('nan'),float('inf')):
            with self.subTest(v=v),self.assertRaises(ValueError):validate_fact(dict(self.claim,value=v))
    def test_invalid_citations(self):
        for c in ('S01',[None],['']):
            with self.subTest(c=c),self.assertRaises(ValueError):audit(self.claim,c,self.sources)
    def test_empty_entity(self):
        with self.assertRaises(ValueError):validate_fact(dict(self.claim,entity=' '))
    def test_dataset_count(self):self.assertEqual((len(self.sources),len(self.cases)),(12,72))
    def test_unique_cases(self):self.assertEqual(len({c['id'] for c in self.cases}),72)
    def test_reproducibility(self):
        for name,obj in zip(('sources','benchmark'),(self.sources,self.cases)):
            self.assertEqual(json.loads((ROOT/'data'/f'{name}.json').read_text(encoding='utf-8')),obj)
    def test_benchmark(self):
        r=evaluate(self.cases,self.sources);self.assertEqual(r['summary']['label_correct'],72);self.assertEqual(r['summary']['citation_correct'],72)
    def test_confusion_matrix(self):
        r=evaluate(self.cases,self.sources);self.assertEqual(sum(sum(row.values()) for row in r['confusion_matrix'].values()),72)
    def test_empty_benchmark(self):self.assertIsNone(evaluate([],self.sources)['summary']['label_accuracy'])
    def test_duplicate_cases(self):
        with self.assertRaises(ValueError):evaluate(self.cases+self.cases,self.sources)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'report.json';subprocess.run([sys.executable,str(ROOT/'auditor.py'),'--output',str(out)],check=True,capture_output=True,timeout=15)
            self.assertEqual(json.loads(out.read_text(encoding='utf-8'))['summary']['cases'],72)
if __name__=='__main__':unittest.main()
