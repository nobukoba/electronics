"""Check high-impedance input, 50 ohm total source, both cables 1 m."""
from tolerance import a,cable,np,csv,itertools
def check(low,high,rail,edge):
 net=a.net(full=True,v=rail,edge=edge,cl=2).replace('pulse(0 3.3 ',f'pulse({low} {high} ')
 net=net.replace('Oin a 0 b 0 coax','Xinput a b coax').replace('Oline tx 0 rx 0 coax','Xoutput tx rx coax').replace('.model coax LTRA(R=0 L=250n C=100p G=0 LEN=1 LININTERP)',cable)
 t,lp,rx=a.run(net,'tran 3p 80n 0 3p','time lp rx')
 assert t[-1]>79.99e-9 and np.isfinite(rx).all()
 t*=1e9
 # Allow initial conditions to settle and sample the high plateau.
 lowv=lp[(t>60)&(t<79)].max()
 highv=lp[(t>22)&(t<26)].min()
 return [low,high,rail,edge*.8,rail/3,rail/3-lowv,highv-rail/3,rx.min(),rx[(t>30)&(t<32)].mean(),*(np.count_nonzero(np.diff(rx<x)) for x in (-.2,-.4,-.6))]
if __name__=='__main__':
 with open('lvcmos.csv','w',newline='') as f:
  w=csv.writer(f)
  w.writerow('low_V high_V rail_V edge_ns ref_V margin_low_V margin_high_V min_rx_V plateau_rx_V n200 n400 n600'.split())
  for pair,v,r in itertools.product([(0,3.3),(.4,2.4),(.8,2.)],[4.6,4.84,5.15],[1.25,5]):
   w.writerow(check(*pair,v,r))
   f.flush()
