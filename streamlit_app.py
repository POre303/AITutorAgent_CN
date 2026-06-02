import streamlit as st
import uuid
from datetime import datetime
from tutorial_agent import TutorialAgent
from database import TutorialDatabase

# 配置 Streamlit 页面
st.set_page_config(
    page_title="AI 教程代理",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化会话状态
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "agent" not in st.session_state:
    st.session_state.agent = TutorialAgent()

if "current_conversation_id" not in st.session_state:
    st.session_state.current_conversation_id = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "subject" not in st.session_state:
    st.session_state.subject = ""

if "selected_example_subject" not in st.session_state:
    st.session_state.selected_example_subject = ""

if "quick_action_message" not in st.session_state:
    st.session_state.quick_action_message = ""

def start_new_tutorial(subject_override=None):
    """开始新的教程会话"""
    subject = subject_override if subject_override else st.session_state.get("new_subject_input", "")

    if subject and subject.strip():
        try:
            result = st.session_state.agent.start_tutorial(
                st.session_state.session_id,
                subject.strip()
            )

            st.session_state.current_conversation_id = result["conversation_id"]
            st.session_state.subject = subject.strip()
            st.session_state.chat_history = [
                {"role": "assistant", "content": result["response"], "type": "tutorial"}
            ]

            st.session_state.selected_example_subject = ""

            st.success(f"已开始教程：{subject}")
            st.rerun()

        except Exception as e:
            st.error(f"启动教程出错：{str(e)}")

def send_message(message_override=None):
    """发送用户消息并获取 AI 回复"""
    user_input = message_override if message_override else st.session_state.get("user_input", "")

    if user_input and user_input.strip() and st.session_state.current_conversation_id:
        try:
            input_type = "question"
            if "test" in user_input.lower() or "quiz" in user_input.lower() or "评测" in user_input.lower():
                input_type = "evaluation_request"

            result = st.session_state.agent.continue_conversation(
                st.session_state.current_conversation_id,
                user_input.strip(),
                input_type
            )

            st.session_state.chat_history.append({
                "role": "user",
                "content": user_input.strip(),
                "type": "message"
            })

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": result["response"],
                "type": "response"
            })

            if message_override:
                st.session_state.quick_action_message = ""

            st.rerun()

        except Exception as e:
            st.error(f"处理消息出错：{str(e)}")

