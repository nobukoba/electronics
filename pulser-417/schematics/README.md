# Rev A の回路

[編集用回路図](pulser-417.kicad_sch) ｜ [PDF](../docs/circuit.pdf) ｜ [TI データシート](https://www.ti.com/lit/ds/symlink/sn74lvc1g132.pdf)

- U1〜U3 は SN74LVC1G132DBVR。1=A、2=B、3=VEE、4=Y、5=SHIELD。電池直結。C3〜C5 各 100 nF と C8 10 µF でバイパスする。
- R3 105 kΩ で OUT を VEE に引く。直流終端で OUT が SHIELD 付近に上がり、R4 105 kΩ と C6 1 nF を介して EN が有効になる。
- U1 の R1 105 kΩ と C1 1 nF で発振。R2 330 Ω、C2 12 pF と U2 で遅延反転し、U3 がクロック立ち上がり時に短い負パルスを生成する。
- R5 91 Ω 直列、R6 150 Ω 分路で出力電流を抑え、C7 4.7 nF で直流を遮断する。3 V 時の推奨吸込電流 24 mA に対し実測で余裕を確認する。
