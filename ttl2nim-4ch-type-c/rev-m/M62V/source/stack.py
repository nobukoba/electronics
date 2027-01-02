import csv
with open('stack.csv','w',newline='') as out:
 w=csv.writer(out)
 w.writerow('hole L head_recess_min nut_recess_min tip_recess_nom tip_recess_min pass_nom pass_min full_thread_min seam_min'.split())
 for hole in ['H1','H2','H3','H4']:
  for L in [14,15,16,18]:
   tip=17.1-L
   through=2.1-tip
   # Seat position uncertainty 0.2, body stack 0.36, length 0.1, pocket 0.1
   worst=through-.76
   values=[.9-.2,2.1-.1,tip,tip-.66,through,worst,max(0,2.3-.4-max(0,.50-worst)),.45-.36]
   if L==16:assert min(values)>0
   w.writerow([hole,L,*[round(x,3) for x in values]])
