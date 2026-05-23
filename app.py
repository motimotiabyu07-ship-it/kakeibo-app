import json
import os
from datetime import date

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

FILE_NAME = "kakeibo.csv"
BUDGET_FILE = "budget.json"
CATEGORIES = ["食費", "交通費", "日用品", "娯楽", "固定費", "美容", "医療", "その他"]

st.set_page_config(
    page_title="家計簿アプリ",
    page_icon="💰",
    layout="wide"
)

st.title("💰 家計簿アプリ")
st.caption("支出入力・集計・グラフ・CSV保存ができるWeb家計簿")

st.markdown("""
<script>
(function () {
    const T = {
        'Deploy': 'デプロイ',
        'Rerun': '再実行',
        'Always rerun': '常に再実行',
        'Auto rerun': '自動再実行',
        'Clear cache': 'キャッシュ削除',
        'Print': '印刷',
        'Record a screencast': '画面録画',
        'Record screen': '画面録画',
        'Settings': '設定',
        'About': 'アプリについて',
        'Light': 'ライト',
        'Dark': 'ダーク',
        'System': 'システム',
        'Theme': 'テーマ',
        'Wide mode': 'ワイドモード',
        'Run on save': '保存時に実行',
        'Cancel': 'キャンセル',
        'Close': '閉じる',
        'Save': '保存',
        'Running…': '実行中…',
        'Source code': 'ソースコード',
        'Report a bug': 'バグを報告',
        'Get help': 'ヘルプ',
        'Hide toolbar': 'ツールバーを隠す',
        'Show toolbar': 'ツールバーを表示',
    };

    function walk(node) {
        if (node.nodeType === 3) {
            const t = node.textContent.trim();
            if (T[t] && node.textContent !== T[t]) {
                node.textContent = T[t];
            }
        } else {
            node.childNodes.forEach(walk);
        }
    }

    const obs = new MutationObserver(() => walk(document.body));
    obs.observe(document.body, { childList: true, subtree: true });
    walk(document.body);
})();
</script>
""", unsafe_allow_html=True)


# --------------------
# データ読み込み・保存
# --------------------
def load_data():
    if os.path.exists(FILE_NAME):
        df = pd.read_csv(FILE_NAME)
    else:
        df = pd.DataFrame(columns=["date", "item", "category", "amount", "memo"])

    if "memo" not in df.columns:
        df["memo"] = ""

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0).astype(int)

    return df


def save_data(df):
    df.to_csv(FILE_NAME, index=False, encoding="utf-8-sig")


