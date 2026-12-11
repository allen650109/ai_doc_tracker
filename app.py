import streamlit as st
import pandas as pd
import time
import re
from datetime import datetime
from google import genai

# --- 頁面基本設定 ---
st.set_page_config(page_title="AI 文書自動化與量化成效追蹤系統", page_icon="📊", layout="wide")

# --- 初始化量化追蹤資料庫 (使用 Session State 模擬資料庫，實際可串接 Google Sheets/SQLite) ---
if "records" not in st.session_state:
    # 預設幾筆歷史展示數據，讓作品集一打開就有豐富的圖表畫面
    st.session_state.records = [
        {"時間": "2026-12-08 09:30", "文書類別": "會議決議追蹤表", "代號": "Case_001", "傳統工時(分)": 30, "AI耗時(分)": 3.5, "淨節省(分)": 26.5, "人工修改幅度": "微調字句"},
        {"時間": "2026-12-09 14:15", "文書類別": "客戶需求訪談紀要", "代號": "Case_002", "傳統工時(分)": 45, "AI耗時(分)": 5.0, "淨節省(分)": 40.0, "人工修改幅度": "無需修改"},
        {"時間": "2026-12-10 11:20", "文書類別": "專案週報彙整", "代號": "Case_003", "傳統工時(分)": 25, "AI耗時(分)": 3.0, "淨節省(分)": 22.0, "人工修改幅度": "無需修改"},
    ]

# --- 各類文書的傳統人工平均基準工時 (Baseline) ---
BASELINE_MINUTES = {
    "會議決議追蹤表": 30.0,
    "客戶需求訪談紀要": 45.0,
    "專案週報彙整": 25.0,
    "標準作業流程 (SOP) 初稿": 60.0
}

# --- 個資去識別化處理函數 ---
def anonymize_text(text, client_name):
    masked = text
    if client_name.strip():
        masked = masked.replace(client_name.strip(), "[客戶代號_MASKED]")
    # 自動遮罩台灣手機號碼與身分證字號格式
    masked = re.sub(r"09\d{2}-?\d{3}-?\d{3}", "[電話_MASKED]", masked)
    masked = re.sub(r"[A-Z][12]\d{8}", "[身分證_MASKED]", masked)
    return masked

# --- 側邊欄：系統設定與資安說明 ---
with st.sidebar:
    st.header("⚙️ 系統設定")
    api_key = st.text_input("輸入 Gemini API Key (選填)", type="password", help="留空則使用內建演示引擎，填入即可啟用真實 AI 生成")
    hourly_wage = st.number_input("估算人力時薪 (NTD)", min_value=183, max_value=3000, value=450, step=50)
    st.divider()
    st.markdown("### 🛡️ 內建資安防護機制")
    st.caption("1. **自動去識別化**：送出 API 前自動替換姓名、電話與證號。\n2. **人在迴路中**：強制人工確認與回饋修改幅度後才寫入紀錄。")

# --- 主畫面標題 ---
st.title("📊 AI 文書自動化與量化成效追蹤系統")
st.markdown("透過 **結構化 Prompt 引擎** 與 **自動化時間埋點**，將行政減負轉化為可量化的營運指標。")

# --- 分頁設計：操作台 vs 量化成效儀表板 ---
tab1, tab2 = st.tabs(["✍️ AI 文書自動化工作台", "📈 行政減負量化儀表板"])

