# signal-generator-32ch | AMANEQ HR-TDCメザニン32 ch試験器 構成案 Rev A

[JLCDFM・KiCad 共通手順](../JLCDFM.md) ｜ [パルサーの検査・修正例](../pulser-417/design/jlcdfm/)

**[第19版・5 V起動対策、KEL取付条件と2台の見積もり](rev-a/jlcpcba/quote-19.md)**　[基板とケースの原寸図](rev-a/assembly/KEL-fit-A4.pdf) ｜ [ケース](rev-a/case/) ｜ [波形](rev-a/si32/)。J1は手持ち品。工場実装はその他133点。発注保留。旧版よりこの指定を優先。

[32ch同時駆動の回路解析・J1の3D FDTD・全波形判定](rev-a/si32/README.md)　重負荷では1 nsが全ch未達。実測は2 nsから。

[要求・設計判断・未解決事項](REQUIREMENTS.md) ｜ [見積もり用データと再出力](rev-a/jlcpcba/README.md)

[Spartan-7自作基板 Rev A](rev-a/README.md) ・ [回路図PDF](rev-a/schematics/sg32.pdf) ・ [配置案](rev-a/pcb/placement.svg)。[32対配線図](rev-a/pcb/lvds.pdf) ・ [実配線モデルの受端波形](rev-a/spice/README.md)。[電源配線図](rev-a/pcb/power.pdf)。未接続0件。コネクタの割当と電源条件が未確定のため発注・実機接続不可。以下の動作は目標仕様。初版は1種類のパターンを32対に出力し、各chの許可を32 bitマスクで指定する。任意の組合せを同時にONにできる。起動時は全OFF。

## 採用候補 Spartan-7 XC7S15-2FTGB196C

[試験設計と解析](spartan7/README.md) ・ [32対の端子表](spartan7/pinout.csv) ・ [XDC](spartan7/sg32.xdc) ・ [LVDS受端波形](spartan7/waveforms.png)。[UART・ILA込みのXC7S6とXC7S15比較](spartan7/fit.md)。両型番ともVivadoで配置配線済み。

## Codexからのチャンネル操作

[sg32.py](sg32.py) はPC側の制御プログラム。波形は全chで共通。ONは波形の出力許可、OFFは論理Low固定。全OFFで出力を停止する。次の例は実機に送信せず、状態を .sg32-sim に保存する。

~~~powershell
py sg32.py only 0-3 31
py sg32.py off 2
py sg32.py on 7
py sg32.py status
py sg32.py on all
py sg32.py off all
~~~

only は指定chだけを有効にし、on と off は指定外を保持する。status は有効なchを表示する。実機評価時は pyserial を導入し、実際のCOM番号を指定する（例 py sg32.py --port COM5 only 0-3 31）。ポートを開閉してもFPGAをリセットしない配線にする。

### USB-UART通信仕様（RTL試験済み、実機未検証）

115200 bps、8N1、ASCII、LF終端。ID? に SG32/1、MASK? に MASK XXXXXXXX を返す。XXXXXXXX はch 0を最下位bitとする8桁の16進数。ON、OFF、ONLY の各コマンドに空白と8桁を続ける。機器側でそれぞれビット和、指定bitのクリア、全置換を行う。不正なコマンドでは変更しない。

連続出力中はダブルパルスの組を最後まで出し、全Lowの休止を挟んで全32 bitを一括更新する。GAP 1 と GAP 2 で間隔を設定し、GAP? で確認する。例 py sg32.py --port COM5 gap 2。OK は設定レジスタへの受付を示し、出力側は次の128 nsフレーム境界で反映する。PCはマスクを MASK? で照合する。読戻しはレジスタの確認であり、端子の実測は別途行う。PCの応答待ちは2秒。自動試験は py -B -m unittest test_sg32 で実行する。

## 接続先の確定と実装前の確認

