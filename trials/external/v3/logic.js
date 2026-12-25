// Pure functions shared by the offline desk and the test suite.
globalThis.SlotProof = (() => {
  // Compare in a folded form only. Quotes and approved fields retain their spelling.
  const foldName = text => text.normalize('NFKD').toLowerCase().replace(/\p{Mn}/gu,'')
  const key = text => foldName(text).replace(/[^\p{L}\p{N}]/gu,'')
  const clock = value => /^(?:[01]\d|2[0-3]):[0-5]\d$/.test(value)
  function validDate(value) {
    if (!/^[1-9]\d{3}-\d\d-\d\d$/.test(value)) return false
    const d = new Date(value+'T00:00:00Z')
    return Number.isFinite(+d) && d.toISOString().slice(0,10)===value
  }
  function begin(rows) {
    return rows.map(r=>({...r,original:{...r.fields},fields:{...r.fields},decision:'pending',note:''}))
  }
  const edited = row => Object.keys(row.fields).filter(k=>row.fields[k]!==row.original[k])
  // A correction may shorten the name or fail span validation. Compare the old
  // title with entire word sequences in the revision, never arbitrary substrings.
  const words = s => foldName(s).match(/[\p{L}\p{N}]+/gu)?.join(' ') || ''
  const revisionCue = row => ['change','cancelled'].includes(row.status) ||
    row.flags.some(f=>f==='Check withdrawal language'||f==='Check for an earlier version')
  function references(revision, original) {
    if(!revisionCue(revision)) return false
    const title=words(original.fields.title)
    return !!title && (' '+words(revision.source||'')+' ').includes(' '+title+' ')
  }
  // Retrieve source context, without copying old values into a new event.
  // Original fields remain stable as the reviewer edits or excludes a notice.
  function link(later, earlier) {
    if(later.id<=earlier.id || ['other','invalid','cancelled'].includes(earlier.status)) return ''
    const a=later.original, b=earlier.original
    const same=k=>key(a[k]) && key(a[k])===key(b[k])
    const revision=revisionCue(later)
    if(same('title') && (revision || same('date'))) return 'Same workshop name'
    if(references(later,{fields:b})) return 'Earlier title in this notice'
    const sentence=' '+words(later.source||'')+' '
    const pronoun=/\b(that|this|same|previous|it|its|essa|esse|esta|este|mesmo|mesma|anterior|dela|dele)\b/u.test(sentence)
    const mentionsHost=words(b.host) && sentence.includes(' '+words(b.host)+' ')
    if(!revision && !(pronoun && /\b(cancel\w*|moved|move|off|mudou|transferida|adiada|remarcada)\b/u.test(sentence))) return ''
    // "Take it off" following a named cancellation usually refers to that
    // same class. Do not join distinct named classes on a room and day alone.
    const refersBack=/\b(?:that|this|same|previous|essa|esse|esta|este|mesma|mesmo)\s+(?:class|workshop|session|one|turma|oficina|aula|sessao|curso)\b/u.test(sentence)
    if(a.title && !refersBack) return ''
    if(same('host') || mentionsHost) return 'Instructor in earlier notice'
    if(same('room') && same('date')) return 'Same room and date'
    if(pronoun && later.id===earlier.id+1) return 'Possible reference to preceding notice'
    return ''
  }
  function context(row,rows) {
    return rows.flatMap(other=>{
      const reason=link(row,other)||link(other,row)
      return reason?[{other,reason}]:[]
    })
  }
  function conflicts(row, rows) {
    const a = row.fields, matches = []
    for (const other of rows) {
      if (row.id===other.id || other.decision==='excluded') continue
      const b = other.fields
      const same = k => key(a[k]) && key(a[k])===key(b[k])
      if (same('title') && (a.date===b.date || !a.date || !b.date ||
          [row,other].some(revisionCue))) {
        matches.push({id:other.id,why:'Competing notice'})
      } else if(references(row,other)||references(other,row)||link(row,other)||link(other,row)) {
        matches.push({id:other.id,why:'Possible revision'})
      }
      if (!a.date || a.date!==b.date || ![a.start,a.end,b.start,b.end].every(clock)) continue
      if (a.start < b.end && b.start < a.end) {
        for (const k of ['room','host']) if (same(k))
          matches.push({id:other.id,why:k==='room'?'Room overlap':'Host overlap'})
      }
    }
    return matches
  }
  function blockers(row, rows) {
    const f = row.fields, reasons = []
    if (['cancelled','other','invalid'].includes(row.status)) reasons.push('Excluded from scheduling by Spark status')
    for (const k of ['title','room','host']) if(!key(f[k])) reasons.push('Missing '+k)
    if (!validDate(f.date)) reasons.push('Supply a valid date')
    if (!clock(f.start)||!clock(f.end)||f.start>=f.end) reasons.push('Check start and end')
    for (const c of conflicts(row, rows)) reasons.push(c.why+' · #'+c.id)
    if ((row.flags.length || row.status!=='confirmed' || edited(row).length) && !row.note.trim())
      reasons.push('Record a verification note')
    return reasons
  }
  function approved(rows) {
    const selected = rows.filter(r=>r.decision==='accepted')
    if (selected.some(r=>blockers(r,rows).length)) throw Error('Resolve conflicts before export')
    if (!selected.length) throw Error('No approved sessions')
    return selected.sort((a,b)=>(a.fields.date+a.fields.start).localeCompare(b.fields.date+b.fields.start))
  }
  const escape = value => value.replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/g,'')
    .replace(/\\/g,'\\\\').replace(/\r\n?|\n/g,'\\n').replace(/[,;]/g,'\\$&')
  function fold(line) {
    const encoder = new TextEncoder()
    let length = 0, out = ''
    for (const char of line) {
      const n = encoder.encode(char).length
      if(length+n>75) {out+='\r\n ';length=1}
      out+=char
      length+=n
    }
    return out
  }
  function calendar(rows,hash,now=new Date()) {
    const stamp = now.toISOString().replace(/[-:]/g,'').replace(/\.\d+Z$/,'Z')
    const lines = ['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//SlotProof//Workshop Desk 1.0//EN','CALSCALE:GREGORIAN']
    for(const row of approved(rows)) {
      const f=row.fields
      const time=t=>f.date.replaceAll('-','')+'T'+t.replace(':','')+'00'
      lines.push('BEGIN:VEVENT','UID:'+hash+'-'+row.id+'@slotproof.local','DTSTAMP:'+stamp,
        'DTSTART:'+time(f.start),'DTEND:'+time(f.end),'SUMMARY:'+escape(f.title),'LOCATION:'+escape(f.room),
        'DESCRIPTION:'+escape('Host: '+f.host+(f.bring?'\nBring: '+f.bring:'')),
        'X-SLOTPROOF-NOTICE:'+row.id,'END:VEVENT')
    }
    return [...lines,'END:VCALENDAR'].map(fold).join('\r\n')+'\r\n'
  }
  function csv(rows) {
    const safe = value => '"'+(/^\s*[=+\-@]/.test(value)?"'":'')+String(value).replaceAll('"','""')+'"'
    const keys = ['date','start','end','title','room','host','bring']
    return '\ufeff'+[['notice',...keys],...approved(rows).map(r=>[r.id,...keys.map(k=>r.fields[k])])]
      .map(row=>row.map(safe).join(',')).join('\r\n')+'\r\n'
  }
  return {begin,edited,validDate,context,conflicts,blockers,approved,calendar,csv}
})()
