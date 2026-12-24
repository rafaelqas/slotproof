import { test } from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import '../ui/logic.js'

const api=globalThis.SlotProof
const read=folder=>api.begin(JSON.parse(fs.readFileSync('evidence/'+folder+'/agenda.json','utf8')).rows)
test('recorded holdout outcomes remain blocked under adverse inputs',()=>{
  const rows=read('holdout')
  for(const id of [1,2,3,4,6,7,8,9,10,12,13,14,15]) {
    const r=rows[id-1]
    assert.ok(api.blockers(r,rows).length,'Expected review for '+id)
  }
  assert.ok(rows[3].flags.includes('Check uncertainty'))
  assert.ok(rows[14].flags.includes('Instruction-like text'))
  assert.equal(rows[8].fields.start,'')
  assert.equal(rows[13].fields.date,'')
  assert.equal(rows[10].fields.room,'Loft 2')
  assert.deepEqual(api.blockers(rows[10],rows),[])
})
test('recorded Studio B omission is visible and guarded',()=>{
  const rows=read('studio'), moved=rows[2]
  assert.equal(moved.fields.room,'')
  assert.match(moved.source,/Studio B/)
  assert.ok(api.blockers(moved,rows).includes('Missing room'))
  assert.ok(api.conflicts(rows[0],rows).some(c=>c.id===2))
  assert.ok(api.conflicts(moved,rows).some(c=>c.id===2))
})
const engine=path.resolve('.local/harness/packages/core/src/skills/structured-executor.js')
test('upstream Harness rejects an input changed between preparation and execution',
  {skip:!fs.existsSync(engine)||!fs.existsSync('.venv/Scripts/python.exe')},async()=>{
    const {StructuredSkillExecutor}=await import('../.local/harness/packages/core/src/skills/structured-executor.js')
    const executor=new StructuredSkillExecutor({directory:path.resolve('.local/harness/resources/python')})
    const directory=fs.mkdtempSync(path.join(os.tmpdir(),'slotproof-'))
    const source=path.join(directory,'source.txt')
    try {
      fs.writeFileSync(source,'First version')
      await assert.rejects(executor.execute({
        directory,python:path.resolve('.venv/Scripts/python.exe'),signal:new AbortController().signal,
        skill:{id:'slotproof',executor:'operations.json'},baseDirectory:path.resolve('skill'),
        operation:'extract',parameters:{source:'source.txt',trace:'trace.json'},
        authorize: async ({tool})=>{if(tool==='write') fs.writeFileSync(source,'Last-minute edit')}
      }), /input or execution contract changed/)
      assert.ok(!fs.existsSync(path.join(directory,'trace.json')))
    } finally { fs.unlinkSync(source);fs.rmdirSync(directory) }
  })
