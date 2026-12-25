"""Build or verify the development tables, including the live ablation runs."""
import json
import sys
from pathlib import Path
from assessment import compare_runs, assessment, changes
from blind import verify_snapshot, hashes, OUTPUTS
from measure import ROOT, KEYS, SLOT, labels, read, ensure, presentation

NAMES={'v1':'1.0','v2':'2.0','v21':'2.1','direct':'Direct questions','roles':'Role hints',
       'control':'First pass + repairs','adaptive':'3.0 adaptive'}
PRODUCT=('contrast/adaptive','sealed/adaptive','tour/studio','tour/holdout','tour/oficinas')
SKILLS={
    'v1':'130d1a3285b8da4501e931c287e3aaa81b7a93297204e316fb5295b83becefae',
    'v2':'34d1296c55e334faf78297d3f423e0eadc3c1501cfee3e6133075685afd0589e',
    'v21':'b97904d1370be15771adeefd9af4f102543849c24fa6fa07d0608a88f90c4326',
    'direct':'d890fbe0c059b7e700fc2c031038b5d4e990fee50da8667d1297d373c3f56144',
    'roles':'117662b71c7d01e93e54f3ab75603e60f3c039dffc18ff5697b32d33353d867e',
    'control':'577de4b9c8e8f714b3d6d2f42408382608a2d908b826dee493ecdfbe14bf274c',
}


def paths(root,name):
    historic={'v1':ROOT/'trials/sealed/base','v2':ROOT/'trials/sealed/choice',
              'v21':ROOT/'trials/maintenance/choice'}
    return {arm:historic[arm] if name=='sealed' and arm in historic else root/name/arm for arm in NAMES}


def verify_current(base):
    manifest=verify_snapshot(ROOT)
    seal=read(base/'prediction-lock.json')
    ensure(seal==dict(snapshot=manifest,outputs=hashes(base,OUTPUTS)),'Prediction lock mismatch')
    run=read(base/'run.json')
    ensure(set(run['info']['contract'])=={'extract','deliver'},'Check native description')
    for r in run['receipts']:
        files={q['path']:q['sha256'] for q in r['executor']}
        for item in ['workshop.py','operations.json']:
            ensure(files[item]==manifest['files']['skill/'+item],'Unexpected executor')
    ensure(hashes(base,['logic.js'])['logic.js']==manifest['files']['ui/logic.js'],'Logic drift')
    ui=ROOT/'ui'
    template=(ui/'desk.html').read_bytes().replace(b'/*STYLE*/',(ui/'style.css').read_bytes())
    template=template.replace(b'/*INTERACTION*/',(ui/'desk.js').read_bytes())
    ensure(template==(base/'desk.html').read_bytes(),'Desk drift')


def paired(root,name):
    dirs=paths(root,name)
    for arm,expected in SKILLS.items():
        for receipt in read(dirs[arm]/'run.json')['receipts']:
            skill={r['path']:r['sha256'] for r in receipt['executor']}
            ensure(skill['workshop.py']==expected,'Unexpected skill revision for '+arm)
    result=compare_runs(name,dirs)
    inputs=labels(name)
    traces={k:read(p/'trace.json') for k,p in dirs.items()}
    ensure(all(v['sameFirst'] for v in result['runs'].values()),'Initial readings differ')
    ensure(all(t['prompt']==traces['v21']['prompt'] and t['schema']==traces['v21']['schema']
               for t in traces.values()),'Initial request drift')
    def plans(k):
        return [(c['notice'],c['key'],c['options']) for c in traces[k]['auxiliary']]
    ensure(plans('direct')==plans('roles'),'Context trial changed routing')
    ensure(traces['direct']['focus']==traces['roles']['focus'],'Context trial changed instructions')
    ensure(not plans('control'),'Unexpected control requests')
    values={k:presentation(p)[3] for k,p in dirs.items()}
    result['pairedEffects']={tag:changes(inputs,values[left],values[right]) for tag,left,right in [
        ('hints','direct','roles'),('withQuestions','control','adaptive'),
        ('adaptiveVsHints','roles','adaptive'),('repairsVsV1','v1','control')]}
    grade=dirs['adaptive']/'assessment.json'
    if grade.exists():
        stored=read(grade)
        key=ROOT/'lab'/name/'lock.json'
        if name=='sealed':
            # Preserve the actual Windows file committed to by this development run.
            # Git stores the older fixture with LF. Never normalize external commitments.
            original=root/name/'original-lock.json'
            ensure(original.read_bytes().replace(b'\r\n',b'\n')==key.read_bytes().replace(b'\r\n',b'\n'),
                   'Historical lock differs from the evaluated fixture')
            key=original
        ensure(stored['predictions']==hashes(grade.parent,['prediction-lock.json'])['prediction-lock.json']
               and stored['key']==hashes(key.parent,[key.name])[key.name],'Wrong commitment')
        ensure(stored['controls']==result['controls'],'Grading controls drift')
        actual={k:v for k,v in result['runs']['adaptive'].items() if k not in ('sameFirst','vs21')}
        ensure(stored['result']==json.loads(json.dumps(actual)),'External scoring drift')
    return result


