from pathlib import Path
import math, csv
from xml.etree import ElementTree as ET

rows=[
("FPGA",43.802,43.802),("電源・発振器・Flash・USB・受動部品",14,28),
("KEL基板コネクタ",7,20),("6層基板の製造費配賦",7,17),
("実装作業等の予備費",2,6),("BGA X線",1.64,1.64),("PA12ケース・ねじ",10,24),
("68芯ケーブル",14,27)]
with open("budget.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f)
    w.writerow(["台数","項目","下限 円/台","上限 円/台"])
    for n in (2,5):
        costs=rows+[("初期費・ステンシル・フィーダー", (25.56+8.21+20*1.53)/n,(25.56+8.21+40*1.53)/n)]
        for item,l,h in costs:
            w.writerow([n,item,round(l*150),round(h*150)])
        totals=[sum(round(c[i]*150) for c in costs) for i in [1,2]]
        print(n,totals)
        w.writerow([n,"合計",*totals])

def area(l,w):
    return w*(l-w)+math.pi*w*w/4
print(16*area(6,3.2),sum(area(l,1.6) for l in [8.2,13,8.2]))
slots=''.join(f'<rect x="{x}" y="{y}" width="6" height="3.2" rx="1.6"/>' for x in [33.15,40.85] for y in [14.95+i*4.7 for i in range(8)])
vents=''.join(f'<rect x="{x}" y="14" width="{l}" height="1.6" rx=".8"/>' for x,l in [(14.3,8.2),(25.5,13),(41.5,8.2)])
screws=''.join(f'<circle cx="{x}" cy="{y}" r="1.7"/>' for x in [6,74] for y in [6,58])
svg=f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="590" viewBox="0 0 900 590">
<rect width="900" height="590" fill="#f5f7fa"/>
<g font-family="Segoe UI, Yu Gothic, sans-serif" fill="#19314a">
<text x="38" y="48" font-size="25" font-weight="bold">SG32   /   HR-TDC 32 ch    通気口の配置案</text>
<text x="38" y="80" font-size="16">外形仮寸法 80 × 64 × 22 mm　｜　端子は位置のみ　｜　製造図には使用不可</text>
<g transform="translate(40 139) scale(5)">
<rect width="80" height="64" rx="4" fill="#25394c"/>
<g fill="#a8b9c7">{screws}</g><g fill="#79e3d8">{slots}</g>
<path stroke="#fcb75b" stroke-width="1.2" d="M34 0H46 M11 64H69"/>
<text x="9" y="34" fill="white" font-size="4">SG32</text>
</g>
<g font-size="16"><text x="214" y="125">USB-C</text><text x="181" y="488">KEL 68極 LVDS</text>
<text x="485" y="137" font-weight="bold">上面排気　16本</text>
<text x="485" y="166">6.0 × 3.2 mm　2列 × 8本</text>
<text x="485" y="193">列間の桟 1.7 mm　上下の桟 1.5 mm</text>
<text x="485" y="256" font-weight="bold">左側面下部の吸気　3本</text>
<g transform="translate(485 278) scale(5)">
<rect width="64" height="22" rx="2" fill="#25394c"/><g fill="#79e3d8">{vents}</g></g>
<text x="485" y="420">長さ 8.2 / 13 / 8.2 mm　高さ 1.6 mm</text>
<text x="485" y="449">開口面積合計 317.4 mm²</text>
<text x="38" y="548">MG57の通気寸法を参考にした初案。基板位置、リブ、コネクタとの干渉と温度は未確認。</text>
</g></g></svg>"""
ET.fromstring(svg)
Path('case.svg').write_text(svg,encoding='utf8')
