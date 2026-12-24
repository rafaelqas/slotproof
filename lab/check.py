"""Byte integrity and accounting checks for a recorded run (no model or browser needed)."""
from pathlib import Path
from hashlib import sha256
import sys
from measure import read, presentation, ensure


def check(base):
    run=read(base/'run.json')
    trace=read(base/'trace.json')
    rows=read(base/'agenda.json')['rows']
    source=(base/'source.txt').read_text(encoding='utf8').splitlines()
    ensure([r['operation'] for r in run['receipts']]==['extract','deliver'],'Missing Harness operations')
    for receipt in run['receipts']:
        for item in receipt['inputs']+receipt['outputs']:
            name=item['path']
            ensure(name in ('source.txt','trace.json','logic.js','desk.html','review.html','review.csv','agenda.json'),'Unknown path')
            ensure(sha256((base/name).read_bytes()).hexdigest()==item['sha256'],'Mismatch in '+name)
    calls=trace['records']+trace.get('auxiliary',[])
    ensure(all(c['finish']=='stop' and c['usage']['completion_tokens'] and
               c['model']+'.gguf'==run['info']['file'] for c in calls),'Check completion and model')
    for i,(row,record) in enumerate(zip(rows,trace['records'],strict=True),1):
        ensure(row['id']==i and row['raw']==record['raw'],'Broken trace')
        ensure('\n'.join(source[record['first']-1:record['last']])==row['source'],'Wrong source')
        if 'checks' in row:
            expected=[c['raw'] for c in trace['auxiliary'] if c['notice']==i]
            ensure([c['raw'] for c in row['checks']]==expected,'Lost specialist response')
    stats=presentation(base)[1]
    print(base.as_posix(),len(rows),'notices',stats['calls'],'calls, receipts and spans OK')


if __name__=='__main__':
    for folder in sys.argv[1:] or ['trials']:
        for path in sorted(Path(folder).rglob('run.json')):
            check(path.parent)
