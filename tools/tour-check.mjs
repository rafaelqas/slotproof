import {chromium} from 'playwright-core'
import fs from 'node:fs'
import path from 'node:path'
import assert from 'node:assert/strict'
import { pathToFileURL } from 'node:url'
const root=path.resolve(process.argv[2]||'.')
const b=await chromium.launch({channel:process.env.BROWSER_CHANNEL||'chrome'})
try{
 const p=await b.newPage({offline:true})
 const err=[]
 p.on('pageerror',e=>err.push(e.message))
 await p.goto(pathToFileURL(path.join(root,'index.html')).href)
 const result=await p.evaluate(()=>({images:Array.from(document.images,i=>i.naturalWidth),links:Array.from(document.links,a=>a.getAttribute('href'))}))
 assert.equal(result.images.length,9)
 assert.ok(result.images.every(w=>w>=1000))
 assert.ok(result.links.every(link=>fs.existsSync(path.join(root,link))))
 for (const id of ['materials','time','room']) {
   await p.locator('[data-key="'+id+'"]').click()
   assert.ok(await p.locator('#'+id).isVisible())
   assert.equal(await p.locator('article:visible').count(),1)
 }
 await p.setViewportSize({width:390,height:844})
 assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 await p.locator('nav a').first().click()
 assert.equal(await p.locator('nav button').count(),7)
 assert.ok(await p.locator('#approve').isDisabled())
 assert.deepEqual(err,[])
 console.log('OK: extracted offline tour, 9 images, '+result.links.length+' links, desk and initial block.')
} finally {await b.close()}