def load_conversation(conversation_id: int):
    """加载历史对话"""
    try:
        db = TutorialDatabase()
        history = db.get_conversation_history(conversation_id)

        import sqlite3
        conn = sqlite3.connect(db.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT subject FROM conversations WHERE id = ?", (conversation_id,))
        result = cursor.fetchone()
        conn.close()

        if result:
            st.session_state.current_conversation_id = conversation_id
            st.session_state.subject = result[0]
            st.session_state.chat_history = []

            for msg in history:
                role = msg["role"]
                content = msg["content"]
                msg_type = msg.get("message_type", "message")

                st.session_state.chat_history.append({
                    "role": role,
                    "content": content,
                    "type": msg_type
                })

            st.success(f"已加载关于：{result[0]} 的对话")
            st.rerun()

    except Exception as e:
        st.error(f"加载对话出错：{str(e)}")

def main():
    """主函数"""

    if st.session_state.selected_example_subject:
        start_new_tutorial(st.session_state.selected_example_subject)
        return

    if st.session_state.quick_action_message:
        send_message(st.session_state.quick_action_message)
        return

    # 标题
    st.title("🤖 AI 教程代理")
    st.markdown("**通过互动式 AI 辅导学习任何主题！**")

    # 侧边栏
    with st.sidebar:
        st.header("📚 教程会话")

        # 新建教程
        st.subheader("开始新教程")
        new_subject = st.text_input(
            "您想学习什么？",
            placeholder="例如：Python 函数、机器学习、古罗马历史...",
            key="new_subject_input"
        )

        if st.button("开始教程", type="primary"):
            start_new_tutorial()

        # 历史会话
        st.subheader("📜 历史会话")
        try:
            db = TutorialDatabase()
            conversations = db.get_conversations_by_session(st.session_state.session_id)

            if conversations:
                for conv in conversations:
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        if st.button(
                            f"{conv['subject'][:30]}...",
                            key=f"load_{conv['id']}",
                            help=f"创建时间：{conv['created_at']}"
                        ):
                            load_conversation(conv['id'])

                    with col2:
                        st.caption(f"{conv['created_at'][:10]}")
            else:
                st.info("暂无历史会话")

        except Exception as e:
            st.error(f"加载会话出错：{str(e)}")

        # 使用说明
        st.subheader("💡 使用指南")
        st.markdown("""
        1. **开始教程**：输入您想学习的主题
        2. **提问**：就教程内容提问
        3. **评测**：输入"测试我"或"测评"获取练习题
        4. **回顾历史**：访问之前的学习会话
        """)

    # 主聊天区域
    if st.session_state.current_conversation_id:
        st.subheader(f"📖 学习中：{st.session_state.subject}")

        chat_container = st.container()

        with chat_container:
            for message in st.session_state.chat_history:
                if message["role"] == "user":
                    with st.chat_message("user"):
                        st.write(message["content"])
                else:
                    with st.chat_message("assistant"):
                        if message.get("type") == "tutorial":
                            st.markdown("### 📚 教程内容")
                        elif message.get("type") == "evaluation_question":
                            st.markdown("### 🤔 快速测验")
                        elif message.get("type") == "evaluation_feedback":
                            st.markdown("### ✅ 反馈")

                        st.write(message["content"])

        st.markdown("---")
        col1, col2, col3 = st.columns([6, 1, 1])

        with col1:
            user_input = st.text_input(
                "提问或请求评测：",
                placeholder="例如：能详细解释一下吗？或 测试我的理解！",
                key="user_input"
            )

        with col2:
            if st.button("发送 💬"):
                send_message()

        with col3:
            if st.button("测试我 🧠"):
                if st.session_state.current_conversation_id:
                    st.session_state.quick_action_message = "请出一道题测试我的理解。"
                    st.rerun()

        # 快捷操作
        st.markdown("### 快捷操作")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            if st.button("📝 更多示例"):
                st.session_state.quick_action_message = "请提供更多示例"
                st.rerun()

        with col2:
            if st.button("🔍 深入解释"):
                st.session_state.quick_action_message = "请更详细地解释这个主题"
                st.rerun()

        with col3:
            if st.button("🎯 实际应用"):
                st.session_state.quick_action_message = "这个主题有哪些实际应用场景？"
                st.rerun()

        with col4:
            if st.button("📚 下一步"):
                st.session_state.quick_action_message = "接下来我应该学习什么？"
                st.rerun()

    else:
        # 欢迎页面
        st.markdown("## 欢迎使用 AI 教程代理！ 🚀")
        st.markdown("""
        这个智能辅导系统将通过以下方式帮助您学习任何主题：

        - **📖 全面教程**：获取任何主题的结构化解释
        - **💬 互动问答**：提问并获得详细解答
        - **🧠 知识测试**：通过练习题巩固理解
        - **📊 进度追踪**：记录您的学习历程

        **开始学习**：在侧边栏输入您想学习的主题！
        """)

        st.markdown("### 💡 热门学习主题")
        st.markdown("*点击任意主题立即开始学习：*")

        example_subjects = [
            "Python 编程", "机器学习", "数据科学",
            "Web 开发", "统计学", "线性代数",
            "计算机网络", "数据库设计", "API 开发",
            "React.js", "Docker", "Git 版本控制"
        ]

        cols = st.columns(3)
        for i, subject in enumerate(example_subjects):
            col_idx = i % 3
            with cols[col_idx]:
                if st.button(f"📚 {subject}", key=f"example_{i}", use_container_width=True):
                    st.session_state.selected_example_subject = subject
                    st.rerun()

if __name__ == "__main__":
    main()