# ==========================================
# 分頁 1：AI 文書自動化工作台
# ==========================================
with tab1:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("1. 原始口語/零散筆記輸入")
        doc_type = st.selectbox("選擇文書類別", list(BASELINE_MINUTES.keys()))
        client_name = st.text_input("敏感對象名稱（系統將自動去識別化）", placeholder="例如：王大明 / 宏達科技")
        raw_input = st.text_area(
            "輸入零散重點或逐字稿",
            height=180,
            placeholder="例如：今天跟王大明開會，電話0912345678，討論官網改版。他希望下週五前看到首頁設計初稿，預算抓15萬左右，另外需要串接 LINE 官方帳號通知功能..."
        )
        generate_btn = st.button("🚀 執行去識別化並生成標準文書", type="primary", use_container_width=True)

    with col2:
        st.subheader("2. 結構化標準文書輸出")
        if generate_btn:
            if not raw_input.strip():
                st.warning("請先輸入原始筆記內容！")
            else:
                start_time = time.time()
                safe_text = anonymize_text(raw_input, client_name)
                
                with st.spinner("正在執行個資遮罩與 AI 結構化生成..."):
                    if api_key:
                        try:
                            client = genai.Client(api_key=api_key)
                            prompt = f"你是一位專業行政特助。請將以下去識別化後的零散紀錄，整理成專業、條理分明的『{doc_type}』，包含摘要、重點事項、待辦與時程：\n\n{safe_text}"
                            response = client.models.generate_content(
                                model="gemini-2.5-flash",
                                contents=prompt,
                            )
                            ai_output = response.text
                        except Exception as e:
                            st.error(f"API 呼叫失敗，已切換為演示模式：{e}")
                            ai_output = None
                    else:
                        time.sleep(1.2)  # 模擬 API 處理延遲
                        ai_output = None

                    # 若未填 API Key 或呼叫失敗，使用高品質模擬模板展示效果
                    if not ai_output:
                        ai_output = f"""### 【{doc_type}】
* **文件編號**：DOC-{datetime.now().strftime('%Y%m%d%H%M')}
* **去識別化處理狀態**：✅ 已自動遮罩敏感個資

#### 一、 核心摘要
針對專案需求進行初步對焦，確認交付時程與功能範疇（原始輸入：{safe_text}）。

#### 二、 決議與行動項目 (Action Items)

| 項目 | 負責單位 | 預計完成日 | 備註 |
|---|---|---|---|
| 產出設計初稿與架構提案 | 設計與開發組 | 下週五前 | 需符合預算評估 |
| 評估 LINE API 串接規格 | 技術支援組 | 本週三前 | 確認自動化通知流程 |
"""
                elapsed_sec = round(time.time() - start_time, 1)
                st.session_state.current_output = ai_output
                st.session_state.current_elapsed_sec = elapsed_sec
                st.session_state.current_doc_type = doc_type

        # 顯示生成結果與「人在迴路中」人工確認區
        if "current_output" in st.session_state:
            edited_output = st.text_area("AI 生成初稿（可直接在此微調編輯）", value=st.session_state.current_output, height=220)
            
            st.markdown("---")
            st.markdown("#### 3. 成效埋點與人工核對（Human-in-the-Loop）")
            c1, c2 = st.columns(2)
            with c1:
                human_review_min = st.number_input("本次人工核對與微調耗時 (分鐘)", min_value=0.5, max_value=60.0, value=2.5, step=0.5)
            with c2:
                edit_level = st.selectbox("AI 準確率回饋（修改幅度）", ["無需修改", "微調字句", "大幅重寫"])

            if st.button("✅ 確認定稿並寫入量化追蹤庫", use_container_width=True):
                d_type = st.session_state.current_doc_type
                baseline = BASELINE_MINUTES[d_type]
                ai_total_min = round((st.session_state.current_elapsed_sec / 60) + human_review_min, 1)
                saved_min = max(0.0, round(baseline - ai_total_min, 1))
                
                new_record = {
                    "時間": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "文書類別": d_type,
                    "代號": f"Case_{len(st.session_state.records) + 1:03d}",
                    "傳統工時(分)": baseline,
                    "AI耗時(分)": ai_total_min,
                    "淨節省(分)": saved_min,
                    "人工修改幅度": edit_level
                }
                st.session_state.records.append(new_record)
                st.success(f"🎉 已歸檔！本筆文書為您節省了 **{saved_min} 分鐘**，請切換至「量化儀表板」查看最新統計。")

# ==========================================
# 分頁 2：行政減負量化儀表板
# ==========================================
with tab2:
    df = pd.DataFrame(st.session_state.records)
    
    # 計算核心 KPI
    total_docs = len(df)
    total_saved_mins = df["淨節省(分)"].sum()
    total_saved_hours = round(total_saved_mins / 60, 1)
    saved_cost = int(total_saved_hours * hourly_wage)
    direct_adopt_rate = round((len(df[df["人工修改幅度"].isin(["無需修改", "微調字句"])]) / total_docs) * 100, 1)

    # KPI 卡片列
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("累計自動化處理份數", f"{total_docs} 份")
    k2.metric("累計淨節省工時", f"{total_saved_mins} 分鐘", f"約 {total_saved_hours} 小時")
    k3.metric("等效釋出人力成本", f"NT$ {saved_cost:,}", f"以時薪 {hourly_wage} 元計")
    k4.metric("AI 初稿可用率", f"{direct_adopt_rate} %", "無需重寫比例")

    st.divider()

    # 圖表區
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.subheader("📊 各類文書累計節省工時 (分鐘)")
        grouped_df = df.groupby("文書類別")["淨節省(分)"].sum()
        st.bar_chart(grouped_df)

    with chart_col2:
        st.subheader("🎯 AI 輸出品質分佈（人工修改幅度）")
        quality_df = df["人工修改幅度"].value_counts()
        st.bar_chart(quality_df)

    st.subheader("📋 自動化處理與工時追蹤明細表")
    st.dataframe(df, use_container_width=True)