AMANEQ上のHR-TDCメザニン1枚を対象とする。[KEKのAMANEQ資料 p.11](https://openit.kek.jp/workshop/2023/dsys/presentation/honda.pdf#page=11) と [HUL User Guide 日本語版 p.12](https://openit.kek.jp/project/HUL/public/hul/HUL_UserGuide.pdf#page=12)・[英語版 p.13](https://openit.kek.jp/project/HUL/public/hul/HUL_UserGuide_En.pdf#page=13) を参照。ガイド記載のカードはGN-1644-1。手元のカードの版は未確認。

|項目|設計への反映|
|---|---|
|入力|LVDS専用、32対。ECL不可。立ち上がり・立ち下がりの両方を評価|
|受信側|KEL 8831E-068-170L-F。発生器側も手持ちのKELを後付けし、両端ソケットの短い68芯ケーブルで接続する案。[KEL製品情報](https://www.kel.jp/product/product_detail/?id=493&pageID=7)|
|基準マーカー直下|A1、A2、B1、B2の4端子はGND。信号には使わない|
|ch順|マーカー側から0〜31、入れ替えなし。マスクのbit 0をメザニン内ch 0に対応させる。DAQ上の番号はスロットとFWで照合|
|配線確定前に必要|受信側の回路図で各対のピン番号とP/N、終端の位置・値を確認。実ケーブルの両端の向きと全68芯の導通を検査。基板配線目標100 Ω差動と受信端の実装抵抗値は別に確認する|

## 短い間隔の試験案

幅 W、1発目の下降から2発目の上昇までのLow時間 G、上昇間隔 Δ とすると Δ = W + G。

- 既存の sweep.csv は W = 10 ns。Δ = 12、11 nsで G = 2、1 ns を試せる。
- [短パルス試験表](short.csv) は py plan.py --width 2 --delta 10 3 で生成。W = 2 ns、Δ = 10〜3 ns。先に同じ幅の単発が安定して通るか確認する。Δ = 4 nsでは G = 2 ns、Δ = 3 nsでは G = 1 ns。
- Δ 自体を2 nsにする限界試験は py plan.py --ch 0 --width 1 --delta 2 2 で計画可能。Δ = 1 nsは1 ns格子でHighとLowを両方確保できない。
- [HUL版HR-TDC仕様 p.50](https://openit.kek.jp/project/HUL/public/hul/HUL_UserGuide.pdf#page=50) の最小幅約2 ns、ダブルヒット分解能約4 nsは参考値。AMANEQ搭載FWでの保証値ではない。受端でLowが閾値を横切るかも測定する。

## 信号経路

PC (Codex → Python → COM) → USB-C (USB 2.0) → USB-UART → FPGA設定レジスタ。
設定、読戻し、開始、停止、完了カウンタを用意。停止中に設定を書き、検証後に一括反映する。USBは開始時刻の精密制御には使わない。

- 低価格候補 [XC7S15-2FTGB196C / C1521909](https://jlcpcb.com/partdetail/XC7S15-2FTGB196C/C1521909) は掲載例で単価43.80米ドル。[DS189](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/Performance-Characteristics) のDDR LVDS送信上限は−2で1250 Mb/s。[AMD公式資料](https://www.amd.com/en/developer/resources/adaptive-socs-and-fpgas/package-pinout-files/spartan-7-package-device-pinout-files.html) から[Bank 14、34の候補48対](spartan7-pairs.csv)を抽出。両バンク2.5 Vで構成する場合は起動用Flashの電圧、UARTレベル変換、兼用ピンとクロック配線の成立性を先に検証する。部品の確定前に1対で受端試験、実機での全32対の評価が必要。
- 比較用 [XC7A35T-2FTG256C / JLCPCB C181716](https://jlcpcb.com/partdetail/XC7A35T-2FTG256C/C181716) を候補とする。[DS181 Table 15](https://docs.amd.com/api/khub/documents/iAkxxTOk96ANLJqYf2hgrQ/content#page=15) のDDR LVDS送信上限は−2で1250 Mb/s、−1で950 Mb/s。速度グレードの置換不可。
- 低ジッタ発振器 → MMCM → 125 MHzで次の8 ns分を並列生成 → 各chのマスクを適用 → OSERDESE2 (8:1、500 MHz DDR) → OBUFDS。1 bit = 1 ns。周期が8の倍数でなくても端数を次のワードに持ち越す。最初は周期を8の倍数に限定して実証してもよい。
- Artix-7用 [AMDピン表](https://www.amd.com/en/developer/resources/adaptive-socs-and-fpgas/package-pinout-files/artix-7-package-device-pinout-files.html) の xc7a35tftg256 から [候補48対](pairs.csv) を抽出。Bank 15、35から16対ずつ仮選定。両バンクのVCCOは2.5 V、[UG471](https://docs.amd.com/api/khub/documents/IbGcnPFe6eF19RHma_Y~IA/content#page=91) のLVDS_25を使用。CSVは配線指示ではない。クロック入力、起動用ピン、電源バンク、配線長を考慮しVivadoで選び直す。
- 設定完了後の非選択chは論理Lowを駆動。切替前にパルスを完了し全ch Lowを挟む。起動・再設定中のHi-Zは別途評価し、出力準備完了後にDAQを開始。

## 試験例

Windowsで次を実行する。plan.py は標準ライブラリのみで動く試験表生成用。送信数は計画値。USB通信や受信測定は行わない。

~~~powershell
py plan.py --ch 0 --width 50 --period 100
py plan.py --width 10 --period 10000 --count 1000 --delta 100 11 > sweep.csv
~~~

1行目は10 MHz、50%を1000周期。2行目は各chで立ち上がり間隔Δを100 nsから11 nsまで1 nsずつ短縮する。各条件1000組。High区間は [0,10) と [Δ,Δ+10) ns。Δ=11 nsでは間のLowが1 nsしかない。最初はΔ=100 nsなど余裕のある条件を測り、受端波形を見ながら短縮する。

1. [単発試験表](single.csv) は py plan.py --width 20 --period 100000 --count 1000 で生成。まずch 0のみを有効にし、受端でアイドル時の極性、High幅、受信時刻差（ToT）を確認。単発反復でch番号・極性・隣接chの誤検出を確認。次に十分離れた2発を受信できることを確認。
2. [ダブルパルス試験表](sweep.csv) の各組で期待するエッジは相対時刻 0、10、Δ、Δ+10 ns の順に上昇、下降、上昇、下降。FWのToTフィルタ、エッジ出力設定、ビジー・欠損フラグを記録。2個の独立したヒットと1個の長いヒットを区別する。
3. AMANEQの受端で差動波形とΔの平均・ばらつきを測る。2発目を受信できた組数を送信組数で割り、ch別にΔに対して記録。DAQの取りこぼし、TDCの不感時間、信号のなまりを切り分ける。1 ns刻みは絶対精度・最小幅・ジッタの保証ではない。

## 設計前レビューと製造条件

|優先度|方針と効果|負担・未確認点と採否条件|
|---|---|---|
|必須|HR-TDC専用配線で誤接続を防止|上記の照合完了まで出力コネクタのネット割当を保留。受端の二重終端を避ける|
|必須|1 ns刻みの発生|先に32対の最小RTLを配置配線。クロック到達性、DRC、セットアップ・ホールド、未制約パスを確認。実測で間隔の変化と余分なエッジの有無を確認|
|必須|USB制御と安定給電|初期評価は外部5 VとUSBデータを分離して逆流防止。CC1/CC2個別Rd、ESD保護、UART電圧整合、1.0/1.8/2.5/3.3 V系、起動順、デカップリング、QSPI Flash、JTAGを検討。最大負荷の電流・温度・電源変動が定格内ならUSB給電も検討|
|必須|JLCPCB組立・ケース|6層を見積もりの起点に差動100 Ω、連続GND面、ペア内長さ整合を確認。部品費・層数と配線性を比較。J1の型番末尾・フック保持、ケーブル引出し、嵌合寸法が未確定。ERC/DRC、Gerber、ドリル、BOM、CPL、実装方向、BGA検査、Flash書込み方法を発注前に確認|
|任意|複数ch同時・外部同期で相対時間比較|同時切替ノイズ、スキューと追加端子の負担。実測で許容値を決める|
|見送り|32独立波形、1 ns幅保証|検証工数を抑える。受端帯域・最短間隔を実測後に再判断|

[TTL2NIM](../ttl2nim-4ch-type-c/)の製造資料の分け方と、[pulser-417](../pulser-417/rev-u/docs/lessons.md)の同一ケーブル・同一受端での比較を採用。USB-Cにはデータ配線も必要。基板、機構、実装データは同一版で管理する。

## 試作費と高速信号の確認

[費用内訳](budget.csv) ・ [ケースの配置図](case.svg) ・ [再計算用スクリプト](estimate.py)

1ドル150円、同一基板のStandard片面実装を仮定。2台なら1台19,744〜32,239円、5台なら16,847〜27,965円。発生器、PA12ケース、ねじ、試験用ケーブルを含む。送料、税、書込み治具、設計工数、再試作は別。見積書ではなく予算検討用。指定数量以外の基板や余剰部品の購入が必要な場合は再計算する。

- [FPGA](https://jlcpcb.com/partdetail/XC7S15-2FTGB196C/C1521909) は43.802ドル。[JLCPCB料金表](https://jlcpcb.com/help/article/pcb-assembly-price)から初期費25.56ドル、ステンシル8.21ドル、フィーダー1.53ドル × 仮に20〜40種、BGA X線1.64ドル/個で計算。その他は仮置き。KELとケーブルの価格、実装可否、基板層構成、造形費は要見積もり。
- [DS189 クロック仕様](https://docs.amd.com/r/en-US/ds189-spartan-7-data-sheet/Clock-Buffers-and-Networks) で−2のBUFG上限628 MHz、BUFIO上限680 MHz。500 MHz DDRは規格内だが、使用バンク、クロック経路と実装後のタイミングを確認する。1 nsのLowが実機でしきい値を通過する保証はない。
- 信号評価は短い実ケーブルで開始。基板の差動100 Ω、連続したGND面、対内の配線長、コネクタ部の反射と隣接対の結合を確認する。受端に二重終端や測定用の長い分岐を追加しない。受端でW=10 ns、G=5→2→1 nsと変え、次にW=2 nsで繰り返す。1 ch、偶数ch、全chの順に実測し、差動振幅、しきい値再交差、Low時間、ch間時間差、非選択chの誤検出、2ヒット検出率を記録。送信波形の確認とTDCの検出限界を分ける。

## ケース案

[TTL2NIMのスリット比較](https://github.com/nobukoba/electronics/tree/main/ttl2nim-4ch-type-c/proposals/vents) と [MG57](https://github.com/nobukoba/electronics/tree/main/ttl2nim-4ch-type-c/rev-m/case/MG57) を参照。天板厚2.4 mm、M2共締め4か所、根元を補強したねじ柱、底リブを検討。KELのフック操作と抜き差しの荷重を受ける位置は実物に合わせて決める。

仮外形80 × 64 × 22 mm。上面16本の排気口をFPGA付近に置く。吸気3本は背面から左側面下部へ移し、両端子面と底面を避ける。上面272.04 mm²に対して吸気は45.39 mm²。吸気が制約になる可能性があるため、基板脇の空気の通り道、ねじ柱、リブを確認し、全ch連続動作でふた有無と左右両側吸気案を温度比較して決める。図はレイアウト検討用で、SG32の熱・電磁界解析と組立検証は未実施。

[STM32G474と外部ORの1 ch予備解析](sim/README.md) ｜ [LVDS波形比較](sim/waveforms.png)

[高速差動ORと32 ch分配・個別OEの解析](sim/fast32/README.md) ｜ [波形](sim/fast32/waveforms.png) ｜ [Spartan-7とのコスト比較](sim/fast32/cost.csv)


[市販モジュールとSpartan-7自作の比較](board-options/README.md) ・ [変換基板込みの単価](board-options/comparison.csv)
