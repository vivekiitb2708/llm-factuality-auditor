"""Generate synthetic evidence records; no external factual claims are implied."""
import json
from pathlib import Path
ROOT = Path(__file__).parent
RECORDS = [
 ('science','Sample Alpha','boiling point',100, '°C'),
 ('science','Sample Beta','mass',42,'g'),
 ('science','Sample Gamma','density',2.7,'g/cm3'),
 ('finance','Company Alder','revenue',120,'million USD'),
 ('finance','Company Birch','operating margin',18,'%'),
 ('finance','Company Cedar','cash balance',35,'million USD'),
 ('operations','Warehouse Delta','inventory',240,'units'),
 ('operations','Warehouse Echo','delivery time',4,'days'),
 ('operations','Warehouse Foxtrot','capacity',600,'units'),
 ('technology','Device Iris','battery capacity',4500,'mAh'),
 ('technology','Device Jade','memory',16,'GB'),
 ('technology','Device Kite','storage',512,'GB'),
]

def generate():
    sources, cases = [], []
    for i,(category,entity,attribute,value,unit) in enumerate(RECORDS,1):
        sid=f'S{i:02d}'
        fact=dict(entity=entity,attribute=attribute,value=value,unit=unit)
        sources.append(dict(id=sid,category=category,text=f'{entity}: {attribute} is {value} {unit}.',facts=[fact],synthetic=True))
        other=f'S{(i%len(RECORDS))+1:02d}'
        variants=[('supported',fact,[sid],'supported'),('contradicted',dict(fact,value=value+1),[sid],'contradicted'),('insufficient',dict(fact,attribute='warranty period'),[sid],'irrelevant'),('insufficient',fact,['UNKNOWN'],'unknown'),('insufficient',fact,[],'missing'),('insufficient',fact,[other],'irrelevant')]
        for label,claim,citations,status in variants:
            cases.append(dict(id=f'C{len(cases)+1:03d}',category=category,claim=claim,citations=citations,expected_label=label,expected_citation_status=status))
    return sources,cases

if __name__=='__main__':
    for name,obj in zip(('sources','benchmark'),generate()):
        (ROOT/'data'/f'{name}.json').write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
