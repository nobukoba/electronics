"""Planning assumptions only. No order, inventory, CAD upload or tax quote."""
import csv
from pathlib import Path
root=Path(__file__).resolve().parent
yen=150
parts=list(csv.DictReader((root.parent/'assembly/BOM-A-DRAFT.csv').open()))
assert len(parts)==36
with (root/'budget.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('qty scenario FPGA_yen setup_per_unit import_per_unit spare_per_unit board_low board_high with_case_low with_case_high with_case_cable_low with_case_cable_high'.split())
    for n in (2,5,10):
        setup=round((25.56+8.21+1.53*len(parts)+3.58+.50)*yen/n)
        for scenario,part in [('JLC-S15',round(43.802*yen)),('import-S15',4814),('import-S6',3824)]:
            duty=0 if scenario=='JLC-S15' else round(max(1500,.02*(n+1)*part)/n)
            spare=0 if scenario=='JLC-S15' else round(part/n)
            base=part+setup+duty+spare+1800+130
            low=base+1500+100+1050+1050+550
            high=base+3500+500+3000+2550+1150
            w.writerow([n,scenario,part,setup,duty,spare,low,high,low+1500,high+3600,low+3600,high+7650])
