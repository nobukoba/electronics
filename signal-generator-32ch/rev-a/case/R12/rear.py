import outline as o
o.S=2
o.page=o.Image.new('RGB',(2800,1420),o.bg)
o.d=o.ImageDraw.Draw(o.page)
o.text(44,50,'SG32   /   R12     背面の拡大図',32,o.ink,True)
o.text(1350,50,'USB-C    +    DC 5 V',24,o.teal,True,'rm')
o.line(44,90,1350,90)
for i in range(2):
 x=44+i*674
 o.text(x,134,['USB-C 外側開口    15.40 × 8.52 mm','同時接続時の樹脂部の間隔    3.00 mm'][i],23,o.teal,True)
 if i:
  for cx,y,z,w,h,color in [(32.4,53.35,10.23,14.4,7.52,[19,128,125]),(16.2,52,15,12,11.6,[55,72,94])]:
   o.box(cx,y+6,z,w,12,h,color)
   o.disc(cx,y+12.01,z,2.45,o.dark,2)
   o.disc(cx,y+12.02,z,1.65,o.black,2)
 o.render(x,180,630,420,16,[0,1,0],[0,0,1],[24.6,55,12.6])
o.text(44,652,'端子側の内幅は 9.74 mm を維持',21,o.ink,True)
o.text(718,652,'緑は USB-C の想定外形  14.40 × 7.52 mm',21,o.ink,True)
o.page.resize((1400,710),o.Image.Resampling.LANCZOS).save('rear.png')
