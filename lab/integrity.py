"""Compare checked-in measurements without generating predictions or opening Chrome."""
from hashlib import sha256
from pathlib import Path
import json
import sys
from ablate import control
from measure import compare, ensure, presentation, read, ROOT
from readback import audit


def predictions(folder):
    trace=read(folder/'trace.json')
    return {
        'prompt':trace['prompt'],'schema':trace['schema'],'focus':trace['focus'],
        'first':[(r['text'],r['raw']) for r in trace['records']],
        'extra':[(r['notice'],r['key'],r['request'],r['options'],r['raw']) for r in trace['auxiliary']]
    }


def same_run(a,b):
    left,_,_,values=presentation(a)
    right,_,_,other=presentation(b)
    ensure(left==right,'Controls changed: '+str(b))
    ensure(predictions(a)==predictions(b),'Different model decisions: '+str(b))
    ensure(values==other,'Different delivered values: '+str(b))


def verify_product(folder):
    # Compare actual shipped assets with the bytes in the Harness receipts.
    ui=ROOT/'ui'
    desk=(ui/'desk.html').read_bytes().replace(b'/*STYLE*/',(ui/'style.css').read_bytes())
    desk=desk.replace(b'/*INTERACTION*/',(ui/'desk.js').read_bytes())
    skill=(ROOT/'skill/workshop.py').read_bytes()
    for run in ('studio','repeat','oficinas','oficinas-repeat','holdout','choice','single'):
        base=folder/run
        ensure(desk==(base/'desk.html').read_bytes(),run+' desk drift')
        ensure((ui/'logic.js').read_bytes()==(base/'logic.js').read_bytes(),run+' logic drift')
        expected=sha256(control(skill) if run=='single' else skill).hexdigest()
        for receipt in read(base/'run.json')['receipts']:
            files={e['path']:e['sha256'] for e in receipt['executor']}
            ensure(files['workshop.py']==expected,run+' skill drift')
            ensure(files['operations.json']==sha256((ROOT/'skill/operations.json').read_bytes()).hexdigest(),
                   run+' contract drift')
    same_run(folder/'studio',folder/'repeat')
    same_run(folder/'oficinas',folder/'oficinas-repeat')
    same_run(ROOT/'trials/demo/studio',folder/'studio')
    for case in ['edit','reset']:
        ensure(read(folder/'journal.json')[case]==dict(approved=[3,6],exportEnabled=True,restore='confirm',
                                                      controlCharactersRemoved=True),
               'Invalid recorded journal test')
    pt=read(folder/'comparison.json')
    ensure(pt['sameFirstPass'] and len(pt['results'])==4,'Portuguese replication missing')
    for run in pt['results']:
        rows=run['checks']
        after=run['stage']=='after'
        ensure(len(rows)==10 and rows[5]['blocked']==after,'Portuguese alias regression')
        if after:
            ensure(all('Check for an earlier version' in rows[i]['alerts'] for i in (2,6)),
                   'Missing Portuguese cues')


def report(folder):
    verify_product(folder)
    v2=ROOT/'trials/sealed/choice'
    full=folder/'choice'
    same_run(v2,full)
    single=predictions(folder/'single')
    ensure(not single['extra'],'Unexpected control requests')
    both=predictions(full)
    ensure({**both,'extra':[]}==single,'Control first readings differ')
    arms=compare('sealed',folder,['single','choice'])['arms']
    def flags(base):
        return {r['id']:r['flags'] for r in read(base/'agenda.json')['rows']}
    old,current=flags(v2),flags(full)
    changed={i:dict(before=old[i],after=v) for i,v in current.items() if old[i]!=v}
    def slate(base):
        return audit(ROOT/'lab/sealed',base)
    old_calendar=slate(v2)
    new_calendar=slate(full)
    return dict(
        integrity=dict(sameModelAnswers=True,sameDeliveredValues=True,changedFlags=changed,
                       v2=old_calendar,maintenance=new_calendar),
        inference=dict(identicalFirstPass=True,single=arms['single']['desk'],full=arms['choice']['desk'],
                       change=arms['choice']['vsBase'],calendarSingle=slate(folder/'single'),
                       cost={k:v['cost'] for k,v in arms.items()}))


if __name__=='__main__':
    base=Path(sys.argv[1] if len(sys.argv)>1 else 'trials/maintenance')
    out=report(base)
    (base/'integrity.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    print('Verified product assets, real control, repeat runs, calendar readbacks and journal observations.')
