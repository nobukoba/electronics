# Rev T　2.5 VでのPMT波形の再調整

![公称波形](wave.png)

[TIのロジックモデル](../../rev-g/ti/)と[PM4目標](../../rev-f/pmt/fit/measured/)を使用。50 Ω単終端、25 ℃、CR2032の起電力3 V・直列15 Ω、SW1の抵抗0.1 Ω、出力寄生はRev K相当、TP6〜8各0.15 pF、TP9はDRV抽出値に含むを仮定。縦軸はパルス直前の基線からの差。図は負方向50%交差で時刻を合わせた。[波形CSV](profiles.csv)

## 電源モデルの限界

[回路](regulated.cir) のU4は自作の近似。出力はVINから仮定の余裕電圧を引いた値と設定値の小さい方、下限0 V。直列0.25 Ωと入力側の負荷電流を含む。余裕電圧の標準シナリオは50 mV。TI製LDOの過渡モデルではなく、実際のドロップアウト、帰還帯域、起動、ノイズ、低負荷時のレギュレーションを予測しない。TIの±1.5%には規定条件があり、特に入力3 V未満での保証として扱わない。[データシート](https://www.ti.com/lit/ds/symlink/tps7a02.pdf) の310 mVは大電流時の規格値。単発の強制駆動であり、発振や電池寿命・平均電流は未評価。

## PM4と出力の比較

PM4の波高を−800 mVに正規化。負方向50%の時刻を揃え、−3〜15 nsで電圧のRMSEを計算。計算波形の波高は補正していない。[時間波形](profiles.csv)と[先頭拡大](edge.png)。表は5 ps刻み指定、絶対値表示。

|条件|波高 mV|半値幅 ns|10→90% ns|90→10% ns|RMSE mV|
|---|---:|---:|---:|---:|---:|
|PM4|800|3.45|1.36|6.22|0|
|Rev S|800.50|3.36|0.14|9.91|85.83|
|Rev T|800.39|3.36|1.09|5.37|18.15|

[RC探索](search.csv)192条件に続き、35 Ω駆動の簡易線形モデルで直列インダクタを比較。[候補上位](linear.csv)を参考に82 nHを採用。線形探索は仮の損失・寄生値で候補を絞るために使用した。[TIロジックモデルによる32条件](trim.csv)からR5を5.1 Ωに絞り、R6を2.2〜4.7 kΩの間の3.9 kΩに調整。[感度](sensitivity.csv)の公称条件で再計算。R8_or_L1列はRC版でΩ、L1版でnH。

[Coilcraftの資料](https://www.coilcraft.com/getmedia/624a615f-2f4d-4200-95a6-61764a49bbc8/0603hp.pdf)から自己共振1.8 GHzに対応する並列容量0.095 pF、250 MHzでQ=45に相当する直列抵抗2.86 Ωを近似値に使用。R5、R9に各0.35 nHを仮定。周波数依存の損失・磁気結合を省略。[損失と寄生27条件](loss.csv)で波高789〜814 mV、RMSE 16.6〜20.6 mV。測定値や保証範囲ではない。

- [電界計算](../em/)からPIN 0.55 pF、DRV 0.50 pF。U3出力の直列1 nHは仮定。[検算](check.csv)で5、2、1 psのピークは−800.39、−800.12、−800.06 mV。1 m無損失同軸モデルで約−804 mV。
- 5 psのU3ピークは37.11 mA。0.25 nH、0.8 pFでは52.59 mA。[TIの連続定格](https://www.ti.com/lit/ds/symlink/sn74lvc1g38.pdf)50 mAとの比較だけでは瞬時許容は判断できない。[旧版の比較](fine.csv)も参照。
- [公差72条件](tolerance.csv)は抵抗±1%、C9/C12±0.25 pF、C10±5%、L1±2%の一様乱数24組と電源設定±1.5%および公称の組合せ。波高778〜821 mV。別の寄生16条件では先頭の逆振れが最大33.7 mVになり得る。電池2.5 Vなら公称約−780 mV。
- [Rev Kの環境](../../rev-k/spice/)でTI_MODELSとNGSPICEを指定。em計算後に python linear.py、python optimize.py --search、python optimize.py、python check.py、python loss.py、python pkg.py、python plot.py、python plot.py --edge の順。pkg.pyはRev Sのネットリストを使用。
