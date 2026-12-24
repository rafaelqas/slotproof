"""Independent of inference, use the shipped traces to recompute release statistics."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_call
from sys import executable
import re
from measure import read, compare, ensure
from check import check
from readback import audit
from field_report import table

root=Path(__file__).resolve().parents[1]
for file in (root/'trials').rglob('run.json'):
    check(file.parent)
for name,arms in [('diagnostic',['base','roles','targeted','choice']),('sealed',['base','choice'])]:
    folder=root/'trials'/name
    result=compare(name,folder,arms)
    ensure(read(folder/'metrics.json')==result,'Score table drift in '+name)
    print(name, 'paired field metrics match')
    if name=='sealed':
        output={k:audit(root/'lab'/name,folder/k) for k in arms}
        ensure(output==read(folder/'readback.json'),'Calendar summary drift')
        ensure(table(folder)==(folder/'scores.md').read_text(encoding='utf8'),'Table drift')
        print('Reopened both ICS downloads and reproduced totals')
        lock=read(root/'lab'/name/'lock.json')
        with TemporaryDirectory() as d:
            new=Path(d)/'fixture'
            check_call([executable,'-I','-B',str(root/'lab'/'make_bank.py'),lock['seed'],str(new)])
            ensure(lock==read(new/'lock.json'),'Fixture regeneration mismatch')
check_call([executable,'-X','utf8',str(root/'tools'/'verify.py'),str(root/'trials'/'demo')])
check_call([executable,'-X','utf8',str(root/'tools'/'verify.py'),str(root/'evidence')])
for md in [root/'README.md',*(root/'docs').glob('*.md'),root/'trials/sealed/scores.md']:
    for href in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
        if '://' not in href:
            ensure((md.parent/href.split('#')[0]).exists(),f'Broken link {href} in {md.name}')
print('OK: paired results, frozen bank, both demo revisions and local document links')
