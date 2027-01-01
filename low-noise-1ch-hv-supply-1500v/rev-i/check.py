from model import batch
if __name__=='__main__':
    batch([(n,7,d,v,False,ms,dt,extra,off) for n,d,v,ms,dt,extra,off in [
    ('nom',124.5,5,12,40,0,10),('fine',124.5,5,12,20,0,10),
    ('lower',123.75,5,10,40,0,10),('upper',125.25,5,10,40,0,10),
    ('drop',135.75,4.75,10,40,0,10),('rise',117,5.25,10,40,0,10),
    ('release',124.5,5,11,40,0,.008),('stray',124.5,5,12,40,20,10)]],'check.csv')
