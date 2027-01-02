import json,math
mv={'Y1':(68,22.55),'C7':(69.1,19.65),'R6':(64.25,23.4),'R12':(66,26.1),'R14':(66,27.8),'R15':(66,29.5),'TP7':(69.5,26.1),'TP8':(64.8,20.4)}
src=open('check.py').read()
exec(src.split('g={};')[0])
def coord(r):
 p=b.FindFootprintByReference(r).GetPosition()
 return p.x/1e6-100,p.y/1e6-60
def metrics():
 def pad(n,net):
  return [(p.GetPosition().x/1e6+shift[n][0],p.GetPosition().y/1e6+shift[n][1]) for p in b.FindFootprintByReference(n).Pads() if p.GetNetname()==net]
 d=math.dist(pad('Y1','/OSC')[0],pad('R6','/OSC')[0])+math.dist(pad('R6','/ref125')[0],pad('U1','/ref125')[0])
 print('Clock pad distances sum',round(d,3),'C7 VIN distance',round(min(math.dist(a,pad('C7','/2V5')[0]) for a in pad('Y1','/2V5')),3))
metrics()
for r,(x,y) in mv.items():
 a,c=coord(r);shift[r]=[round(x-a,5),round(y-c,5)]
metrics()
json.dump(shift,open('shift-osc.json','w'))
exec(src.replace('shift50.json','shift-osc.json').replace('courtyards.json','courtyards-osc.json'))
