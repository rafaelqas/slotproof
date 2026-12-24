// Exercise the exact downloaded HTML, with the network disabled.
import { chromium } from 'playwright-core'
import { readFileSync, writeFileSync } from 'node:fs'
import { resolve, join } from 'node:path'
import { pathToFileURL } from 'node:url'
import assert from 'node:assert/strict'

const root=resolve(process.argv[2]||'trials/maintenance')
const journal=JSON.parse(readFileSync(join(root,'exports/decisions.json'),'utf8'))
const before=process.argv.includes('--reproduce')
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'chrome'})
const report={}
try {
  for(const mode of ['edit','reset']){
    const page=await browser.newPage({offline:true})
    page.setDefaultTimeout(6000)
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    await page.goto(pathToFileURL(join(root,'studio/review.html')).href)
    const field=id=>page.locator('#'+id)
    const open=id=>page.locator('nav button[data-id="'+id+'"]').click()
    const ids=()=>page.locator('nav button:has(.ok)').evaluateAll(nodes=>nodes.map(b=>Number(b.dataset.id)))
    const restore=async data=>{
      const dialog=page.waitForEvent('dialog')
      const fill=field('file').setInputFiles({name:'decisions.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(data))})
      const d=await dialog
      await d.accept()
      await fill
      await page.waitForFunction(()=>!document.querySelector('#file').value)
      return d.type()
    }
    const save=async()=>{
      const [file]=await Promise.all([page.waitForEvent('download'),field('save').click()])
      return JSON.parse(readFileSync(await file.path(),'utf8'))
    }
    assert.equal(await restore(journal),'confirm')
    assert.deepEqual(await ids(),[1,3,6])
    await open(5)
    if(mode==='edit'){
      await field('room').fill('Studio A')
      await field('start').fill('09:00')
      await field('end').fill('10:00')
    }else{
      await field('title').fill('Another course')
      await open(1)
      await page.getByRole('button',{name:'Reopen'}).click()
      await field('title').fill('Book Arts')
      await field('note').fill('Organizer corrected the title')
      await field('approve').click()
      await open(5)
      assert.deepEqual(await ids(),[1,3,6])
      await page.getByRole('button',{name:'Reset fields'}).click()
    }
    const approved=await ids()
    if(!before){
      assert.match(await field('revoked').textContent(),/#1\b/)
      assert.deepEqual(approved,[3,6])
      if(mode==='edit' && process.argv.includes('--record'))
        await page.screenshot({path:join(root,'images/revoked.png'),fullPage:true})
    }
    const saved=await save()
    const exportEnabled=await field('ics').isEnabled()
    await page.reload()
    const result=await restore(saved)
    report[mode]={approved,exportEnabled,restore:result}
    console.log(mode,report[mode])
    assert.deepEqual(approved,before?[1,3,6]:[3,6])
    assert.equal(result,before?'alert':'confirm')
    assert.equal(exportEnabled,!before)
    if(!before){
      assert.deepEqual(await ids(),[3,6])
      assert.deepEqual(await save(),saved)
      if(mode==='reset') assert.equal(saved.rows[0].note,'Organizer corrected the title')
      const bad=structuredClone(saved)
      bad.rows[0].decision='accepted'
      assert.equal(await restore(bad),'alert')
      assert.deepEqual(await save(),saved)
      const [ics]=await Promise.all([page.waitForEvent('download'),field('ics').click()])
      const text=readFileSync(await ics.path(),'utf8')
      assert.deepEqual([...text.matchAll(/X-SLOTPROOF-NOTICE:(\d+)/g)].map(m=>Number(m[1])),[3,6])
      await open(5)
      await field('title').fill('No clash')
      await field('room').fill('Outside')
      assert.deepEqual(await ids(),[3,6])
      const manual=structuredClone(saved)
      manual.rows[5].fields.bring='gloves\u0001 and an apron\u007f'
      manual.rows[5].note='Edited material'
      assert.equal(await restore(manual),'confirm')
      const [clean]=await Promise.all([page.waitForEvent('download'),field('ics').click()])
      const calendar=readFileSync(await clean.path(),'utf8')
      assert.doesNotMatch(calendar,/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/)
      assert.ok(calendar.includes('gloves and an apron'))
      report[mode].controlCharactersRemoved=true
    }
    assert.deepEqual(errors,[])
    await page.close()
  }
  if(!before && process.argv.includes('--record')) writeFileSync(join(root,'journal.json'),JSON.stringify(report,null,2)+'\n')
} finally { await browser.close() }
