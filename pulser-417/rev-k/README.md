# PP417 Rev K　側面電源スイッチ・CR2032・横付けSMA / LEMO 00

**標準ケースは[M2皿ねじ＋六角ナットの4本止め](nuts/)です。** SMA・LEMO 00ともに市販の[TRUSCO Y826-0212](https://axel.as-1.co.jp/asone/d/69-9298-48/)を4本使用。[標準ケース用金具表](nuts/m2/cad/hardware.csv)。熱圧入不要。

別仕様は[M3ナット式](nuts/#m3後部2本止め)、[M3インサート式](m3/)、下記末尾のM2インサート式。基板は共通。

プラスチックシンチレータ＋PMT模擬用。試作候補。共通基板を基本とし、J1はどちらか1個だけをはんだ付けする。ケースは端子の軸高に合わせて上下セットで選ぶ。交換パネルなし。

|端子|ケース本体 mm|端子込み mm|3Dデータ|JLC3DP用 STL|
|---|---|---|---|---|
|[BWSMA-KE-P001](https://jlcpcb.com/partdetail/C496550) 横付け|34 × 29 × 13.65|42 × 29 × 13.65|[FreeCAD](nuts/m2/cad/fit/PP417-fit-sma.FCStd) · [STEP](nuts/m2/cad/fit/fit-sma.step)|[下](nuts/m2/cad/fit/base-sma.stl) · [上](nuts/m2/cad/fit/lid-sma.stl)|
|[EPL.00.250.NTN](https://web.lemo.com/ged_drw/CD-EPL.00.250.NTN-01-en.pdf) L字|34 × 29 × 14|42.44 × 29 × 14|[FreeCAD](nuts/m2/cad/fit/PP417-fit-lemo.FCStd) · [STEP](nuts/m2/cad/fit/fit-lemo.step)|[下](nuts/m2/cad/fit/base-lemo.stl) · [上](nuts/m2/cad/fit/lid-lemo.stl)|

操作つまみの追加造形は不要。端子に合わせて上下ケースを各1個造形する。旧型とは上下セットで交換する。

![SMA](docs/closed-sma.png)
![LEMO](docs/closed-lemo.png)

[内部 SMA](docs/open-sma.png) · [内部 LEMO](docs/open-lemo.png) · [基板表](docs/top.png) · [裏](docs/bottom.png) · [KiCad一式](docs/PP417-K-KiCad.zip) · [回路図](docs/circuit.pdf)

## JLCで端子まで実装する場合

[端子込みの発注データと条件](jlcpcba/) を使用する。専用SMA版と共通基板の2案。下のDNP-J1ファイルは端子後付け専用。

[R5とC12を変更した比較試作用BOMと公差解析](jlcpcba/margin/) も用意。以下の回路図と解析値は標準版。

## 立ち下がりの振れを抑えたPM4模擬回路

Rev Jの直列抵抗を2本に分け、間にC12を追加。公称解析でピーク到達前の逆方向への最大振れが19.33 mVから0.039 mVに減少。配線寄生の仮定で結果は変わる。現物未測定。

R5 150 Ω、R8 330 Ω、C12 2 pF、R6 120 Ω、C10 3.9 pF、C11 22 pF に更新。旧版の部品表と混用しない。[比較・試験条件](spice/)

![立ち下がり](spice/edge.png)

![PM4](spice/wave.png)

## スイッチ操作

端子を左、スイッチを手前にして、左の O は電源断、右の I は自動運転。I では従来どおり OUT と SHIELD 間の直流経路を検知して発振する。負荷は50 Ωを想定。電池の＋接点 BAT_P と同軸外導体 SHIELD をSW1で切り離す。OFF直後の残留電圧と切り替え時の過渡パルスに注意。

- [SHOU HAN MSK12C02 / C431540](https://jlcpcb.com/partdetail/ShouHan-MSK12C02/C431540) は裏面実装。[図面 p.1](https://datasheet.lcsc.com/datasheet/pdf/5162155576bfd231c35aa9a893d25c8c.pdf) に合わせ端子2が電池＋、1がSHIELD、3が未接続、4が金属ケースでSHIELD。従来CPLは位置決め穴の中点。JLC用は部品ライブラリ原点に補正。実装プレビューでつまみが長辺の外を向くことを確認。Rev Iとケースや製造データを混用しない。
- ケースの下端を半径9 mm、中央深さ1.3 mmで切り欠き、ふた側には半径8 mmのアーチを設けた。SW1のレバー先端は側面から0.55 mm内側。切り欠き中央の下端より0.75 mm手前に出る。側面の下から爪を掛けて直接操作する。開口から基板の一部が見える。
- 電池を外し、SW1を側面の溝に合わせて基板を上から入れる。ふたを閉じて両端の導通を確認。SMA版とLEMO版で全ストローク1.6 mmの干渉および両端と中央への直径4 mmの丸棒の進入をCADで検査。指での操作感と造形公差は試作確認。金色はスイッチの簡略モデル。
- [SMA側面](docs/switch-sma.png) · [LEMO側面](docs/switch-lemo.png)

## 実装と確認

- [Gerber試作版](gerber/PP417-K-single-DRAFT.zip) は単板31 × 25.8 mm、2層1.6 mm、1 oz、ENIG、ビアテント想定。両面 [BOM](assembly/BOM-K-DNP-J1.csv) と [CPL](assembly/CPL-K-DNP-J1.csv) はJ1を除く25点。JLCに面付け、端面加工、電池接点の無ペースト、部品の向きを確認する。
- J1は[選択部品](assembly/select-one.csv)。C496550の図面（2025年7月 p.6）を基に表の信号と表裏のシールドに幅1.3 × 長さ4.4 mmのランドを設計。LEMO用5穴はピッチ5.08 mm角と中心、仕上がり径0.85 mm想定。先端側の2穴がSMA外脚の下に入る。両方ともJ1はペーストなし。JLCの一般的な実装対応表示だけではこの共用パターンの可否は未確定。JLC一括なら手付け工程と穴へのはんだ流れを事前相談する。
- 電池を外した状態で、SMAの中心ピンを表にして基板端まで差し込む。公称スロット1.7 mmで余裕は0.1 mm。板厚とめっき込みの現物を確認し、無理に押し込まない。外脚を対角に仮止めし、中心と外脚4点を仕上げる。LEMOは表から差し込み裏ではんだ付け。各端子で信号と外導体の短絡、導通、引張と挿抜を確認する。
- 標準ケースはPA12想定。底面に六角ナットを4個入れ、基板とCR2032（＋を上）を収めてふたを皿ねじで固定する。[組立手順](nuts/#組み立て)を参照。
- [ナット掃引](cad/fit/nut-sweep.step) は同軸で回転・挿入する想定。[隙間](cad/nut-check.csv) は対辺8 mm・先端から5.41 mmで2.59 mm、外径10 mm・6 mmで2.00 mm。工具や大径ブーツは別確認。各組立STEPの37ソリッドで公称干渉なし。端子、ホルダ、部品は簡略形状。はんだ盛り、組立公差は未評価。
- [Rev KのTIモデル解析と公差](spice/) を参照。配線・端子変更による寄生は未抽出。外導体はSW1経由で電池＋、VEEは電池−で接地しない。50 Ω終端で負パルスの振幅、半値幅、反射を両端子で確認する。高電圧重畳端子へ接続しない。

再生成はPythonで design/schematic.py → design/board.py → cad/build.py（OCP、KiCad 10のLEMOモデル）→ KiCadでゾーン再充填・保存 → design/verify.py（kicad-cli）→ FreeCADで cad/fit.FCMacro。KiCad 10.0.9でERC、DRC、未配線、回路図との差分は各0件。

## 別仕様専用　M2インサート式の金具と組立手順（標準ナット式には不要）

インサート式には[専用の造形データ](cad/fit/)を使用する。

[機構部品表](cad/hardware.csv) は基板実装用の部品表と別管理。金具は下記各4点。タッピングねじの旧ケースと混用しない。

|商品|用途|数量 / 台|
|---|---|---|
|[TRUSCO Y826-0212](https://axel.as-1.co.jp/asone/d/69-9298-48/)|十字穴付きステンレス皿小ねじ M2 × 12、頭を含む全長、頭径4、高さ1.2 mm|4本|
|[TRUSCO Y0SB-M2L2D3](https://axel.as-1.co.jp/asone/d/65-2716-65/)|黄銅ビットインサート M2、長さ2、外径3.0 / 3.3 mm|4個|

![圧入位置](docs/inserts-sma.png)

1. [JLC3DPの標準圧入サービス](https://jlc3dp.com/blog/threaded-inserts-3d-printing) はM3、M4、M5。M2は別途取り付ける想定。発注には上表の上下ケースSTLか個別のbase / lid STEPを使用。組立STEPとFreeCAD内の下ケースは圧入後の形状。
2. 空のPA12下ケースで直径6.2 mmのボスの下穴を測る。設計径3.05 mm、深さ2.60 mm、底肉0.90 mm。粉残りや収縮に注意。基板、電池を外した状態で熱圧入し、インサート上端をボス面から0.10 mm下に合わせる。十分冷めてから割れや盛り上がりがないことを確認する。
3. 基板の取付穴は直径2.3 mm、ふたの通し穴は2.4 mm。90°皿もみと入口径4.6 mmの逃げを設定。皿頭上面はSMA版で0.15 mm、LEMO版で0.50 mm沈む設計。ねじ込み長さは公称1.90 mm、ねじ先端から穴底まで0.60 mm。締め付け前に個体差による底付きと頭の突出を確認する。
4. 図は金具の外形近似で、ねじ山、ローレット、圧入変形は省略。実効ねじ掛かり、保持力、適正締付トルクと繰り返し開閉は試作評価が必要。
