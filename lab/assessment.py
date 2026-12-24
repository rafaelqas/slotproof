"""Post-run attribution. No inference imports, network or label access in the host."""
from pathlib import Path
from hashlib import sha256
import json
import sys

from check import check
from measure import ROOT, KEYS, SLOT, ensure, presentation, score, read, labels
from readback import audit


def changes(expected, before, after):
    result = dict(fixed=[], regressed=[], recovered=[], changedWrong=[])
    columns = KEYS + SLOT if len(expected[0]) == 8 else KEYS
    for i, (gold, left, right) in enumerate(zip(expected, before, after, strict=True), 1):
        for k, g, x, y in zip(columns, gold, left[:len(columns)], right[:len(columns)], strict=True):
            g, x, y = (' '.join(s.casefold().split()) for s in (g, x, y))
            if x == y:
                continue
            label = f'{i}.{k}'
            if g == y:
                result['fixed'].append(label)
                if not x and g:
                    result['recovered'].append(label)
            elif g == x:
                result['regressed'].append(label)
            else:
                result['changedWrong'].append(label)
    return result


def assessment(base, expected, dataset=None):
    check(base)
    controls, cost, raw, delivered = presentation(base)
    ensure(len(expected)==len(delivered),'Unexpected number of paragraphs')
    desk = score(expected, delivered)
    data = read(base/'agenda.json')['rows']
    follow = [claim.copy() for claim in raw]
    decisions = []
    for row, vals in zip(data, follow, strict=True):
        for question in row.get('checks',[]):
            answers=json.loads(question['raw'])
            ensure(set(answers)=={'answer'} and answers['answer'] in question['options'],'Invalid option')
            decisions.append(dict(id=row['id'],field=question['key'],value=answers['answer']))
        for c in row.get('changes',[]):
            if c['applied'] and c['reason'].startswith('Spark') and c['key'] in KEYS:
                i=KEYS.index(c['key'])
                ensure(vals[i]==c['before'],'Cannot isolate field transition')
                vals[i]=c['proposed']
    ensure(len(decisions)+len(raw)==cost['calls'],'Unaccounted requests')
    report=dict(cost=cost,first=score(expected,raw),afterQuestions=score(expected,follow),
                delivered=desk,questions=decisions,abstained=sum(not d['value'] for d in decisions),
                questionEffects=changes([g[:5] for g in expected],raw,follow),
                reconciliation=changes([g[:5] for g in expected],follow,delivered))
    if dataset is not None:
        calendar=audit(dataset,base)
        entries=read(dataset/'key.json')
        report['languages']={}
        for lang in sorted({r['language'] for r in entries}):
            ids=[i for i,r in enumerate(entries) if r['language']==lang]
            report['languages'][lang]=score([expected[i] for i in ids],[delivered[i] for i in ids])
        report['calendar']=calendar
        report['wrongButReady']=sorted(set(calendar['ready']) & set(desk['errors']))
        report['correctButHeldOnSlate']=[i for i in calendar['omitted'] if i not in desk['errors']]
    return controls,raw,delivered,report


def compare_runs(dataset, paths):
    expected=labels(dataset)
    folder=ROOT/'lab'/dataset if dataset!='diagnostic' else None
    text=folder/'input.txt' if folder else ROOT/'lab/diagnostic.txt'
    controls=None
    result={}
    reference=paths['v21']
    for name,base in {'v21':reference,**paths}.items():
        actual,first,values,report=assessment(base,expected,folder)
        ensure(actual['source']==sha256(text.read_bytes()).hexdigest(),'Input drift')
        if controls is None:
            controls,ref_first,ref_values=actual,first,values
        ensure(controls==actual,'Runtime drift')
        report['sameFirst']=ref_first==first
        report['vs21']=changes(expected,ref_values,values)
        result[name]=report
    return dict(dataset=dataset,controls=controls,runs=result)


if __name__=='__main__':
    name,*arms=sys.argv[1:]
    paths={a:ROOT/'trials/advanced'/name/a for a in arms}
    if name=='sealed':
        paths.update(v1=ROOT/'trials/sealed/base',v2=ROOT/'trials/sealed/choice',
                     v21=ROOT/'trials/maintenance/choice',single=ROOT/'trials/maintenance/single')
    if name=='diagnostic':
        paths.update(v1=ROOT/'trials/diagnostic/base',v2=ROOT/'trials/diagnostic/choice')
    report=compare_runs(name,paths)
    for k,r in report['runs'].items():
        f=r['delivered']
        print(k,f['five'],f['allValues'],f['nonempty'],r['cost'],r['vs21'])
    path=ROOT/'trials/advanced'/name/'scores.json'
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