def load_budget():
    if os.path.exists(BUDGET_FILE):
        with open(BUDGET_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_budget(budget):
    with open(BUDGET_FILE, "w", encoding="utf-8") as f:
        json.dump(budget, f, ensure_ascii=False, indent=2)


df = load_data()
budget = load_budget()


# --------------------
# サイドバー：予算設定
# --------------------
with st.sidebar:
    st.header("📋 予算設定")
    st.caption("カテゴリごとの月の予算を設定してください")

    with st.form("budget_form"):
        new_budget = {}
        for cat in CATEGORIES:
            new_budget[cat] = st.number_input(
                cat,
                min_value=0,
                step=1000,
                value=int(budget.get(cat, 0)),
                format="%d",
            )
        if st.form_submit_button("予算を保存", use_container_width=True):
            save_budget(new_budget)
            budget = new_budget
            st.success("予算を保存しました")
            st.rerun()


# --------------------
# 入力エリア
# --------------------
st.header("支出を追加")

with st.form("add_form"):
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        input_date = st.date_input("日付", value=date.today())

    with col2:
        item = st.text_input("項目", placeholder="例：昼ごはん")

    with col3:
        category = st.selectbox("カテゴリ", CATEGORIES)

    with col4:
        amount = st.number_input("金額", min_value=0, step=100)

    memo = st.text_input("メモ", placeholder="任意")

    submitted = st.form_submit_button("追加する")

    if submitted:
        if item == "" or amount <= 0:
            st.warning("項目と金額を入力してください")
        else:
            new_data = pd.DataFrame([{
                "date": pd.to_datetime(input_date),
                "item": item,
                "category": category,
                "amount": int(amount),
                "memo": memo
            }])

            df = pd.concat([df, new_data], ignore_index=True)
            save_data(df)
            st.success("支出を追加しました！")
            st.rerun()


# --------------------
# 集計
# --------------------
st.header("ダッシュボード")

this_month = pd.Timestamp.today().strftime("%Y-%m")
df["month"] = df["date"].dt.strftime("%Y-%m")

month_options = sorted(df["month"].dropna().unique(), reverse=True)

if len(month_options) > 0:
    selected_month = st.selectbox("表示する月", month_options)
    filtered_df = df[df["month"] == selected_month]
else:
    selected_month = this_month
    filtered_df = df

total = filtered_df["amount"].sum()
count = len(filtered_df)
daily_average = int(total / max(1, filtered_df["date"].dt.date.nunique())) if count > 0 else 0

total_budget = sum(budget.values())

col1, col2, col3, col4 = st.columns(4)
col1.metric("今月の支出", f"{total:,}円")
col2.metric("月の予算合計", f"{total_budget:,}円" if total_budget > 0 else "未設定")
col3.metric("入力件数", f"{count}件")
col4.metric("1日平均", f"{daily_average:,}円")


# --------------------
# 予算 vs 実績
# --------------------
has_budget = any(v > 0 for v in budget.values())

if has_budget:
    st.subheader("予算 vs 実績")

    rows = []
    for cat in CATEGORIES:
        b = int(budget.get(cat, 0))
        if b == 0:
            continue
        a = int(filtered_df[filtered_df["category"] == cat]["amount"].sum())
        remaining = b - a
        pct = min(a / b * 100, 100) if b > 0 else 0
        rows.append({
            "カテゴリ": cat,
            "予算": b,
            "実績": a,
            "残り": remaining,
            "使用率(%)": round(pct, 1),
        })

    if rows:
        budget_df = pd.DataFrame(rows)

        # 進捗バー付きで各カテゴリを表示
        for _, row in budget_df.iterrows():
            pct = row["使用率(%)"]
            remaining = row["残り"]
            over = remaining < 0

            col_cat, col_bar, col_nums = st.columns([2, 4, 3])

            with col_cat:
                label = f"{'🔴' if over else '🟢'} {row['カテゴリ']}"
                st.write(label)

            with col_bar:
                st.progress(min(pct / 100, 1.0))

            with col_nums:
                if over:
                    st.write(
                        f"<span style='color:red'>**{row['実績']:,}円** / {row['予算']:,}円 "
                        f"（超過 {abs(remaining):,}円）</span>",
                        unsafe_allow_html=True,
                    )
                else:
                    st.write(
                        f"**{row['実績']:,}円** / {row['予算']:,}円 "
                        f"（残 {remaining:,}円）"
                    )

        st.divider()

        # サマリーテーブル
        with st.expander("予算一覧テーブルを表示"):
            display_budget = budget_df.copy()
            display_budget["予算"] = display_budget["予算"].apply(lambda x: f"{x:,}円")
            display_budget["実績"] = display_budget["実績"].apply(lambda x: f"{x:,}円")
            display_budget["残り"] = display_budget["残り"].apply(
                lambda x: f"▲ {abs(x):,}円" if x < 0 else f"{x:,}円"
            )
            display_budget["使用率(%)"] = display_budget["使用率(%)"].apply(lambda x: f"{x}%")
            st.dataframe(display_budget, use_container_width=True, hide_index=True)
else:
    st.info("サイドバーからカテゴリごとの予算を設定すると、ここに実績との比較が表示されます。")


# --------------------
# グラフ
# --------------------
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("カテゴリ別支出")

    if len(filtered_df) == 0:
        st.info("データがありません")
    else:
        category_total = filtered_df.groupby("category")["amount"].sum().sort_values(ascending=False)
        st.bar_chart(category_total)

with col_right:
    st.subheader("日別支出")

    if len(filtered_df) == 0:
        st.info("データがありません")
    else:
        daily_total = filtered_df.groupby(filtered_df["date"].dt.strftime("%m/%d"))["amount"].sum()
        st.line_chart(daily_total)


# --------------------
# データ一覧
# --------------------
st.header("支出一覧")

display_df = filtered_df.copy()
display_df["date"] = display_df["date"].dt.strftime("%Y/%m/%d")

st.dataframe(
    display_df[["date", "item", "category", "amount", "memo"]].rename(columns={
        "date": "日付", "item": "項目", "category": "カテゴリ",
        "amount": "金額（円）", "memo": "メモ",
    }),
    use_container_width=True
)


# --------------------
# 削除機能
# --------------------
st.subheader("データ削除")

if len(df) > 0:
    df_for_delete = df.copy()
    df_for_delete["表示"] = (
        df_for_delete["date"].dt.strftime("%Y/%m/%d")
        + "｜"
        + df_for_delete["item"].astype(str)
        + "｜"
        + df_for_delete["category"].astype(str)
        + "｜"
        + df_for_delete["amount"].astype(str)
        + "円"
    )

    delete_target = st.selectbox("削除するデータを選択", df_for_delete["表示"])

    if st.button("選択したデータを削除"):
        delete_index = df_for_delete[df_for_delete["表示"] == delete_target].index[0]
        df = df.drop(delete_index).reset_index(drop=True)
        save_data(df)
        st.success("削除しました")
        st.rerun()
else:
    st.info("削除できるデータがありません")


# --------------------
# CSVダウンロード
# --------------------
st.header("データ出力")

csv_data = df.drop(columns=["month"], errors="ignore").to_csv(index=False, encoding="utf-8-sig")

st.download_button(
    label="CSVをダウンロード",
    data=csv_data,
    file_name="kakeibo_export.csv",
    mime="text/csv"
)
