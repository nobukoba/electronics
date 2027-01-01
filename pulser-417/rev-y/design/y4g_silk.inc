silk('PP417 Y4G',9.6,2,'F')
silk('CR2032',8.7,21.1,'F')
silk('+ UP',6.6,23,'F')
silk('J1',3.5,17.55,'F')
# KiCad font size is height then width. Match the tested signature.
for text,y in [('NK by Codex',5.70),('Jan. 1, 2027',7.55)]:
    b.append(f'(gr_text "{text}" (at 104.45 {y+80}) (layer "F.SilkS") (effects(font(size 1 0.8)(thickness .16))))')
silk('G=0V   2=VEE -2.5V',15.0,1.24)
silk('11:VIN B:BASE',9.84,3.1)
silk('ON',14.35,20.47)
silk('OFF',5.30,20.47)
probe_label={
    1:(12.78,20.34), 2:(25.85,15.5), 3:(21.6,17.2),
    4:(21.75,18.62), 5:(26.0,3.5), 6:(20.7,12.77),
    7:(21.35,3.42), 8:(17.62,9.04), 9:(12.45,17.28),
    10:(15.02,16.1), 11:(17.25,20.43), 12:(17.48,10.57)
}
