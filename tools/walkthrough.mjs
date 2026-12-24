// Scripted operator for the documented fixture. Does not generate or replace model outputs.
import fs from 'node:fs'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
import { execFileSync } from 'node:child_process'
import assert from 'node:assert/strict'
import { chromium } from 'playwright-core'

const root=path.resolve(process.argv[2]??'trials/advanced/tour')
for(const archived of ['evidence','trials/demo','trials/maintenance'])
  assert.notEqual(root.toLowerCase(),path.resolve(archived).toLowerCase(),'Keep archived demos immutable')
const studio=path.join(root,'studio')
const images=path.join(root,'images')
const exportsDir=path.join(root,'exports')
for (const folder of [images,exportsDir]) fs.mkdirSync(folder,{recursive:true})
const read=name=>JSON.parse(fs.readFileSync(path.join(studio,name),'utf8'))
const run=read('run.json'), trace=read('trace.json'), {info}=run
const browser=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'chrome',headless:true})
try {
  const context=await browser.newContext({viewport:{width:1320,height:1020},locale:'en-GB',offline:true})
  const page=await context.newPage()
  page.setDefaultTimeout(7000)
  const errors=[]
  page.on('pageerror',error=>errors.push(error.message))
  const capture=async name=>page.screenshot({path:path.join(images,name+'.png'),fullPage:true})
  const on=id=>page.locator('#'+id)
  const notice=id=>page.locator('nav button[data-id="'+id+'"]').click()
  const download=async id=>{
    const [file]=await Promise.all([page.waitForEvent('download'),on(id).click()])
    await file.saveAs(path.join(exportsDir,file.suggestedFilename()))
  }
  await page.goto(pathToFileURL(path.join(studio,'review.html')).href)
  assert.equal(await page.locator('nav button').count(),7)
  assert.ok(await on('ics').isDisabled())
  assert.ok(await on('approve').isDisabled())
  assert.match(await on('alerts').textContent(),/Room overlap/)
  await capture('02-conflict')
  await notice(3)
  assert.match(await on('alerts').textContent(),/Competing notice/)
  assert.ok(await on('approve').isDisabled())
  assert.equal(await on('room').inputValue(),'Studio B')
  assert.match(await page.locator('.checks').innerText(),/Studio B/)
  assert.match(await page.locator('.comparison').innerText(),/Studio A/)
  await page.locator('summary').click()
  await capture('03-recovery')
  await notice(2)
  await on('note').fill('Superseded by the move in notice 3. Same class and instructor.')
  await on('exclude').click()
  // "Take it off" belongs to the explicitly named Clay Time cancellation.
  await notice(3)
  assert.doesNotMatch(await on('alerts').textContent(),/Possible revision/)
  await notice(4)
  assert.ok(await on('approve').isDisabled())
  await on('note').fill('Lines 8–9 withdraw Clay Time, not Paper Fold.')
  await on('exclude').click()
  await notice(3)
  assert.equal(await on('room').inputValue(),'Studio B')
  assert.ok(await on('approve').isDisabled())
  await on('note').fill('Line 6 explicitly moves Paper Fold to Studio B at 10:15. Old slot excluded.')
  await on('approve').click()
  for(const id of [1,6]) {await notice(id); await on('approve').click()}
  await notice(7)
  assert.ok(await on('approve').isDisabled())
  await on('note').fill('Instruction, no workshop.')
  await on('exclude').click()
  await notice(5)
  assert.ok(await on('approve').isDisabled())
  await notice(3)
  await capture('04-confirmation')
  for(const id of ['save','csv','ics']) await download(id)
  await on('preview').click()
  assert.equal(await page.locator('article').count(),3)
  await capture('05-programme')
  await page.emulateMedia({media:'print'})
  assert.ok(!await page.locator('main').isVisible())
  await page.emulateMedia({media:'screen'})
  await on('close').click()
  await notice(2)
  await page.getByRole('button',{name:'Reopen'}).click()
  assert.match(await on('summary').textContent(),/1approved|1 approved/)
  page.once('dialog',d=>d.accept())
  await on('file').setInputFiles(path.join(exportsDir,'decisions.json'))
  await page.waitForFunction(()=>document.querySelectorAll('nav .ok').length===3)
  await page.setViewportSize({width:390,height:844})
  await notice(3)
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
  await page.setViewportSize({width:1200,height:760})
  assert.deepEqual(errors,[])
  const python=path.resolve('.venv/Scripts/python.exe')
  const verified=execFileSync(python,['-X','utf8','tools/verify.py',root],{encoding:'utf8'})
  console.log(verified)
  fs.writeFileSync(path.join(exportsDir,'verification.txt'),verified)
  const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
  const report=async (title,body,name)=>{
    const html='<!doctype html><html lang="en"><meta charset="utf-8"><title>'+title+'</title><style>'+
      'body{margin:0;background:#f5f4ed;color:#12342e;font:18px/1.5 Segoe UI,Arial,sans-serif}header{padding:17px 56px;background:#12342e;color:#d8fa74;font-weight:600}main{padding:24px 56px}h1{font:46px Georgia;letter-spacing:-1.4px;margin:0 0 25px}h2{font:600 15px Consolas;text-transform:uppercase;color:#02614e;letter-spacing:1px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:white;border-left:5px solid #a2c452;font:19px/1.5 Consolas,monospace;padding:17px;margin:10px 0 23px}p{margin:8px 0}code{font:16px Consolas}footer{font-size:15px;margin-top:18px}</style>'+
      '<header>SlotProof &nbsp; / &nbsp; Local run record &nbsp; · &nbsp; '+esc(info.started)+'</header><main><h1>'+title+'</h1>'+body+'</main></html>'
    fs.writeFileSync(path.join(images,name+'.html'),html)
    await page.goto(pathToFileURL(path.join(images,name+'.html')).href)
    await capture(name)
  }
  const record=trace.records[2]
  const check=trace.auxiliary.find(c=>c.notice===3&&c.key==='room')
  assert.equal(JSON.parse(check.raw).answer,'Studio B')
  await report('The room was there all along',
    '<h2>source.txt &nbsp; / &nbsp; notice 03 · line '+record.first+'</h2><pre>'+esc(record.text)+'</pre>'+
    '<h2>trace.json &nbsp; / &nbsp; '+esc(record.model)+' · '+record.seconds+' s · '+record.usage.completion_tokens+' generated tokens</h2>'+
    '<pre>'+esc(record.raw)+'</pre><h2>Local follow-up · '+esc(check.question)+' · '+check.seconds+' s</h2>'+
    '<pre>'+esc(JSON.stringify(check.options))+'  →  '+esc(check.raw)+'</pre>'+
    '<h2>run.json &nbsp; / &nbsp; SparkACEHarness '+info.harness.slice(0,10)+' · StructuredSkillExecutor</h2>'+
    '<p>'+esc(info.transport)+' · 8 CPU threads</p><pre>'+
    run.receipts.map(r=>esc(r.operation.padEnd(9)+' → '+r.outputs.map(v=>v.path).join(', ')+'    '+info[r.operation+'Ms']/1000+' s')).join('\n')+
    '\nReceipts '+esc(run.checks.receipts)+'   ·   CSV '+esc(run.checks.csv)+'   ·   '+run.checks.notices+' notices</pre>'+
    '<code>'+esc(info.model)+' @ '+esc(info.revision)+'</code><footer>Recorded responses from the same model. An empty string is an allowed abstention.</footer>','01-inference')
  const ics=fs.readFileSync(path.join(exportsDir,'workshops.ics'),'utf8')
  const event=ics.split('BEGIN:VEVENT')[2].split('END:VEVENT')[0]
  await report('Reopen the calendar',
    '<h2>workshops.ics &nbsp; / &nbsp; second event · excerpt</h2><pre>'+esc(event.trim().split(/\r?\n/).filter(l=>/^(DTSTART|DTEND|SUMMARY|LOCATION|DESCRIPTION|X-)/.test(l)).join('\n'))+
    '</pre><h2>tools/verify.py &nbsp; / &nbsp; independent readback with icalendar</h2><pre>'+esc(verified.trim())+
    '</pre><footer>Scripted review on synthetic notices. The check compares both exports to the decision log and the expected schedule.</footer>','06-verification')
} finally {
  await browser.close()
}
