# 💰 家計簿アプリ

Streamlit で作ったシンプルなWeb家計簿アプリです。支出の記録・集計・グラフ表示・予算管理をブラウザ上で行えます。

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 機能

| 機能 | 説明 |
|------|------|
| 支出の追加 | 日付・項目・カテゴリ・金額・メモを入力して記録 |
| ダッシュボード | 月ごとの支出合計・件数・1日平均を表示 |
| 予算管理 | カテゴリ別に月の予算を設定し、実績と比較 |
| グラフ表示 | カテゴリ別棒グラフ・日別折れ線グラフ |
| 支出一覧 | 月ごとにフィルタリングして一覧表示 |
| データ削除 | 個別レコードの削除 |
| CSVエクスポート | 全データをCSVファイルでダウンロード |

### カテゴリ一覧
食費 / 交通費 / 日用品 / 娯楽 / 固定費 / 美容 / 医療 / その他

---

## スクリーンショット

> アプリを起動後、ブラウザで `http://localhost:8501` を開いた画面です。

**ダッシュボード（予算 vs 実績）**
- 進捗バーで予算消化率を視覚的に確認
- 予算超過のカテゴリは赤、予算内は緑で表示

---

## 技術スタック

| ライブラリ | 用途 |
|-----------|------|
| [Streamlit](https://streamlit.io/) | WebアプリUI |
| [pandas](https://pandas.pydata.org/) | データ処理・集計 |
| [matplotlib](https://matplotlib.org/) | グラフ描画 |

データは CSV・JSON ファイルにローカル保存されます（サーバー不要）。

---

## セットアップ

### 必要環境
- Python 3.8 以上

### インストール

```bash
git clone https://github.com/motimotiabyu07-ship-it/kakeibo-app.git
cd kakeibo-app
pip install streamlit pandas matplotlib
```

### 起動

```bash
streamlit run app.py
```

ブラウザで `http://localhost:8501` が自動的に開きます。

---

## 使い方

### 支出を追加する
1. 「支出を追加」フォームに日付・項目・カテゴリ・金額を入力
2. 「追加する」ボタンをクリック
3. データは `kakeibo.csv` に自動保存されます

### 予算を設定する
1. 画面左のサイドバーを開く
2. カテゴリごとに月の予算金額を入力
3. 「予算を保存」ボタンをクリック
4. ダッシュボードに予算 vs 実績の比較が表示されます

### データをエクスポートする
- ページ下部の「CSVをダウンロード」ボタンから全データを取得できます

---

## ファイル構成

```
kakeibo-app/
├── app.py          # アプリ本体
├── .gitignore
└── README.md
```

> `kakeibo.csv`（支出データ）と `budget.json`（予算設定）は `.gitignore` で除外しています。個人データはローカルにのみ保存されます。

---

## ライセンス

MIT License
