from physical import *
if __name__=='__main__':
    jobs=[(f'alt{r}_{leak}',150000,r,1,'shared',4.3,250,1,leak,10) for r in (6.8,8.2) for leak in (0,-.5,.5)]
    with ProcessPoolExecutor(4) as pool,(base/'alternate.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow((base/'em-summary.csv').read_text().splitlines()[0].split(','))
        for row in pool.map(solve,jobs):
            assert row[14]>=159.99
            w.writerow(row)
