from sim import *
def bank(n):
 lines=['Vsrc vin 0 4.66','Rsrc vin va 0.10','Lsrc va aa 12n','Cpre aa 0 .7u','Rsw aa vs .052','Csw vs 0 6u','Rdcr vs vl .033','Lmain vl mid 1u','Cmid mid 0 6u','Rd mid dam .22','Cdamp dam 0 26u','Rfb mid vf .05','Lfb vf vp .47u','Rloss vf vp 350','Cbus vp 0 12.08u','Vldo ldo 0 3.3','Rldo ldo vc .04','Cldo vc 0 3u','Ildo vp 0 .09']
 for j in range(4):
  lines.extend([f'Rin{j} vp cp{j} .47',f'Cinp{j} cp{j} 0 3u',f'Iin{j} cp{j} 0 .130',f'E{j} nv{j} 0 0 cp{j} 1',f'Rpump{j} nv{j} raw{j} 2.5',f'Craw{j} raw{j} 0 6u',f'Rout{j} raw{j} vm{j} .68',f'Cvm{j} vm{j} 0 12u'])
 for i in range(16):
  s=lane(ch=i+1)
  if i>=n:s=s.replace(' 4n 1n',' 60n 1n')
  td=1.15*5.91
  s=s.replace('Lj0 tx ',f'Cx1 tx 0 {td/100}p\nLx tx ext {td*50}p\nCx2 ext 0 {td/100}p\nLj0 ext ')
  lines.extend([f'.subckt path{i} vc vp vm rx',s,f'.ends path{i}',f'Xlane{i} vc vp vm{i//4} y{i} path{i}'])
 lines.append(libs(1))
 t,v,vm,vc,*ys=run('\n'.join(lines),'tran 3p 46n 0 3p','time vp vm0 vc '+' '.join('y'+str(i) for i in range(16)))
 t*=1e9
 assert t[-1]>45.9
 with open(f'bank{n}.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('ch idle level fall_ns rise_ns mid_ns min max crossings'.split())
  for i,y in enumerate(ys):
   if i<n:w.writerow([i+1,*metrics(t,y,1)])
   else:w.writerow([i+1,y[t<3].mean(),'','','','',y.min(),y.max(),len(np.where(np.diff(np.sign(y+.4))!=0)[0])])
 np.savetxt(f'trace{n}.csv',np.c_[t,v,vm,vc,ys[0],ys[7],ys[15]],delimiter=',',header='ns,VCC,VM1,VCMP,CH1,CH8,CH16',comments='',fmt='%.8g')
for n in [16,15]:
 print(n, flush=True)
 bank(n)

