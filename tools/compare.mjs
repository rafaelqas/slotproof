// Inspect the *delivered files* in Chrome offline, including the original failure.
import { chromium } from 'playwright-core'
import fs from 'node:fs'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
import assert from 'node:assert/strict'

const root=path.resolve(process.argv[2]||'runs/portuguese')
const pre=path.resolve(process.argv[3]||'evidence/before')
assert.notEqual(root.toLowerCase(),path.resolve('evidence').toLowerCase(),'Keep historical results immutable')
assert.notEqual(root.toLowerCase(),path.resolve('trials/maintenance').toLowerCase(),'Keep V2.1 immutable')
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'chrome'})
try {
  const page=await browser.newPage({offline:true,viewport:{width:1320,height:1020},locale:'en-GB'})
  const results=[]
  let reference
  fs.mkdirSync(path.join(root,'images'),{recursive:true})
  for(const [stage,folder] of [['before',pre],['after',root]]) {
    for(const run of ['oficinas','oficinas-repeat']) {
      const base=path.join(folder,run)
      const read=name=>JSON.parse(fs.readFileSync(path.join(base,name),'utf8'))
      const {info}=read('run.json')
      const {prompt,schema,records}=read('trace.json')
      const input={model:info.sha256,revision:info.revision,runtime:info.serverSha256,
        cpu:info.cpu,harness:info.harness,settings:info.sampler,
        command:info.command.map((arg,i)=>info.command[i-1]==='--port'?'PORT':arg),
        prompt,schema,claims:records.map(r=>[r.text,r.raw])}
      reference??=input
      assert.deepEqual(input,reference)
      await page.goto(pathToFileURL(path.join(base,'review.html')).href)
      assert.equal(await page.locator('nav button').count(),10)
      const checks=[]
      for(let id=1;id<=10;id++){
        await page.locator('nav button[data-id="'+id+'"]').click()
        const blocked=await page.locator('#approve').isDisabled()
        const reasons=await page.locator('#why').innerText()
        const alerts=await page.locator('#alerts').textContent()
        checks.push({id,blocked,reasons,alerts})
        if(id===6&&run==='oficinas') {
          await page.screenshot({path:path.join(root,'images','alias-'+stage+'.png'),fullPage:true})
        }
      }
      assert.equal(checks[5].blocked,stage==='after')
      assert.equal(checks[5].alerts.includes('Possible revision'),stage==='after')
      if(stage==='before') assert.match(checks[2].alerts,/Unsupported title/)
      else {
        assert.match(checks[2].alerts,/Check for an earlier version/)
        assert.match(checks[6].alerts,/Check for an earlier version/)
      }
      assert.match(checks[7].alerts,/time zone/)
      assert.match(checks[9].alerts,/Multiple time options/)
      if(stage==='after') assert.ok(checks.every(c=>c.blocked))
      results.push({stage,run,started:info.started,checks})
      console.log(stage,run,'initial approvals blocked',checks.filter(c=>c.blocked).length,'of 10')
    }
  }
  fs.writeFileSync(path.join(root,'comparison.json'),JSON.stringify({sameFirstPass:true,results},null,2)+'\n')
} finally {await browser.close()}
