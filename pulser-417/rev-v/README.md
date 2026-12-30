# PP417 Rev V　2個のコイルによるPMT波形整形

**ngspiceで50 Ω直結時に−798.3 mV、半値幅3.38 ns。** 31.15 × 25.5 mm、CR2032、2.5 V LDO、M2皿ねじ4本、測定点10個を維持。実機・実装審査前の試作設計。

[回路図](docs/circuit.pdf) ｜ [共通KiCad](docs/PP417-V-KiCad.zip) ｜ [SMA専用KiCad](jlcpcba/SMA-only-KiCad.zip) ｜ [部品表](assembly/parts-V.csv) ｜ [試作9構成](packages/) ｜ [波形解析](spice/) ｜ [電界計算](em/)

![PM4とRev UのRLC版、Rev Vの2コイル版](spice/direct.png)

## 変更した理由

[Rev U](../rev-u/)のRLC版はPM4より負方向のエッジが速かった。L1 82 nHとL2 27 nHの間にC12を置き、L1に並列のR10 1 kΩで減衰を調整。C9・C12・C14は10 pF、C10は27 pF、R9は22 Ω。L1とL2の中心間隔は2.70 mmで、間にR10を配置。旧R8位置の部品名はR10、旧R5位置はL2。旧版の部品表と混ぜない。

- 直結の波形誤差は約46%減少。1 m同軸モデルでも波高と幅は目標に近い。ただし[先頭の振れ](spice/shared.png)が共通版で約51 mV。低いしきい値で使う場合は余分なトリガの有無を確認する。
- コイル間の結合係数は未測定。U3の瞬時電流と実波形の確認前に量産判断をしない。[感度解析](spice/)を参照。
- 比較試作では同一端子でDualとRLCを各1台。インダクタなしのRCも同一の基板で選べる。標準KiCad、回路図、CAD、jlcpcba直下の製造データはDual用。別方式には必ず[方式別セット](packages/)を使う。

![裏面](docs/bottom.png)

## 検査と初回試験

共通版と専用版でERC、DRC、未配線、回路図不一致0件。3構成の測定パッドと取付穴を検査。標準DualのCADでSMA・LEMO各41形状の公称干渉と組立経路を検査。コイル外形は近似で、実装公差・ランド適合と在庫は発注前に確認する。

[パッド位置](docs/probes.csv)と[Rev Uの電源・測定手順](../rev-u/docs/bench.md)を使用。オシロの接地はSHIELD（TP3またはTP10）に限定。TP2は電池の負極。内部プローブを外してJ1で測定する。TP9が正常でJ1が出ない場合はC10、L1と並列R10、C12、L2、R6、C9、C7、J1の実装を確認。端子の方向と組立条件は[実装メモ](jlcpcba/assembly-notes.txt)を参照。

## 専用ケースと金具

|端子|本体 mm|端子込み長さ mm|M2皿ねじ|造形用STL|組立確認|
|---|---|---:|---|---|---|
|SMA|33.95 × 28.3 × 11.35|42.05|[Y826-0210](https://axel.as-1.co.jp/asone/d/69-9298-47/) 10 mm ×4|[下](compact/fit/base-sma.stl)・[上](compact/fit/lid-sma.stl)|[STEP](compact/fit/fit-sma.step)|
|LEMO|33.95 × 28.3 × 13.70|42.49|[Y826-0212](https://axel.as-1.co.jp/asone/d/69-9298-48/) 12 mm ×4|[下](compact/fit/base-lemo.stl)・[上](compact/fit/lid-lemo.stl)|[STEP](compact/fit/fit-lemo.step)|

ナットは[ウィルコ UNT-02](https://wilco.jp/products/U/UNT.html) 対辺4、厚さ1.6 mmを4個。底の六角穴に入れ、弱粘着テープで仮止めする。基板と電池を入れ、ふたを真上から載せる。4本を対角順に少しずつ締め、ねじ先端が突出しないことを確認する。爪やスライド操作は不要。電池交換時はナットの脱落に注意。


## 再生成

Rev Vで python design/schematic.py、python design/board.py、kicad-cli pcb drc --refill-zones --save-board -o drc.rpt pcb/pulser-417.kicad_pcb、python design/orders.py、python design/check_pads.py、python design/packages.py の順。ケースは python compact/build.py。KiCad 10、OCP、KiCadのLEMOモデルを使用。
