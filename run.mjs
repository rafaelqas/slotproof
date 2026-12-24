import fs from 'node:fs'
import path from 'node:path'
import os from 'node:os'
import net from 'node:net'
import { spawn, execFileSync, spawnSync } from 'node:child_process'
import { createHash, randomBytes } from 'node:crypto'
import { setTimeout as sleep } from 'node:timers/promises'
import { once } from 'node:events'
import { createEdgeModelGateway } from './.local/harness/packages/core/src/model/edge-model-gateway.js'
import { StructuredSkillExecutor } from './.local/harness/packages/core/src/skills/structured-executor.js'
import { deliverableProblem, extractDates, ungroundedDateProblem } from './.local/harness/packages/core/src/policy/delivery-check.js'

const root = import.meta.dirname
const local = path.join(root,'.local')
const harness = path.join(local,'harness')
const python = path.join(root,'.venv','Scripts','python.exe')
const server = path.join(local,'cpu','llama-server.exe')
const model = 'Spark-X2.6-1.7B-Q4_K_M'
const weights = path.join(local, model + '.gguf')
const expected = '7abd9859c10924be3c583945456fa9b25d0569484876105a7b7376f7938fffb7'
const commit = '241b2d51e9c5c8c6a12287e90ab6e1eddf0f18a6'
const revision = '547ea7e236a6021ff027eab8e393f1bc38b6de81'
const input = path.resolve(process.argv[2] ?? 'examples/studio.txt')
const directory = path.resolve(process.argv[3] ?? 'runs/' + Date.now())
const here = n => path.join(directory,n)
const read = n => fs.readFileSync(here(n),'utf8')
const write = (n,obj) => fs.writeFileSync(here(n),JSON.stringify(obj,null,2)+'\n')
const exec = (file,args) => execFileSync(file,args,{encoding:'utf8',windowsHide:true}).trim()
async function hash(file) {
  const h = createHash('sha256')
  for await (const chunk of fs.createReadStream(file)) h.update(chunk)
  return h.digest('hex')
}
const git = (...args) => exec('git',['-C',harness,...args])
if (git('rev-parse','HEAD') !== commit || git('status','--porcelain','--untracked-files=no'))
  throw Error('Expected clean pinned Harness checkout')
if (await hash(weights) !== expected) throw Error('Unexpected Spark weights')
const source = new TextDecoder('utf8',{fatal:true}).decode(fs.readFileSync(input)).replace(/\r\n?/g,'\n')
if (!source.trim()) throw Error('Empty bulletin')
fs.mkdirSync(path.dirname(directory),{recursive:true})
fs.mkdirSync(directory)
fs.writeFileSync(here('source.txt'),source)
const runtime = path.join(harness,'resources','python')
const executor = new StructuredSkillExecutor({directory:runtime})
const skill = {id:'slotproof', executor:'operations.json'}
const baseDirectory = path.join(root,'skill')
// Use the same native manifest view for preflight and both operations.
const {result:contract} = await executor.execute({skill,baseDirectory,operation:'describe'})
const names = ['source.txt','trace.json','desk.html','logic.js','review.html','review.csv','agenda.json']
const parameters = {
  extract:{source:'source.txt',trace:'trace.json'},
  deliver:Object.fromEntries(names.map(n=>[n,n]))
}
for(const [op,args] of Object.entries(parameters)){
  const schema=contract[op]?.parameters
  if(schema?.additionalProperties!==false || schema.required.length!==Object.keys(args).length ||
      Object.entries(args).some(([key,value])=>!schema.required.includes(key)||schema.properties[key]?.const!==value))
    throw Error('Incompatible Harness operation: '+op)
}
const abort = new AbortController()
process.once('SIGINT',()=>abort.abort())
const receipts = [], authorizations = []
const info = {
  started:new Date().toISOString(), harness:commit, contract, model:'XHToken/Spark-X2.6-1.7B-GGUF',
  revision, file:path.basename(weights), sha256:expected, cpu:os.cpus()[0].model.trim(),
  ramBytes:os.totalmem(), os:os.version(), build:os.release(), node:process.version,
  python:exec(python,['--version']), serverSha256:await hash(server),
  sampler:{seed:17,temperature:0,enable_thinking:false}, transport:'SparkACEHarness createEdgeModelGateway → llama-server, IPv4 loopback',
}
const probe = flags => {
  const {status,stdout,stderr}=spawnSync(server,flags,{encoding:'utf8',windowsHide:true})
  if (status) throw Error('Runtime probe failed')
  return (stdout+stderr).replaceAll(root,'<project>').trim()
}
info.version=probe(['--version'])
info.devices=probe(['--verbose','--list-devices'])
const ui = name => fs.readFileSync(path.join(root,'ui',name),'utf8')
const desk = ui('desk.html').replace('/*STYLE*/',()=>ui('style.css')).replace('/*INTERACTION*/',()=>ui('desk.js'))
const logic = ui('logic.js')
function clean(receipt) {
  const result = structuredClone(receipt)
  for (const key of ['inputs','outputs','executor'])
    for (const entry of result[key]) entry.path = path.basename(entry.path)
  return result
}
async function operation(operation, parameters, environment) {
  const allowed = new Set(Object.values(parameters).map(here))
  const before = performance.now()
  const response = await executor.execute({
    skill,baseDirectory,
    operation,parameters,directory,python,environment,signal:abort.signal,
    authorize:async ({tool,targets}) => {
      if (targets.some(target => !allowed.has(target))) throw Error('Unexpected skill path')
      authorizations.push({operation,tool,files:targets.map(t=>path.basename(t))})
    }
  })
  receipts.push(clean(response.receipt))
  info[operation+'Ms'] = Math.round(performance.now()-before)
  console.log('Harness',operation,receipts.at(-1).outputs.map(o=>o.path).join(', '),info[operation+'Ms'],'ms')
}
async function portNumber() {
  const s = net.createServer()
  s.listen(0,'127.0.0.1')
  await once(s,'listening')
  const port = s.address().port
  await new Promise(done=>s.close(done))
  return port
}
const port = await portNumber()
const url = 'http://127.0.0.1:'+port
const args = ['-m',info.file,'--alias',model,'--host','127.0.0.1','--port',String(port),
  '-t','8','-tb','8','-ngl','0','-c','4096','-np','1','--offline','--no-webui',
  '--reasoning','off','--no-context-shift']
