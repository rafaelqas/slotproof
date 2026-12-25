"""Independent of inference, use the shipped traces to recompute release statistics."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_call, check_output
from sys import executable
import re
import csv
import json
from measure import read, compare, ensure
from check import check
from readback import audit
from field_report import table
from integrity import report
from study import study

root=Path(__file__).resolve().parents[1]
for file in (root/'trials').rglob('run.json'):
    check(file.parent)
for name,arms in [('diagnostic',['base','roles','targeted','choice']),('sealed',['base','choice'])]:
    folder=root/'trials'/name
    result=compare(name,folder,arms)
    # JSON object keys are strings even for numeric notice IDs.
    ensure(read(folder/'metrics.json')==json.loads(json.dumps(result)),'Score table drift in '+name)
    print(name, 'paired field metrics match')
    if name=='sealed':
        output={k:audit(root/'lab'/name,folder/k) for k in arms}
        ensure(output==read(folder/'readback.json'),'Calendar summary drift')
        ensure(table(folder)==(folder/'scores.md').read_text(encoding='utf8'),'Table drift')
        print('Reopened both ICS downloads and reproduced totals')
        assisted=folder/'assisted'
        check_export=audit(root/'lab'/name,assisted)
        ensure(check_export['expected']==check_export['correct']==check_export['exported']==6,
               'Scripted review calendar drift')
        journal=read(assisted/'decisions.json')
        original=read(folder/'choice'/'agenda.json')
        ensure(journal['sourceHash']==original['sourceHash'],'Different assisted source')
        changes={}
        released={}
        for old,row in zip(original['rows'],journal['rows'],strict=True):
            i=row['id']
            ensure(i==old['id'] and row['original']==old['fields'],'Original changed')
            for key,value in old['fields'].items():
                if row['fields'][key]!=value:
                    ensure(row['note'].strip(),'Undocumented change')
                    changes[i,key]=row['fields'][key]
            if row['decision']=='accepted':
                released[str(i)]=row['fields']
        ensure(changes=={(23,'room'):'Varanda',(23,'bring'):'',(28,'bring'):''},'Unexpected edit')
        with (assisted/'approved.csv').open(encoding='utf-8-sig',newline='') as f:
            records=list(csv.DictReader(f))
        ensure(len(records)==len(released)==6 and {r.pop('notice'):r for r in records}==released
               and set(released)=={str(r['id']) for r in read(root/'lab'/name/'calendar.json')},
               'Scripted review CSV mismatch')
        print('Separate scripted handoff verified against key and journal, 3 edits, 6 events')
        lock=read(root/'lab'/name/'lock.json')
        with TemporaryDirectory() as d:
            new=Path(d)/'fixture'
            check_call([executable,'-I','-B',str(root/'lab'/'make_bank.py'),lock['seed'],str(new)])
            ensure(lock==read(new/'lock.json'),'Fixture regeneration mismatch')
maintenance=root/'trials'/'maintenance'
first=check_output([executable,'-X','utf8',str(root/'tools/evaluate.py'),str(maintenance)])
ensure(json.loads(first)==read(maintenance/'first-pass.json'),'Five-run first-pass drift')
ensure(json.loads(json.dumps(report(maintenance)))==read(maintenance/'integrity.json'),
       'Maintenance report drift')
print('Verified 2.1 UI, skill hashes, replication, live control and delivery comparison')
check_call([executable,'-X','utf8',str(root/'tools'/'verify.py'),str(maintenance)])
check_call([executable,'-X','utf8',str(root/'tools'/'verify.py'),str(root/'trials'/'demo')])
check_call([executable,'-X','utf8',str(root/'tools'/'verify.py'),str(root/'evidence')])
advanced=root/'trials'/'advanced'
study(advanced)
check_call([executable,'-X','utf8',str(root/'tools'/'verify.py'),str(advanced/'tour')])
for md in [root/'README.md',*(root/'docs').glob('*.md'),root/'trials/sealed/scores.md',advanced/'scores.md']:
    for href in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
        if '://' not in href:
            ensure((md.parent/href.split('#')[0]).exists(),f'Broken link {href} in {md.name}')
print('OK: paired results, frozen host, historical evidence, four demo revisions and local document links')
