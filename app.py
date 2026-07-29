import streamlit as st
from google import genai

# 設定網頁標題與排版
st.set_page_config(page_title="Admission Note Generator", page_icon="🏥", layout="centered")

# 左側邊欄：設定 API Key
with st.sidebar:
    st.header("⚙️ 設定檔")
    api_key = st.text_input("輸入你的 Gemini API Key", type="password")
    st.markdown("[點此取得免費 Gemini API Key](https://aistudio.google.com/app/apikey)")
    st.info("💡 你的 API Key 只會在本次網頁執行時使用，重整網頁後就會消失，確保安全。")

# 網頁大標題與隱私警告
st.title("🏥 PGY1 Admission Note & DDx Generator")
st.warning("⚠️ **資安與隱私提醒**：請勿輸入病人的姓名、身分證字號或病歷號，確保所有資料均已去識別化 (De-identified)。")

st.markdown("---")

# 第一區塊：基本資料
st.header("1. Patient Profile")
col1, col2 = st.columns(2)
with col1:
    age = st.text_input("Age (年齡)", placeholder="e.g., 65")
with col2:
    gender = st.selectbox("Gender (性別)", ["", "Male", "Female", "Other"])

# 第二區塊：臨床資訊
st.header("2. Clinical Details")
cc = st.text_input("Chief Complaint (CC - 主訴)", placeholder="e.g., Chest pain for 2 days")
pi = st.text_area("Present Illness (PI - 現在病史)", height=150, placeholder="描述症狀發作過程、加重/緩解因子...")
med_hx = st.text_area("Past Medical History (過去病史 / 過敏 / 常規用藥)", height=100)
pe = st.text_area("Physical Exam & Vitals (理學檢查與生命徵象)", height=100)
lab_img = st.text_area("Lab & Imaging (抽血與影像報告異常值)", height=100)

st.markdown("---")

# 產出按鈕與 AI 串接邏輯
if st.button("Generate Admission Note (產生病歷與 DDx)", type="primary"):
    # 防呆機制
    if not api_key:
        st.error("🔑 請先在左側邊欄輸入你的 Gemini API Key！")
    elif not cc or not pi:
        st.error("❗ 請至少輸入主訴 (CC) 與現在病史 (PI)！")
    else:
        # 當資料都填妥時，顯示 loading 狀態
        with st.spinner("🧠 正在思考鑑別診斷與撰寫病歷中，請稍候..."):
            try:
                # 這裡改用全新的 Google GenAI SDK 初始化方式
                client = genai.Client(api_key=api_key)
                
                # 組合我們設計好的 Prompt (支援中文輸入，全英文輸出)
                prompt = f"""
                You are an expert attending physician helping a PGY1 resident write an admission note and formulate a clinical plan. 
                The resident may provide the patient information in Chinese, English, or a mix of both. 
                Your task is to understand the provided information, translate it into standard medical English, and generate a comprehensive and professional Admission Note.

                Patient Information:
                - Age: {age}
                - Gender: {gender}
                - Chief Complaint: {cc}
                - Present Illness: {pi}
                - Past Medical History: {med_hx}
                - Physical Exam: {pe}
                - Lab & Imaging Data: {lab_img}

                Output the response strictly in the following format in ENGLISH:

                **[Admission Note]**
                - **Chief Complaint:** [Generate concise CC in professional medical English]
                - **Present Illness:** [Organize the history into a coherent medical narrative in English, translating all Chinese terms into appropriate medical terminology]
                - **Past Medical History:** [Summarize underlying diseases and allergies in English]
                - **Physical Examination:** [List vital signs and significant findings in English]
                - **Laboratory & Imaging Data:** [Summarize significant abnormal results in English]

                **[Assessment & Plan]**
                - **Problem 1: [Most likely primary diagnosis in English]**
                  - **Differential Diagnoses:** [List 2-3 possible DDx with brief reasoning based on the provided data in English]
                  - **Diagnostic Plan:** [Next steps for investigation in English]
                  - **Therapeutic Plan:** [Initial management, monitoring, and medications in English]
                - **Problem 2: [Secondary problem or important underlying disease in English]**
                  - **Plan:** [Maintenance or specific management in English]
                """
                
                # 使用最新支援的 gemini-3.6-flash 模型產生內容
                response = client.models.generate_content(
                    model='gemini-3.6-flash',
                    contents=prompt,
                )
                
                st.success("✅ 病歷生成完成！")
                
                # 顯示產生的結果
                st.subheader("📝 Generated Admission Note")
                st.write(response.text)
                
            except Exception as e:
                st.error(f"❌ 發生錯誤：{e}")