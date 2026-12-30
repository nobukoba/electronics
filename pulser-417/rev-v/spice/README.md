# PM4への合わせ込みとコイルの影響

[目標波形の出典と加工方法](../../rev-f/pmt/fit/measured/) ｜ [公称条件](results.csv) ｜ [同一基板の別実装](options.csv) ｜ [ネットリスト](save-direct.cir)

![直結](direct.png)

|指標|PM4|Rev U RLC|Rev V Dual|
|---|---:|---:|---:|
|負ピーク mV|−800|−800.66|−798.33|
|10→90% ns|1.36|1.08|1.35|
|半値幅 ns|3.45|3.35|3.38|
|回復 ns|6.22|5.38|5.89|
|波形RMSE mV|0|18.21|9.80|
|U3ピーク mA|対象外|37.26|43.37|

25 ℃、電池3 V、2.5 V近似電源、50 Ω直結、刻み指定2 ps。PM4を−800 mVに換算し、50%通過点で整列。−3〜15 nsで比較した。ngspice単発解析で、実測・発振試験は未実施。[波形CSV](direct.csv)と図の橙は旧Rev UのRLC。同じRev Vに1個のコイルを載せた場合は[別計算](options.csv)で、1 ps刻み、46 nsまでの解析。主解析は58 nsまで。別実装では長い時間窓の一部で収束しなかったため、先頭と回復だけを比較する。

![共通基板と無損失1 m同軸](shared.png)

[共通版](save-shared.cir)と[SMA専用](save-field.cir)は遷移部の寄生も異なる。先頭の逆振れは共通版で50.74 mV、[刻み指定を1 ps](steps.csv)にしても50.96 mV。これはピークまでにいったん戻る最大電圧差。低いしきい値での多重交差は実測で確認する。同じRev Vでコイル1個のRLC案は1 m共通モデルで約14.84 mV。直結での波形一致と微小信号の判別を別々に評価する。

## 選定とモデルの限界

[線形予備探索](linear.csv) → [TIロジックモデルで候補比較](search.csv) → [抵抗の調整](trim.csv) → [新しい基板寄生](../em/)を反映した検算。予備探索のR5=0はL2の直列に追加抵抗を入れない選択。RdはL1に並列のR10。R9=22 Ω、R10=1 kΩは電流と波高のバランスで選択した。

- L1は[Coilcraft 0603HP-82NXGRW](https://jlcpcb.com/partdetail/Coilcraft-0603HP82NXGRW/C40536204)。[メーカーデータ](https://www.coilcraft.com/getmedia/624a615f-2f4d-4200-95a6-61764a49bbc8/0603hp.pdf)を参考に2.87 Ω、0.095 pFを近似。
- L2は[0603DC-27NXJRW](https://jlcpcb.com/partdetail/Coilcraft-0603DC27NXJRW/C5469180)。[公称自己共振2.5 GHz](https://www.coilcraft.com/en-us/products/rf/ceramic-core-chip-inductors/0603-%281608%29/0603dc/0603dc-27n/)から0.15 pF、直列損失は仮に1 Ωとした。どちらも一定損失の近似で、メーカーの広帯域モデルではない。
- [結合とL2損失・容量の45条件](coupling.csv)は結合係数−0.2〜+0.2、損失0.3〜1.86 Ω、容量0.10〜0.22 pFを仮定。振幅760〜804 mV、RMSE 9.73〜22.01 mV。実際の結合係数を抽出した結果ではない。公称は結合0。実測でコイルの向きと先頭の振れを確認する。
- [公差36条件](tolerance.csv)は独立一様乱数12組と電圧設定3点。抵抗±1%、コンデンサ±5%、L1±2%、L2±5%、電源±1.5%。振幅775〜831 mV。保証範囲ではない。U3直列0.25 nH・PIN 0.8 pFでは約52.6 mA。瞬時許容は未確認。

[Rev K環境](../../rev-k/spice/)でTI_MODELSとNGSPICEを設定。Rev Tのモデル生成コードとRev Uの比較データに依存する。em再計算後、linear.py、opt.py、trim.py、verify.py、steps.py、tolerance.py、options.pyをそれぞれPythonで実行。plot.pyはdirect、shared、fieldを個別に指定する。
