from alternates import *
with open('matching.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(cols)
 for rs,mi,mo,cl in itertools.product((45,50,55),(.25,1.,2.),(.25,1.,2.),(2,5)):
  w.writerow(test(10,rs,mi,mo,cl,3));f.flush()
 for cf,rs,mi,width in itertools.product((10,47),(40,50),(1.,2.),(1,2,3,5,10,20)):
  w.writerow(test(cf,rs,mi,width=width,dt=3));f.flush()
