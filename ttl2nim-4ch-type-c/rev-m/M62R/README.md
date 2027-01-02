# M62R ｜ 電源コネクタの突出警告を解消

[最終JLCDFM](https://jlcdfm.com/viewer?pcbUploadFileId=662252291767599105) ・ [集計](dfm/checks.csv) ・ [検査したGerber](dfm/M62R-gerber.zip) ・ [KiCad](pcb/M62R-KiCad.zip) ・ [回路図PDF一式](schematics/M62R-pdf.zip) ・ [BOM](assembly/M62R-BOM.csv) ・ [CPL](assembly/M62R-CPL.csv)

**実装時の外形でSMTのDanger・Warningともに0。USBプラグの適合と電源過渡は製造前に要確認。** 外形検査のためのCPL補正や部品除外は行っていない。J9 C3151650、J10 C129006を含む31品種が一致。実装101点。

![電源端子の基板外形](pcb/power.svg)

## 検査経過

対象は2027年1月2日のJLCDFM。突出と端距離は別項目。画面の端距離の境界は0.51 / 0.81 mm。最終ZIPはM62R-ecea9804.zipとして送信し、掲載GerberとSHA-256一致。検査値は画面転記。

|版|J9 USB-C|J10 DC|対応|
|---|---|---|---|
|[M62Q](../M62Q/)|突出 Warning|突出 Warning|元の長方形|
|[試行1](https://jlcdfm.com/viewer?pcbUploadFileId=662249795097415681)|0.19 mm Danger|0.30 mm Danger|1.45 / 1.80 mm延長。採用せず|
|[試行2](https://jlcdfm.com/viewer?pcbUploadFileId=662251537000255490)|0.72 mm Warning|0.95 mm Good|2.20 / 2.45 mm延長。左の斜辺が近い|
|[最終版](https://jlcdfm.com/viewer?pcbUploadFileId=662252291767599105)|0.94 mm Good|0.95 mm Good|斜辺を左へ0.40 mm移動|

PCBはDanger 0、Warning 36。LEMO周辺の近接30組と長穴幅6件は[M62Qの残件](../M62Q/)を継承。画面でNPTHもPlatedと表示されるため、発注前に非めっき穴の指定を再確認する。[DRC・回路照合](pcb/parity.rpt)と[ERC](schematics/erc.rpt)で違反0件。M62Qから製造データで変わったのは外形と裏面の版名。時刻等を除いて4層の銅、両マスク、ペースト、両ドリルは同一。BOMとCPLは同一原点で内容一致。配線と部品の検証は[M62Qの解析](../M62Q/analysis/)を参照。基材・筐体外形の変更後に電磁界を再計算していない。5.5 Vの電源余裕は未確定。

## ケースとプラグ着座

**[USB-C開口拡大版（推奨）・プラグ寸法と組立図](case/wide/)** ｜ 未加工基板用。USB-CとDCはどちらか一方を接続し、使うプラグの肩距離と外形を確認する。以下は従来ケースの記録。

[従来の上下ケース STEP / STL](case/M62R-case.zip) ・ [組立確認用STEP](case/M62R-fit.zip) ・ [干渉検査](case/fit.log) ・ [再読込検査](case/verify.log)

- 基板本体49.50 × 53.00 mm、延長部分を含む最大49.50 × 55.45 mm。追加面積66.80 mm²。四隅の穴は旧矩形の各辺から2.25 mm、中心間45.0 × 48.5 mm。積み重ね時の互換性のため、局所延長を含めた外接矩形に対しては前後非対称。金具から延長部まで最短1.03 mm。
- **M62Rの上下ケースを組で使用する。** 外寸58.18 × 58 × 16 mm。旧底ケースとは干渉するため前壁の一部を上蓋側に移し、基板を垂直に挿入できる構造に変更した。延長部と上下ケースの隙間は各0.30 mm。電源端子の下には基板端が見える。上下ともSTEP再読込で単一の有効ソリッド、閉じたメッシュであることを確認。組立図はコネクタ・金具と基板形状の確認用。DCは簡略形状、全実装部品の詳細は含まない。壁の強度、印刷公差は未実測。
- 電源コネクタは元の位置。DCは径14 mmの根元モデルと基板の隙間0.35 mm。USBは幅14 × 高さ7 mm、完全挿入時にレセプタクル先端から樹脂部まで0.40 mmの従来モデルで基板と0.55 mm干渉。**未加工なら同寸の樹脂部が先端から1.25 mm以上離れるプラグを選ぶ。** 1.25 mmで基板との隙間0.30 mm。ケーブルの金属部の全長を指す寸法ではない。
- 従来のプラグを使う場合の任意の後加工案は、基板左端から18.375 mmまでのUSB側だけ、旧端より1.35 mmを残すように無配線部を0.85 mm短縮する。CADでは0.30 mmの隙間。[加工後の検査と寸法図](trim/)ではJ9が端距離0.09 mmでDanger。発注外形は未加工のままとする。実装後の加工性、異物対策、実物での完全挿入と保持は未確認。無理に挿さない。

## 再現

source内のスクリプトはM62R作業ディレクトリに置き、隣にM62QのZIP・CSVおよびM62/case/M62-fit.stepを配置する。KiCadフォルダにM62QのKiCad ZIPを展開し、空のgerbersを準備。KiCad 10のPythonでoutline.pyを実行後、cliとpyをKiCad CLIとPythonのパスに設定しexport.ps1を実行。FreeCAD 26.3のPythonでfit.py、verify.pyの順に実行する。造形には組立図を使わず上下の個別ファイルを使う。
