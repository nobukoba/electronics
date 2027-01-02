from pathlib import Path
import csv,json,os
import pymupdf as pdf
os.chdir(Path(__file__).resolve().parent)
doc=pdf.open()
navy=(.06,.16,.26);teal=(.01,.37,.37);red=(.69,.2,.08)
def text(x,y,s,sz=10,c=navy,b=False):
 assert x+pdf.get_text_length(s,fontname='hebo' if b else 'helv',fontsize=sz)<587,s
 p.insert_text((x,y),s,fontname='hebo' if b else 'helv',fontsize=sz,color=c)
def page(n,title):
 global p
 p=doc.new_page(width=595,height=842)
 text(32,35,'SG32     /     Q20     +     CPL-Q20      |      ENGINEERING REVIEW ONLY',10,teal,True)
 text(32,70,title,21,navy,True)
 text(32,95,'HOLD   /   Confirm the following before production. No substitutions or geometry changes without approval.',9,red,True)
 p.draw_line((32,110),(563,110),color=teal)
 text(32,818,'SG32-RevA-QUOTE-20.zip     /     dimensions in mm     /     NOT FOR SCALE',9)
 text(527,818,f'{n} / 2',10,teal,True)
page(1,'Controlled impedance and fabrication')
text(32,137,'01    LVDS   /   32 differential pairs   /   100 ohm differential, +/-10%',13,teal,True)
text(32,159,'Proposed JLC06161H-3313, six layers, TG155, OSP. Confirm stack, copper, mask and finished geometry.')
text(32,175,'Use L3 and L5 as GND references for L4. Use L5 for L6. L1 uses L2. Confirm with a field solver.')
g=json.load(open('../../pcb/geometry.json'))
for i,(layer,label,width,gap) in enumerate([('In3.Cu','L4    In3.Cu    /    sg32-In3_Cu.g3',.105,.215),('B.Cu','L6    B.Cu    /    sg32-B_Cu.gbl',.135,.185)]):
 y=207+i*164
 text(32,y,label,12,navy,True)
 ch=[n for n in range(32) if any(s[0]==layer for s in g[f'CH{n:02d}_P'])]
 assert len(ch)==16
 text(32,y+21,'Channels    '+', '.join('%02d'%n for n in ch))
 for j in range(2):
  x=72+j*112
  p.draw_rect((x,y+48,x+width*350,y+68),fill=(.74,.4,.12),color=None)
 for dy in ([35,87] if i==0 else [35]):
  p.draw_rect((42,y+dy,260,y+dy+3),fill=teal,color=None)
 text(284,y+53,'W = %.3f     S = %.3f     Pitch = 0.320'%(width,gap),11,navy,True)
 text(284,y+72,'W is copper width. S is edge-to-edge gap.')
 text(32,y+113,'Representative coupled runs only. Fanout, bends, tuning and pad entries have variable gaps.',9)
 p.draw_line((32,y+133),(562,y+133),color=(.8,.83,.86))
text(32,547,'L1 breakout 0.120 wide. L6 necks 0.105 wide. Do not treat necks or via escapes as uniform coupon lines.')
text(32,565,'Send proposed widths, gaps, stack and impedance test plan before CAM release. Keep pair matching.')
text(32,603,'02    Mechanical acceptance   /   finished board 90 x 72',13,teal,True)
for i,line in enumerate(['Finished thickness 1.50 to 1.80 including both J1 hook locations. Nominal stack tolerance alone is insufficient.',
 'Top view, origin at upper left, X right, Y down. Two J1 non-plated holes in GM1 at (18.33,65.50), (71.67,65.50).',
 'Diameter 2.30 +/-0.10. Pitch 53.34 +/-0.15. Keep all eight round GM1 holes non-plated. J1 PTH finished >=0.80.',
 'Review four J2 plated slots (width 0.62), three J3 slots, mask registration and opening-to-trace clearances.',
 'Send final CAM data and confirm the above limits. Stop if the limits cannot be guaranteed.']):
 text(32,628+i*24,line,9.6)
page(2,'Assembly and first-article checks')
text(32,137,'03    Standard PCBA   /   2 units   /   top only',13,teal,True)
for i,line in enumerate(['Use BOM-without-J1.csv and CPL-Q20.csv. 38 codes, 133 placements per board. J1 is installed by the customer.',
 'CPL origin is LOWER left, +Y up. Table below uses UPPER left, +Y down. Do not apply CPL offsets twice.',
 'U1 FTGB196 uses 0.40 Cu / 0.50 mask / 1.00 pitch per AMD UG475 Appendix A. Retain NSMD geometry.',
 'Review generic DFM ball overhang 0.05 and area ratio 0.64. Confirm stencil, process and BGA X-ray inspection.',
 'J2 opening flush to edge. Confirm rails, nozzle access and depaneling. J3 intentionally projects beyond edge.',
 'Check adjacent C73, R37 and C74. Confirm J3 polarity visually before insertion. Review covered silk.',
 'Align J2 tabs and J3 terminals to actual slots. Do not shift the ports relative to board edge to clear DFM flags.']):
 text(32,161+i*19,line,9.5)
text(32,318,'04    Pin reference   /   top view from upper left   /   not placement centers',12,teal,True)
for j,s in enumerate(['Ref','Pad','X','Y','Corner','Net']):text([44,109,175,255,340,420][j],350,s,10,navy,True)
for i,row in enumerate(csv.reader(open('pin1.csv'))):
 if not i:continue
 y=353+i*22
 if i%2:p.draw_rect((32,y-14,560,y+5),fill=(.92,.96,.96),color=None)
 for j,s in enumerate(row):text([44,109,175,255,340,420][j],y,s)
text(32,737,'TL / TR = upper left / right. BL / BR / BC = lower left / right / center.')
text(32,768,'Request placement preview and confirmation of connector orientation before assembly.',10,red,True)
doc.save('CAM-review.pdf',deflate=True,garbage=4)
