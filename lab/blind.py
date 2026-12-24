"""Two-phase external assessment. The run command has no answer-file argument."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

from measure import ensure, read, ROOT
from check import check

FILES=('run.mjs','package.json','skill/workshop.py','skill/SKILL.md','skill/operations.json',
       'ui/desk.html','ui/desk.js','ui/logic.js','ui/style.css')
OUTPUTS=('run.json','source.txt','trace.json','desk.html','logic.js','review.html','review.csv',
         'agenda.json','server.log')


def hashes(base, names):
    return {name:sha256((base/name).read_bytes()).hexdigest() for name in names}


def write(path, value):
    with path.open('x',encoding='utf8',newline='\n') as stream:
        json.dump(value,stream,ensure_ascii=False,indent=2)
        stream.write('\n')


def input_digest(path):
    return sha256(path.read_text(encoding='utf-8-sig').encode()).hexdigest()


def verify_snapshot(stage):
    lock=read(ROOT/'lab/frozen.json')
    ensure(hashes(stage,FILES)==lock['files'],'Use the exact frozen product snapshot')
    return lock


def run(stage, bulletin, destination):
    stage,bulletin,destination=stage.resolve(),bulletin.resolve(),destination.resolve()
    lock=verify_snapshot(stage)
    ensure(stage!=ROOT and not (stage/'lab').exists(),'Use a separate product-only stage')
    ensure(not destination.exists(),'Choose a fresh output path')
    digest=input_digest(bulletin)
    check_call(['node','run.mjs',str(bulletin),str(destination)],cwd=stage)
    check(destination)
    verify_snapshot(stage)
    ensure(digest==hashes(destination,['source.txt'])['source.txt'],'Input changed')
    write(destination/'prediction-lock.json',dict(snapshot=lock,outputs=hashes(destination,OUTPUTS)))
    print('Seal this digest before requesting the key:',hashes(destination,['prediction-lock.json'])['prediction-lock.json'])


def validate_key(entries,slate,n):
    ensure(len(entries)==n,'Wrong number of notices')
    for i,row in enumerate(entries,1):
        vals=row['labels']
        ensure(isinstance(vals,list) and len(vals)==8 and all(isinstance(v,str) for v in vals),
               f'Expected eight strings at {i}')
        ensure(vals[0] in ('confirmed','change','tentative','cancelled','other'),'Invalid intent')
        ensure(isinstance(row['language'],str) and row['language'].strip(),'Missing language')
        if 'parent' in row:
            ensure(type(row['parent']) is int and 0<row['parent']<i,'Expected earlier parent ID')
    ids=[r['id'] for r in slate]
    ensure(len(set(ids))==len(ids) and all(type(i) is int and 1<=i<=n for i in ids),'Invalid slate')
    for row in slate:
        ensure(len(row['fields'])==6 and all(isinstance(v,str) for v in row['fields']),'Invalid event')


def grade(base, answers, digest, key_digest):
    # Run on the evaluator's machine after receiving the full frozen output directory.
    ensure(__debug__,'Use standard Python with assertions enabled')
    from assessment import assessment
    base,answers=base.resolve(),answers.resolve()
    ensure(not (base/'assessment.json').exists(),'Keep the original grade')
    ensure(hashes(base,['prediction-lock.json'])['prediction-lock.json']==digest,'Changed prediction lock')
    lock=read(base/'prediction-lock.json')
    ensure(lock['snapshot']==verify_snapshot(ROOT),'Wrong snapshot')
    ensure(hashes(base,OUTPUTS)==lock['outputs'],'Changed predictions')
    check(base)
    ensure(hashes(answers,['lock.json'])['lock.json']==key_digest,'Wrong key commitment')
    seal=read(answers/'lock.json')['sha256']
    for name,value in hashes(answers,['key.json','calendar.json']).items():
        ensure(seal[name]==value,'Changed answer file')
    ensure(seal['input.txt']==lock['outputs']['source.txt'],'Wrong bulletin')
    entries,slate=read(answers/'key.json'),read(answers/'calendar.json')
    validate_key(entries,slate,len(read(base/'agenda.json')['rows']))
    with TemporaryDirectory() as tmp:
        ids=Path(tmp)/'ids.json'
        write(ids,[{'id':r['id']} for r in slate])
        check_call(['node',str(ROOT/'lab/calendar.mjs'),str(ids),str(base.parent),base.name])
    controls,_,_,result=assessment(base,[r['labels'] for r in entries],answers)
    ensure(hashes(base,OUTPUTS)==lock['outputs'],'Changed predictions during grading')
    write(base/'assessment.json',dict(predictions=digest,key=key_digest,controls=controls,result=result))
    print('Exact eight-field notices:',result['delivered']['allValues'],'of',len(entries))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    cmds=parser.add_subparsers(dest='command',required=True)
    p=cmds.add_parser('run')
    for name in ('stage','bulletin','destination'):
        p.add_argument(name,type=Path)
    p=cmds.add_parser('grade')
    p.add_argument('base',type=Path)
    p.add_argument('answers',type=Path)
    p.add_argument('digest')
    p.add_argument('key_digest')
    args=vars(parser.parse_args())
    fn={'run':run,'grade':grade}[args.pop('command')]
    fn(**args)
