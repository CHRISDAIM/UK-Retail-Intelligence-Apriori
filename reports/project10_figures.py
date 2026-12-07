import json
import math
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
p=Path(__file__).resolve().parent
r=json.loads((p/'project10_archive_audit.json').read_text())
labels=['Half / 0.5% / L2','Half / 0.5% / L4','Half / 5% / L2','Half / 5% / L4','Full / 0.5% / L2','Full / 0.5% / L4','Full / 5% / L2','Full / 5% / L4']
fig,ax=plt.subplots(1,3,figsize=(11,5.2),sharey=True)
colors={'apriori':'#ad331d','eclat':'#0f6d67','fpgrowth':'#3e51a2'}
for i, a in enumerate(ax):
 for j, (k,seq) in enumerate(r['memray_overlap_MiB'].items()):
  for z,(n,s) in enumerate(seq.items()):
   a.scatter(s[i],j+(z-1)*.20,label=n if not j else None, color=colors[n], marker=['s','o','^'][z],s=36,edgecolors='white',linewidths=.45)
 a.set_xscale('log')
 a.set_xlim(8,350)
 a.set_xticks([10,25,50,100,250],['10','25','50','100','250'])
 a.grid(axis='x',alpha=.2)
 a.set_title(['Sampled RSS increase','Python-traced peak','Memray-tracked peak'][i],fontsize=11,fontweight='bold')
 a.set_xlabel('MiB (log scale)')
 a.spines[['right','top']].set_visible(False)
ax[0].set_yticks(range(8),labels)
ax[0].invert_yaxis()
fig.suptitle('Lowest measured memory depends on what is measured',fontsize=16,fontweight='bold',y=.975)
handles,_=ax[0].get_legend_handles_labels()
fig.legend(handles,['Apriori','Eclat','FP-Growth'],loc='upper center',bbox_to_anchor=(.55,.925),ncol=3,frameon=False)
fig.text(.5,.025,'Eight common configurations: prefix / minimum support / maximum itemset length. RSS and Python: median of 3; Memray: 1 run.',ha='center',size=9)
fig.subplots_adjust(left=.19,right=.98,top=.81,bottom=.16,wspace=.17)
for ext in ('png','svg','pdf'): fig.savefig(p/f'memory-endpoints.{ext}',dpi=180)
run={n:json.loads((p/n/'evidence.json').read_text()) for n in ('original','replication')}
from statistics import median
def ratio(data):
 return [median(i['seconds'] for i in row['runs'] if i['algorithm']=='apriori')/median(i['seconds'] for i in row['runs']if i['algorithm']=='eclat') for row in data['rows']]
x=ratio(run['original']); y=ratio(run['replication'])
assert len(x)==len(y)==60
fig,ax=plt.subplots(figsize=(7.3,6.6))
ax.set_xscale('log');ax.set_yscale('log')
colors={.005:'#ad331d',.01:'#3e51a2',.02:'#0f6d67',.03:'#61528c',.05:'#755333'}
for s,c in colors.items():
 sel=[i for i,r in enumerate(run['original']['rows']) if r['support']==s]
 ax.scatter([x[i] for i in sel],[y[i] for i in sel],s=45,c=c,label=f'{100*s:g}%',alpha=.82,edgecolors='white',linewidths=.5)
lo=min(x+y)*.88;hi=max(x+y)*1.14
ax.plot([lo,hi],[lo,hi],color='#848484',linestyle=':',zorder=0)
ax.axhline(1,color='#515151',linewidth=.8);ax.axvline(1,color='#515151',linewidth=.8)
ax.set(xlim=(lo,hi),ylim=(lo,hi),xlabel='Original run: Apriori / Eclat median runtime',ylabel='Replication: Apriori / Eclat median runtime')
ax.grid(which='major',alpha=.2)
ax.legend(title='Minimum support',loc='upper left',fontsize=9)
fig.suptitle('Paired runtime ranking across two runners',fontweight='bold',fontsize=15,y=.965)
fig.text(.5,.035,'60 common configurations; ratios above 1 favour Eclat. Dotted line shows equal ratios.',ha='center',fontsize=9)
fig.subplots_adjust(left=.14,right=.955,bottom=.15,top=.88)
for ext in ('png','pdf'):fig.savefig(p/f'runtime-replication.{ext}',dpi=165)
