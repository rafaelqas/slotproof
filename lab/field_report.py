"""Generate the public score tables from scored files, separately from inference."""
from pathlib import Path
import json
import sys


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def ratio(a,b):
    return f'{a}/{b} ({100*a/b:.1f}%)' if b else '—'


def table(source):
    data=read(source/'metrics.json')
    results=data['arms']
    readback=read(source/'readback.json')
    n=data['n']
    assert list(results)==['base','choice']
    out=['# Paired field and delivery scores', '',
         'Exact match after case folding and whitespace normalization. Precision counts correct nonempty values divided by all proposed values. Recall counts them against all expected nonempty values. Exact includes correctly absent values. Date and time are literal parser values. No review edits enter these scores.', '',
         '| Field | V1 exact | V2 exact | V1 precision | V2 precision | V1 recall | V2 recall |',
         '|---|---:|---:|---:|---:|---:|---:|']
    for key in results['base']['desk']['byField']:
        fields=[r['desk']['byField'][key] for r in results.values()]
        row=[ratio(f['exact'],n) for f in fields]+[ratio(f['hit'],f[d]) for d in ['proposed','expected'] for f in fields]
        out.append('| '+key+' | '+' | '.join(row)+' |')
    out += ['','## Error attribution','',
            'Five labels = status, title, room, host and attendee material. The middle stage applies accepted Spark answers to the first pass, before deterministic boundary work. Eight values include the date and time pair. A title that is absent in an implicit update should stay blank. Context links are scored separately.',
            '', '| Stage | Five correct | Content precision | Content recall | Missing expected spans |',
            '|---|---:|---:|---:|---:|']
    for arm,stage,label in [('base','raw','Original first pass'),('base','desk','V1 delivered'),('choice','raw','V2 first pass'),('choice','specialist','With Spark follow-ups'),('choice','desk','V2 delivered')]:
        score=results[arm][stage]
        v=score['nonempty']
        out.append(f"| {label} | {score['five']}/{n} | {ratio(v['hit'],v['proposed'])} | {ratio(v['hit'],v['expected'])} | {v['omitted']} |")
    out+=['','| Batch | Five correct | Eight correct | Needs a content correction (five) | Initial gate holds |',
          '|---|---:|---:|---:|---:|']
    for arm,label in [('base','V1'),('choice','V2')]:
        r=results[arm]
        v=r['desk']
        out.append(f"| {label} | {v['five']}/{n} | {v['allValues']}/{n} | {v['needFive']} | {readback[arm]['held']} |")
        for lang,s in r['languages'].items():
            m=s['byField']['status']['expected']
            out.append(f"| {label} {lang.upper()} | {s['five']}/{m} | {s['allValues']}/{m} | {s['needFive']} | — |")
    out+=['','## Resource use','',
          '| Version | Model calls | Prompt tokens | Cached prefix | Generated | Prompt + generated | Extraction s | Total s | Peak server MiB |',
          '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for arm,label in [('base','V1'),('choice','V2')]:
        a=results[arm]['cost']
        out.append(f"| {label} | {a['calls']} | {a['prompt']} | {a['cached']} | {a['generated']} | {a['prompt']+a['generated']} | {a['extract']:.3f} | {a['seconds']:.3f} | {a['peakMiB']} |")
    out+=['','## Calendar readback','',
          'The scripted reader clicks only predeclared source IDs with approval enabled. It never edits content or bypasses a warning. No account, invitation or live import. Exact counts require all expected fields, including the description.',
          '', '| Version | Expected | Exported | Exact | Omitted | Unexpected | Wrong field IDs | Linked prior notices |',
          '|---|---:|---:|---:|---|---|---|---:|']
    for arm,label in [('base','V1'),('choice','V2')]:
        a=readback[arm]
        out.append(f"| {label} | {a['expected']} | {a['exported']} | {a['correct']} | {a['omitted']} | {a['unexpected']} | {list(a['wrong'])} | {len(a['linked'])}/{a['referenceTargets']} |")
    out += ['', 'Linked prior notices count expected targets present among conflict links. A link is a review prompt, not a correct inheritance decision. All claims still require human review. [Detailed transitions](metrics.json) · [Independent calendar checks](readback.json)']
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    root=Path(sys.argv[1] if len(sys.argv)>1 else 'trials/sealed')
    (root/'scores.md').write_text(table(root),encoding='utf8',newline='\n')
