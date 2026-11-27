'use strict';
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let state=null,selected=null,busy=false;
const identity=f=>state.identities[f.finding_id];
const localNote=f=>state.notes[identity(f)]||{state:'todo',note:''};
async function api(path,body){const r=await fetch(path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const d=await r.json();if(!r.ok)throw Error(d.error||'Request failed');return d;}
function message(text,error=false){$('message').hidden=false;$('message').className=error?'error':'';$('message').textContent=text;}
async function task(fn){if(busy)return;busy=true;try{await fn();}catch(e){message(e.message,true);}finally{busy=false;}}
function locationText(f){return f.location.path+(f.location.kind==='file'?':'+f.location.range.start_line:'');}
function detail(){const f=state?.report?.findings.find(f=>identity(f)===selected);if(!f){$('detail').innerHTML='<p class="muted">Select a finding to inspect its evidence and remediation.</p>';return;}
 const note=localNote(f);
 $('detail').innerHTML='<span class="tag">'+esc(f.rule_id)+'</span><h2>'+esc(f.title)+'</h2><p>'+esc(locationText(f))+'</p><p><span class="tag severity-'+esc(f.severity)+'">'+esc(f.severity)+'</span> · '+esc(f.status)+' · '+esc(f.source)+'</p><p>'+esc(f.description)+'</p><h3>Evidence</h3><pre><code>'+esc(f.evidence.kind==='static'?f.evidence.snippet:JSON.stringify(f.evidence,null,2))+'</code></pre><h3>Remediation</h3><p>'+esc(f.remediation)+'</p><p class="muted">'+esc(f.owasp_category.id+' · '+f.owasp_category.name)+'</p><h3>Local review note</h3><p class="muted">This note does not suppress the finding or change its scanner status.</p><label class="field">Review state <select id="note-state"><option value="todo">To review</option><option value="reviewed">Reviewed locally</option></select></label><label class="field">Note<textarea id="note-text" maxlength="2000">'+esc(note.note)+'</textarea></label><button id="save-note">Save note</button>';
 $('note-state').value=note.state;
 $('save-note').addEventListener('click',()=>task(async()=>{const r=await api('/api/note',{identity:selected,state:$('note-state').value,note:$('note-text').value});message(r.message);render(await api('/api/state'));}));
}
function list(){if(!state)return;const findings=state.report?.findings||[];const q=$('search').value.toLowerCase();
 const rows=findings.filter(f=>(!q||[f.title,f.rule_id,f.description,f.location.path].join(' ').toLowerCase().includes(q))&&(!$('severity').value||f.severity===$('severity').value)&&(!$('delta').value||f.baseline_matched===($('delta').value==='matched'))&&(!$('local-state').value||localNote(f).state===$('local-state').value));
 $('findings').innerHTML=rows.map(f=>'<tr class="'+(identity(f)===selected?'selected':'')+'"><td><button class="finding-button" data-identity="'+esc(identity(f))+'">'+esc(f.title)+'</button><small>'+esc(f.rule_id+' · '+locationText(f))+'</small><small>'+esc(localNote(f).state==='reviewed'?'Reviewed locally':'To review')+'</small></td><td><span class="tag severity-'+esc(f.severity)+'">'+esc(f.severity)+'</span></td><td>'+esc(f.baseline_matched===null?'—':f.baseline_matched?'Matched':'New')+'</td></tr>').join('')||'<tr><td colspan="3" class="empty">'+(state.report?'No findings match. Check completion and coverage before drawing conclusions.':'No report loaded. Import native JSON or scan the configured target.')+'</td></tr>';
 $('count').textContent=rows.length+' of '+findings.length+' findings';
}
function render(data){state=data;const r=state.report;
 $('target').textContent=r?r.target.display_name+' · '+new Date(r.completed_at).toLocaleString():'No report loaded';
 $('scan').disabled=!state.can_scan||state.job.running;
 $('baseline').disabled=!r||state.job.running;
 $('clear-baseline').disabled=!state.has_baseline||state.job.running;
 $('status').textContent=state.job.running?'Rules-only scan running; prior report remains visible.':state.job.error?'Scan failed: '+state.job.error:r?'Analysis '+(r.analysisComplete?'complete':'incomplete')+' · execution '+(r.executionSuccessful?'successful':'unsuccessful')+' · model review '+(r.gpt_review?r.gpt_review.mode:'not run'):'Ready for a report.';
 const counts=r?.summary.by_severity||{};
 $('summary').innerHTML=['Critical','High','Medium','Low','Informational'].map(s=>'<div class="metric"><strong>'+Number(counts[s]||0)+'</strong><span>'+s+'</span></div>').join('');
 const b=r?.baseline;$('baseline-status').textContent=b?b.new_finding_count+' new · '+b.matched_finding_count+' matched · '+b.resolved_finding_count+' no longer observed.':'No baseline comparison in this report.';
 $('warnings-title').textContent=(r?.warnings.length||0)+' scan warnings · coverage and stages';
 $('warnings').innerHTML=(r?.warnings||[]).map(w=>'<p><strong>'+esc(w.code)+'</strong> · '+esc(w.message)+'</p>').join('')+(r?'<h3>Stages</h3><pre>'+esc(JSON.stringify(r.stages,null,2))+'</pre><h3>Static coverage</h3><pre>'+esc(JSON.stringify(r.static_analysis?.coverage??'Not recorded',null,2))+'</pre>':'');
 if(!r?.findings.some(f=>identity(f)===selected))selected=r?.findings[0]?identity(r.findings[0]):null;
 list();detail();
}
$('findings').addEventListener('click',e=>{const b=e.target.closest('[data-identity]');if(b){selected=b.dataset.identity;list();detail();}});
for(const id of ['search','severity','delta','local-state'])$(id).addEventListener(id==='search'?'input':'change',list);
for(const [id,path] of [['scan','/api/scan'],['baseline','/api/baseline'],['clear-baseline','/api/clear-baseline']])$(id).addEventListener('click',()=>task(async()=>{message((await api(path,{})).message);render(await api('/api/state'));}));
$('import').addEventListener('change',e=>task(async()=>{const f=e.target.files[0];if(!f||f.size>7_000_000)throw Error('Choose a native JSON report smaller than 7 MB.');message((await api('/api/import',{content:await f.text()})).message);render(await api('/api/state'));e.target.value='';}));
task(async()=>render(await api('/api/state')));
setInterval(()=>{if(!busy&&state?.job.running)task(async()=>render(await api('/api/state')));},2000);
