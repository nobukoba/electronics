from bus import *
with open(BASE/'damping.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow('case gap_ns pattern pull_ohms shunt_ohms clean_pairs min_low_ns max_low_ns worst_off_mV'.split())
    for p in PROFILES:
        for g in [1,2]:
            for name in ('even','all','except15'):
                t,v,on,gate,st,b=run(g,p,MASKS[name])
                for rb,sh in [(820,np.inf),(680,470),(620,330)]:
                    re=1/(1/rb+2/sh)
                    v=bus((2*b-1)*on[:,None]*PROFILES[p][-1]*.001-2.5/(2*rb),p,.01,re)
                    a=stats(t,v,on)
                    w.writerow([p,g,name,rb,sh,*a[1:4],a[7]])

with open(BASE/'cost.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['台数','構成','項目','個/台','USD/個','下限 円/台','上限 円/台'])
    for n in (2,5):
        for name in ('FPGA','MCU'):
            parts=[('XC7S15-2FTGB196C',1,43.802)] if name=='FPGA' else [
                ('STM32G474CBT6',1,3.7529),('MC100EPT22DTG',1,11.66),
                ('MC100EP05DG',1,10.9702),('LMK1D1204RGTR',1,5.8402),
                ('LMK1D1208PRHAR',4,15.32 if n==2 else 12.104),('74HC595相当 仮置き',4,.25)]
            total=np.zeros(2)
            for part,k,usd in parts:
                total+=k*usd*150
                w.writerow([n,name,part,k,usd,*([round(150*k*usd,2)]*2)])
            w.writerow([n,name,'主要IC小計','','',*np.rint(total).astype(int)])
            for label,a,b in [('共通部材・組立・ケース・ケーブル',54,122),
                              ('初期費・版・フィーダー',(25.56+8.21+20*1.53)/n,(25.56+8.21+40*1.53)/n),
                              ('X線検査引当',1.64,1.64 if name=='FPGA' else 5*1.64)]:
                line=np.array([a,b])*150
                w.writerow([n,name,label,'','',*np.rint(line).astype(int)])
                total+=line
            print(n,name,total)
            w.writerow([n,name,'合計','','',*np.rint(total).astype(int)])


