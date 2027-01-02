"""Plot axial FreeCAD sections. Do not infer contact engagement from the schematic metal."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Patch
from matplotlib import font_manager
from matplotlib.ticker import MultipleLocator
jp=Path('C:/Windows/Fonts/meiryo.ttc')
if jp.exists():
 font_manager.fontManager.addfont(jp)
 plt.rcParams['font.family']=font_manager.FontProperties(fname=jp).get_name()
d=json.loads(Path('sections.json').read_text())
fig,axs=plt.subplots(1,2,figsize=(12,6))
fig.subplots_adjust(top=.80,bottom=.21,wspace=.22,left=.07,right=.97)
ink='#193850'
c=dict(base='#c5d6e1',lid='#c5d6e1',pcb='#128572',part='#365875',grip='#f0ac58',metal='#d16e30')
for ax,key,title,cy,h,offset,margin in zip(axs,['USB','DC'],['USB-C   /   USB4105','DC   /   PJ-102AH'],[10.23,15],[2.46,5.5],[1.85,.50],[.50,.45]):
 for tag in ['base','lid','pcb','part','grip']:
  for poly in d[key][tag]:
   ax.fill(*zip(*poly),fc=c[tag],ec=ink,lw=.65)
 x0=42.5 if key=='DC' else 51.5
 ax.add_patch(Rectangle((x0,cy-h/2),51.5+offset-x0,h,fc=c['metal'],alpha=.88))
 for x in [51.5,52.5]:
  ax.plot([x,x],[5.85,8.55],ls=':',color=ink,lw=1.1)
 ax.annotate('',(51.5,6.15),(52.5,6.15),arrowprops={'arrowstyle':'<->','color':ink,'shrinkA':0,'shrinkB':0})
 ax.text(52,5.8,'1.00 mm',ha='center',va='top',color=ink,fontsize=10,bbox={'facecolor':'white','edgecolor':'none','pad':1})
 ax.annotate('',(55.35,cy),(59.35,cy),arrowprops={'arrowstyle':'->','color':ink,'lw':2})
 ax.set(xlim=(42,60),ylim=(4.5,16.5 if key=='USB' else 24.5),aspect='equal')
 ax.set_title(title+'    最小隙間 %.2f mm'%margin,color=ink,fontsize=12,pad=10)
 ax.set_xlabel('ケース奥行き方向 Y  (mm)',fontsize=9)
 ax.xaxis.set_major_locator(MultipleLocator(3))
 ax.tick_params(colors=ink,labelsize=8)
 ax.set_axisbelow(True);ax.grid(color='#ecf1f4')
fig.text(.5,.918,'SG32   /   R11     背面プラグを奥まで挿したときの断面',ha='center',color=ink,size=17)
fig.legend(handles=[Patch(facecolor=c[t],label=l) for t,l in zip(['lid','pcb','part','metal','grip'],['ケース','基板','端子','金属部（模式）','プラグ樹脂部'])],loc='lower center',ncol=5,frameon=False,bbox_to_anchor=(.5,.062))
fig.text(.5,.036,'1.00 mm は基板端から端子先端まで。最小隙間は樹脂部とケースの公称値。USB-C の内部接点は省略。',ha='center',size=9,color=ink)
fig.savefig('insertion.png',dpi=175)
