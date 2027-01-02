# SG32 FIT50 DFM1 配線途中の検査記録

2027-01-02、75 × 50 mm、6層。[基板](sg32.kicad_pcb) / [前版](../filter/DFM.md) / [JLCDFM再解析](https://jlcdfm.com/viewer?pcbUploadFileId=662184807871610881)

**未配線260件。製造・実装・通電不可。** ZIPは検査専用。J1は後付け。実装136点、38品種が照合済み。在庫確認や発注は行っていない。

|検査|前版 Danger / Warning / Good|今回 Danger / Warning / Good|
|---|---:|---:|
|PCB|0 / 334 / 547|0 / 349 / 625|
|SMT|251 / 7 / 50|251 / 3 / 54|

画面の項目別件数を合算。重複と50件までの表示があり、固有の不良数ではない。判定閾値は変更していない。

## U1 と J2 の判断

- [AMD UG475 表A-1](https://docs.amd.com/api/khub/documents/kHyYQ6XzXnQwR2O~gaV~MQ/content#page=337) のFT/FTGはピッチ1 mm、銅ランド最大径0.40 mm、マスク開口径0.50 mm。FTGB196は図4-2でボール公称径0.50 mm。提出ZIPを u1.py で読み、同じ196座標すべてで銅径0.40、開口径0.50、ペースト径0.40 mmを確認。ペーストは現設計値。銅径を拡大しない。ボール投影に対して片側差0.05 mm、面積比0.64となり、JLCDFMの4方向各50件と重なり50件の判定と整合する。これだけで実装可否は確定できない。JLC側でU1のモデル、向き、中心、ステンシルと実装可否を確認する。
- [GCT USB4105 図面 B4](https://gct.co/files/drawings/usb4105.pdf#page=1) に合わせ、前面は基板端に維持。端からの公称距離はシールド穴2.60 / 6.78、位置決め穴6.28、端子列7.355 mm。穴と銅の間隔確保のため、GND端子4個を7.435から7.395 mm、位置決め穴を6.245 mmとした。公称から各 +0.040 / −0.035 mmの偏差が逆方向であり、加工公差込みの嵌合は未確認。シールド長穴幅0.62 mm。J2端面0 mmは装着機の基準0.51 mmを下回りDanger 1件。基板端の捨て板・搬送治具の対応、プラグとケースの干渉を要確認。
- 端部6点と近傍のU9、U11、C75、C76を移動。C72は0.84 mm、C74・C55・C56は0.85 mmでGood。C73・R37は0.74 mmで基準0.81 mm未満。J3突出も含めWarning 3件が残る。外形とケースは未変更。
- PCB Warningは環状幅231、BGA 50、THT対SMD 17、配線幅15、負のマスク拡張14、フィデューシャル8、複数セグメントのマスク開口4、長穴幅4、シルク対パッド2、シルク対穴2、項目名空欄2。前版との差は配線幅+15、シルク対穴+2、フィデューシャル−2。USBの線幅は積層と差動インピーダンスを検証してから再検討する。

## 配線と検証

[DRC](drc.txt) は違反0、回路図差分0、未接続417 → 260。[ERC](erc.txt) は違反0。J2両面のD+/D−からD1経由でU2まで表面0.125 mm幅、信号ビアなし。CC1/CC2とGNDを接続。TP1を移して2V5に接続。GND未接続0。全196ビアが穴径0.30、外径0.51 mm。うちGNDは169個で3面に接続。[ビア検査](verify.txt) / [配線検査](routes.txt)

USB3V3などの電源と32対のLVDSを含む信号の配線が残る。USBの両挿入方向の波形、電源帰路、LVDSの等長・32ch同時出力は未検証。今回の形状では3D電磁界解析・SPICE未実施。配線確定後に再解析し、同一版の製造データで再度DFMを行う。

## 再現

このフォルダでKiCad 10付属Pythonから build.py を実行する。前版 ../filter と保存済みの stitch.json を使用する。ground.py は配置候補の生成用。再生成で基板とZIPを上書きするため作業コピーを使う。

1. kicad-cli pcb drc --refill-zones --save-board --all-track-errors --schematic-parity -o drc.txt sg32.kicad_pcb
2. kicad-cli sch erc -o erc.txt sg32.kicad_sch
3. KiCad Pythonで ../filter/export_routes.py sg32.kicad_pcb、../filter/verify.py、cpl_dfm.py、export_dfm.py を順に実行。
4. gerbonara、Shapely等を入れたPythonで ../filter/check_routes.py sg32.json、planes_dfm.py、u1.py を実行。GND 3面の表現変換による面積差は各0 mm²。

提出した SG32-FIT50-DFM1-DFM-ONLY.zip のSHA256は F98582F8BC54190508C1CBA5167C279A66527F8AE76467D43DB8C6E177DCF8BC。再生成時刻により変わる。
