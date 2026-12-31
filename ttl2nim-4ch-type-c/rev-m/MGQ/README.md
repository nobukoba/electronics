# Rev MGQ ｜ USB-Cの抜き差しと無給電入力への保護

**試作候補。** 5 V給電、3.3 V LVCMOS、送端合計50 Ω、NIM受端50 Ωを前提とする。抜き差し中の誤トリガーは許容。通常時のDC動作と高速パルスを残す。旧[MGP](../MGP/)の実装表は使わない。

[KiCad 10基板](pcb/ttl2nim-mgq.kicad_pcb) ・ [DRC](pcb/drc.rpt) ・ [ピン接続表](schematics/connections.csv) ・ [全部品](assembly/parts.csv) ・ [BOM](assembly/BOM-MGQ-DRAFT.csv) ・ [CPL](assembly/CPL-MGQ-DRAFT.csv) ・ [手付け](assembly/manual.csv)

## 対策と判断

|優先項目|変更|効果・副作用・判定|
|---|---|---|
|必須・逆流|J9とU2の間にD1 [PMEG2010ER](https://assets.nexperia.com/documents/data-sheet/PMEG2010ER.pdf)。1番カソードがVBLOCK、2番アノードがVBUS|ポートを0 Vに引き下げたときの逆流を抑制。VFの分だけ電源余裕が減る。漏れと接合容量による電流は残る。|
|必須・再接続|U2のCT 1 nF、C9 1 µF＋R51 15 Ωを維持。R5∥R9とR10∥R50を各5 Ωに変更|試算中、D1と旧0.5 Ω枝の組合せで再投入時にU2に3.56 A。3.4 Ω案も比較し、残留電圧に頼らず抵抗で制限する5 Ωを選択。5.5 V、抵抗−1%、下流0 Vの抵抗負荷換算で2.22 A。これは両枝の初期値であり、USB全電流や許容持続時間の保証ではない。|
|必須・無給電入力|R15/R25/R35/R45を430 Ω。C15/C25/C35/C45は未実装|TLV3601の入力制限10 mAに対し、3.63 V直流でソース抵抗0、クランプ電圧0、抵抗−1%とした上限8.53 mA/端子。通電していない内部電源を持ち上げる電流は残る。|
|電源断時の基準電圧|C4/C12/C22/C32/C42を各1 nF|VREFの時定数を3.33 msから33.3 µsへ短縮。停止時の電荷を減らす。低周波リップルを通しやすくなる。|
|波高と速度|R13/R23/R33/R43を560 Ωに変更|電圧降下による出力低下を補う。受端で立ち上がりと再交差を確認。|
|熱・実装|R5/R9/R10/R50とR51をVishay CRCW0603-HP e3に変更|[10 Ω](https://www.lcsc.com/product-detail/C313648.html)と[15 Ω](https://www.lcsc.com/product-detail/C313670.html)。通常品への自動置換は避ける。JLCPCB在庫とD1の極性・実装回転は発注前に確認。|

~~~text
J9 VBUS ── D1 ── VBLOCK ┬── C9 ─ R51 ─ GND
                         └── U2 TPS22918 ─ VSW ┬── R5∥R9   ─ VPUMP ─ LM2776 ─ VRAW ─ R8 ─ VNEG
                                               └── R10∥R50 ─ VUSB ┬─ R6 ─ VCMP
                                                                   └─ R7 ─ VAMP
LEMO IN ── 430 Ω ── TLV3601 ── 1.5 kΩ ── OPA695（帰還560 Ω）── 47 Ω ── LEMO OUT
~~~

## 解析結果

[電源の全99件](spice/hotplug.csv)のうちMGQは97件。残り2件は旧版と比較案。下表は各条件群における正方向ピークの最大値。U2の前にあるC9枝の電流はポート側だけに含まれる。

|MGQの条件|件数|USB側|U2|
|---|---:|---:|---:|
|初回投入 cold|22|0.339 A|0.297 A|
|接点開放と再接続 open|8|1.198 A|1.048 A|
|電源低下時にソフトスタート再始動 reset|10|0.237 A|0.237 A|
|スイッチONのまま電源低下と復帰 hold|41|1.474 A|1.262 A|
|4回の断続 bounce|16|1.322 A|1.132 A|

- U2入力最大5.248 V、出力最大5.009 V。[TI TPS22918](https://www.ti.com/lit/ds/symlink/tps22918.pdf)の入力動作上限5.5 V、連続2 A、300 µs未満かつデューティ2%で2.5 A。D1の逆電圧最大9.69 V、定格20 V。USB側の逆方向ピークは約24 mA。給電元に無制限の電流を要求できるという意味ではない。
- 5 V、0.2 Ω、0.5 µH、500 µs低下、1 µs復帰のholdではU2正方向ピークがMGQで0.900 A。比較行のMGPはU2を強制ONにしたストレス試験。実際の遮断制御や電源の保護停止を予測するものではない。
- [Vishayの連続パルス曲線 p.5](https://www.vishay.com/docs/20043/crcwhpe3.pdf)で確認。10 Ω各抵抗のピークは最大約1.00 W、R51は1.74 W。各記録の積算エネルギー上限はそれぞれ156 µJ、21.2 µJ。ピークと同じ矩形に換算した目安は156 µs、12.2 µs。いずれも曲線下。別条件の最大同士の比較で、実温度・繰返し平均電力の保証には使わない。ポンプ145 mA時は10 Ω各約53 mW。
- [無給電入力36件](spice/unpowered.csv)はVCMPを0 Vに固定した別試験。3.63 V、40/50/55 Ω、0.25/1/2 m、0.5/1.25 nsランプでクランプ電流の最大は旧版34.73 mA、MGQ 7.24 mA。[TI TLV3601 §6.1 注2](https://www.ti.com/lit/ds/symlink/tlv3601.pdf)の10 mA以下。無給電での5 V入力は対象外。
- [通常信号54件](spice/signal.csv)は4ch High相当の電源収支から1chの送受信を計算。3.3 V、送端50 Ω、入出力各0.25/1/2 m、受端50 Ω＋2/5 pF、入力ランプ1.25 ns、平坦部1/2/20 ns。受端の−0.4 V、−0.6 V交差は全件各2回。DC推定値の10〜90%に至る負方向エッジは0.862〜0.937 ns。5 V代表条件でDC推定−0.776 V、全条件で−0.687〜−0.835 V。低電圧側で波高の余裕が減る。出力端子に別の信号源をつなぐ試験は含まない。

## 条件、再現、未確認事項

[hotplug.py](spice/hotplug.py) ・ [unpowered.py](spice/unpowered.py) ・ [signal_test.py](spice/signal_test.py) をPython＋NumPyで実行する。[共通環境とTIモデル](../spice/receiver/README.md)と[MGPの受動回路](../MGP/spice/power.py)を使用。信号解析にTI_MODELSの指定が必要。

- 電源は4.75〜5.25 V、0.05〜0.4 Ω、0.1〜2 µH、主なMLCCの容量係数0.5〜1.1、全High/Low。断時間5 µs〜2 ms。抜き取り条件で全組合せではない。初期の試行で4.75 Vの16件が初期値設定で停止。動作点の初期推定を供給電圧に合わせて再実行し、最終99件は完走。最大電流の条件で時間刻みを1/4にすると1.262→1.259 A。
- D1、U2のボディダイオードとスイッチ制御、[LM2776](https://www.ti.com/lit/ds/symlink/lm2776.pdf)の電荷移送、入力クランプは近似モデル。resetは仮定したゲート波形、holdは強制ON。実際の制御タイミングを保証しない。各電源のGNDは共通。スイッチング、ESD、短絡、USB PD誤給電、接地電位差、温度全域、抜去時の全IC内部端子、3次元電磁界は未検証。
- [基板照合](export.py)はKiCad 10のPythonで205ピン接続、実装70点、手付け8点、未実装4点を確認。DRC違反・未配線0。外形と端子位置を維持。[MG57](../case/MG57/)の上下STEPと移動・追加部品の[直方体検査](assembly/MG57-clearance.csv)で最小隙間0.361 mm。再現はFreeCAD Pythonでrev-mからMGQ/assembly/case_fit.pyにbase.stepとlid.stepのあるフォルダを渡す。
- 試作では電流制限つき5 V電源で開始し、実使用の電源・ケーブルでもVBUS、VBLOCK、VSW、VCMP、VREF、VAMP、VNEG、D1と各抵抗の温度を確認する。3.3 V入力を残した抜去、短時間再接続、連続Highを含めて確認する。誤パルス許容は抜き差し時のみ。電源安定後の再交差、波高、ジッタとノイズ耐性は実測する。
