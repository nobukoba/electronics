"""Cross-check actual placed board pad nets, external XDC pins and J1 polarity."""
from pathlib import Path
import json,re,csv
_,pads,vias=json.load(open('sg32.json'))
byref={r:n for n,r,_,_ in pads}
src=Path('../../../../../../spartan7')
text=(src/'sg32.xdc').read_text()
io=re.findall(r'PACKAGE_PIN (\w+) IOSTANDARD (\w+)\} \[get_ports \{?(\w+(?:\[\d+\])?)\}?\]',text)
assert len(io)==69 and len(set(x[0] for x in io))==69,io
rows=[]
for pin,std,port in io:
 n=byref['U1.'+pin]
 if port.startswith('out'):
  pol,i=re.fullmatch(r'out_([pn])\[(\d+)\]',port).groups()
  expected=f'/CH{int(i):02}_{pol.upper()}'
  j=5+2*int(i)+(pol=='n')
  assert std=='LVDS_25' and byref['J1.'+str(j)]==expected
 else:
  j=''
  expected={'uart_rx':'/UART_TO_FPGA','uart_tx':'/UART_FROM_FPGA'}.get(port,'/'+port)
  assert std=='LVCMOS25'
 assert n==expected,(pin,n,expected)
 rows.append([port,pin,std,n,j])
with open('io.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['port','pin','io_standard','net','J1']);w.writerows(rows)
print('Matched pins',len(rows))
