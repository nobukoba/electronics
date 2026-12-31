import csv
from ng import *
from parasitics import extract
g=extract()
ci,cp,cq,cs,cd,co=[g[n+'1'][-2] for n in ['IN','LP','Q','SUM','DRV','NIM']]
li,ls,lo=[g[n+'1'][-1] for n in ['IN','SUM','NIM']]
# additional connector launch, residual pad and lead parasitics
ci+=1;co+=1;li+=1;lo+=1
with open('feedback.csv') as fp:
 row=list(csv.DictReader(fp))[-1]
 assert float(row['xy_mm'])==.05
 mut=float(row['mutual_pF'])
 cs=float(row['SUM_total_pF'])-mut
 cd=float(row['DRV_total_pF'])-mut
opa=lib('sboc036d')
cmp=lib('sbombz3')
def net(rf=510,rg=1500,k=1,rl=50,v=4.84,full=False,rs=50,cl=2,edge=1,rc=47,ro=47,cf=10,bias=0,width=20):
 src=f"""Vin src 0 pulse(0 3.3 2n {edge}n {edge}n {width}n 100n)
Rs src a {rs}
Oin a 0 b 0 coax
Lin b inp {li*k}n
Cin inp 0 {ci*k}p
Rp inp 0 10k
Rin inp lp0 {rc}
Llp lp0 lp {g["LP1"][-1]*k}n
Clp lp 0 {cf+cp*k}p
Vref ref 0 {v/3}
Xcmp lp ref vp 0 q TLV3601
{cmp}""" if full else f'Vq q 0 dc {bias}'
 return f"""{src}
Vp vp 0 {v}
Vm vm 0 -4.45
Cq q 0 {cq*k}p
Lq q qt {g["Q1"][-1]*k}n
Rg qt sum {rg}
Cs sum 0 {cs*k}p
Ls sum inv {ls*.35*k}n
Xamp 0 inv out vp vm OPA695
Cd out 0 {cd*k}p
Cmut fb sum {mut*k}p
Vtest fb out dc 0 ac 1
Lf fb fr {(ls*.65+g["DRV1"][-1]/2)*k}n
Rf fr sum {rf}
Cfeed fr sum {0.06*k}p
Ld out dr {g["DRV1"][-1]*k/2}n
Ro dr drive {ro}
Lo drive tx {lo*k}n
Co tx 0 {co*k}p
Oline tx 0 rx 0 coax
.model coax LTRA(R=0 L=250n C=100p G=0 LEN=1 LININTERP)
Rl rx 0 {rl}
Cload rx 0 {cl}p
.options reltol=0.0005
{opa}"""
