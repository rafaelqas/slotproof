const $ = id => document.getElementById(id)
const api = globalThis.SlotProof
const data = JSON.parse($('data').textContent)
let rows = api.begin(data.rows), current = 1
const names = {title:'Workshop',host:'Instructor',date:'Date',start:'Start',end:'End',room:'Room',bring:'Bring'}
const checkName = key => key==='slot'?'Time range':names[key]||'Intent'
const selected = () => rows[current-1]
const pad = id => String(id).padStart(2,'0')
function el(tag,text,cls) {
  const element = document.createElement(tag)
  if(text!==undefined) element.textContent = text
  if(cls) element.className = cls
  return element
}
function button(label,fn,cls) {
  const b=el('button',label,cls)
  b.onclick=fn
  return b
}
function choose(id) {
  current=id
  if(!visible(selected())) $('filter').value='all'
  render()
}
function visible(r) {
  if($('filter').value==='checked') return !!r.changes?.length
  if($('filter').value==='related') return !!api.context(r,rows).length
  return $('filter').value==='all'||$('filter').value===r.decision
}
function comparison(row) {
  const section=el('section',undefined,'comparison')
  for(const {other,reason} of api.context(row,rows)){
    const card=el('div',undefined,'sibling')
    const title=el('div',undefined,'row')
    title.append(el('small',reason+' · '+other.decision),
      button('See #'+pad(other.id),()=>choose(other.id)))
    card.append(title,el('p',other.source))
    section.append(card)
  }
  return section
}
function checks(row) {
  const section=el('section',undefined,'checks')
  if(!row.changes?.length) return section
  section.append(el('small','Field checks before review'))
  for(const action of row.changes) {
    const line=el('div',undefined,'check')
    const record=el('div')
    record.append(el('b',checkName(action.key)),el('span',action.reason))
    const result=el('div')
    const provided=action.key==='bring' && !action.proposed && action.applied
    if(action.applied) {
      const old=action.before||(action.key==='slot'?'Two ranges':'Missing')
      result.append(el('del',old),' → ',el('strong',provided?'Provided on site':action.proposed))
    } else result.append(el('span',action.proposed?'Kept original':'No supported answer'))
    line.append(record,result)
    section.append(line)
  }
  return section
}
// Revalidate every accepted row on edits, resets and decisions. Never reinstate
// an approval automatically, even if a later keystroke removes the collision.
function revokeBlocked() {
  const revoked=[]
  for(const item of rows) if(item.decision==='accepted' && api.blockers(item,rows).length) {
    item.decision='pending'
    revoked.push('#'+item.id)
  }
  if(revoked.length) {
    $('revoked').textContent='Returned to review after a conflict: '+revoked.join(', ')+'. Check again before approving.'
    $('detail').querySelector('.comparison')?.replaceWith(comparison(selected()))
  }
}
function refresh() {
  const accepted=rows.filter(r=>r.decision==='accepted')
  const excluded=rows.filter(r=>r.decision==='excluded')
  const total=rows.length, pending=total-accepted.length-excluded.length
  $('summary').replaceChildren()
  for(const [n,t] of [[pending,'pending'],[accepted.length,'approved'],[excluded.length,'excluded']]) {
    const s=el('span')
    s.append(el('b',n),t)
    $('summary').append(s)
  }
  $('summary').append(el('span',accepted.length?'Only approved sessions will be exported':'No sessions selected for export'))
  const clash=accepted.some(r=>api.blockers(r,rows).length)
  if(clash) $('summary').lastChild.textContent='Resolve the new conflict to export.'
  $('preview').disabled=$('ics').disabled=$('csv').disabled=!accepted.length||clash
  $('list').replaceChildren()
  for(const r of rows.filter(visible)) {
    const b=button('',()=>choose(r.id))
    b.dataset.id=r.id
    b.setAttribute('aria-current',String(current===r.id))
    const f=r.fields, label=el('span')
    label.append(el('b',f.title||'Untitled notice'),el('span',[f.date,f.start,f.room].filter(Boolean).join(' · ')||'No slot','time'))
    if(r.changes?.length) label.append(el('span','↳ '+[...new Set(r.changes.map(c=>checkName(c.key)))].join(', ')+' checked','extra'))
    const alert=api.blockers(r,rows).length||r.flags.length
    const [tag,cls]=r.decision==='accepted'?['Approved','ok']:r.decision==='excluded'?['Excluded','']:alert?['Check','warn']:['Ready','']
    b.append(el('small',pad(r.id)),label,el('span',tag,'tag '+cls))
    $('list').append(b)
  }
  if(!$('list').children.length) $('list').append(el('p','No matching notices.','hint'))
}
function validate() {
  const r=selected(), reasons=api.blockers(r,rows)
  $('approve').disabled=!!reasons.length || r.decision!=='pending'
  $('why').textContent=r.decision==='pending'? reasons.join(' · ')||'Compare all fields with the source before approving.' : 'Reopen this decision to make changes.'
  const panel=$('alerts')
  panel.replaceChildren()
  if(r.decision==='pending') {
    for(const flag of r.flags) panel.append(el('div',flag))
    for(const c of api.conflicts(r,rows)) {
      const line=el('div',c.why+' with ')
      line.append(button('#'+c.id+' '+rows[c.id-1].fields.title,()=>choose(c.id)))
      panel.append(line)
    }
  }
  panel.hidden=!panel.childElementCount
  refresh()
}
function decide(action) {
  const r=selected()
  if(action==='accepted' && api.blockers(r,rows).length) return
  if(action==='excluded'&&!r.note.trim()) {
    $('why').textContent='Add a reason for excluding this notice.'
    $('note').focus()
    return
  }
  r.decision=action
  $('revoked').textContent=''
  revokeBlocked()
  if(!visible(r)) current=rows.find(visible)?.id??r.id
  if(!visible(selected())) $('filter').value='all'
  render()
}
function render() {
  const r=selected(), locked=r.decision!=='pending'
  const pane=$('detail'), head=el('div',undefined,'row')
  head.append(el('small','Notice '+pad(r.id)+'  /  '+(r.lines[0]===r.lines[1]?'Line '+r.lines[0]:'Lines '+r.lines.join('–'))),el('span','Spark · '+r.status,'tag'))
  const quote=el('blockquote'), chars=Array.from(r.source)
  let mark
  chars.forEach((char,i)=>{
    const hit=Object.values(r.spans).some(([a,b])=>i>=a&&i<b)
    if(hit&&!mark) {mark=el('mark');quote.append(mark)}
    if(!hit) mark=null
    ;(mark||quote).append(char)
  })
  const raw=el('details')
  raw.append(el('summary','Spark response · first pass '+r.seconds.toFixed(1)+' s'),el('pre',r.raw))
  for(const c of r.checks||[]) {
    raw.append(el('b',checkName(c.key)+' · '+c.seconds.toFixed(1)+' s'),el('pre',c.request),el('pre',c.raw))
  }
  const alerts=el('div',undefined,'alert')
  alerts.id='alerts'
  const grid=el('div',undefined,'grid')
  for(const [k,title] of Object.entries(names)) {
    const label=el('label',title,['title','host','room','bring'].includes(k)?'wide':'')
    const input=el('input')
    input.id=k
    input.type=k==='date'?'date':['start','end'].includes(k)?'time':'text'
    input.value=r.fields[k]
    input.disabled=locked
    input.classList.toggle('changed',api.edited(r).includes(k))
    input.oninput=()=>{
      r.fields[k]=input.value.replace(/\0/g,'').trim()
      revokeBlocked()
      input.classList.toggle('changed',api.edited(r).includes(k))
      validate()
    }
    label.append(input)
    grid.append(label)
  }
  const label=el('label','Verification note'),note=el('textarea')
  note.id='note'
  note.rows=2
  note.disabled=locked
  note.value=r.note
  note.placeholder='Record the correction, confirmation or reason for exclusion.'
  note.oninput=()=>{r.note=note.value;validate()}
  label.append(note)
  const actions=el('div',undefined,'actions')
  const approve=button('Approve session',()=>decide('accepted'),'primary')
  approve.id='approve'
  const exclude=button('Exclude',()=>decide('excluded'))
  exclude.id='exclude'
  exclude.hidden=locked
  const reopen=button('Reopen',()=>decide('pending'))
  reopen.hidden=!locked
  approve.hidden=locked
  const why=el('p')
  why.id='why'
  why.setAttribute('role','status')
  actions.append(reopen,exclude,button('Reset fields',()=>{
    r.fields={...r.original}
    revokeBlocked()
    render()
  }),approve)
  actions.children[2].hidden=locked
  pane.replaceChildren(head,quote,checks(r),raw,comparison(r),alerts,grid,label,why,actions)
  validate()
}
function download(name,text,type) {
  const a=el('a')
  a.href=URL.createObjectURL(new Blob([text],{type}))
  a.download=name
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),10000)
}
$('filter').onchange=()=>{
  if(rows.some(visible)) choose(rows.find(visible).id)
  else { refresh(); $('detail').replaceChildren(el('p','Change the filter to review another notice.')) }
}
$('ref').textContent='Local file / '+data.sourceHash.slice(0,8)
$('preview').onclick=()=>{
  $('events').replaceChildren()
  let date
  for(const {fields:f} of api.approved(rows)) {
    if(f.date!==date) {
      date=f.date
      $('events').append(el('h2',date))
    }
    const item=el('article'), info=el('div')
    info.append(el('h3',f.title),el('p',f.room+' · '+f.host))
    if(f.bring) info.append(el('p','Bring '+f.bring))
    item.append(el('b',f.start+' – '+f.end),info)
    $('events').append(item)
  }
  $('sheet').showModal()
}
$('close').onclick=()=>$('sheet').close()
$('print').onclick=()=>window.print()
$('ics').onclick=()=>download('workshops.ics',api.calendar(rows,data.sourceHash),'text/calendar')
$('csv').onclick=()=>download('approved.csv',api.csv(rows),'text/csv')
$('save').onclick=()=>{
  revokeBlocked()
  refresh()
  download('decisions.json',JSON.stringify({sourceHash:data.sourceHash,rows},null,2),'application/json')
}
$('load').onclick=()=>$('file').click()
$('file').onchange=async()=>{
  try {
    const saved=JSON.parse(await $('file').files[0].text())
    if(saved.sourceHash!==data.sourceHash||saved.rows.length!==rows.length) throw Error()
    const restored=api.begin(data.rows)
    for(const r of restored) {
      const v=saved.rows[r.id-1]
      if(v.id!==r.id||v.raw!==r.raw||v.status!==r.status||typeof v.note!=='string'||!['pending','accepted','excluded'].includes(v.decision)) throw Error()
      for(const k of Object.keys(names)) {
        if(v.original[k]!==r.original[k] || typeof v.fields[k]!=='string' ||
           (v.fields[k]!==r.original[k] && /[\r\n\0]/.test(v.fields[k]))) throw Error()
        r.fields[k]=v.fields[k]
      }
      r.note=v.note
      r.decision=v.decision
    }
    if(restored.some(r=>r.decision==='accepted'&&api.blockers(r,restored).length||r.decision==='excluded'&&!r.note.trim())) throw Error()
    if(confirm('Replace current decisions with this saved review?')) {
      rows=restored
      $('revoked').textContent=''
      choose(1)
    }
  } catch {alert('Cannot restore this review. Check its source and decisions.')}
  $('file').value=''
}
render()
