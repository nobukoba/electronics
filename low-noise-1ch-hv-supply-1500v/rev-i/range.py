from model import batch
if __name__=='__main__':
    batch([(f'_v{int(v*100)}p{d}',7,d,v,True,1.5,40) for v in [4.75,5,5.25] for d in [110,115,120,125,130,145]],'range.csv')