def historical(root):
    inputs=labels('diagnostic')
    result={}
    for name,gold in [('studio',inputs[:7]),('holdout',inputs[7:23]),('oficinas',inputs[23:])]:
        ref=None
        result[name]={}
        for label,base in [('v21',ROOT/'trials/maintenance'),('adaptive',root/'tour')]:
            config,raw,_,r=assessment(base/name,gold)
            if ref is None:
                ref=(config,raw)
            ensure((config,raw)==ref,'First pass or controls differ in '+name)
            result[name][label]=r
    return result


def fmt(count,total):
    return f'{count}/{total}'


def table(reports,old):
    out=['# Development measurements','',
         'Exact includes correctly absent fields. Precision and recall cover populated title, room, teacher and attendee material only. Eight includes status, date, start and end. A correction candidate has at least one wrong value. Holds refer to initial approval state. All rows still require a decision.','']
    for label,name in [('Direction and responsibility','contrast'),('Formerly reserved bilingual bulletin','sealed')]:
        runs=reports[name]['runs']
        out += [f'## {label}','','[Details and paired changes]('+name+'/scores.json)','',
            '| Host | Intent | Five exact | Eight exact | Precision | Recall | Rows to fix | Holds | Wrong but ready | ICS exact / exported / intended |',
            '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
        for arm,title in NAMES.items():
            r=runs[arm]
            s=r['delivered']
            m=s['nonempty']
            n=s['five']+s['needFive']
            c=r['calendar']
            values=[title,fmt(s['byField']['status']['exact'],n),fmt(s['five'],n),fmt(s['allValues'],n),
                    fmt(m['hit'],m['proposed']),fmt(m['hit'],m['expected']),n-s['allValues'],c['held'],
                    len(r['wrongButReady']),f"{c['correct']}/{c['exported']}/{c['expected']}"]
            out.append('| '+' | '.join(map(str,values))+' |')
        out+=['','| Host | Calls | Prompt | Cached | Generated | Tokens | Batch s | Server MiB |',
              '|---|---:|---:|---:|---:|---:|---:|---:|']
        for arm,title in NAMES.items():
            c=runs[arm]['cost']
            out.append(f"| {title} | {c['calls']} | {c['prompt']} | {c['cached']} | {c['generated']} | {c['prompt']+c['generated']} | {c['seconds']:.3f} | {c['peakMiB']} |")
        out+=['','| Field | 2.1 exact | 3.0 exact | 3.0 precision | 3.0 recall |',
              '|---|---:|---:|---:|---:|']
        for key in KEYS+SLOT:
            a,b=(runs[k]['delivered']['byField'][key] for k in ('v21','adaptive'))
            out.append(f"| {key} | {a['exact']}/{n} | {b['exact']}/{n} | {b['hit']}/{b['proposed']} | {b['hit']}/{b['expected']} |")
        out+=['']
    out+=['## Older bulletins, separate runs','',
          'Only five-field labels exist here. V1 archives use a different Python patch version and the V2.0 development run combined the inputs. Both are omitted from this split comparison. [Per-notice outcomes](historical.json)','',
          '| Input | V2.1 | V3.0 | V3.0 calls | V3.0 s |','|---|---:|---:|---:|---:|']
    for name,arms in old.items():
        cells=[name]
        for arm in ('v21','adaptive'):
            s=arms[arm]['delivered']
            cells.append(fmt(s['five'],s['five']+s['needFive']))
        c=arms['adaptive']['cost']
        out.append('| '+' | '.join(cells)+f" | {c['calls']} | {c['seconds']} |")
    return '\n'.join(out)+'\n'


def study(root,save=False):
    for path in PRODUCT:
        verify_current(root/path)
    reports={k:paired(root,k) for k in ['contrast','sealed']}
    old=historical(root)
    for name,value in [('contrast/scores.json',reports['contrast']),('sealed/scores.json',reports['sealed']),
                       ('historical.json',old),('scores.md',table(reports,old))]:
        rendered=value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n'
        p=root/name
        if save:
            p.write_text(rendered,encoding='utf8',newline='\n')
        else:
            ensure(p.read_text(encoding='utf8')==rendered,'Report drift in '+name)
    print('Verified frozen host, prediction locks, paired trials, calendar files and historical results')


if __name__=='__main__':
    study(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'trials/advanced','--write' in sys.argv)
