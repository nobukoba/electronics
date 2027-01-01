from model import batch
if __name__=='__main__':
    batch([(n,7,124.5,v,False,4,40,0,10,k) for n,v,k in [('lineLow',4.75,.998),('lineHigh',5.25,.998),('looser',5,.997),('closer',5,.999)]],'corners.csv')
