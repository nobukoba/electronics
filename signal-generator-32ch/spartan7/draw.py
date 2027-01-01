from pathlib import Path
from matplotlib import pyplot as plt
import csv
balls={}
for row in csv.DictReader(open('pinout.csv')):
    for k,s in [('P','+'),('N','-')]:
        balls[row[k]]=(row['ch']+s,'#00685e' if row['bank']=='14' else '#21588e')
for row in csv.DictReader(open('reserved.csv')):
    label=row['role'].replace('_future','').replace('ref125','CLK').replace('PUDC_B','PUDC').replace('CFGBVS','CFG').replace('FCS_B','CS')
    balls[row['pin']]=(label,'#994516')
fig,ax=plt.subplots(figsize=(8,8))
ax.set_aspect('equal')
for i,r in enumerate('ABCDEFGHJKLMNP'):
    ax.text(-1,i,r,ha='center',va='center',weight='bold')
    for j in range(14):
        if i==0: ax.text(j,-1,str(j+1),ha='center',va='center',weight='bold')
        label,color=balls.get(r+str(j+1),('','#e2e9ef'))
        ax.add_patch(plt.Circle((j,i),.445,facecolor=color))
        ax.text(j,i,label,ha='center',va='center',color='white',fontsize=7 if len(label)>3 else 9,weight='bold')
ax.set(xlim=(-1.6,13.6),ylim=(14.9,-1.6))
ax.axis('off')
ax.set_title('XC7S15  /  FTGB196      •      PCB top view      •      A1 upper left',weight='bold',fontsize=13)
for x,label,c in [(-1,'Bank 34','#21588e'),(2,'Bank 14','#00685e'),(5,'Reserved','#994516'),(8.3,'Other incl. supplies','#64788a')]:
    ax.text(x,14.25,label,color=c,weight='bold',fontsize=10)
fig.savefig('pins.png',dpi=180,bbox_inches='tight')
