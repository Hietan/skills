---
name: japanese-tex-codex-preview
description: Diagnose missing Japanese glyphs in Codex PDF preview when a Japanese TeX PDF displays correctly in other viewers. Generate a separate compatible PDF and optionally integrate it with latexmk. Applies to Adobe-Japan1 CID fonts from workflows such as platex and dvipdfmx.
---

# 日本語TeX PDFのCodexプレビュー

## 診断

1. 対象PDFがmacOSのプレビューなど別のビューアで日本語を表示できるか確認する．元PDFでも日本語が欠ける場合は，TeXのログとフォント設定を調べる．
2. `pdffonts <PDF>` でCJKフォントの埋め込みと `uni` 列を確認する．日本語だけ欠け，該当する埋め込みCIDフォントが `Identity-H` かつ `uni=no` なら，ビューア側の文字マップ対応を疑う．
3. `qpdf --json <PDF>` のフォント辞書で `/Type0`，`/Identity-H`，子フォントの `/CIDSystemInfo` が `Adobe / Japan1`，および親フォントに `/ToUnicode` がないことを確認する．別の文字コレクションやエンコーディングに同じマップを流用しない．

## プレビュー用PDFを生成

Python 3，JSON更新に対応するqpdf，Popplerの `Adobe-Japan1-UCS2` が必要．このSKILL.mdと同じディレクトリを SKILL_DIR とし，同梱の `scripts/make_codex_preview.py` を使用する．マップは標準のHomebrew／Unixパスを探索する．別の場所にある場合は `CODEX_PDF_CMAP` にファイルパスを指定する．

```sh
python3 "$SKILL_DIR/scripts/make_codex_preview.py" out/main.pdf
```

PDFと同じディレクトリに `main-codex-preview.pdf` を生成する．元PDFは提出・配布用として保持する．スクリプトは対象辞書が見つからない場合も別名コピーを作るため，コピーの生成だけで修正成功と判定しない．

## latexmkへの組み込み

自動生成を依頼された場合は，スクリプトを対象プロジェクトの `scripts/` に置き，既存の `.latexmkrc` とフックを確認する．フックがない場合の例．

```perl
$success_cmd = 'python3 scripts/make_codex_preview.py %D';
$clean_full_ext .= ' %R-codex-preview.pdf';
```

既存の成功フックがあればその処理を維持して統合する．プロジェクトのコマンドと出力パスでビルドし，生成PDFを既存のビルド出力の扱いに合わせる．

## 検証

- `qpdf --check` でプレビュー用PDFを検証し，`pdffonts` で対象フォントの `uni` が `yes` になったことを確認する．
- 元PDFとプレビュー用PDFを `pdftotext` で比較し，日本語本文を確認する．必要に応じて同じ条件でページをレンダリングし，レイアウトを比較する．
- Codexの表示面を使える場合は，プレビュー用PDFを開いて日本語を確認する．未確認なら，PDFの構造・文字抽出の検証と，ビューア上の確認状況を区別して報告する．
