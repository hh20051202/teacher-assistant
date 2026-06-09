import streamlit as st
from openai import OpenAI
import json

# ========== 页面配置 ==========
st.set_page_config(
    page_title="教师作业批改助手",
    page_icon="📚",
    layout="wide"
)

# ========== 侧边栏：设置 ==========
with st.sidebar:
    st.header("⚙️ 设置")
    
    # API Key输入
    api_key = st.text_input(
        "DeepSeek API Key",
        type="password",
        help="在 platform.deepseek.com 获取"
    )
    
    # 模型选择
    model = st.selectbox(
        "选择模型",
        ["deepseek-chat", "deepseek-coder"]
    )
    
    st.divider()
    
    st.markdown("### 📖 使用说明")
    st.markdown("""
    1. 输入DeepSeek API Key
    2. 选择学科
    3. 粘贴作业内容
    4. 点击开始批改
    """)

# ========== 主界面 ==========
st.title("📚 教师作业批改助手")
st.caption("支持语文读后感、数学解答题、英语作文的自动批改")

# 学科选择
subject = st.radio(
    "选择学科",
    ["语文", "数学", "英语"],
    horizontal=True
)

st.subheader("📝 作业内容")

# 初始化
full_input = ""

# 语文
if subject == "语文":
    title = st.text_input("篇目名称", "《背影》")
    content = st.text_area("读后感内容", height=200)
    full_input = f"语文 {title}\n{content}"

# 数学
if subject == "数学":
    question = st.text_area("题目", height=80)
    answer = st.text_area("标准答案", height=80)
    solution = st.text_area("学生解答", height=80)
    full_input = f"题目：{question}\n标准答案：{answer}\n学生解答：{solution}"

# 英语
if subject == "英语":
    topic = st.text_input("作文题目", "My Hobby")
    essay = st.text_area("作文内容", height=200)
    full_input = f"英语 {topic}\n{essay}"

# 提示词函数
def get_system_prompt(subject):
    if subject == "语文":
        return '''你是一位初中语文特级教师。批改《背影》读后感，总分100分：
1.切题与准确性10分 2.情感理解30分 3.内容概括15分 4.联系实际25分 5.语言与结构20分

输出JSON格式：
{"总分":数字,"切题准确性得分":数字,"情感理解得分":数字,"内容概括得分":数字,"联系实际得分":数字,"语言结构得分":数字,"综合评语":"字符串","改进建议":"字符串"}'''

    if subject == "数学":
        return '''你是一位中学数学老师。检查解答的逻辑和计算。

输出JSON格式：
{"is_correct":true/false,"final_score":数字,"error_step":"第X步","error_type":"错误类型","error_reason":"错误原因","corrected_solution":"正确解法"}'''

    if subject == "英语":
        return '''你是一位英语写作教师。

输出JSON格式：
{"得分":数字,"错误列表":[{"位置":"位置","错误类型":"类型","错误内容":"原文","修改建议":"正确写法"}],"润色后作文":"修正后作文"}'''

# 批改按钮
if st.button("🚀 开始批改", type="primary"):
    if not api_key:
        st.error("请输入DeepSeek API Key")
    elif not full_input.strip():
        st.error("请输入作业内容")
    else:
        with st.spinner("批改中..."):
            try:
                client = OpenAI(
                    api_key=api_key,
                    base_url="https://api.deepseek.com/v1"
                )
                
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": get_system_prompt(subject)},
                        {"role": "user", "content": full_input}
                    ],
                    temperature=0.3
                )
                
                result_text = response.choices[0].message.content
                
                try:
                    result = json.loads(result_text)
                    st.success("批改完成！")
                    st.subheader("📊 批改结果")
                    st.json(result)
                except:
                    st.text(result_text)
                    
            except Exception as e:
                st.error(f"错误：{str(e)}")

st.divider()
st.caption("教师作业批改助手 | 基于DeepSeek API")