"""Check actual browser downloads against the independently specified release slate."""
from pathlib import Path
import json
import sys
from icalendar import Calendar


def read(p):
    return json.loads(p.read_text(encoding="utf8"))


def audit(dataset,base):
    slate = {row['id']:row['fields'] for row in read(dataset/'calendar.json')}
    entries=read(dataset/'key.json')
    desk=read(base/'audit.json')
    assert len(entries)==desk['count']==len(desk['ready'])+len(desk['held'])
    related=[(i,row['parent']) for i,row in enumerate(entries,1) if row.get('parent')]
    found=[i for i,p in related if p in desk['links'][str(i)]]
    actual={}
    if desk['approved']:
        raw=(base/'audit.ics').read_bytes()
        assert all(len(line)<=75 for line in raw.split(b'\r\n'))
        events=Calendar.from_ical(raw).walk('VEVENT')
        assert len({str(e['uid']) for e in events})==len(events)
        for event in events:
            key=int(event['X-SLOTPROOF-NOTICE'])
            a,b=event.decoded('dtstart'),event.decoded('dtend')
            assert a.tzinfo is b.tzinfo is None and a.date()==b.date() and a<b
            assert key not in actual
            actual[key]=[str(event['summary']),str(event['location']),str(a.date()),
                         a.strftime('%H:%M'),b.strftime('%H:%M'),str(event['description'])]
    assert sorted(actual)==sorted(desk['approved'])
    return dict(held=len(desk['held']),ready=desk['ready'],referenceTargets=len(related),linked=found,
                expected=len(slate),exported=len(actual),correct=sum(slate.get(i)==e for i,e in actual.items()),
                omitted=sorted(slate.keys()-actual.keys()),unexpected=sorted(actual.keys()-slate.keys()),
                wrong={str(k):v for k,v in actual.items() if k in slate and v!=slate[k]})


if __name__=='__main__':
    dataset,folder,*arms=sys.argv[1:]
    result={a:audit(Path('lab')/dataset,Path(folder)/a) for a in arms}
    print(json.dumps(result,indent=2,ensure_ascii=False))
    (Path(folder)/'readback.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
