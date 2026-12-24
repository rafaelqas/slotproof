import {test} from 'node:test'
import assert from 'node:assert/strict'
import '../ui/logic.js'
const api=globalThis.SlotProof
const pair=()=>api.begin(['Cerâmica','Barro'].map((title,i)=>({
  id:i+1,status:'confirmed',flags:[],source:title,
  fields:{title,room:['Ateliê','Atelie'][i],host:['José','Jose'][i],bring:'',
          date:'2027-10-22',start:'11:00',end:'12:00'}
})))

test('accent-insensitive comparisons preserve display values',()=>{
  const rows=pair()
  assert.deepEqual(api.conflicts(rows[0],rows).map(c=>c.why),['Room overlap','Host overlap'])
  assert.equal(rows[0].fields.room,'Ateliê')
  rows[1].fields.title='Cera\u0302mica'
  assert.equal(api.conflicts(rows[1],rows)[0].why,'Competing notice')
})
test('an incidental pronoun in a named cancellation does not block the preceding workshop',()=>{
  const rows=pair(), [first,next]=rows
  next.status='cancelled'
  next.fields.start='13:00'
  next.fields.end='14:00'
  next.source='Barro was cancelled. Please take it off the board.'
  assert.deepEqual(api.conflicts(first,rows),[])
  next.source='That class was cancelled. Please take it off the board.'
  assert.equal(api.context(first,rows)[0]?.other.id,next.id)
})
for(const flag of ['Check withdrawal language','Check for an earlier version']){
  test(flag+' links a confirmed alias across dates and blocks the stale original',()=>{
    const rows=pair(),[old,update]=rows
    update.fields.date=update.original.date='2027-11-01'
    update.flags=[flag]
    update.source='Barro (apelido de Ceramica)'
    assert.equal(api.context(old,rows)[0]?.other.id,2)
    assert.equal(api.conflicts(old,rows)[0]?.why,'Possible revision')
    assert.equal(api.conflicts(update,rows)[0]?.why,'Possible revision')
    update.source='Barro (apelido de Ceramicas)'
    assert.deepEqual(api.conflicts(old,rows),[])
    update.fields.title='Ceramica'
    assert.equal(api.conflicts(old,rows)[0]?.why,'Competing notice')
    update.decision='excluded'
    assert.deepEqual(api.conflicts(old,rows),[])
  })
}
test('calendar drops forbidden controls and preserves escaped newlines and accents',()=>{
  const rows=pair().slice(0,1),r=rows[0]
  r.fields.bring='A\0\x01\x08\x0b\x0c\x0e\x1f\x7fB\r\nC'
  r.note='Verified'
  r.decision='accepted'
  const file=api.calendar(rows,'source')
  assert.doesNotMatch(file,/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/)
  assert.ok(file.includes('Bring: AB\\nC'))
  assert.ok(file.includes('LOCATION:Ateliê'))
})
