"""AF6 legend study only. Never overwrite production layout."""
import re,uuid
from pathlib import Path
exec(Path('check_spacers.py').read_text().split('fig,axes=')[0])
from shapely.affinity import scale
from matplotlib.font_manager import FontProperties
jp=FontProperties(fname='C:/Windows/Fonts/meiryo.ttc')
fig,axes=plt.subplots(2,4,figsize=(11,6.6))
fig.subplots_adjust(left=.016,right=.984,top=.83,bottom=.04,hspace=.19,wspace=.05)
fig.text(.025,.94,'SG32   /   対辺 6 mm のシルク案',fontproperties=jp,fontsize=18)
fig.text(.025,.885,'白は印刷する線、赤は切り取った部分。水色の破線は金具の回転範囲。金具の取付は未対応。',fontproperties=jp,fontsize=12)
s=Path('sg32.kicad_pcb').read_text()
for j in range(48):
 uid=uuid.uuid5(uuid.NAMESPACE_URL,'sg32/route9/spacer/'+str(j))
 s,n=re.subn(r'\t\(gr_line\n(?:\t\t[^\n]*\n)*?\t\t\(uuid "'+str(uid)+r'"\)\n\t\)\n','',s)
 assert n==1
lines=[]
z=zipfile.ZipFile('SG32-M3.zip')
for row,(face,ext,mask) in enumerate([('F','gto','gts'),('B','gbo','gbs')]):
 silk=read(z,ext);pads=read(z,mask)
 for col,(x,Y) in enumerate([holes[i] for i in [0,1,3,2]]):
   y=50-Y
   seg=[LineString([(a,50-b),(c,50-d)]) for side,u,w,(a,b),(c,d) in json.load(open('hex.json')) if (side,u,w)==(face,x,Y)]
   rest=[o for o in silk if not(type(o).__name__=='Line' and abs(o.aperture.diameter-.16)<1e-6 and any(LineString([(o.x1,o.y1),(o.x2,o.y2)]).hausdorff_distance(l)<.00001 for l in seg))]
   assert len(silk)-len(rest)==6
   other=geometry(rest,x,y);pad=geometry(pads,x,y)
   clear=unary_union([Point(o.x,o.y).buffer(o.aperture.diameter/2) for o in rest if not o.polarity_dark and type(o).__name__=='Flash' and abs(o.x-x)<5 and abs(o.y-y)<5 and hasattr(o.aperture,'diameter')])
   safe=box(.582,.582,74.418,49.418).difference(unary_union([clear.buffer(.10),pad.buffer(.285),other.buffer(.235)]))
   full=[scale(l,1.2,1.2,origin=(x,y)) for l in seg]
   parts=[p for l in full for p in get_parts(l.intersection(safe)) if p.length>.4]
   for p in parts:
    (a,b),(c,d)=p.coords[0],p.coords[-1]
    lines.append(f'(gr_line (start {100+a:.6f} {110-b:.6f}) (end {100+c:.6f} {110-d:.6f}) (stroke (width 0.16) (type default)) (layer "{face}.SilkS") (uuid "{uuid.uuid5(uuid.NAMESPACE_URL,"sg32/af6/"+str(len(lines)))}"))')
   ink=unary_union(parts).buffer(.08)
   edge=ink.distance(box(0,0,75,50).boundary)
   assert edge>=.50 and ink.distance(pad)>.20 and (other.is_empty or ink.distance(other)>.15) and not ink.intersects(clear)
   print(face,col+1,round(edge,3),round(ink.distance(pad),3),round(100*sum(p.length for p in parts)/sum(l.length for l in full),1))
   ax=axes[row,col]
   for shapes,color in [(box(0,0,75,50),'#105347'),(pad,'#daa95e'),(other.difference(clear),'#fafafa'),(unary_union(full).buffer(.08),'#ff6c58'),(ink,'white')]:
    for g in get_parts(shapes):
     if g.geom_type=='Polygon':
      ax.fill(*g.exterior.xy,color=color,lw=0)
      for ring in g.interiors:ax.fill(*ring.xy,color='#105347',lw=0)
   ax.add_patch(Circle((x,y),1.65,color='#091d25'))
   ax.add_patch(Circle((x,y),math.sqrt(12),fill=False,ec='#4ecbd8',ls='--'))
   ax.set(xlim=(x-4,x+4) if not row else (x+4,x-4),ylim=(y-4,y+4),xticks=[],yticks=[],aspect='equal',facecolor='#dce4e8',title=f'{"Front" if not row else "Back"}   /   H{col+1}')
fig.savefig('AF6-preview.png',dpi=135)
Path('AF6-review-only.kicad_pcb').write_text(s[:s.rindex(')')]+'\n'.join(lines)+'\n)\n')
