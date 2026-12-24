"""Paired scoring after inference. This module never loads the product."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
KEYS = ['status', 'title', 'room', 'host', 'bring']
SLOT = ['date', 'start', 'end']


def read(file):
    return json.loads(file.read_text(encoding='utf8'))


def norm(text):
    return ' '.join(text.casefold().split())


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def labels(dataset):
    if dataset == 'diagnostic':
        g = read(ROOT/'examples/gold.json')
        return g['studio']+g['holdout']+read(ROOT/'examples/oficinas-gold.json')
    directory=ROOT/'lab'/dataset
    lock=read(directory/'lock.json')
    for name,digest in lock['sha256'].items():
        ensure(sha256((directory/name).read_bytes()).hexdigest()==digest,'Changed fixture '+name)
    return [r['labels'] for r in read(directory/'key.json')]


def presentation(folder):
    info = read(folder/'run.json')['info']
    trace = read(folder/'trace.json')
    rows = read(folder/'agenda.json')['rows']
    calls = trace['records'] + trace.get('auxiliary', [])
    ensure(len(rows)==len(trace['records']), 'unaccounted paragraph')
    ensure(len({c['id'] for c in calls})==len(calls),'duplicate call id')
    report = dict(calls=len(calls), prompt=sum(c['usage']['prompt_tokens'] for c in calls),
                  cached=sum(c['timings']['cache_n'] for c in calls),
                  generated=sum(c['usage']['completion_tokens'] for c in calls),
                  seconds=info['totalMs']/1000, extract=info['extractMs']/1000,
                  peakMiB=round(info['peakServerWorkingSetBytes']/2**20,1))
    controls={k:info[k] for k in ['model','revision','sha256','cpu','ramBytes','build','node','python',
                                 'serverSha256','harness','sampler','version']}
    controls['args']=['PORT' if info['command'][i-1]=='--port' else v for i,v in enumerate(info['command'])]
    controls['source']=sha256((folder/'source.txt').read_bytes()).hexdigest()
    raw, final = [], []
    for r, t in zip(rows, trace['records'], strict=True):
        ensure(t['text']==r['source'], 'source mismatch')
        try:
            answer=json.loads(t['raw'])
            val=[answer[k] for k in KEYS]
            if t['finish']!='stop' or not all(isinstance(v,str) for v in val):
                raise ValueError()
        except (ValueError,KeyError,TypeError):
            val=['<invalid>']*5
        raw.append(val)
        for k in KEYS[1:]:
            if r['fields'][k]:
                start,stop=r['spans'][k]
                ensure(r['source'][start:stop]==r['fields'][k], 'unsupported '+k)
        final.append([r['status']]+[r['fields'][k] for k in KEYS[1:]+SLOT])
    return controls,report,raw,final


def score(expected,actual):
    keys=KEYS+SLOT if len(expected[0])==len(actual[0])==8 else KEYS
    fields={}
    for i,k in enumerate(keys):
        pairs=[(norm(e[i]),norm(a[i])) for e,a in zip(expected,actual,strict=True)]
        fields[k]=dict(exact=sum(g==v for g,v in pairs),hit=sum(bool(g) and g==v for g,v in pairs),
                       expected=sum(bool(g) for g,v in pairs),proposed=sum(bool(v) for g,v in pairs),
                       omitted=sum(bool(g) and not v for g,v in pairs))
    content=Counter()
    for k in KEYS[1:]:
        content.update(fields[k])
    mismatches={}
    for idx,(exp,pred) in enumerate(zip(expected,actual),1):
        diffs={k:[exp[j],pred[j]] for j,k in enumerate(keys) if norm(exp[j])!=norm(pred[j])}
        if diffs:
            mismatches[idx]=diffs
    need=sum(bool(set(diff)&set(KEYS)) for diff in mismatches.values())
    return dict(byField=fields,nonempty=dict(content),five=len(actual)-need,
                needFive=need,allValues=len(actual)-len(mismatches),errors=mismatches)


def transitions(expected, old, new):
    out={'fixed':[], 'regressed':[], 'recovered':[], 'changedWrong':[]}
    for i,(truth,a,b) in enumerate(zip(expected,old,new,strict=True),1):
        for k,g,x,y in zip(KEYS,truth,a,b):
            g,x,y=map(norm,(g,x,y))
            label=f'{i}.{k}'
            if x==y:
                continue
            if y==g:
                out['fixed'].append(label)
                if not x and g:
                    out['recovered'].append(label)
            elif x==g:
                out['regressed'].append(label)
            else:
                out['changedWrong'].append(label)
    return out


def specialist_only(folder,raw):
    # Offline attribution only. Preserve first-pass values before deterministic repairs.
    answers=[row[:] for row in raw]
    attempts=abstained=accepted=0
    for i,r in enumerate(read(folder/'agenda.json')['rows']):
        for change in r.get('changes',[]):
            if not change['reason'].startswith('Spark'):
                continue
            attempts+=1
            abstained+=not change['proposed']
            if change['applied']:
                accepted+=1
                k=KEYS.index(change['key'])
                ensure(answers[i][k]==change['before'],'wrong initial field')
                answers[i][k]=change['proposed']
    return answers,dict(attempts=attempts,abstained=abstained,accepted=accepted)


def compare(dataset,folder,arms):
    truth=labels(dataset)
    first=None
    output={}
    for arm in arms:
        base=folder/arm
        controls,cost,raw,final=presentation(base)
        source=ROOT/'lab'/('diagnostic.txt' if dataset=='diagnostic' else dataset+'/input.txt')
        ensure(controls['source']==sha256(source.read_bytes()).hexdigest(),'different source')
        if first is None:
            first=(controls,raw,final)
        ensure(first[0]==controls,'mismatched controls')
        specialist,counts=specialist_only(base,raw)
        output[arm]=dict(cost=cost,raw=score(truth,raw),desk=score(truth,final),
                         specialist=score(truth,specialist),followUps=counts,
                         specialistEffect=transitions(truth,raw,specialist),
                         validationEffect=transitions(truth,specialist,final),
                         sameFirstPass=first[1]==raw,
                         vsBase=transitions(truth,first[2],final),
                         rawVsBase=transitions(truth,first[1],raw),
                         afterSpark=transitions(truth,raw,final))
        if dataset!='diagnostic':
            languages=[item['language'] for item in read(ROOT/'lab'/dataset/'key.json')]
            by_language={}
            for language in sorted(set(languages)):
                subset=[i for i,l in enumerate(languages) if l==language]
                by_language[language]=score([truth[i] for i in subset],[final[i] for i in subset])
            output[arm]['languages']=by_language
    return dict(dataset=dataset,n=len(truth),controls=first[0],arms=output)


if __name__=='__main__':
    name, base, *arms=sys.argv[1:]
    payload=compare(name,Path(base),arms)
    (Path(base)/'metrics.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    for arm,r in payload['arms'].items():
        print(arm,r['cost'])
        for part in ('raw','desk'):
            s=r[part]
            print(part,[v['exact'] for v in s['byField'].values()],s['five'],s['nonempty'])
        print(r['vsBase'])
        print(r['desk']['errors'])
