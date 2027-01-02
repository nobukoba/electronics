from pathlib import Path
import csv,sys,json,os

os.environ.setdefault('TI_MODELS','../../../../../level_adapter/m-analysis')
from ng import run,lib,np
from coax import net as cable
rows=list(csv.DictReader(open('lengths.csv',encoding='utf-8-sig')))
spec=json.load(open('coax.json'))
lc=json.load(open('lc.json'))
template='Xa p n vc 0 q TLV3601\nXb 0 inv out vp vm OPA695\nCc vp 0 80n\nCcmp vc 0 80n\nCnrail vm 0 80n\nRa a pa 50\nRb b nb 50\nLpa pa p 1n\nLnb nb n 1n\nCpa p 0 0.3p\nCnb n 0 0.3p\nRt p n 100\nRp p 0 10k\nRn n vc 10k\nCp p 0 2p\nCn n 0 2p\nCq q 0 1.5p\nRg q s 1500\nCs s 0 1.5p\nLs s inv 1n\nCd out 0 1p\nLf out fr 2n\nRf fr s 530\nCf fr s 0.06p\nRo out dr 47\n'
def supply(v=5,lead=.1,duty=.5,vf=.34,iq=.014,comp=.005,rpump=2.5):
 vp=v
 for j in range(15):
  out=3.3*510/1000
  bank=4*(iq+duty*(out/97+out/510))
  amps=16*(iq+comp+.00035+duty*3.3/1000)+4*(bank+.0001)
  vp=v-vf-amps*(lead+.052+.033+.05)
 vm=vp-(.47+rpump+.68)*bank
 return [vp,vm,amps,bank,(v-lead*amps)*amps-16*duty*(out*50/97)**2/50]
def lane(ch=8,cap=6.8,rl=50,m=1.,amp=.35,z=50,td=6,cl=2,par=1,esl=.35,rf=510,rg=1000,ro=47,edge=1,width=20):
 r=rows[ch-1]
 net=template.replace('Ra a pa','Ra a aa').replace('Rb b nb','Rb b bb').replace(' 530',f' {rf}').replace(' 1500',f' {rg}').replace(' 47',f' {ro}')
 for a,b,key,sign in [('aa','pa','P_mm',1),('bb','nb','N_mm',-1)]:
  net+=f'O{a} {a} 0 {b} 0 mod{a}\n.model mod{a} LTRA(R=0 L={z*td}p C={td/z}p G=0 LEN={float(r[key])-1.6} LININTERP)\nV{a} {a[0]} 0 pulse({1.2-sign*amp} {1.2+sign*amp} 4n {edge}n {edge}n {width}n 100n)\n'
 net+=f'Lo dr tx .55n\nCpar tx 0 {par}p\nLcap tx tc {esl}n\nRcap tc cc .12\nCo cc 0 {cap}p\n'
 a='tx'
 for j,(l,c) in enumerate(zip(lc[::2],lc[1::2])):
  b=f'h{j}'
  net+=f'Lj{j} {a} {b} {l}n\nCj{j} {b} 0 {c}p\n'
  a=b
 net+=(f'Xline {a} rx coax\n' if m else f'Rshort {a} rx .001\n')+f'Rl rx 0 {rl}\nCload rx 0 {cl}p\n'
 return net
def libs(m):
 return '\n'.join([cable(spec[str(float(m))]) if m else '','.options reltol=.0003 method=gear',lib('sboc036d'),lib('sbombz3')])
def metrics(t,y,m):
 t0=5.05274*m
 h=y[t<3].mean();l=y[(t>t0+17)&(t<t0+24)].mean()
 def cr(f):
  v=y-h-(l-h)*f
  i=np.where(np.diff(np.sign(v))!=0)[0]
  return t[i]-v[i]*np.diff(t)[i]/np.diff(v)[i]
 a,b,c=map(cr,[.1,.9,.5])
 return [h,l,b[0]-a[0],a[-1]-b[-1],c[0],y.min(),y.max(),len(c)]
def sim(name,ps={},step=8,vc=3.3,**kw):
 vp,vm,amps,bank,w=supply(**ps)
 m=kw.get('m',1)
 net=f'Vcmp vc 0 {vc}\nVp vp 0 {vp}\nVm vm 0 -{vm}\n'+lane(**kw)+libs(m)
 t,p,n,q,out,tx,h,y=run(net,f'tran {step}p 49n 0 {step}p','time p n q out tx h5 rx')
 t*=1e9
 assert t[-1]>48
 res=metrics(t,y,m)
 print(name,np.round([vp,*res[1:6]],5),flush=True)
 if name in ('base','weak','strong','direct','long','tune','double','short','open'):
  np.savetxt(name+'.csv',np.c_[t,p-n,q,out,tx,h,y],delimiter=',',header='ns,diff,Q,OPA,tx,jack,rx',comments='',fmt='%.7g')
 return [name,vp,-vm,amps,bank,w,*res,*metrics(t,h,0)[1:3]]
