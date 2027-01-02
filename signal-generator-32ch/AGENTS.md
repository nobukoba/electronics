# SG32 の基板設計

リポジトリ共通の AGENTS.md、DESIGN_RULES.md、JLCDFM.md と、この機器の REQUIREMENTS.md を確認する。

ビアは小径加工費を抑えるため、BGAを含む全層で大きめの貫通ビアを優先する。SG32では[Q23](rev-a/jlcpcba/q23/)の穴径0.30 mm・ランド外径0.50 mmを基準とする。旧版の自動生成で穴径0.20 mmに戻さない。拡大時はKiCadの間隔規則を維持し、GND面、32対の等長と波形、最終ドリル・Gerberの全ビア、同条件の実見積もりを確認する。例外は理由と費用を記録する。Q23の再生成は同フォルダのverify.ps1を使う。旧版のdesign/build.pyやdesign/quote.pyはQ23の入稿には使用しない。

