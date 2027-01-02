# M62P ｜ 4 ch TTL・3.3 V LVCMOS → NIM

2027-01-02 JST。**検査版、製造保留。** [M62N](../M62N/)と同じ49.5 × 53 mm、端子位置、四隅穴、ケース、回路定数、BOM。専用測定点37個と部品端子を含めた測定座標80点を維持した。

[KiCad一式](pcb/M62P-KiCad.zip) ・ [Gerber](dfm/M62P-gerber.zip) ・ [BOM](assembly/BOM-review.csv) ・ [CPL](assembly/CPL-review.csv) ・ [測定座標](bench/probe-points.csv) ・ [SHA-256](SHA256SUMS)

## 2027-01-02 裏面シルク更新

M62Pの電気設計を固定し、欠けていたロゴと指定日付を追加。旧版の[検査対象Gerber](https://github.com/nobukoba/electronics/blob/745013164456edbe80d324d9bc41dc25d780cd5e/ttl2nim-4ch-type-c/rev-m/M62P/dfm/M62P-gerber.zip)と区別する。**更新後のJLCDFMと現物の印刷確認は未実施。**

- [RCNP公式SVG](https://www.rcnp.osaka-u.ac.jp/ja/common/img/head_logo.svg)の先頭パス（dのSHA-256は `4157b58f16cf6c9282b6249975bfab602241d683877bad3246b591a26b8b67d7`）を[SG32の抽出方法](../../../signal-generator-32ch/rev-a/jlcpcba/fit50/power/filter/silk_logo.py)で照合。太さは塗り形状に含まれるため、線を足さずシンボルと文字を一緒に等比変換。公式の固定線幅指定は確認していない。
- 幅8 mm案は文字間隔0.137 mmで[JLCPCBの文字推奨値](https://jlcpcb.com/help/article/instructions-for-ordering)0.15 mmを下回り不採用。最終Gerberは幅9.100 × 高さ9.466 mm、文字間隔最小0.156 mm。輪郭を片側0.075 mmずつ内側・外側に動かした別々の検査で、内側で5要素、外側で8個の抜きを維持。先端を含む全点の線幅保証ではない。SVG近似形状とGerberの面積差（排他的論理和）は0.000021 mm²。日付「Jan. 2, 2027」は文字設定高1 mm、線幅0.18 mm。
- ロゴと日付からビア穴縁まで最小0.175 / 0.513 mm。裏面マスク開口外接矩形まで各6 mm以上、四隅の仮の半径3 mm座面まで各13 mm以上。印刷位置ずれは未加算。既存表示の欠落なし。KiCad 10.0.9で再出力し、裏面シルク以外の10ファイルは生成日時を除いて旧版と一致。解析モデルはシルクインクを含まない。
- 下図は裏面視。最終Gerberのシルク、マスク開口の外接矩形とビア穴位置を重ねた検査図。色は説明用。

![裏面シルク検査図](pcb/rear.png)

## 検査結果

[シルク改訂前のJLCDFM](https://jlcdfm.com/viewer?pcbUploadFileId=661942726679023618) ・ [主要項目の転記](dfm/checks.csv) ・ [KiCad DRC](pcb/parity.rpt) ・ [ERC](schematics/erc.rpt)

|項目|M62N|M62P|
|---|---:|---:|
|PCB・SMT Danger合計|0|0|
|LEMOと測定点の間隔|27|18|
|LEMOと他の部品の間隔|12|12|
|長穴の幅|6|6|
|SMT外形交差|2|2|
|Warning合計|47|38|

PCB Warning 36、SMT Warning 2。検査条件の変更、警告の除外なし。部品31品種照合、BOM・CPLの101点が一致。KiCadで違反、未配線、回路図不一致、ERCは各0件。Web画面の再表示には元セッションが必要な場合あり。

## 変更と理由

- [移動量](pcb/moves.json)はM62N比、mm、右・下が正。各チャンネルのGND測定点8個と電源測定点TP14を移動し、LEMOとの近接警告9件を解消。GND測定点からビアまでの配線を2.99 mmから0.875～0.900 mmに短縮。GNDビア250 → 252個。R11/R21/R31/R41とTP5も移動。
- 初回PCB検査でパッド間隔の警告が1件発生。丸パッド径0.80 mmとビア外径0.62 mmの間隔表示は0.11 mm。4チャンネルとも入力側の抵抗近傍ビアを0.14 mm移し、再検査でこの項目はDanger 0、Warning 0、Good 87。
- 入出力の信号測定点は元の直線配線上を移動し、分岐を追加せず、隣接LEMOランドとの距離を入力2.309 → 2.600 mm、出力2.239 → 2.586 mmに広げた。TP2は2.176 → 2.820 mm。さらに移すと保護素子や隣接部品のスペースが狭くなる。
- [プローブ進入の概算](bench/access.csv)は蓋・ねじを外し、筐体下部と端子、主要部品の簡略形状に対して垂直な軸を仮定。信号用径0.3 mm、その他径1 mm。最小隙間はTP14で0.205 mm。80点の座標とネット名も配置データと照合。実工具の肩、斜め挿入、公差は未検証。

## 製造前の判断

[残る近接30組](dfm/tht.csv)の最小はJ1–C8の2.107 mmで前版と同じ。LEMOは裏面から最後に手付けし、穴の保護、隣接部品の濡れと再溶融を確認する。J9・J10の長穴は公称幅0.70 mm、短辺残銅片側0.20 mmを維持。プラグ着座と残銅を優先し、コネクタを内側に移す変更や穴の追加拡大は見送った。端子最大寸法での挿入・固定、実装治具とレールの逃げ、追加はんだと[版厚段差](dfm/steps.csv)の工程確認が残る。[開口量](dfm/paste.csv)は設計上の試算。[初期解析](analysis/)の代表1回路は0.832 ns。[4回路再解析](analysis/convergence/)では単独0.831～1.021 nsで、同時駆動時に遅延増加と再交差がある。5 GHz全域の格子収束は未確認。実機評価、問い合わせ、発注は未実施。
