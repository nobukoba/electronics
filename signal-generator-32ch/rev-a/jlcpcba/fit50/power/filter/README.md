# SG32 75 × 50 mm 強化入力フィルター

[JLCDFM実行結果（部分配線・製造不可）](DFM.md)

[電源の配線見直し・JLCDFM事前検査・C62の三次元解析](ROUTING.md)

[回路図](sg32.kicad_sch) ｜ [部分配線](sg32.kicad_pcb) ｜ [BOM](BOM-without-J1.csv) ｜ [元の検討版](../README.md)

**製造・通電不可。** 5 V入力でDC-DCのスイッチング周波数付近の減衰を優先した。J3 → U11（起動制御）→ SOFT5（C77追加）→ L4 1 µH → EXT5（C75とC8・C10・C12）とする。R36 0.22 ΩとC72・C76の減衰枝を維持。C77は既存と同じ[10 µF、10 V、X5R、0603のC19702](https://jlcpcb.com/partdetail/C19702)。BOMの品種数を増やさず1点追加。直流経路に新しい直列抵抗を入れない。R19、R20を移動し、C77とR20のGNDビアを分離。今回の設計変更はこのフォルダ内だけ。

|優先度|比較・理由|結果と残件|
|---|---|---|
|必須|[TLV62569P](https://www.ti.com/lit/ds/symlink/tlv62569.pdf)の代表1.5 MHzと高調波の減衰を増やす。共振、突入電流との両立を確認|[5条件のC77比較](sweep.csv)で1.5 MHzは全条件19.0～28.3 dB改善。3 MHzで10.9～23.3 dB、6 MHzで6.0～8.9 dB改善。100 kHzは4条件で悪化。素子間の直接結合等を含まないため絶対値は実機保証に使わない|
|必須|部品干渉、DRC、回路図一致、GND帰路|155点で重なりなし。[ERC](erc.txt)・[DRC](drc.txt)の間隔違反と回路図不一致0、未配線417件。旧R19の配線端を修正。[確認](verify.txt)で0.30/0.51 mmビア59本、GND32本は全3面に接続。C77の最小ビアランド間隔0.24 mm|
|比較|C77なし、4.7、10、22 µFを比較。R36は0.10～0.47 Ω|代表条件で10 µFから22 µFに増やすと1.5 MHzの改善は0.15 dB、U11起動電流は0.278→0.304 A。[抵抗比較](damping.csv)で0.47 Ωは一部の共振に有利だが、100 kHzの減衰や抵抗瞬時電力と両立するため既存0.22 Ωを暫定維持|
|見送り|GND直列素子、FPGA側の容量増加|帰路維持と電源ICの安定性を優先。[1 V出力容量と電源ICの未解決事項](../README.md)は残る|

## 解析条件

ngspiceの集中定数感度試験。ACは5 Ω負荷、100 Hz～30 MHzで200点/桁。電源側1 V励振時のEXT5電圧比、負荷側1 A励振時の電源側電流比を各々計算。スイッチはオン抵抗近似。主な仮定はC77のESR 15 mΩ、ESL 1.5 nH、全フィルター容量の実効率25～100%、L4 0.7～1.3 µH、直流抵抗16 mΩ、ケーブル100～700 nH。実配線寄生、コイル間結合、DC-DC制御系、負性入力抵抗と放射は未モデル化。C62の3D結果は別の電源系であり流用していない。

過渡は[従来モデル](../../../../design/startup.py)を基に[TPS22810](https://www.ti.com/lit/ds/symlink/tps22810.pdf)をRC遅延・傾斜制限・オン抵抗で近似。初期0 V、4.75～5.25 V電源。7 msから0→0.25→1→0.25 A。計8 ms、出力刻み0.2 µsに加え[0.02 µsで再計算](fine.csv)。代表条件ではC77追加で100 kHzの減衰が22.86→18.39 dBに低下。1.5 MHzの減衰は23.88 dB増加。起動時のU11電流ピーク0.256→0.278 A。AC最大利得は5条件中最大+2.88 dB（約24 kHz）。

追加後5条件で、0.02 µs計算のRAW5最大10.17 VはU11手前の速い投入時。EXT5の起動最大5.276 V、負荷変動時範囲4.419～5.305 V。U11起動時最大0.981 A。ジャックの突入電流とは異なる。電源の抜き差し・遮断、実効容量、熱、実負荷の安定性、フィルター周辺の3D結合、32ch同時出力でのリップルとジッタは実装前後に再確認する。CPL、最終シルク、全配線、JLCDFM、在庫・価格は未更新。

## 再現

このディレクトリでKiCad 10付属Pythonからbuild.pyを実行する。親の電源配線版とQ30から生成し、このフォルダの検討用KiCadファイルを上書きする。kicad-cli sch erc -o erc.txt sg32.kicad_sch と kicad-cli pcb drc --refill-zones --save-board --schematic-parity --all-track-errors -o drc.txt sg32.kicad_pcb の後、KiCad Pythonでverify.pyを実行。ngspiceとNumPyを使ってsweep.py、damping.py、fine.pyを実行する。

## 裏面シルク

R6の rcnp-header.svg から基板用にRCNPロゴを生成し、その下に「By NK & Codex」と「Jan. 2, 2027」を配置。下図は裏面シルクGerberを基板裏から見た拡大図。緑は表示用。KiCad 10、fontTools, gerbonara、Shapelyを使って proof.py を実行し、続いてMatplotlibで render.py を実行すると再生成できる。

![裏面シルクの拡大図](rear-silk.png)

### 公式ロゴ

[RCNP公式ヘッダー](https://www.rcnp.osaka-u.ac.jp/ja/common/img/head_logo.svg) の先頭パスとR6保存版の一致を確認し、silk_logo.py でパスのハッシュを検査。シンボルと文字をまとめて幅13.56 mmに等比変換。線幅補正、文字間隔の調整は行わない。旧位置ではビアに重なるため全体を0.85 mm上へ移動。署名、日付、ケース、配線は変更なし。

silk_logo.py で silk_logo.json を再生成可能。proof.py で曲線を折れ線化した公式図と裏面Gerberを照合。Nの一点で差が約0.00226 mmあり、全体の輪郭差0.003 mm未満、面積差（対称差）0.0001 mm²未満を確認。輪郭を±0.08 mm動かしても5図形と内部の抜き8か所を維持。マスク開口まで0.88 mm、ビア穴まで0.62 mm、文字間0.23 mm以上。実印刷は未確認。未配線417件の検討版。

![左が公式ロゴ、右が裏面Gerber](official-vs-gerber.png)
