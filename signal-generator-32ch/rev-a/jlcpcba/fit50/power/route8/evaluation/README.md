# SG32 ROUTE8B 健全性確認　2027-01-02

[基板](../) 75×50 mm、6層、[ケースR12](../../../../../case/R12/)用。試作評価はまず2 ns。1 ns保証・量産承認・発注は保留。基板の変更なし。

![表](top.png)
![裏](bottom.png)

KiCad 10表示用コピーのU1、Y1、J3、J1は簡略形状。機械干渉はケース側の記録を参照。

## 製造・帰路

- [DRC](drc.txt)・[ERC](erc.txt)、未配線、回路図差異は現行規則で0。無効項目は各末尾参照。再抽出した配線・パッド・ビアが解析入力と一致。見積用ZIPの0.30/0.51 mmビア491個を6層照合。U1の銅0.40、マスク0.50、ペースト0.40 mmは各196個。[ハッシュと確認結果](validation.txt)。XDC 69端子とネット一致、うち64本はJ1まで極性一致。[対応表](io.csv)
- 既存JLCDFMはPCB Danger 0 / Warning 835、SMT Danger 250はU1。メーカー推奨径を維持したまま工場の実装審査が必要。今回は再入稿なし。
- [GND面](returns.csv)は各線分の中心を25 µm以下の刻みでIn1/In2/In4の塗りつぶし領域に投影。自ネットのビア・J1中心から0.85 mm以内を除いても64線中58線が面外を通り、累計最大CH05_P 4.66 mm。信号ビアから最近のGNDビアまたはGNDめっき端子までの平面距離は最大CH07_P 7.75 mm、CH09_P 6.18 mm。端子銅、対向線による帰路、別の面は投影に含めず、連続欠落長や不良件数を意味しない。CH05、07、09の帰路とGNDビア追加余地を重点確認。

## 32ch同時、10 nsパルス間のLow

−100、0、+100 mVを各4回横切り始終がLowなら分離とした。内側の−100 mV交差間を有効Lowとする。HR-TDCの実際の判定や不感時間は未測定。

|モデル・条件|1 ns 分離 / 有効1 ns以上|2 ns 分離 / 有効1 ns以上|2 ns最短Low|
|---|---:|---:|---:|
|基板FDTD＋ケーブル 標準|32 / 0|32 / 32|1.839 ns|
|同 ストレス|0 / 0|32 / 32|1.301 ns|
|実配線SPICE＋J1局所応答 標準|32 / 0|32 / 32|1.797 ns|
|同 重負荷|5 / 0|32 / 32|1.454 ns|
|同 ストレス|0 / 0|32 / 32|1.237 ns|

![全基板近似](field.png)

標準は±350 mV、20–80% 0.30 ns、遅延1.5 nsの100 Ω線、100 Ω / 2 pF受端。重負荷は±247 mV、0.60 ns、110 Ω線、95 Ω / 5 pF。ストレスではさらにLowを0.20 ns短縮。設計感度のための仮定。標準1 nsの有効Lowは基板FDTDで0.840–0.850 ns、SPICE＋J1で0.733–0.823 ns。

- [openEMS 0.37](board.py) は全64線の中心線をPEC階段状細線に近似。信号ビア142、J1信号64、GNDビア169、3枚の理想GND面に概略開口。厚さ1.5384 mm、比誘電率4.2、導電率0.01 S/m、6面MUR。0–8 GHzガウス波を各50 Ω逆相同時励振、J1各100 Ω。入射平均で正規化した同時応答をngspiceケーブルと整合接続。全S行列、実銅幅、実際の面欠損、他回路、電源結合、筐体、パッケージ、接点と再反射を網羅していない。
- 約0.141/0.127 mm格子、510/619万セル、6400/6800ステップ。最終表示−25.17/−25.36 dBで目標−50 dBに未収束。1.70 ns窓で0–3 GHz複素伝達の格子間最大差0.205、細格子で1.35 ns窓との差0.060。表は細格子1.70 ns。参考値に限る。[集計](field-summary.csv)・[生波形からの処理](boardpost.py)
- [別モデル](summary.csv)は実配線の長さ・幅・ビア由来の等価線路、層位置0/0.838/1.58 mm。J1形状が一致するROUTE4の同時応答を使用（fine7.5）。基板FDTDとは独立。J1局所単独励振の再計算も未収束。直接過渡解析の重負荷1 nsは7対分離。[刻み3→1.5 ps](timesteps.csv)で128条件の分離判定変化0、分離時のLow差最大0.02 ps。モデル誤差は含まない。

## 電源とFPGA

[入力20条件](sweep.csv)と[C77 10 µFの5条件](fine.csv)。U11簡易立ち上がり、L4 1 µH、R36 0.22 Ω、C72/76各22 µF。入力端最大10.17 V、フィルター後起動最大5.276 V、負荷0.25→1→0.25 A時4.419–5.305 V。最大共振+2.88 dB付近23.8 kHz。実ICの制御、保護、停止、電源順序、温度は未検証。初回は電流制限下でRAW5、SOFT5、5 Vと各レールを観測する。

[Vivado 2025.2 ILA入り](fpga.txt) 内部WNS +0.704 ns、WHS +0.060 ns、配線エラー0。PDCN-1569が3件、RTSTAT-10が1件。外部出力遅延未制約。推定1.319 Wは動作ベクトルなし。XSim UNISIMは参照より8 ns遅く、補正後368,640点一致。ILAは直列化前。Hardware ManagerでJTAGターゲット0。FT2232H認識、書込み、実機観測は未確認。

## 再現

このディレクトリで親のgeometry.json、j1.json、KiCad Pythonで再抽出したsg32.jsonを用意。fresh.kicad_pcbに親基板をコピーし ../../filter/export_routes.py fresh.kicad_pcb をKiCad Pythonで実行。returns.pyも同Python。crosscheck.py、xref.pyは通常Python。ngspice_conをPATHに置きwave.py、halfstep.py、sweep.py、fine.pyを実行。../../route4/ のall-ports.npz、fine-ports.npzをコピーしacwave.py、assess.pyの順で実行。

保存済みboard9.npz、board10.npzからboardpost.pyで再集計できる。再解析はopenEMS Pythonで board.py 9 6400 all と board.py 10 6800 all を実行し、各work/board{9,10}all内で openEMS.exe model.xml --numThreads=10 の出力をsolver.logに保存後、ここでboardpost.pyを実行。FPGAはspartan7のimplement.tclに ila xc7s15ftgb196-2 を渡す。xsim.ps1はsg32.sv、uart.sv、tb.svのあるxsimサブフォルダで実行、親で参照シミュレーションとlogic.pyを実行。
