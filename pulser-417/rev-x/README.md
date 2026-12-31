# PP417 Rev X　高周波トランジスタ出力

**試作候補・未実測・発注保留**　[回路図](docs/circuit.pdf) ｜ [KiCad](docs/PP417-X-KiCad.zip) ｜ [表面](docs/top.png) ｜ [裏面](docs/bottom.png) ｜ [共通基板＋SMA標準セット](packages/PP417-X-shared-SMA-Standard-DRAFT.zip) ｜ [BOM](jlcpcba/shared-SMA/shared-SMA-BOM.csv) ｜ [CPL](jlcpcba/shared-SMA/shared-SMA-CPL.csv)

CR2032、2.5 V LDO、31.15 × 25.5 mm、M2皿ねじ4本とナット、[測定点10個](docs/probes.csv)を維持。標準は1コイル。逆振れ優先なら同一銅箔の[2コイル版](docs/PP417-X-Dual-KiCad.zip)も比較する。

## 駆動段の変更

Rev Wのオープンドレイン直駆動を分離。U3 [SN74LVC1G08DCKR](https://jlcpcb.com/partdetail/C7832) が CLK と INV の論理積を作り、R11 390 Ω を介して Q1 [2SC3356](https://jlcpcb.com/partdetail/C193010) を駆動する。Q1のエミッタをVEEに置き、コレクタをR7 22 kΩでSHIELDへ戻す。R9 47 Ωで減衰を調整。U3周囲の配線、バイパス、測定点も変更した。比較した東芝SSM3K35AMFVの公式モデルではゲート抵抗330 Ωの案が約−290 mV、13.1 nsとなり採用を見送った。

|位置|Standard|Dual|
|---|---|---|
|L1 / L2|82 nH / **10 Ω抵抗**|82 nH / 27 nH|
|C9 / C12|6.8 / 1 pF|10 / 10 pF|
|R6|3.9 kΩ|22 kΩ|
|R10 / C14|未実装|1 kΩ / 10 pF|

## 共通基板、1 m同軸、50 Ωの計算

[同軸長・終端・入力容量の追加解析](spice/cable.md)では、主ピークの後に出る反射を評価。再計算は `.\run-models.cmd --cable`。

![PM4参考波形との比較と36点の分布](spice/rev-x.png)

左は[既存のPM4参考波形](../rev-v/spice/shared.csv)と各公称値を負方向50%点で合わせた。右は各36条件の抜き取り。電圧の基準は同軸外導体。

|指標|[Standard](spice/corners.csv)|[Dual](spice/dual.csv)|
|---|---:|---:|
|公称波高 / 半値幅（2 ps刻み指定）|−806.5 mV / 3.427 ns|−820.3 mV / 3.457 ns|
|公称の逆振れ / Q1電流ピーク|10.18 mV / 17.35 mA|2.73 mV / 25.90 mA|
|ランダム36条件の波高|−820.6 ～ −776.6 mV|−835.4 ～ −781.5 mV|
|同 半値幅|3.335 ～ 3.554 ns|3.374 ～ 3.574 ns|
|同 逆振れ最大|21.53 mV|4.56 mV|
|別枠の低速Q1仮定での逆振れ|33.16 mV|7.77 mV|

各46条件。CSVのpeak_mVは絶対値、reverse_mVは主ピークまでの負方向の進行が一時的に戻った最大幅、positive_mVは全区間の正側最大。標準のピーク後残留は100 nsで+4.82 mV、500 nsで+2.62 mV、1 µsで+1.20 mV。標準では逆振れ10 mV以下を保証できない。

- 固定10条件は公称、時間刻み変更、Q1低速・高速、寄生小・大、48 / 52 Ω、電源上下。ランダム先頭12点は抵抗±1%、C10±5%、L1±2%、基板容量±20%、ESL、コイル損失等。残り24点はさらにQ1の電流増幅率50～300、接合容量・遷移時間、電源±1.5%、終端49～51 Ωを変動。[標準条件](spice/corners.py)と[Dual差分](spice/dual.py)に範囲を記載。歩留まりや全組合せの保証値ではない。
- Q1のコレクタ電流絶対最大100 mAに対し公称17.3 mA。ただしQ1は仮定したGummel–Poonモデル。低電圧飽和時の蓄積電荷と接合容量は要実測。公称計算でコレクタがVEEを約94 mV下回る。Dualではコイル間結合を無視しC14は理想化した。
- R11は公称最大6.57 mA、標準ランダム最大7.10 mA。[TI仕様](https://www.ti.com/lit/gpn/sn74lvc1g08)の2.3 V時の出力電流条件8 mAと比較した。R11手前の配線等の充放電を含むU3端子電流は公称29.40 mA、8 mA超の合計は約111 ps、標準ランダム最大35.95 mA。直流の定格だけで過渡動作の余裕は判定できない。試作時はU3出力のオーバーシュートと電源変動も確認する。
- [基板容量](em/jlc-matrix.csv)はGerberからの静電界近似。出力部は[断面解析](em/shared.csv)から48.61 Ω、23.74 psの線路を使用。コネクタは集中定数近似。3D全波解析、温度全域、LEMO固有の反射は未検証。LDOは簡易モデル、発振入力は強制エッジであり起動・繰返し・電池寿命は対象外。

## 試作前チェック

[5台分の実装条件・納期・日本向け送料](assembly/jlc-review.md) ｜ [AI向け引き継ぎ](../AGENTS.md)

KiCadの共通版・SMA専用版でERC、DRC、未配線、回路図との整合性を確認。各構成の[製造セット](packages/)ごとにGerber、BOM、CPLを揃える。Dualはペースト開口が違う。J1は片方のみ。SMA専用版にはLEMOを実装できない。[SMAケース](compact/sma-case.zip)と[LEMOケース](compact/lemo-case.zip)は標準構成用。SMAの[ナット隙間](compact/nut-check.csv)とLEMOの[部品隙間](compact/lemo-gaps.csv)は公称モデルでの確認。Dualは再確認が必要。

**[調達メモと代替候補](assembly/sourcing.md)**　L1、DualのL2とも村田LQW18ANに変更。パッド外幅を2.00 mmに縮小。旧Gerberとは混用しない。

[JLC取得時の表示](assembly/availability.csv)でQ1 51,207、U3 92,819、[L1](https://jlcpcb.com/partdetail/C98085)は25,544、[Dual用L2](https://jlcpcb.com/partdetail/C98072)は8,485、LEMOは0。予約なし。両面Standard PCBAで[実装指示](jlcpcba/assembly-notes.txt)に従い、U3・Q1の裏面回転、J1後付け手はんだ、共通ランドの吸い込み、板厚、面付けと部品引当をJLCに確認してから発注する。

電池を入れたらTP3/TP10（SHIELD）を基準にTP2が約−2.5 Vか確認。**同軸接続中に接地クリップをTP2へつながない。** TP6→TP7→TP8→TP9の順に低容量プローブで追う。最終波形はプローブを外し同軸と50 Ω終端で記録する。

## 再計算

[公式モデルの自動取得と解析](spice/README.md)は、WindowsではngspiceとPythonランチャーを用意し `.\run-models.cmd` を実行する。NumPyを導入済みの環境では `python -u spice/run_models.py` で実行する。公差解析とグラフの別フォルダ出力は `--full`、東芝の比較実験は `--mos` を追加する。

以下は手動での一括再計算。こちらはリポジトリ内の結果CSVとPNGを更新する。

ngspice、Python、NumPyを使用。TIの[1G08](https://www.ti.com/lit/zip/scem642)と[1G132](https://www.ti.com/lit/zip/scem636)からSN74LVC1G08.cirとSN74LVC1G132.cirをローカルで用意し、環境変数X_MODELSにそのフォルダの絶対パス、NGSPICEに実行ファイルを設定。メーカー製モデルは同梱しない。rev-xから次を実行する。

```
python spice/opt.py
python spice/corners.py
python spice/dual.py
python spice/audit.py
python spice/alternates.py
python spice/plot.py
```

描画にはPillowとArialが必要。波形CSVはピーク時刻を0として間引き保存。表の値は間引き前に算出した。
