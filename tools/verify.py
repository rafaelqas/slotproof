"""Independent verification. No calls to the app, model or Harness."""
from hashlib import sha256
from pathlib import Path
import csv
import json
import sys

from icalendar import Calendar

ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def verify_run(folder):
    run=read(folder/'run.json')
    records=read(folder/'trace.json')['records']
    agenda=read(folder/'agenda.json')
    source=(folder/'source.txt').read_text(encoding='utf8')
    digest=sha256(source.encode()).hexdigest()
    require(digest==agenda['sourceHash'],'Source hash mismatch')
    require([r['operation'] for r in run['receipts']]==['extract','deliver'],'Unexpected operations')
    for receipt in run['receipts']:
        for entry in receipt['inputs']+receipt['outputs']:
            name=entry['path']
            require(name in ['source.txt','desk.html','logic.js','trace.json','agenda.json','review.csv','review.html'],'Unknown receipt file')
            require(sha256((folder/name).read_bytes()).hexdigest()==entry['sha256'],'Changed file '+name)
        for entry in receipt['executor']:
            if entry['path'] in ['workshop.py','operations.json']:
                # The immutable v1 examples were created by the approved skill at b3433f0.
                expected=sha256((ROOT/'skill'/entry['path']).read_bytes()).hexdigest()
                if folder.resolve().is_relative_to(ROOT/'evidence') and entry['path']=='workshop.py':
                    expected='130d1a3285b8da4501e931c287e3aaa81b7a93297204e316fb5295b83becefae'
                if folder.resolve().is_relative_to(ROOT/'trials'/'demo') and entry['path']=='workshop.py':
                    expected='34d1296c55e334faf78297d3f423e0eadc3c1501cfee3e6133075685afd0589e'
                if folder.resolve().is_relative_to(ROOT/'trials'/'maintenance') and entry['path']=='workshop.py':
                    expected='b97904d1370be15771adeefd9af4f102543849c24fa6fa07d0608a88f90c4326'
                require(expected==entry['sha256'],'Changed skill')
    with (folder/'review.csv').open(encoding='utf-8-sig',newline='') as stream:
        csv_rows=list(csv.DictReader(stream))
    require(len(csv_rows)==len(records)==len(agenda['rows'])>0,'Missing notices')
    for i,(record,row,line) in enumerate(zip(records,agenda['rows'],csv_rows),1):
        raw='\n'.join(source.splitlines()[record['first']-1:record['last']])
        require(row['source']==record['text']==raw and record['raw']==row['raw'],'Source mismatch')
        require(row['id']==i==int(line['notice']),'Broken notice ID')
        require(record['finish']=='stop' and record['usage']['completion_tokens']>0,'Incomplete response')
        require(record['model']+'.gguf'==run['info']['file'],'Unexpected model')
        for k in ['title','host','room','bring']:
            if row['fields'][k]:
                a,b=row['spans'][k]
                require(raw[a:b]==row['fields'][k],'Ungrounded '+k)
    label=('before/' if folder.parent.name=='before' else '')+folder.name
    print(f'{label}: {len(records)} notices, both receipt chains and field spans verified')
    return agenda


def verify_exports(studio, exports):
    review=read(exports/'decisions.json')
    require(studio['sourceHash']==review['sourceHash'],'Wrong review')
    rows=review['rows']
    require(len(rows)==7,'Expected seven notices')
    for r,original in zip(rows,studio['rows'],strict=True):
        require(r['original']==original['fields'] and r['source']==original['source'] and r['raw']==original['raw'],'Lost original')
        if r['fields']!=r['original'] or r['decision']=='excluded':
            require(r['note'].strip(),'Missing reason')
    require([r['id'] for r in rows if r['decision']=='accepted']==[1,3,6],'Wrong approval set')
    require(rows[1]['decision']=='excluded','Old slot still open')
    require(rows[2]['fields']['room']=='Studio B' and 'Studio B' in rows[2]['source'],'Wrong move')
    v2='checks' in studio['rows'][2]
    if v2:
        require(all(r['original']==r['fields'] for r in rows),'Unexpected field edit in scripted review')
        require(json.loads(rows[2]['raw'])['room']=='','Expected first-pass omission')
        require(any(json.loads(c['raw'])['answer']=='Studio B' for c in studio['rows'][2]['checks']),'No model recovery')
        print('PASS  Spark recovered Studio B. No fields were typed by the scripted reviewer.')
    expected=[
        (1,'Ink Lab','Studio A','09:00','10:00','Ana','gloves'),
        (3,'Paper Fold','Studio B','10:15','11:00','Jo','paper'),
        (6,'Screen Print','Studio A','14:00','15:00','Ana','an apron' if v2 else 'apron'),
    ]
    raw=(exports/'workshops.ics').read_bytes()
    require(raw.endswith(b'\r\n') and all(len(line)<=75 for line in raw.split(b'\r\n')),'Invalid folding')
    calendar=Calendar.from_ical(raw)
    events=calendar.walk('VEVENT')
    with (exports/'approved.csv').open(encoding='utf-8-sig',newline='') as stream:
        table=list(csv.DictReader(stream))
    require(len(events)==len(table)==len(expected),'Wrong count')
    require(len({str(e['uid']) for e in events})==len(events),'Duplicate UID')
    for e,line,(num,title,room,start,end,host,bring) in zip(events,table,expected,strict=True):
        a,b=[e.decoded(k) for k in ('dtstart','dtend')]
        require(a.tzinfo is b.tzinfo is None and a.date()==b.date() and str(a.date())=='2027-02-06','Wrong date / timezone')
        actual=(int(e['X-SLOTPROOF-NOTICE']),str(e['summary']),str(e['location']),a.strftime('%H:%M'),b.strftime('%H:%M'))
        require(actual==(num,title,room,start,end),'Calendar mismatch')
        require(str(e['description'])==f'Host: {host}\nBring: {bring}','Wrong description')
        require(line==dict(notice=str(num),date='2027-02-06',title=title,room=room,start=start,end=end,host=host,bring=bring),'CSV mismatch')
        require(rows[num-1]['fields']=={k:v for k,v in line.items() if k!='notice'},'Review mismatch')
        print(f'PASS  #{num}  2027-02-06  {start}–{end}  {title:<14} {room}   {host}')
    print('PASS  3 events. No obsolete, cancelled, incomplete or unrelated notice exported.')


if __name__=='__main__':
    root=Path(sys.argv[1] if len(sys.argv)>1 else 'evidence')
    agenda=verify_run(root/'studio')
    for label in ['repeat','holdout','oficinas','oficinas-repeat']:
        if (root/label).exists():
            verify_run(root/label)
    if (root/'before').exists():
        for label in ['oficinas','oficinas-repeat']:
            verify_run(root/'before'/label)
    verify_exports(agenda,root/'exports')
