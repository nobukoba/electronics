from pathlib import Path
import math,re
source=Path('../sg32.kicad_pcb')
s=source.read_text('utf8')
black='.105 .12 .14'; dark='.04 .05 .06';metal='.69 .72 .74';gold='.88 .64 .24'
def block(x,y,z,w,d,h,color):
 pts=[(x+i*w/2,y+j*d/2,z+k*h) for k in [0,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 shape(pts,[[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],color)
def shape(pts,faces,color):
 points=', '.join(' '.join('%.6f'%(c/2.54) for c in v) for v in pts)
 ids=', '.join(' '.join(map(str,f))+' -1' for f in faces)
 data.append('Shape { appearance Appearance { material Material { diffuseColor '+color+' specularColor 0.16 0.16 0.16 shininess 0.32 } } geometry IndexedFaceSet { solid FALSE coord Coordinate { point [ '+points+' ] } coordIndex [ '+ids+' ] } }')
def disc(x,y,z,r,col):
 shape([(x+math.cos(i*math.pi/20)*r,y+math.sin(i*math.pi/20)*r,z) for i in range(40)],[list(range(40))],col)
def save(name):
 global s
 file=Path(name+'.wrl').resolve()
 file.write_text('#VRML V2.0 utf8\n'+'\n'.join(data))
 data.clear()
 a=s.index('(property "Reference" "'+name+'"')
 b=s.index('\n\t)',a)
 m='(model "'+file.as_posix()+'"'
 if name=='U1':
  i=s.index('(model "',a,b)
  s=s[:i]+m+s[s.index('\n',i):]
 else:s=s[:b]+'\n\t\t'+m+' (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'+s[b:]
data=[]
block(0,0,.30,15,15,.46,'.07 .20 .15')
block(0,0,.76,14.8,14.8,.94,black)
disc(-6.3,6.3,1.71,.37,metal)
save('U1')
block(0,0,.02,3.2,2.5,.7,black);block(0,0,.72,3.06,2.35,.23,metal);save('Y1')
block(0,0,0,9,14.4,11,black)
for radius,y,c in [(3.6,7.22,metal),(3.15,7.24,dark),(1,7.26,metal)]:
 shape([(math.cos(i*math.pi/20)*radius,y,6.5+math.sin(i*math.pi/20)*radius) for i in range(40)],[list(range(39,-1,-1))],c)
save('J3')
block(0,-2.075,0,58.31,13.75,7,black)
block(0,-10.775,.1,46.23,3.65,6.8,black)
block(0,-12.62,1,45,.04,5,dark)
for side in (-1,1):
 block(26.67*side,-7,0,3.8,4,7,metal)
 block(26.67*side,-9.05,1.65,2.2,.15,3.7,dark)
for i in range(34):
 for z in (2.2,4.2):block((i-16.5)*1.27,-12.66,z,.42,.04,.60,gold)
save('J1')
Path('display.kicad_pcb').write_text(s,'utf8')
