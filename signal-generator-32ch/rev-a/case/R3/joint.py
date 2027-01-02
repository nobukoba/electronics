import FreeCAD as App, Part
from pathlib import Path
root=Path(__file__).parent
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="800" viewBox="0 0 880 800"><rect width="880" height="800" fill="#fafbfc"/>']
def label(x,y,t,size=18):
 svg.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="#16324a">{t}</text>')
label(35,41,'SG32   /   R3       M2 × 30 mm   ·   90°      |      X = 6.50 mm',24)
svg.append('<g transform="translate(220 729) scale(21 -21)">')
for s in Part.read(str(root/'SG32-R3-review.step')).Solids:
 b=s.BoundBox
 if b.XMin>=6.5 or b.XMax<=6.5:continue
 color='#aecddd' if b.XLength>92 else '#329987' if b.XLength>80 else '#e8a84f' if b.ZLength<2 else '#596b81'
 for w in s.slice(App.Vector(1,0,0),6.5):
  pts=' '.join(f'{p.y-6.5:.3f},{p.z:.3f}' for p in w.discretize(Deflection=.02))
  svg.append(f'<polygon points="{pts}" fill="{color}" stroke="#183647" stroke-width=".035"/>')
svg.append('</g><rect x="357" width="523" height="800" y="60" fill="#fafbfc"/>')
for z,t in [(30,'皿穴 Ø4.20   /   頭 Ø4.00   ·   沈み 0.10'),(26,'上ケース   /   軸穴 Ø2.50'),(18,'M2 × 30   /   ねじ山・十字穴は省略'),(10.5,'上ボス下面 Z8.70   /   シム 0.20 想定'),(7.6,'基板 1.60   /   穴 Ø2.20'),(4.1,'下ケース   /   補強径 Ø7.60'),(1.5,'六角穴 対辺4.32 深さ2.25   /   ナット厚1.60'),(-.4,'先端 Z−0.10   /   ゴム足を使用')]:
 y=729-21*z
 svg.append(f'<path d="M245 {y} H384" stroke="#748da0"/>')
 label(397,y+6,t)
(root/'joint.svg').write_text(''.join(svg)+'</svg>',encoding='utf8')
