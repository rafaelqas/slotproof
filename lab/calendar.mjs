// Post-run measurement only. IDs come from a precommitted schedule, never from model output.
import { chromium } from 'playwright-core'
import fs from 'node:fs'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
import assert from 'node:assert/strict'

const [dataset,folder,...arms]=process.argv.slice(2)
const assisted=arms[0]==='--scripted-review'
if (assisted) {
  assert.deepEqual([dataset,...arms],['sealed','--scripted-review','choice'])
  arms.shift()
}
const scheduleFile=path.isAbsolute(dataset)?dataset:path.join('lab',dataset,'calendar.json')
const schedule=JSON.parse(fs.readFileSync(scheduleFile,'utf8'))
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'chrome',headless:true})
try {
  for (const arm of arms) {
    const root=path.resolve(folder,arm)
    const output=assisted?path.resolve(folder,'assisted'):root
    if(assisted) fs.mkdirSync(output,{recursive:true})
    const page=await browser.newPage({offline:true,locale:'en-GB'})
    page.setDefaultTimeout(8000)
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    await page.goto(pathToFileURL(path.join(root,'review.html')).href)
    const count=await page.locator('nav button').count()
    const open=id=>page.locator('nav button[data-id="'+id+'"]').click()
    const byId=name=>page.locator('#'+name)
    assert.ok(count>0 && await byId('ics').isDisabled())
    const held=[],ready=[],links={},approved=[]
    for(let i=1;i<=count;i++){
      await open(i)
      const reasons=await byId('why').textContent()
      if(await byId('approve').isDisabled()) held.push([i,reasons])
      else ready.push(i)
      links[i]=await page.locator('#alerts button').evaluateAll(bs=>bs.map(b=>Number(b.textContent.match(/^#(\d+)/)[1])))
    }
    for(const id of schedule.map(s=>s.id)){
      await open(id)
      // Optional post-score simulation. Never run these edits for either measured arm.
      if(assisted && (id===23 || id===28)){
        if(id===23){
          assert.equal(await byId('room').inputValue(),'')
          await byId('room').fill('Varanda')
        }
        assert.equal(await byId('bring').inputValue(),id===23?'Material incluso':'Supplies')
        await byId('bring').fill('')
        await byId('note').fill(id===23?'Varanda is the venue. Materials are included.':'Supplies included. Nothing to bring.')
      }
      if(await byId('approve').isDisabled()) continue
      await byId('approve').click()
      approved.push(id)
    }
    if(approved.length) {
      for(const name of assisted?['ics','csv','save']:['ics']) {
        const [file]=await Promise.all([page.waitForEvent('download'),byId(name).click()])
        await file.saveAs(path.join(output,name==='ics'?'audit.ics':file.suggestedFilename()))
      }
    } else assert.ok(await byId('ics').isDisabled())
    assert.deepEqual(errors,[])
    fs.writeFileSync(path.join(output,'audit.json'), JSON.stringify({count,ready,held,links,approved,assisted:assisted||undefined},null,2)+'\n')
    console.log(path.basename(output), {count,ready,approved})
    await page.close()
  }
} finally {await browser.close()}
