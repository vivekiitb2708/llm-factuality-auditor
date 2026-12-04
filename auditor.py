"""Offline structured-claim auditor. Does not verify open-world truth or live URLs."""
import argparse,json,math
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).parent
LABELS=('supported','contradicted','insufficient','conflicting')

def validate_fact(fact):
    if not isinstance(fact,dict) or set(fact)!={'entity','attribute','value','unit'}:
        raise ValueError('Expected entity, attribute, value, unit')
    if any(not isinstance(fact[k],str) or not fact[k].strip() for k in ('entity','attribute','unit')):
        raise ValueError('Entity, attribute and unit must be nonempty strings')
    v=fact['value']
    if type(v) not in (int,float) or (type(v) is float and not math.isfinite(v)):
        raise ValueError('Value must be a finite number')

def key(f):
    return (f['entity'].strip().casefold(), f['attribute'].strip().casefold(), f['unit'].strip())

def audit(claim,citations,sources):
    validate_fact(claim)
    if not isinstance(citations,list) or any(not isinstance(c,str) or not c.strip() for c in citations):
        raise ValueError('Citations must be a list of nonempty source IDs')
    index={s['id']:s for s in sources}
    if len(index)!=len(sources): raise ValueError('Duplicate source IDs')
    details=[]; matches=[]; contradictions=[]
    for sid in dict.fromkeys(citations):
        if sid not in index:
            details.append(dict(id=sid,status='unknown')); continue
        relevant=[]
        for f in index[sid]['facts']:
            validate_fact(f)
            if key(f)==key(claim): relevant.append(f)
        equal=any(f['value']==claim['value'] for f in relevant)
        different=any(f['value']!=claim['value'] for f in relevant)
        if equal: matches.append(sid)
        if different: contradictions.append(sid)
        status='conflicting' if equal and different else 'supported' if equal else 'contradicted' if different else 'irrelevant'
        details.append(dict(id=sid,status=status))
    label='conflicting' if matches and contradictions else 'supported' if matches else 'contradicted' if contradictions else 'insufficient'
    # Claim evidence and citation integrity are independent dimensions.
    statuses={d['status'] for d in details}
    citation_status='missing' if not details else next(iter(statuses)) if len(statuses)==1 else 'mixed'
    return dict(label=label,citation_status=citation_status,citations=details,supporting_sources=matches,contradicting_sources=contradictions)

def evaluate(cases,sources):
    rows=[]
    if len({c['id'] for c in cases})!=len(cases): raise ValueError('Duplicate case IDs')
    for c in cases:
        result=audit(c['claim'],c['citations'],sources)
        rows.append(dict(id=c['id'],category=c['category'],expected_label=c['expected_label'],expected_citation_status=c['expected_citation_status'],**result))
    n=len(rows)
    label_correct=sum(r['label']==r['expected_label'] for r in rows)
    citation_correct=sum(r['citation_status']==r['expected_citation_status'] for r in rows)
    matrix={a:{b:0 for b in LABELS} for a in LABELS}
    for r in rows: matrix[r['expected_label']][r['label']]+=1
    return dict(summary=dict(cases=n,label_correct=label_correct,citation_correct=citation_correct,label_accuracy=label_correct/n if n else None,citation_accuracy=citation_correct/n if n else None,labels=dict(Counter(r['label'] for r in rows))),confusion_matrix=matrix,results=rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources',type=Path,default=ROOT/'data/sources.json');p.add_argument('--benchmark',type=Path,default=ROOT/'data/benchmark.json');p.add_argument('--output',type=Path,default=ROOT/'report.json')
    a=p.parse_args(); load=lambda p:json.loads(p.read_text(encoding='utf-8'))
    report=evaluate(load(a.benchmark),load(a.sources));a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report['summary'],indent=2))
if __name__=='__main__': main()
