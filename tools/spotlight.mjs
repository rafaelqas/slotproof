// Read-only browser views on real deliveries. No edits, calls or approvals.
import { chromium } from 'playwright-core'
import path from 'node:path'
import fs from 'node:fs'
import { pathToFileURL } from 'node:url'
import assert from 'node:assert/strict'

const root=path.resolve(process.argv[2]||'trials/advanced')
const out=path.join(root,'tour/images')
fs.mkdirSync(out,{recursive:true})
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'chrome'})
try {
  const page=await browser.newPage({offline:true,locale:'en-GB',viewport:{width:1350,height:1030}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  const results=[]
  for(const [group,id,name] of [
    ['contrast',8,'materials'],['contrast',3,'time'],['sealed',24,'room']
  ]){
    const file=path.join(root,group,'adaptive','review.html')
    await page.goto(pathToFileURL(file).href)
    await page.locator('nav button[data-id="'+id+'"]').click()
    const row=JSON.parse(fs.readFileSync(path.join(path.dirname(file),'agenda.json'),'utf8')).rows[id-1]
    for(const [key,value] of Object.entries(row.fields))
      assert.equal(await page.locator('#'+key).inputValue(),value)
    assert.ok(row.checks.length>0)
    assert.ok(await page.locator('#ics').isDisabled())
    await page.locator('summary').click()
    const panel=await page.locator('details').textContent()
    for(const c of row.checks) assert.ok(panel.includes(c.request) && panel.includes(c.raw))
    await page.screenshot({path:path.join(out,name+'.png'),fullPage:true})
    const held=await page.locator('#approve').isDisabled()
    results.push({group,id,held,fields:row.fields})
    await page.setViewportSize({width:390,height:844})
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    await page.setViewportSize({width:1350,height:1030})
  }
  assert.deepEqual(errors,[])
  console.log(JSON.stringify(results))
} finally {await browser.close()}
