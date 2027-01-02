"""A4 1:1 opaque film cutting patterns and section views. Run after build.py."""
from pathlib import Path
import pymupdf as fitz
import json, math
root=Path(__file__).resolve().parent
u=72/25.4
doc=fitz.open()
p=doc.new_page(width=210*u,height=297*u)
def color(h):
    return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
ink='123044';teal='006B62';gray='49616C'
def label(x,y,s,size=9,c=ink):
    p.insert_text((x*u,y*u),s,fontsize=size,fontname='helv' if all(ord(ch)<256 for ch in s) else 'japan',color=color(c))
def rect(x,y,w,h,c=ink,fill=None):
    p.draw_rect((x*u,y*u,(x+w)*u,(y+h)*u),color=color(c),fill=color(fill) if fill else None,width=.28)
label(14,17,'SG32   /   R2      端子用シート原寸型紙',16)
label(14,26,'白色・不透明の絶縁シート。粘着層込み 0.10 mm。印刷は A4 で実際のサイズを選択。',9)
label(14,32,'外枠と内窓の線の中心で切る。最初は紙で試し、現物の端子と段差に合わせて微調整する。',9)
def frame(x,y,w,h,wi,hi,offset):
    rect(x,y,w,h)
    left=x+(w-wi)/2
    if wi!=8.94:
        rect(left,y+offset,wi,hi)
    else:
        r=1.28
        pts=[]
        for dx,dy,angle in [(wi-r,r,-90),(wi-r,hi-r,0),(r,hi-r,90),(r,r,180)]:
            for i in range(17):
                a=math.radians(angle+90*i/16)
                pts.append(((left+dx+r*math.cos(a))*u,(y+offset+dy+r*math.sin(a))*u))
        p.draw_polyline(pts,color=color(ink),width=.28,closePath=True)
for y,tag in ((51,'1'),(91,'2')):
    label(14,y-7,tag+'   /   KEL',10,teal)
    label(104,y-7,'USB-C',10,teal)
    label(155,y-7,'DC',10,teal)
    frame(14,y,69.2,12.2,58.31,7,2.55)
    frame(104,y,15.4,8.30,8.94,3.16,2.39)
    frame(155,y,13.6,16.2,9,11,3.0)
    label(14,y+22,'69.2 × 12.2   /   58.31 × 7',8)
    label(104,y+22,'15.4 × 8.3   /   8.94 × 3.16  R1.28',8)
    label(155,y+22,'13.6 × 16.2   /   9 × 11',8)
rect(14,123,50,1,teal,teal)
label(70,125,'50 mm   印刷倍率の確認用     /     寸法は外枠、内窓の順。図の上が天板側。',8)
label(14,144,'端子の縦断面   /   外側を右に統一',13)
data=json.loads((root/'sections.json').read_text())
palette={'base':'698397','lid':'B5CBD8','part':'142F42','pcb':'278578','film':'D04413','grip':'F6CA7A'}
for x,tag,t in zip((14,45,72,100,129,161),palette,['底ケース','上蓋','端子','基板','シート','プラグの逃げ']):
    rect(x,151,3,3,palette[tag],palette[tag]);label(x+4,154,t,8)
for k,x in [('KEL',14),('USB',77),('DC',140)]:
    label(x,168,k+'   /   X = '+{'KEL':'47.5','USB':'32','DC':'15'}[k],10,teal)
    for tag in ['lid','base','pcb','part','grip','film']:
        for loop in data[k][tag]:
            coords=[((x+35+(-y if k=='KEL' else y-77)*3.3)*u,(254-z*3.3)*u) for y,z in loop]
            for j,sign,bound in [(0,1,x*u),(0,-1,(x+55)*u),(1,1,172*u),(1,-1,254*u)]:
                take=[]
                for a,b in zip(coords,coords[1:]+coords[:1]):
                    inside=lambda v:sign*(v[j]-bound)>=0
                    if inside(a):take.append(a)
                    if inside(a)!=inside(b):
                        f=(bound-a[j])/(b[j]-a[j])
                        take.append(tuple(a[i]+f*(b[i]-a[i]) for i in range(2)))
                coords=take
            if len(coords)>2:
                c=color(palette[tag])
                p.draw_polyline(coords,color=c,fill=c,width=.26,closePath=True,fill_opacity=.45 if tag=='grip' else 1)
    rect(x,172,55,82,'8FA9B8')
    label(x,261,'外側くぼみ  '+('2.50' if k=='USB' else '1.00')+' mm',8)
label(14,274,'断面は拡大参考図。橙色は肩・ラッチの移動範囲。嵌合部品の内部形状は省略。',8,gray)
label(14,281,'シートは組立後に各段の奥へ貼る。端子内部に掛けない。分解前にシートを外す。',8,gray)
doc.save(root/'SG32-R2-mask-A4.pdf',garbage=4,deflate=True,no_new_id=True)
