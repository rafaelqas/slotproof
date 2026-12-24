import {test} from 'node:test'
import assert from 'node:assert/strict'
import '../ui/logic.js'
const api=globalThis.SlotProof
const claims = () => api.begin([1,2].map(id=>({
  id, status:'confirmed', flags:[],
  fields:{title:'Lab '+id,host:'J'+id,room:'Room '+id,bring:'paper',date:'2027-01-04',start:'09:00',end:'10:00'}
})))
test('empty approvals cannot produce even a header-only agenda',()=>{
  assert.throws(()=>api.csv(claims()))
  assert.throws(()=>api.calendar(claims(),'hash'))
})
test('same venue after normalization and separate host overlaps',()=>{
  const rows=claims(), [a,b]=rows
  b.fields.room='ROOM-1'
  b.fields.host='J1'
  assert.deepEqual(api.conflicts(a,rows).map(c=>c.why),['Room overlap','Host overlap'])
  b.fields.start='10:00'
  b.fields.end='11:00'
  assert.deepEqual(api.conflicts(a,rows),[])
})
test('changed slot still collides with original, reopening closes export',()=>{
  const rows=claims(), [a,b]=rows
  a.decision='accepted'
  b.fields.title='Lab 1'
  b.fields.date='2027-02-02'
  b.status='change'
  assert.throws(()=>api.approved(rows))
  b.decision='excluded'
  assert.deepEqual(api.approved(rows),[a])
})
test('calendar-invalid and inverted sessions never pass',()=>{
  for(const bad of ['2027-02-29','2027-04-31','27/12/25','2027-00-10','']) assert.equal(api.validDate(bad),false)
  assert.ok(api.validDate('2028-02-29'))
  const rows=claims()
  for(const end of ['08:00','09:00','26:00','10:60','']) {
    rows[0].fields.end=end
    rows[0].note='Checked'
    assert.ok(api.blockers(rows[0],rows).length)
  }
})
test('a source reference catches changed and unsupported titles without substring matches',()=>{
  const rows=claims(), [a,b]=rows
  a.fields.title='Arte'
  b.status='change'
  b.source='Mudança para Parte'
  assert.deepEqual(api.conflicts(a,rows),[])
  b.source='Mudança (apelido de Arte).'
  for(const title of ['Art','']){
    b.fields.title=title
    assert.equal(api.conflicts(a,rows)[0].why,'Possible revision')
    assert.equal(api.conflicts(b,rows)[0].why,'Possible revision')
  }
})
test('an implicit update links the prior notice without importing old details',()=>{
  const rows=claims(), [a,b]=rows
  b.original.title=b.fields.title=''
  b.original.room=b.fields.room=''
  b.original.host=b.fields.host=''
  b.status='change'
  b.source='That class is moving to 14:00.'
  assert.equal(api.context(b,rows)[0].other.id,a.id)
  assert.ok(api.conflicts(a,rows).some(c=>c.why==='Possible revision'))
  a.decision='excluded'
  assert.equal(api.context(b,rows).length,1)
  assert.equal(b.fields.title,'')
  assert.equal(b.fields.room,'')
  assert.ok(api.blockers(b,rows).includes('Missing room'))
})
test('unrelated classes stay independent even with the same instructor',()=>{
  const rows=claims(),[a,b]=rows
  b.original.host=b.fields.host=a.fields.host
  b.source='Correction: Lab 2 now runs at 15:00.'
  b.status='change'
  b.fields.start='15:00'
  b.fields.end='16:00'
  assert.deepEqual(api.context(a,rows),[])
  assert.deepEqual(api.conflicts(a,rows),[])
})
test('changes and uncertainty require evidence of review',()=>{
  const rows=claims(), r=rows[0]
  r.fields.room='Updated'
  assert.ok(api.blockers(r,rows).length)
  r.note='   '
  r.status='tentative'
  assert.ok(api.blockers(r,rows).length)
  r.note='Venue confirmed'
  assert.deepEqual(api.blockers(r,rows),[])
  for (r.status of ['cancelled','invalid','other']) assert.ok(api.blockers(r,rows).length)
})
test('spreadsheet formulas neutralized, iCalendar lines escaped and folded on UTF-8 boundaries',()=>{
  const rows=claims(), r=rows[0]
  r.fields.title='  =SUM(A1,A2);\\\nEND:VEVENT\n'+('茶🎨'.repeat(50))
  r.note='Corrected'
  r.decision='accepted'
  assert.ok(api.csv(rows).includes('"\'  =SUM'))
  const calendar=api.calendar(rows,'a'.repeat(64))
  assert.equal(calendar.split('\r\n').filter(l=>l==='END:VEVENT').length,1)
  for(const line of calendar.split('\r\n')) assert.ok(Buffer.byteLength(line)<=75)
  assert.ok(calendar.replace(/\r\n /g,'').includes('A1\\,A2)\\;\\\\\\nEND:VEVENT'))
  assert.ok(!calendar.includes('Lab 2'))
})
