"""
AI 教程代理配置设置
"""

# 数据库配置
DATABASE_PATH = "tutorial_agent.db"

# LLM 配置
LLM_MODEL = "MiniMax-M2.7"
LLM_TEMPERATURE = 0.7
MAX_CONTEXT_MESSAGES = 5  # 包含在上下文中的历史消息数量

# 教程生成设置
TUTORIAL_LENGTH_TARGET = "300-500 字"
TUTORIAL_DIFFICULTY_LEVEL = "初学者至中级学习者"

# 评测设置
EVALUATION_QUESTION_FORMAT = "1-3 句话"
MAX_EVALUATIONS_PER_SESSION = 10

# UI 配置
STREAMLIT_PAGE_TITLE = "AI 教程代理"
STREAMLIT_PAGE_ICON = "🤖"
STREAMLIT_LAYOUT = "wide"

# 回复模板
TUTORIAL_PROMPT_TEMPLATE = """你是一位专业的 AI 导师。请为 {subject} 创建一份全面但简洁的教程。

请按以下结构组织你的回复：
1. 主题简要介绍
2. 核心概念与定义
3. 重要示例
4. 常见应用场景
5. 进一步学习的建议

保持教程引人入胜、教育性强，适合 {difficulty_level}。
使用清晰的示例和解释。目标篇幅约 {length_target}。"""

QUESTION_PROMPT_TEMPLATE = """你是一位专业的 AI 导师，正在教授 {subject}。

之前的对话上下文：
{context}

学生问道："{question}"

请提供清晰、详细的解释，直接回答他们的问题。适当使用示例。
要鼓励他人、有教育意义。如果问题偏离主题，温和地引导他们回到 {subject}。"""

EVALUATION_PROMPT_TEMPLATE = """你是一位专业的 AI 导师。根据关于 {subject} 的教程内容，创建一个思考性的评测问题。

教程内容摘要：
{content}

创建一道评测问题，要求：
1. 测试对核心概念的理解
2. 难度适中
3. 需要学生展示理解能力
4. 可以在 {answer_format} 内回答

格式如下：
问题：[你的问题]

这是第 {question_number} 道评测问题。"""

FEEDBACK_PROMPT_TEMPLATE = """你是一位专业的 AI 导师，评估学生关于 {subject} 的回答。

评测问题：{question}
学生的回答：{answer}

请提供建设性的反馈：
1. 认可学生回答正确的部分
2. 温和地纠正任何误解
3. 必要时提供额外说明
4. 鼓励继续学习

要 supportive and educational. 评价他们的理解程度并提供具体反馈。"""

# 错误消息
ERROR_MESSAGES = {
    "api_error": "抱歉，连接 AI 服务时出错。请重试。",
    "database_error": "保存对话时出现问题。请重试。",
    "conversation_not_found": "找不到该对话。请开始新教程或检查对话 ID。",
    "no_subject": "请指定您想学习的主题。",
    "general_error": "出了点问题。请重试，如问题持续存在请联系客服。"
}

# 成功消息
SUCCESS_MESSAGES = {
    "tutorial_started": "太好了！我已经准备好了关于 {subject} 的教程。让我们开始学习！",
    "conversation_loaded": "欢迎回来！我已加载您之前关于 {subject} 的对话。",
    "evaluation_complete": "做得好！您对 {subject} 的理解正在进步。"
}

# 快捷操作按钮
QUICK_ACTIONS = [
    {
        "label": "📝 更多示例",
        "prompt": "请提供更多示例"
    },
    {
        "label": "🔍 深入解释",
        "prompt": "请更详细地解释这个主题"
    },
    {
        "label": "🎯 实际应用",
        "prompt": "这个主题有哪些实际应用场景？"
    },
    {
        "label": "📚 下一步学习",
        "prompt": "接下来我应该学习什么？"
    }
]

# 欢迎页面的示例主题
EXAMPLE_SUBJECTS = [
    "Python 编程",
    "机器学习",
    "数据科学",
    "Web 开发",
    "统计学",
    "线性代数",
    "计算机网络",
    "数据库设计",
    "API 开发",
    "React.js",
    "Docker",
    "Git 版本控制"
]

# 日志配置
ENABLE_LOGGING = True
LOG_LEVEL = "INFO"
LOG_FILE = "tutorial_agent.log"