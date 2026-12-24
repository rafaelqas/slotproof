"""Measure first-pass classifications and extractions without using the review UI."""
from pathlib import Path
import json
import re
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
GOLD = json.loads((ROOT/'examples/gold.json').read_text(encoding='utf8'))
GOLD['oficinas'] = json.loads((ROOT/'examples/oficinas-gold.json').read_text(encoding='utf8'))
KEYS = ['status', 'title', 'room', 'host', 'bring']


def baseline(text):
    for label, pattern in [
        ('cancelled', r'cancel\w*|called off|withdrawn'),
        ('change', r'change\w*|moved|update|instead|rescheduled'),
        ('tentative', r'maybe|tentative|waiting|pending|TBD|might|TBC'),
        ('confirmed', r'\d{1,2}:\d\d')
    ]:
        if re.search(pattern, text, re.I):
            return label
    return 'other'


def load(folder, name):
    return json.loads((folder/name).read_text(encoding='utf8'))


def clean(text):
    return ' '.join(text.casefold().split())


def measure(folder, label):
    records = load(folder,'trace.json')['records']
    agenda = load(folder,'agenda.json')['rows']
    info = load(folder,'run.json')['info']
    gold = GOLD[label]
    assert (folder/'source.txt').read_text(encoding='utf8') == (ROOT/'examples'/f'{label}.txt').read_text(encoding='utf8')
    hits = dict.fromkeys(KEYS,0)
    present = correct = literal = unsupported = filled = all_ok = 0
    misses = []
    for i,(record,expected,row) in enumerate(zip(records,gold,agenda,strict=True),1):
        assert record['text']==row['source'] and row['id']==i
        pred = json.loads(record['raw'])
        literal += baseline(record['text'])==expected[0]
        errors = {}
        for k,target in zip(KEYS,expected,strict=True):
            value = pred[k]
            hit = clean(value)==clean(target)
            hits[k] += hit
            if not hit:
                errors[k] = [target,value]
            if k!='status':
                if target:
                    present += 1
                    correct += hit
                if value:
                    filled += 1
                    if value.strip() not in record['text']:
                        unsupported += 1
                        if row['fields'][k]:
                            assert any(c['key']==k and c['applied'] for c in row['changes'])
                        else:
                            assert 'Unsupported '+k in row['flags']
                if row['fields'][k]:
                    a,b = row['spans'][k]
                    assert record['text'][a:b]==row['fields'][k]
        if errors:
            misses.append([i,errors])
        else:
            all_ok += 1
    n = len(records)
    timing = [r['timings'] for r in records]
    return dict(notices=n,exact=hits,all_five=all_ok,baseline_status=literal,
                expected_nonempty=present,correct_nonempty=correct,proposed_nonempty=filled,
                unsupported=unsupported,errors_expected_then_actual=misses,
                extract_seconds=info['extractMs']/1000,total_seconds=info['totalMs']/1000,
                peak_server_MiB=round(info['peakServerWorkingSetBytes']/2**20,1),
                median_request_seconds=round(statistics.median(r['seconds'] for r in records),3),
                generated_tokens=sum(r['predicted_n'] for r in timing),
                decode_tokens_per_second=round(1000*sum(r['predicted_n'] for r in timing)/sum(r['predicted_ms'] for r in timing),2))


if __name__=='__main__':
    path=Path(sys.argv[1] if len(sys.argv)>1 else 'evidence')
    result={k:measure(path/k,'studio' if k=='repeat' else k) for k in ['studio','repeat','holdout']}
    def predictions(name):
        return [json.loads(r['raw']) for r in load(path/name,'trace.json')['records']]
    result['studio_repeat_equal']=predictions('studio')==predictions('repeat')
    if (path/'oficinas').exists():
        for name in ['oficinas','oficinas-repeat']:
            result[name]=measure(path/name,'oficinas')
        result['oficinas_repeat_equal']=predictions('oficinas')==predictions('oficinas-repeat')
    print(json.dumps(result,indent=2,ensure_ascii=False))
