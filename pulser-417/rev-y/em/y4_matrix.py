import matrix,csv
from pathlib import Path
matrix.labels['ZDRV']=9
if __name__=='__main__':
    with (matrix.base/'local4.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['grid','span','mask','er','lam','err','name',*matrix.labels])
        w.writerows(matrix.extract((.125,16,12.7,3.8,20.32)))
