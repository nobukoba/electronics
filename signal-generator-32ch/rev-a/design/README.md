# Rev Aの設計判断

|優先|方針と理由|副作用と確認方法|
|---|---|---|
|必須|[XC7S15-2FTGB196C](https://jlcpcb.com/partdetail/XC7S15-2FTGB196C/C1521909)のBank 14/34に16対ずつ。外部分配を省く|VCCO各2.5 V。Vivadoでパッケージ、OSERDESE2、クロック領域間の制約、全32対のSTAを確認。ピン交換はXDCと同時に行う|
|必須|外部安定化5 VをJ3から給電。PC給電能力への依存を避ける|別ケーブルが必要。過電流、逆接、突入、未通電時の信号注入対策は未確定。VBUSはUSBブリッジ系専用。USB非接続時のレベル変換ICの高インピーダンスを確認|
|必須|[TLV62569P](https://www.ti.com/lit/ds/symlink/tlv62569.pdf)を3個。PG連鎖で1.0 → 1.8 → 2.5 Vを狙う|FB下側10 kΩ、上側6.65/20/31.6 kΩ。公称0.999/1.800/2.496 V。PGの無効時挙動と低電圧時、ENしきい値、逆順停止、DCバイアス後の容量、BGA近傍の電圧と電流余裕を再評価。出力容量とL値は暫定|
|必須|USB-C、個別CC抵抗、ESD、FT2232HLとSN74AVC4T245を使用。M5受信、M4送信|5 V外部給電時・USB単独時の突入電流、電源順序、絶対最大定格を確認。D+/D−は90 Ω差動目標|
|必須|125 MHzをG11へ。MX25V8035FM1IでSPI x1起動予定、M[2:0]=001、JTAGはUSBと治具接点|Flash電圧、SOIC幅、QE、Vivadoの間接書込対応、DONE/INITと起動中のI/O状態を確認。TP1〜6は2V5/GND/TCK/TMS/TDI/TDO。TP7〜14はPROGRAM_B/INIT_B/DONE/arm/gap2/1V0/1V8/EXT5|
|必須|6層1.6 mm、90 × 72 mm。L1/L4/L6信号、L2/L3/L5を暫定GND|電源線は信号層に分配。参照面を変更する際は再解析が必要。BGA脱出で裏面デカップリングやピン再配置が必要になる可能性。層変更部のGNDビアと差動内スキューを検証|
|必須|[KEL 8831Eの部品面図](https://www.kel.jp/files/user/product_design/assets/pdf/c_8822E_en.pdf#page=5)から68極の独自フットプリントを作成。第11版で[3M P50E](../jlcpcba/quote-11.md)に更新|端子穴0.8 mmは図面最小値。めっき後の穴公差と基板端、嵌合を確定。取付穴2.3 mm。J1の1〜4をGND、5+2chをP、6+2chをNとした仮説は[HUL資料](https://openit.kek.jp/project/HUL/public/hul/HUL_UserGuide.pdf#page=12)だけでは確定できない|
|必須|J1を含む全部品をJLCPCBへ依頼する前提。ケースは4点支持、吸排気スリット|手はんだ対象の調達可否、隙間、剛性、温度試験を確認。全実装可否の確定まで発注保留|

## 再現方法

rev-aで下記を実行する。build.pyは手編集した回路図、基板、BOM、CPLも上書きするので別コピーで実行。check.py単独なら読取り照合だけ行う。balls.csvは[AMD公式パッケージ](https://download.amd.com/adaptive-socs-and-fpgas/developer/adaptive-socs-and-fpgas/package-pinout-files/s7packages/s7all.zip)から抽出。上位spartan7/pinout.csvとreserved.csvも必要。

~~~powershell
$d = 'C:/Program Files/KiCad/10.0/bin'
$env:SG32_EXPORT = '1'
& "$d/python.exe" design/build.py
Remove-Item Env:SG32_EXPORT
& "$d/python.exe" design/build.py
& "$d/python.exe" design/check.py
& "$d/python.exe" design/layout.py
& ../sim/.venv/Scripts/python.exe design/drop.py
& ../sim/.venv/Scripts/python.exe design/view_power.py
& "$d/kicad-cli.exe" sch erc -o schematics/erc.txt schematics/sg32.kicad_sch
& "$d/kicad-cli.exe" pcb drc --refill-zones --save-board --all-track-errors -o pcb/drc.txt pcb/sg32.kicad_pcb
& "$d/python.exe" design/extract.py
& ../sim/.venv/Scripts/python.exe design/view_routes.py
& "$d/kicad-cli.exe" sch export pdf -o schematics/sg32.pdf schematics/sg32.kicad_sch
& "$d/kicad-cli.exe" pcb export pdf --mode-single --layers F.Cu,F.Silkscreen,Edge.Cuts --scale 2 -o pcb/top.pdf pcb/sg32.kicad_pcb
~~~

端子照合は同一設計元からの変換エラーを検出する。誤った設計仮説までは検出できない。

## LVDS配線の設計判断

- Bank34でch16と18、ch27と29のペアを入れ替え、XDCとKiCadを同期。J1側の論理順は維持した。非LVDS信号を含めて引き出し、全経路を再抽出済み。
- L1に幅0.12 mmのドッグボーン、ドリル0.2/ランド0.4 mmの貫通ビア各1個、BGA脱出は幅0.10 mm、隣接クリアランス最小0.10 mm。LVDS専用ネットクラスを設定。JLCの積層・製造区分・最小クリアランスとビア公差は発注時に再確認。初期35本に追加のGNDビアを設け、L2/L3/L5のGNDゾーンを維持。L3を電源に振り替えたり分割する場合、L4の参照面連続性を要検証。
- L4主幹は幅0.105 mm・間隔0.215 mm、L6は幅0.135 mm・間隔0.185 mm。各16対。P側3か所の蛇行でJ1までの長さを揃えた。隣接蛇行部の結合は未検証。チャンネル間は等長ではない。
- [KiCad基板](../pcb/sg32.kicad_pcb)と同じ場所のsg32.kicad_proを維持する。extract.pyは保存済み基板を読み、始端から終端への連続性、ビア数、XDC、J1の仮番号を検査。再解析は[spice](../spice/README.md)を参照。



## 電源と制御線の配線

[電源配線図](../pcb/power.pdf) ・ [DC計算結果](../pcb/drop.csv) ・ [DRC](../pcb/drc.txt)

- 再生成には保存済みの escape.json と [rails.json](rails.json) を使う。後者は電源、追加GNDと制御線の確定座標で、各行の配列はネット名、始点x/y、終点x/y、層、半幅を表す。単位はmmで基板左上原点。層0がF.Cu、1がB.Cu、2がIn3.Cu、viaは貫通ビア。部品移動後は配線の再設計が必要。旧bridge.py、controls.py、returns.pyとその出力は旧配置用で現在のビルドでは読まない。
- FT2232HL用のレベル変換ICを上端に移動。6個のJTAG用試験点を右上にまとめ、電源試験点TP12〜14は各電源付近へ移動した。C2ボールのGNDを引き出すため、CH26_Nのビアを基板座標(39.125, 29.125)に変更。表層長を含めてP側を補正した。
- 基板の最小幅・間隔0.10 mm、穴クリアランス0.25 mmは維持。従来の一部の制御線0.125 mmと電源・GNDの0.20 mmから、23ネットにDenseクラスの最小間隔0.10 mmを適用。残りはkicad_proを参照。旧クラスで同じ基板を検査すると間隔違反499件。[JLCPCB製造能力](https://jlcpcb.com/capabilities/pcb-capabilities)の多層1 oz条件を参考にした。穴0.20 mm・ランド0.40 mmは追加費用の可能性がある。積層、銅厚、公差、BGAのレジストと開口をCAMで確認する。DRCの除外項目はレポート末尾を参照。
- 1.0、1.8、2.5 Vに並列給電経路を追加。幅0.10〜0.80 mm。電源はL1/L4/L6に配線し、GND参照層は維持。電源と高速信号の並走、ビアによる面の切れ目、帰路、コンデンサのループ、同時スイッチング時の電源変動を別途確認する。
- [drop.py](drop.py) はrails.jsonの中心線を0.05 mm格子で分割し抵抗網を解く。銅抵抗率1.724×10⁻⁵ Ω mm、外層35 µm、内層15.2 µm、ビアめっき20 µmを仮定。L1〜L3の出力側またはU10出力から対象ICの同一レール全端子へ均等負荷を仮定した最大電圧降下。250 mAと500 mAは比較用の合計電流。実電流、GND、他ICの負荷、発熱、パッドの面積やアナログ過渡応答を含まない。実際の電源余裕の保証には使用しない。

<a id="fpga-review"></a>
## FPGA設計確認

[AMD UG483 表2-1と表2-5](https://docs.amd.com/api/khub/documents/6L8DUUei7ZCE78qwQafC3A/content#page=14)を基にXC7S15 FTGB196用にC14〜33、C38〜39を変更し、C59〜70を追加。VCCINTとVCCBRAMは合算。VCCOはBank 0も含め3バンクで計上し、47 µFを共用。下表はFPGA用の公称個数で、別の平滑用容量を除く。

|系統|100 µF|47 µF|4.7 µF|0.47 µF|
|---|---:|---:|---:|---:|
|1.0 V|1|1|3|5|
|1.8 V|0|1|1|3|
|2.5 V|0|1|6|12|

- check.pyから[fpga_check.py](fpga_check.py)を実行。196ボールのパッケージ表、電源とGND、未使用DXP/DXN、CFGBVS、M[2:0]=001、GNDゾーンの層、容量別個数を照合。U1ランドとビアランドの最小端間距離は0.130 mm。GND面の局所的な分断やリターン電流分布は別途確認する。
- **実装保留**。1.0 VはC9、C34、C35を含め公称196.45 µF。[TI TLV62569P 表4](https://www.ti.com/lit/ds/symlink/tlv62569.pdf#page=9)の検証済み組合せから外れる。1.8 Vと2.5 Vも含め、電源ICとL値の再選定、実効容量・ESR・ESL、起動時突入、負荷過渡、電源順序と停止順序の検証が必要。部品数だけでPDN適合とは判定しない。
- LVDSの抽出座標は変更前後で一致。既存の波形試算は電源ノイズや追加配線との結合を含まない。J1の実機接続は保留。
