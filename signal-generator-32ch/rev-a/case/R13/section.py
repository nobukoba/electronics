import json
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
f=font_manager.FontProperties(fname='C:/Windows/Fonts/meiryo.ttc')
d=json.load(open('axis.json'))
c={'base':'#93b8c4','lid':'#93b8c4','screw':'#425f7f','nut':'#dda145','pcb':'#198474'}
fig=plt.figure(figsize=(11.2,6.5),facecolor='#f5f8fa')
def label(x,y,t,sz=12,col='#133249'):
 fig.text(x,y,t,fontproperties=f,fontsize=sz,color=col,va='center')
label(.042,.942,'SG32   /   R13     四隅の固定部',19)
label(.696,.941,'ねじ軸を通る断面   |   単位 mm',11)
def draw(rect,yy,xlim):
 ax=fig.add_axes(rect)
 for k in ('base','lid','pcb','nut','screw'):
  for path in d[k]:
   ax.fill(*zip(*path),fc=c[k],ec='#233c50',lw=.52)
 for x in (-2.4,1.25):
  ax.add_patch(Rectangle((x,8.5),1.15,.2,fc='#ed8d65'))
 for z in [0,31.5]:
  ax.axhline(z,c='#778691',lw=.85,ls='--')
 ax.set(xlim=xlim,ylim=yy,aspect='equal');ax.axis('off')
 return ax
draw([.02,.083,.237,.78],(-1,32.5),(-7,7))
draw([.267,.526,.354,.34],(26.9,32.45),(-4.36,4.36))
draw([.267,.067,.354,.413],(-.9,6),(-4.36,4.36))
label(.055,.047,'M2 × 30   全長は頭込み',10)
label(.64,.814,'天面   /   90° 皿穴',16,'#00695f')
label(.64,.749,'皿頭の引っ込み     0.50',14)
label(.64,.684,'穴入口  Ø5.00     頭径  Ø4.00')
label(.64,.628,'支柱の貫通穴  Ø2.50')
label(.64,.527,'基板は緑、調整用シムは橙',10,'#167968')
label(.64,.406,'底面   /   回り止め六角穴',16,'#00695f')
label(.64,.34,'ねじ先の引っ込み     1.00',14)
label(.64,.279,'ナットの引っ込み     2.60',14)
label(.64,.207,'六角穴  対辺 4.30    深さ 4.20')
label(.64,.148,'ナット  対辺 4.00    厚さ 1.60')
label(.64,.056,'公称断面。ねじ山と先端面取りは省略。',9)
fig.savefig('section.png',dpi=160)
