"""CH1 screening, not a guarantee of temperature coverage in the device models."""
from tolerance import a,cable,np,csv,itertools
def run(temp,sign,rs,cl,n=1,dt=5):
 r=sign*(.01+abs(temp-25)*.0001)
 c=sign*(.05+abs(temp-25)*.00003)
 v=4.84+sign*.2
 ref=v*(1-r)/(2*(1+r)+1-r)-.0267
 net=a.net(full=True,edge=1.25,rs=rs,cl=cl,v=v,rf=510*(1+r),rg=1500*(1-r),rc=47*(1-r),ro=47*(1-r),cf=10*(1-c))
 net=net.replace('Oin a 0 b 0 coax','Xinput a b coax').replace('Oline tx 0 rx 0 coax','Xoutput tx rx coax').replace('.model coax LTRA(R=0 L=250n C=100p G=0 LEN=1 LININTERP)',cable)
 net=net.replace(f'Vref ref 0 {v/3}',f'Vref ref 0 {ref}').replace('Vm vm 0 -4.45',f'Vm vm 0 {-4.45-.2*sign}').replace('20n 100n)','20n 50n)')
 net+=f'\n.temp {temp}\n.save v(rx) v(lp)'
 end=50*n+15
 t,x,y=a.run(net,f'tran {dt}p {end}n 0 {dt}p','time rx lp')
 assert t[-1]>(end-.01)*1e-9 and np.isfinite(x).all()
 t*=1e9
 plateau=[x[(t>30+50*i)&(t<32+50*i)].mean() for i in range(n)]
 def edges(z):
  k=np.flatnonzero(np.diff(x<z))
  return t[k]+(z-x[k])*(t[k+1]-t[k])/(x[k+1]-x[k])
 lo,hi=edges(.1*plateau[0]),edges(.9*plateau[0])
 both=len(lo)==len(hi)==2*n
 return [temp,sign,rs,cl,n,dt,v,ref,y.min(),x.min(),x.max(),plateau[0],plateau[-1],*[len(edges(l)) for l in (-.2,-.4,-.6)],max(hi[::2]-lo[::2]) if both else '',max(lo[1::2]-hi[1::2]) if both else '']
if __name__=='__main__':
 with open('temperature.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('temp_C sign Rs load_pF pulses step_ps Vp Vref min_lp min_rx max_rx first_V last_V n200 n400 n600 fall_max_ns rise_max_ns'.split())
  for args in list(itertools.product((0,27,60),(-1,0,1),(45,50,55),(2,5)))+[(t,d,50,5,6,dt) for t,d in [(0,-1),(27,0),(60,1)] for dt in (5,2.5)]:
   w.writerow(run(*args));f.flush()
