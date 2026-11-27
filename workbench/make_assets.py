"""Generate portfolio data figures; these are not UI screenshots."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
report=json.loads((root/'examples/demo-report.json').read_text())
out=root/'docs/assets'
ink='#25323d';muted='#5d6b78';blue='#285874';bg='#fafbfc'
plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','text.color':ink})
fig=plt.figure(figsize=(8,4),facecolor=bg)
fig.text(.065,.85,'MCP SECURITY / LOCAL REVIEW',size=10,color=blue,weight='bold')
fig.text(.065,.64,'Sentinel Workbench',size=32)
fig.text(.065,.50,'Inspect evidence. Compare scans. Keep review notes.',size=14,color=muted)
fig.text(.065,.29,'Rules-only workflow · No model calls · No target execution',size=12,color=blue)
fig.text(.065,.12,'Extension of PortunusMCP Sentinel by Malik Bashaar Javaid and contributors.',size=9,color=muted)
for ext in ['png','svg']:
 p=out/f'cover.{ext}';fig.savefig(p,dpi=160,facecolor=bg)
 if ext=='svg':p.write_text('\n'.join(x.rstrip() for x in p.read_text().splitlines())+'\n')
plt.close(fig)
fig=plt.figure(figsize=(10,6.25),facecolor=bg)
fig.text(.07,.90,'SENTINEL WORKBENCH',size=11,color=blue,weight='bold')
fig.text(.07,.80,'A real offline fixture scan',size=25)
fig.text(.07,.73,'Public vulnerable fixture · Seven candidates · All need review',size=12,color=muted)
ax=fig.add_axes([.15,.29,.75,.33],facecolor=bg)
counts=report['summary']['by_severity'];labels=['Critical','High','Medium','Low','Informational']
ax.bar(labels,[counts[x] for x in labels],color=blue,width=.5)
ax.set_ylim(0,4);ax.set_yticks(range(5));ax.tick_params(length=0,labelsize=12)
for s in ax.spines.values():s.set_visible(False)
for i,x in enumerate(labels):ax.text(i,counts[x]+.12,str(counts[x]),ha='center',size=14,color=ink)
fig.text(.07,.16,'Source: workbench/examples/demo-report.json. No GPT or Docker stage ran.',size=11,color=muted)
fig.text(.07,.10,'Fixture integration evidence only; not a security guarantee or accuracy benchmark.',size=11,color=muted)
for ext in ['png','svg']:
 p=out/f'fixture-scan.{ext}';fig.savefig(p,dpi=160,facecolor=bg)
 if ext=='svg':p.write_text('\n'.join(x.rstrip() for x in p.read_text().splitlines())+'\n')
plt.close(fig)
