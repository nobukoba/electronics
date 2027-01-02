# SG32 ROUTE9　2027-01-03

[ROUTE8B](../route8/evaluation/)から帰路と投入時の過渡応答を改善。[KiCad基板](sg32.kicad_pcb)・[回路図](sg32.kicad_sch)・[1月2日版のJLCDFM検査](https://jlcdfm.com/viewer?pcbUploadFileId=662278811598671874)。未発注。KEL J1は手付け、接続は相手側配列照合後。

## 1月3日の裏面シルク変更

署名と日付を上下2行に配置。文字高1 mm、線幅0.17 mm。両ZIPを再生成し、KiCad DRC・未配線・回路図差異0件。銅箔・マスク・穴位置は変更なし。以下のオンライン検査は変更前の結果。再入稿は未実施。

![裏面シルクとマスク開口](silk.png)

## 変更方針と結果

- 必須の帰路対策はLVDS近傍に25個、入力RCに1個のGND貫通ビアを追加。穴径0.30 / 外径0.51 mmを維持。全517個を両ZIPの全6層で確認。GND 195個の中心が各GND面内にある。[検証](verify.txt)・[面照合](grounds.txt)。信号ビア142個から最近のGNDビアまたはGNDめっき端子への距離は最大7.752→4.038 mm、CH07_P 7.752→1.523、CH09_P 6.182→1.839 mm。中心間距離は帰路インダクタンスの代用指標。面開口を横切る箇所は残る。[全64線](returns.csv)
- 必須の電源対策は5 V入力RAW5とGND間に[R38 1 Ω](https://jlcpcb.com/partdetail/18616-1206W4F100KT5E/C17928)と[C78 10 µF](https://jlcpcb.com/partdetail/C19702)の直列枝を追加。C71を残す。出力側の制動抵抗[R36](https://jlcpcb.com/partdetail/24144-0603WAF470LT5E/C23411)は0.22→0.47 Ω。C78は既存品を流用、BOMは1品種増。費用、在庫引当、熱・単発パルス許容は未確定。
- 75×50 mm、6層、R12ケース、LVDS信号線、AMD推奨ランドを維持。追加部品とJ3の初期の配置干渉を解消。KiCad 10 DRC・ERC・未配線・回路図差異0。ケースの再造形、実機通電は見送り。

## ngspice 41

[30条件](power.csv)から選び、[同一5条件の前後比較](fine.csv)は刻み20 ns。簡易U11、電源4.75–5.25 V、線路100–700 nH、容量25–100%、負荷0.25→1→0.25 A。各列は条件全体での極値。

|項目|旧|新|
|---|---:|---:|
|RAW5最大 V|10.169|6.370|
|出力起動最大 V|5.276|5.271|
|AC最大 dB|+2.878|+2.211|
|負荷変化 V|4.419–5.305|4.419–5.309|
|入力線の瞬時最大 A|5.564|7.018|

標準時の1.5/3/6 MHzは−112/−124/−132 dB。実基板の寄生結合を含まない理想化値。共振は24.3 kHz付近に残る。1条件ではRAW5が5.459→5.566 Vに増加。R38ピーク28.81 W、最大積算0.139 mJ。定常250 mWの表示だけで耐量を判断しない。突入増加と抵抗のパルス耐量は発注前に確認する。

[停止感度](off.csv)は20 Ω負荷、700 nH、入力電圧源を0.1/100 µsで0 Vへ強制。U11開放・導通固定の両極端で、急降下時には逆流と負電圧が出る。導通固定時出力最小−1.26 V。実際の抜線やICの保護動作を模擬していない。電源側の吸い込み能力、電源順序、実ICの制御安定性は要実測。

## 3D電磁界と32ch同時出力

[前版と同じ近似](../route8/evaluation/)でopenEMS 0.37、0.127 mm格子、625万セル。実基板から再抽出した全ビア位置・信号配線を入力と照合。PEC細線64本、信号ビア142、GNDビア195、J1信号端子64、GND理想面3枚、厚さ1.5384 mm、εr 4.2、σ 0.01 S/m、6面MUR。各50 Ω逆相0–8 GHz同時励振、J1各100 Ω、整合接続したngspiceケーブル。電源回路や筐体、パッケージ、正確な面欠損、実線幅は未モデル化。

[ログ](solver.txt)は9000ステップ294秒で−27.86 dB。6762ステップで−26.09 dBから減衰が遅く、長引く場合は切り上げる指示により−50 dBまで延長せず。新基板の格子依存性は未確認。0–3 GHzの複素伝達最大差は旧版比0.076、窓1.70/2.30 ns間0.021。改善有意性や実機性能の保証はできない。

[集計](field-summary.csv)の8は旧版、10は新版、10longは新版の長窓。−100/0/+100 mVを各4回横切る場合に分離、内側の−100 mV交差間を有効Lowとする。標準は±350 mV、0.30 ns、100 Ω線、100 Ω/2 pF、ストレスは±247 mV、0.60 ns、110 Ω線、95 Ω/5 pF、Low 0.20 ns短縮。

|設定|標準 分離/有効Low≧1 ns|ストレス 分離/有効Low≧1 ns|
|---|---|---|
|1 ns|32/0、最短0.840 ns|0/0|
|2 ns|32/32、最短1.840 ns|32/32、最短1.301 ns|

![32ch同時波形](field.png)

[別系統の実配線SPICE＋J1応答](summary.csv)を再計算。fine7.5の2 nsストレス最短は1.237 ns。信号線を維持し、この等価線路にはGNDビア効果は含めない。初回評価は2 nsを推奨。

## JLCDFM

[初回](https://jlcdfm.com/viewer?pcbUploadFileId=662277841396686850)でシルク対穴Danger 1、線幅Warning 2。両面のビア周囲を抜き、追加部品の短線を図面層へ移動。初回と最終のシルク以外のGerber図形の外接枠・線端点とドリル座標を照合。

- 最終PCB表示 Danger / Warning / Good は0 / 835 / 898。シルク・マスク露出の指摘0。旧版と同様に幅・間隔・環状幅・長穴などの警告は残る。検査専用ZIPは8個のNPTHを外形に含む。見積用は別ドリル。
- SMTは39/39品種照合、CPL 138点、上面。配置プレビュー画像取得がタイムアウトしたため目視確認は未完。部品衝突・間隔・端面のDangerなし。250 / 0 / 60は各項目表示上限あり。内側はD1の6件0.07 mmとU1の44件、他3方向各50件と面積比0.64の50件はU1。D1の品番・座標・向き・全6ランドは旧版と一致。U1は銅0.40/マスク0.50/ペースト0.40 mm各196個。工場の個別審査は未実施。

## 再現

KiCad 10 Pythonで親版のsg32.jsonを ../filter/export_routes.py から生成し、通常Pythonでplace.py、KiCad Pythonでbuild.py。kicad-cli pcb drc --refill-zones --save-board --all-track-errors --schematic-parity -o drc.txt sg32.kicad_pcb と sch erc を実行。新版でもsg32.jsonを再抽出し、KiCad Pythonでgrounds.py、returns.py、export_dfm.py、quote.py、通常Pythonでplanes_dfm.py、verify.py。ngspice_conをPATHに置きpower.py、fine.py、off.py。../route4/のall-ports.npzとfine-ports.npzをコピーしてacwave.py、assess.py。openEMS Pythonでboard.py 10 9000 all、work/board10all内でopenEMS.exe model.xml --numThreads=12 のログをsolver.logに保存し、ここでboardpost.py。保存済みboard10.npzからも後処理可能。
