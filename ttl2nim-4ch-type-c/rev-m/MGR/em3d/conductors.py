"""Check solver PEC edge graph, not only CAD geometry. Native VTK compressed data."""
import numpy as np,xml.etree.ElementTree as ET,base64,zlib,csv
from pathlib import Path
def graph(file):
 tree=ET.parse(file)
 blob=tree.find('AppendedData').text.strip()[1:]
 def read(node,typ):
  s=blob[int(node.attrib['offset']):]
  n=int(np.frombuffer(base64.b64decode(s[:8]),'<u4',count=1)[0])
  count=((3+n)*4+2)//3*4
  h=np.frombuffer(base64.b64decode(s[:count]),'<u4')
  raw=base64.b64decode(s[count:count+((int(sum(h[3:]))+2)//3*4)])
  chunks=np.cumsum([0,*h[3:]])
  return np.frombuffer(b''.join(zlib.decompress(raw[a:b]) for a,b in zip(chunks,chunks[1:])),typ)
 xyz=np.round(read(tree.find('.//Points/DataArray'),'<f4').astype(float).reshape(-1,3)*1000,5)
 edges=read(tree.find('.//Lines/DataArray'),'<i8').reshape(-1,2)
 parents=list(range(len(xyz)))
 def find(a):
  while parents[a]!=a:
   parents[a]=parents[parents[a]]
   a=parents[a]
  return a
 for a,b in edges:
  parents[find(a)]=find(b)
 nodes={tuple(pos):find(j) for j,pos in enumerate(xyz)}
 print(file,len(xyz),len(edges),len(set(nodes.values())))
 return nodes
def verify(mode):
 nodes=graph('pec'+mode+'/PEC_dump.vtp')
 def island(x,y,z):
  point=(round(x,5),round(y,5),round(z,5))
  if point not in nodes:print('missing',point)
  return nodes.get(point)
 ref=island(9,9.46,-.21)
 rows=[]
 for side,base in [('IN',9),('NIM',34.75)]:
  for n,y in enumerate([12,22,32,42],1):
   a=side=='IN'
   cable=island(-5 if a else 48.75,y,3.1)
   pin=island(base,y,0)
   board=island(14.55 if a else 30.2,y+.95,0)
   tv=island(13.2 if a else 30.55,y+(.175 if a else -.4),0)
   refs=[island(-5 if a else 48.75,y,2.1),island(14.55 if a else 30.2,y+.95,-.21),island(13.2 if a else 30.55,y+(.175 if a else -.4),-.21)]
   ok=cable==pin==board==tv and pin not in [None,ref] and all(w==ref and w is not None for w in refs)
   rows.append([mode,side+str(n),cable,pin,board,tv,*refs,ok])
   print(rows[-1])
 return rows
if __name__=='__main__':
 with open('conductors.csv','w',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow('mode end external contact pcb tvs external_gnd pcb_gnd tvs_gnd connected'.split())
  for mode in ['full','fine']:
   rows=verify(mode)
   w.writerows(rows)
   assert len(set(r[3] for r in rows))==8 and all(r[-1] for r in rows)
