# SG32 FIT50 ROUTE2　32対の等長調整と製造性の検討

2027-01-02　75 × 50 mm、6層。[前版](../route1/) / [KiCad基板](sg32.kicad_pcb) / [回路図](sg32.kicad_sch) / [JLCDFM最終結果](https://jlcdfm.com/viewer?pcbUploadFileId=662201269155655682)

**発注保留。** 基板Danger 0。実装Danger 251。端子の実物照合と受端測定が済むまでHR-TDCへ接続しない。

## 設計方針と検査結果

- 必須　ビア径を変えずLVDSをペア単位で引き直し、各P/Nをビア縦方向込みで等長化する。部品位置、ケース、端子割当、積層、DRC規則を維持。ビア位置と本数は経路に追従。全482→491個、LVDSは135→144個。穴径0.30 mm、ランド径0.51 mmを全6層とドリルで照合。対SMDランド隙間は同一ネット0.2054 mm以上、異ネット0.202 mm以上。
- 必須　[DRC](drc.txt)違反・未配線・回路図差分・[ERC](erc.txt)は各0。[64端点](endpoints.csv)はU1から仮割当J1まで確認。実ケーブルの番号、GND、極性、メザニンとの対応は未確認。[配線検査](routes.txt)の違反角度、中心線重複、信号のT分岐は0。電源分岐は残存。2V5の裏面 (24.7,33.8) は斜め幹線上で中心線検査のみ自由端と表示。全ネットの無分岐検査には未合格。
- 改善　同層で相手線に近づく経路を優先し、短い側の45°折返しと線分の位置調整で長さを合わせた。全ネットのパッド外配線長は4111.862→4248.659 mm。最小線幅は0.10→0.1036 mm。C68からC65を経由して電源ビアへ至るように2V5の折返しを解消。1V0の表面枝線1区間を0.16→0.136 mmに調整。電源幹線とフィルター部品は維持。枝線の電流分担・発熱、起動と過渡応答は要検証。
- 保留　[GNDビア169個](verify.txt)は3面に接続。[参照面の開口上](ref.txt)にビア半径0.55 mm外で2537標本。端子穴も含み、帰路連続性の保証はできない。前版のD1局所3D解析では今回の信号ビアや層変更を評価できない。最終積層、差動100 Ω、ビアスタブ、帰路結合、電源変動を含む3D解析と実測は未実施。ケースと価格の再評価なし。

## 差動配線

![層別経路](pairs.png)

[対別長さと遅延](lengths.csv)は表面・In3・裏面の高さを0、0.838、1.58 mmと仮定。片側23.671～57.553 mm。最大対内差11.024→0.00001 mm以下はCAD上の値。32ch相互の長さは揃えていない。10対はP/Nでビア数が異なり、推定対内遅延差の最大は71.72→12.81 ps（CH10）。

相手線が同層で中心距離0.65 mm以内の長さは総長比9.34→69.00%（0.1 mm以下で標本化）。[近接かつ進行方向も平行な部分](parallel.csv)は8.17→57.66%（0.025 mm以下の標本、最近傍の向きで近似）。最小はCH09の14.38%。全長一定間隔には未達。CH09の引き出し、CH10の層構成、両端の分離部を次に見直す。

## JLCDFM

|対象|Danger|Warning|Good|
|---|---:|---:|---:|
|前版PCB|171|689|866|
|[今回1回目PCB](https://jlcdfm.com/viewer?pcbUploadFileId=662200262123839490)|4|892|855|
|最終PCB|0|895|855|
|最終SMT（前版と同数）|251|3|54|

画面項目の合計。表示上限・重複あり。細線と開口露出のDangerを解消後、配線間隔4件を修正して再投入。Warningは環状幅300、配線間隔148＋7、線幅150、開口による露出35など。検査用ZIPのSHA256は 5C086CE5B5EF4E911E744501DE9648405F6506E1342C8109ADE63BC53D398EC8 。PTH566レコード。NPTH丸穴8は外形層。GND面の再表現による面積差は3層とも0 mm²。公式ロゴの境界差0.00192 mm。

J1は後付け。BOM/CPLは38品種すべて照合、在庫保証なし。[メーカー寸法の確認記録](../dfm1/README.md)を継承。U1の4方向と面積が各50件。実際の196点の銅径0.40、開口径0.50、ペースト径0.40 mmを確認。銅径はAMDの上限。J2前面の端距離0 mmが1件。警告は端距離2と外形突出1。USB嵌合とランド寸法を優先し、判定回避のための移動や拡径は行わない。J2の位置決め穴とGND端子の公称差、搬送治具、U1のステンシルと実装可否は要確認。

## 32ch同時の受端予測

![モデル波形](receivers.png)

10 nsパルス間のLow時間を指定。−100、0、+100 mVの各しきい値を4回横切ることを分離条件とした。HR-TDCの不感時間・2ヒット効率は含まない。

|負荷|設定|分離数（両モデル共通）|−100 mV未満の最短時間　区間別 / 簡略過渡|
|---|---:|---:|---:|
|基本|1 ns|32/32|0.743 / 0.734 ns|
|基本|2 ns|32/32|1.808 / 1.805 ns|
|重負荷|1 ns|0/32|判定未達|
|重負荷|2 ns|32/32|1.255 / 1.254 ns|

[区間別AC](acwaves.csv)と[簡略過渡](waves.csv)は[前版と同じ負荷・励振条件](../route1/README.md)。幅と相手線距離から断面モデルで近似。薄線集計は幅0.110 mm以下。両者とも差動等価モデルで実FPGAのSSO、損失、全配線結合、同相変換を含まない。初期試験は2 nsを推奨。

## 作業コピーでの再現

1. jobs.json、paths.txt、narrow.json（調整前の幅指定）、changes.json（最終補正）を正本とし、KiCad 10 Pythonで build.py、apply.py を順に実行。前版と同じ格子。探索フラグは合否を示さない。補正を再計算する場合のみ build.py 直後に dump.py sg32.kicad_pcb を実行し、sg32.json と geometry.json を raw.json と before.json に複製してPythonの adjust.py を実行。SciPy、NumPy、Shapelyを使用。求解結果が変わる場合は全検査をやり直す。
2. kicad-cli pcb drc --refill-zones --save-board --all-track-errors --schematic-parity -o drc.txt sg32.kicad_pcb と kicad-cli sch erc -o erc.txt sg32.kicad_sch を実行。
3. KiCad Pythonで ../filter/export_routes.py sg32.kicad_pcb、../filter/verify.py、export_dfm.py を実行。sg32.json を audit.json に複製し、Pythonで ../filter/check_routes.py audit.json、planes_dfm.py、u1.py、audit.py、proof.py を実行。gerbonara、fontToolsが必要。
4. NumPy、SciPy、Matplotlib、ngspice_con で parallel.py、acwave.py --plot、wave.py を実行。