info.command = ['llama-server',...args]
const start = performance.now()
const key=randomBytes(32).toString('hex')
const proc = spawn(server,args,{cwd:local,windowsHide:true,stdio:['ignore','pipe','pipe'],
  env:{SystemRoot:process.env.SystemRoot,PATH:process.env.PATH,LLAMA_API_KEY:key}})
let logs = '', gateway, failure
proc.on('error',e=>{failure=e})
for (const stream of [proc.stdout,proc.stderr]) stream.on('data',b=>{logs+=b.toString()})
const env = {SystemRoot:process.env.SystemRoot,PATH:process.env.PATH,TEMP:process.env.TEMP,TMP:process.env.TMP}
try {
  for (;;) {
    abort.signal.throwIfAborted()
    if (failure || proc.exitCode!==null || performance.now()-start>180000)
      throw failure ?? Error('Could not start llama-server. Inspect server.log')
    const r = await fetch(url+'/health',{signal:AbortSignal.timeout(3000)}).catch(()=>null)
    if(r?.ok) break
    await sleep(200)
  }
  info.startupMs = Math.round(performance.now()-start)
  gateway = await createEdgeModelGateway({profile:{baseUrl:url+'/v1'},key,sampling:{temperature:0},signal:abort.signal})
  console.log('Spark ready on CPU. Reading',path.basename(input),'through SparkACEHarness')
  await operation('extract',parameters.extract,{
    ...env,SLOT_PORT:new URL(gateway.profile.baseUrl).port,SLOT_KEY:gateway.providerKey,SLOT_MODEL:model
  })
  info.peakServerWorkingSetBytes = Number(exec('powershell.exe',['-NoProfile','-Command',
    '(Get-Process -Id '+proc.pid+').PeakWorkingSet64']))
} finally {
  await gateway?.close()
  proc.kill()
  fs.writeFileSync(here('server.log'),logs.replaceAll(key,'[redacted]').replaceAll(root,'<project>'))
}
info.runtime = logs.split('\n').filter(l=>/loading model '|threadpool init|n_ctx_slot|model loaded/.test(l))
  .map(l=>l.replaceAll(root,'<project>').replaceAll(local,'<runtime>').trim())
fs.writeFileSync(here('desk.html'),desk)
fs.writeFileSync(here('logic.js'),logic)
await operation('deliver',parameters.deliver,env)
const checks = {}
for(const receipt of receipts) {
  for(const entry of [...receipt.inputs,...receipt.outputs]) {
    if(await hash(here(entry.path))!==entry.sha256) throw Error('Receipt mismatch '+entry.path)
  }
}
checks.receipts = 'verified'
checks.csv = deliverableProblem(here('review.csv')) ?? ungroundedDateProblem(here('review.csv'),extractDates(source)) ?? 'pass'
const agenda = JSON.parse(read('agenda.json'))
if (checks.csv!=='pass' || !agenda.rows.length || !read('review.html').includes(agenda.sourceHash))
  throw Error('Delivery failed: '+JSON.stringify(checks))
checks.notices = agenda.rows.length
checks.htmlSha256 = await hash(here('review.html'))
info.totalMs = Math.round(performance.now()-start)
write('run.json',{info,authorizations,receipts,checks})
console.log('Verified',checks.notices,'notices →',here('review.html'))
