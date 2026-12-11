# AI 文書自動化與量化成效追蹤系統

使用 Streamlit 建立的行政文書自動化工作台，可去識別化零散筆記、呼叫 Gemini 生成結構化文書，並追蹤節省工時與人力成本。

## 安裝

```powershell
python -m pip install -r requirements.txt
```

## 執行

```powershell
streamlit run app.py
```

可在側邊欄填入 Gemini API Key 啟用真實生成；未填入時會使用內建演示模式。
