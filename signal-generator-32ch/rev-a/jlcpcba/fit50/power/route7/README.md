# SG32 FIT50 ROUTE7B　2027-01-02

[ROUTE6](../route6/)の基板75×50 mm、6層でJ2とJ3の先端を基板端から各1.00 mm内側とする。対応する[ケースR10と挿入断面図](../../../../case/R10/)。J1は手持ちKELを後付け。発注保留。NPTH 8個を外形層に入れた検査用ZIP。

## 配置と変更点

|端子|KiCad基板左上基準 X,Y mm|端面距離の変化 mm|最寄りのFab外形 mm|最寄りのパッド群 mm|
|---|---|---|---|---|
|J2 USB4105-GF-A|29.90,4.675|0.54 → 1.00|C50 0.9771|D1 0.370|
|J3 PJ-102AH|13.70,8.20|0.60 → 1.00|U4 0.985|C77 0.625|

[外形照合](clearance.txt)は線幅込み外接矩形による平面距離。J3後端のCourtyardを基準から8.20→7.78 mmに変更。最奥パッド端7.50に対し0.28 mm確保。本体・端子穴・ランドは維持。入力電源部の部品は動かさずRAW5の末端だけを延長。USB-Cの板端位置はメーカー推奨図と異なる。実ケーブルで要検証。

旧D1を移動するとFT2232H付近で短絡するため、[ST USBLC6-2](https://www.st.com/resource/en/datasheet/usblc6-2.pdf)のSC6から小型P6（[C15999](https://jlcpcb.com/partdetail/Stmicroelectronics-USBLC62P6/C15999)）へ変更。信号は1・6がN、3・4がP、2がGND、5がVBUS。KiCad 10 SOT-666のパッドを使用し、シルクを0.16 mm化。ST図21の参考ランドとは寸法が異なるため実装承認前に確認。JLCDFMでCPL 180°は90°ずれていた。最終90°で1番が右上、6端子の列とランドの方向を拡大照合。USB、CC、VBUS、REF12K、FT_TDI、Y2近傍GNDを局所変更。USB N/Pのパッド外長4.252/4.849 mm。

## JLCDFM

[最終解析](https://jlcdfm.com/viewer?pcbUploadFileId=662240355293868034)で38/38品種を照合。J1を除く上面136点。表示は項目ごとに50件などの上限あり。実装承認、在庫確保、発注は未実施。

|版|PCB Danger / Warning / Good|SMT Danger / Warning / Good|
|---|---|---|
|ROUTE6|0 / 871 / 862|250 / 2 / 57|
|ROUTE7 初回|2 / 873 / 857|D1の角度不一致で中止|
|ROUTE7B 最終|0 / 871 / 861|250 / 0 / 60|

初回のD1近傍の同一ネット配線とマスク開口の0.01/0.06 mm指摘を引き直しで解消。端面距離はJ2とJ3が各1 mm Good、距離判定8件全てGood。部品衝突0/0/2、間隔0/0/50。U4とJ3の組もGood。PCBには配線間隔・幅、環状幅、マスク、長穴等のWarningが残る。

SMT Dangerは端子内外左右と面積の5項目が各50件。U1の内側0.05 mm、面積比0.64を詳細で確認。AMD UG475表A-1の銅径0.40、マスク径0.50 mmを維持し、ペースト径0.40 mmを含む196端子を最終Gerberで検査。

## 検証記録

[ROUTE6の手順](../route6/)で入力をROUTE6としKiCad 10 Pythonでbuild.pyを実行。KiCadのスクリプト終了時にSWIGのメモリ解放警告が出る。保存した基板を別プロセスで再読込しDRC、ERC、未配線、回路図不一致、規定外角度は各0。ビア全491個を全6層で確認。穴0.30、外径0.51 mm。GND 169個が3面接続。ビアとSMDの最短間隔は同ネット0.20378、別ネット0.2066 mm。GND三面のGerber正規化前後の面積差は各0。

/CHの1963線分・128パッド・142ビアはROUTE6と一致。64端点の極性照合済み。ref.txtの帰路開口候補2647サンプルは前版と同数。routes.txtは分岐等の要確認箇所を含む。USB信号品質、電源過渡、電磁界・SPICE、32ch波形の再評価は未実施。sample.csvは架空データ。

|入力ファイル|SHA256|
|---|---|
|SG32-FIT50-ROUTE7B-DFM-ONLY.zip|d66bfdf5f4efefe2c32e57b9c032f9a6153732d999f85603f55341613b9b369d|
|BOM-without-J1.csv|d1181855e2fe86e33ca2ea2fcfd65fb00066c0eeaa6d3f959e145a41d8249306|
|CPL-FIT50.csv|75b7e0fb593cdb0cf1c9f2e7bce86aa5d8a2184a4e72d745defb43b23987e472|
