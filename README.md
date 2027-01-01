## 共通方針　改善項目はすべて先に提示する

[共通設計・検証ルールと記録用テンプレート](DESIGN_RULES.md) ｜ [JLCDFM・KiCad の確認手順](JLCDFM.md)

設計・改版に着手する前に、改善項目をすべて洗い出し、ユーザーに一覧で一括提示する。既知の項目を作業途中や完了後に小出しにしない。 [開発手順](AGENTS.md)

## [16CH LVDS to Fast NIM](lvds2nim_16ch_mmcx/)

16ch LVDS入力、MMCX出力、USB-C・DC給電の試作基板 Rev L-F と電源端子にくぼみを設けたケース R2。実機未評価。

## [AMANEQ HR-TDC用 32ch LVDS信号発生器 ・ Rev A](signal-generator-32ch/)

Spartan-7とFT2232Hで共通波形と個別ON/OFFを制御する試作設計。発注・実機接続は保留。

[要求と設計判断](signal-generator-32ch/REQUIREMENTS.md) ｜ [回路図・基板](signal-generator-32ch/rev-a/) ｜ [1〜2 nsの受端波形予測](signal-generator-32ch/rev-a/spice/)

## [TTL2NIM 4ch ・ Rev M ＋ M54F](ttl2nim-4ch-type-c/)

3.3 V LVCMOSからFast NIMへの変換器。USB-C給電、連続レベルと高速トリガーに対応する試作設計。

[設計方針と解析結果](ttl2nim-4ch-type-c/) ｜ [次の改版と試作の確認事項](ttl2nim-4ch-type-c/docs/CODEX_HANDOFF.md) ｜ [スリット比較図](ttl2nim-4ch-type-c/proposals/vents/M54F-vent-comparison.pdf)

## [携帯型パルサー 417 ・ Rev U](pulser-417/rev-u/)

CR2032駆動、50 Ω終端で−800 mVを目標とした試作設計。実測前。PMT波形の再現にはRLC版を推奨。

[設計の知見](pulser-417/rev-u/docs/lessons.md) ｜ [試作用データ6構成](pulser-417/rev-u/packages/) ｜ [初回測定・故障切り分け](pulser-417/rev-u/docs/bench.md)

**[Rev T共通基板 ・ RC版とRLC版の比較、選択用BOM](pulser-417/rev-t/variants/)**

**[Rev T ・ PMT波形を82 nHで整形、50 Ω直結で約−800 mV](pulser-417/rev-t/)**

**[Rev S ・ U3電流低減と電磁界解析、50 Ω直結で約−800 mV](pulser-417/rev-s/)**

**[Rev R ・ 50 Ωで−800 mV目標、2.5 V LDO、31.15 × 25.5 mm](pulser-417/rev-r/)**

**[Rev K ・ 立ち下がりの振れを抑えたPMT模擬パルサー](pulser-417/rev-k/)**

**[Rev J ・ 側面電源スイッチ、CR2032、横付けSMA / LEMO 00](pulser-417/rev-j/)**

**[Rev I ・ CR2032、横付けSMA / LEMO 00選択基板と平らなケース](pulser-417/rev-i/)**

**[Rev H ・ 34 mmケースとTI公式モデルによる解析](pulser-417/rev-h/)**

**[Rev G ・ 実測PM4波形に合わせたPMT模擬パルサー](pulser-417/rev-g/)**

**[Rev F ・ Model 417の報告値に合わせた6 ns負パルス設計と波形比較](pulser-417/rev-f/)**

**[Rev E ・ C496551 / LEMO 00 共通基板、ケース、ナット干渉検査](pulser-417/rev-e/)**

**[Rev D ・ 同じ5穴にL字SMAまたはLEMO 00を実装する小型パルサー](pulser-417/rev-d/)**

# 携帯型 NIM パルサー 417

[Rev A の回路図と基板](pulser-417/) ｜ [KiCad 一式](pulser-417/docs/PP417-A-KiCad.zip) ｜ [ケース](pulser-417/cad/sma/) ｜ [部品と予算](pulser-417/assembly/)

[Rev B ・ SMA / LEMO 00 交換式パルサー](pulser-417/rev-b/)
