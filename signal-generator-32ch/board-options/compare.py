from pathlib import Path
import csv
base=Path(__file__).parent
def estimate(n,board):
    # USD, fixed budget assumptions for comparison with the existing model
    setup=lambda k:(25.56+8.21+1.53*k)/n
    mod={'TE0714':99.96,'TE0725':111.86,'SP701':836,'XC7S15':0}[board]
    items={'module':(mod,mod),'pcb':(7,17),'KEL':(7,20),'assembly':(2,6),
           'power_uart_misc':(8,16),'setup':(setup(10),setup(18)),
           'case':(10,24),'cable':(14,27)}
    if board=='XC7S15':
        items.update(module=(43.802,43.802),power_uart_misc=(14,28),
                     setup=(setup(20),setup(40)),xray=(1.64,1.64))
    if board=='TE0714':
        items['two_B2B']=(25.82,25.82)
    if board=='TE0725': items['headers']=(2,5)
    if board=='SP701': items.update(FMC=(25,60),power_uart_misc=(0,2))
    def total(keys):
        return [round(150*sum(items[k][i] for k in keys)) for i in range(2)]
    return items,total(set(items)-{'module','case','cable'}),total(items)
with open(base/'comparison.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f)
    w.writerow('units board board_or_chip_JPY carrier_or_rest_PCB_min carrier_or_rest_PCB_max case_cable_min case_cable_max total_min_JPY total_max_JPY'.split())
    for n in (1,2,5):
        for b in ('XC7S15','TE0714','TE0725','SP701'):
            items,adapter,total=estimate(n,b)
            row=[n,b,round(items['module'][0]*150),*adapter,3600,7650,*total]
            print(row);w.writerow(row)
