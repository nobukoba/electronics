# PP417 Rev I　CR2032・横付けSMA / LEMO 00

プラスチックシンチレータ＋PMT模擬用。試作候補。基板は共通で、J1はどちらか1個だけをはんだ付けする。ケースは端子の軸高に合わせて上下セットで選ぶ。交換パネルなし。

|端子|ケース本体 mm|端子込み mm|3Dデータ|JLC3DP用 STL|
|---|---|---|---|---|
|[BWSMA-KE-P001](https://jlcpcb.com/partdetail/C496550) 横付け|34 × 28 × 13|42 × 28 × 13|[FreeCAD](cad/fit/PP417-fit-sma.FCStd) · [STEP](cad/fit/fit-sma.step)|[下](cad/fit/base-sma.stl) · [上](cad/fit/lid-sma.stl)|
|[EPL.00.250.NTN](https://web.lemo.com/ged_drw/CD-EPL.00.250.NTN-01-en.pdf) L字|34 × 28 × 14|42.44 × 28 × 14|[FreeCAD](cad/fit/PP417-fit-lemo.FCStd) · [STEP](cad/fit/fit-lemo.step)|[下](cad/fit/base-lemo.stl) · [上](cad/fit/lid-lemo.stl)|

![SMA](docs/closed-sma.png)
![LEMO](docs/closed-lemo.png)

[内部 SMA](docs/open-sma.png) · [内部 LEMO](docs/open-lemo.png) · [基板表](docs/top.png) · [裏](docs/bottom.png) · [KiCad一式](docs/PP417-I-KiCad.zip) · [回路図](docs/circuit.pdf)

## 実装と確認

- [Gerber試作版](gerber/PP417-I-single-DRAFT.zip) は単板31 × 24.8 mm、2層1.6 mm、1 oz、ENIG、ビアテント想定。両面 [BOM](assembly/BOM-I-DNP-J1.csv) と [CPL](assembly/CPL-I-DNP-J1.csv) はJ1を除く22点。JLCに面付け、端面加工、電池接点の無ペースト、部品の向きを確認する。
- J1は[選択部品](assembly/select-one.csv)。C496550の図面（2025年7月 p.6）を基に表の信号と表裏のシールドに幅1.3 × 長さ4.4 mmのランドを設計。LEMO用5穴はピッチ5.08 mm角と中心、仕上がり径0.85 mm想定。先端側の2穴がSMA外脚の下に入る。両方ともJ1はペーストなし。JLCの一般的な実装対応表示だけではこの共用パターンの可否は未確定。JLC一括なら手付け工程と穴へのはんだ流れを事前相談する。
- 電池を外した状態で、SMAの中心ピンを表にして基板端まで差し込む。公称スロット1.7 mmで余裕は0.1 mm。板厚とめっき込みの現物を確認し、無理に押し込まない。外脚を対角に仮止めし、中心と外脚4点を仕上げる。LEMOは表から差し込み裏ではんだ付け。各端子で信号と外導体の短絡、導通、引張と挿抜を確認する。
- PA12想定。基板を上から入れ、CR2032は＋を上。ねじは樹脂用M2 × 10 mmを4本、頭径4 mm以下、高さ1.4 mm以下、下穴径1.7 mm。座面高さ11.35 mm。ねじ先端の底面までの公称残り1.35 mm。頭とボスのみモデル化。ねじ長さ、下穴、造形収縮と電池交換は試作で確認。
- [ナット掃引](cad/fit/nut-sweep.step) は同軸で回転・挿入する想定。[隙間](cad/nut-check.csv) は対辺8 mm・先端から5.41 mmで2.59 mm、外径10 mm・6 mmで2.00 mm。工具や大径ブーツは別確認。各STEPの30ソリッドで公称干渉なし。端子、ホルダ、部品は簡略形状。はんだ盛り、組立公差は未評価。
- Rev Hと同一定数。[TIモデル解析](../rev-g/ti/) は参考値。配線・端子変更による寄生は未抽出。外導体は電池＋、VEEは電池−で接地しない。50 Ω終端で負パルスの振幅、半値幅、反射を両端子で確認する。高電圧重畳端子へ接続しない。

再生成はPythonで design/schematic.py → design/board.py → cad/build.py（OCP、KiCad 10のLEMOモデル）→ KiCadでゾーン再充填・保存 → design/verify.py（kicad-cli）→ FreeCADで cad/fit.FCMacro。KiCad 10.0.9でERC、DRC、未配線、回路図との差分は各0件。
