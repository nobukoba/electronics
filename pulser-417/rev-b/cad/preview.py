"""Project Rev B CAD solids from above, lid removed. Pillow + NumPy + OCP."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from OCP.STEPControl import STEPControl_Reader
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_FACE,TopAbs_REVERSED
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
root=Path(__file__).resolve().parent
img=Image.new('RGB',(3200,1330),'#f2f5f8')
draw=ImageDraw.Draw(img)
def text(x,y,t,h,clr='#112d43'):
    try: f=ImageFont.truetype('arial.ttf',h)
    except OSError: f=ImageFont.truetype('DejaVuSans.ttf',h)
    draw.text((x,y),t,font=f,fill=clr)
text(108,60,'417    /    REV B         INTERCHANGEABLE OUTPUTS',54)
text(108,146,'One panel per assembly    |    45.5 x 28 x 13.6 mm body    |    Lid removed    |    Component envelopes',37)
for index,mode in enumerate(('sma','lemo')):
    reader=STEPControl_Reader()
    reader.ReadFile(str(root/('fit-'+mode+'.step')))
    reader.TransferRoots()
    solids=TopExp_Explorer(reader.OneShape(),TopAbs_SOLID)
    items=[]
    while solids.More():
        items.append(solids.Current())
        solids.Next()
    assert len(items)==33-index
    xoff=index*1560+50
    text(xoff+60,250,['SMA    /    901-9889-RFX','LEMO 00    /    ERA.00.250.CTL'][index],45)
    colors=['b6c3cd','d7a347','ed813a','ad9852','dba451' if not index else 'adbcc5','8597a3','d3ae6f','343b4d']+(['b69955'] if not index else [])+['303449']*17+['skip']*4+['30506a','skip','198272']
    assert len(colors)==len(items)
    depth=np.full((870,1540),-1000.)
    pixels=np.full((870,1540,3),[242,245,248],dtype=np.uint8)
    for s,col in zip(items,colors):
        if col=='skip': continue
        rgb=np.array(list(bytes.fromhex(col)))
        BRepMesh_IncrementalMesh(s,.03,False,.16,True)
        faces=TopExp_Explorer(s,TopAbs_FACE)
        while faces.More():
            f=TopoDS.Face(faces.Current())
            faces.Next()
            loc=TopLoc_Location()
            mesh=BRep_Tool.Triangulation_s(f,loc)
            pts=np.array([mesh.Node(i).Transformed(loc.Transformation()).Coord() for i in range(1,mesh.NbNodes()+1)])
            for i in range(1,mesh.NbTriangles()+1):
                q=pts[np.array(mesh.Triangle(i).Get())-1]
                n=np.cross(q[1]-q[0],q[2]-q[0])
                if f.Orientation()==TopAbs_REVERSED:n=-n
                if np.linalg.norm(n)<1e-8: continue
                n/=np.linalg.norm(n)
                light=.77+.33*max(0,n@[-.45,.42,.77])
                x,y,z=q.T
                X=455+21*x-13*y
                Y=700-6*x-10*y-21*(z-6)
                Z=-10*x-16*y+11*z
                l,r=max(0,int(X.min())),min(1540,int(X.max())+1)
                t,b=max(0,int(Y.min())),min(870,int(Y.max())+1)
                if r<=l or b<=t:continue
                A=np.array([X,Y,np.ones(3)])
                if abs(np.linalg.det(A))<1e-7:continue
                inv=np.linalg.inv(A)
                v,u=np.ogrid[t:b,l:r]
                a,c,e=[k*u+m*v+p for k,m,p in inv]
                d=a*Z[0]+c*Z[1]+e*Z[2]
                mask=(a>=-1e-6)&(c>=-1e-6)&(e>=-1e-6)&(d>depth[t:b,l:r])
                depth[t:b,l:r][mask]=d[mask]
                pixels[t:b,l:r][mask]=np.clip(rgb*light,0,255)
    img.paste(Image.fromarray(pixels),(xoff,325))
text(110,1210,'ORANGE    Replaceable front panel                     GREEN    Shared PCB                     GOLD    U.FL interface',39)
img.resize((1600,665),Image.Resampling.LANCZOS).save(root.parent/'docs/assembly.png')

