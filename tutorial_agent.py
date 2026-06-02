from typing import Dict, List, Any, TypedDict, Annotated
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from database import TutorialDatabase

# 导入 API 配置
from LLM_api import client

class TutorialState(TypedDict):
    """教程代理状态对象"""
    messages: Annotated[List[BaseMessage], add_messages]
    subject: str
    conversation_id: int
    current_mode: str  # 'tutorial', 'qa', 'evaluation'
    evaluation_count: int
    user_understanding: Dict[str, Any]

class TutorialAgent:
    """基于 LangGraph 的 AI 教程代理"""

    def __init__(self):
        self.db = TutorialDatabase()
        self.graph = self._create_graph()

    def _create_graph(self) -> StateGraph:
        """创建 LangGraph 工作流"""
        workflow = StateGraph(TutorialState)

        # 添加节点
        workflow.add_node("generate_tutorial", self._generate_tutorial)
        workflow.add_node("handle_question", self._handle_question)
        workflow.add_node("create_evaluation", self._create_evaluation)
        workflow.add_node("evaluate_answer", self._evaluate_answer)

        # 设置入口点
        workflow.set_entry_point("generate_tutorial")

        # 添加条件边
        workflow.add_conditional_edges(
            "generate_tutorial",
            self._route_after_tutorial,
            {
                "question": "handle_question",
                "evaluation": "create_evaluation",
                "end": END
            }
        )

        workflow.add_conditional_edges(
            "handle_question",
            self._route_after_question,
            {
                "question": "handle_question",
                "evaluation": "create_evaluation",
                "end": END
            }
        )

        workflow.add_conditional_edges(
            "create_evaluation",
            self._route_after_evaluation,
            {
                "question": "handle_question",
                "evaluation": "create_evaluation",
                "end": END
            }
        )

        workflow.add_conditional_edges(
            "evaluate_answer",
            self._route_after_evaluation_answer,
            {
                "question": "handle_question",
                "evaluation": "create_evaluation",
                "end": END
            }
        )

        return workflow.compile()

    def _generate_tutorial(self, state: TutorialState) -> TutorialState:
        """为主题生成初始教程内容"""
        subject = state["subject"]

        prompt = f"""你是一位专业的 AI 导师。请为 {subject} 创建一份全面但简洁的教程。

请按以下结构组织你的回复：
1. 主题简要介绍
2. 核心概念与定义
3. 重要示例
4. 常见应用场景
5. 进一步学习的建议

保持教程引人入胜、教育性强，适合初学者至中级学习者。
使用清晰的示例和解释。目标篇幅约 300-500 字。"""

        response = self._call_llm(prompt)

        # 保存到数据库
        self.db.add_message(
            state["conversation_id"],
            "assistant",
            response,
            "tutorial"
        )

        tutorial_message = AIMessage(content=response)

        return {
            **state,
            "messages": state["messages"] + [tutorial_message],
            "current_mode": "qa"
        }

    def _handle_question(self, state: TutorialState) -> TutorialState:
        """处理用户关于教程内容的问题"""
        subject = state["subject"]
        user_question = state["messages"][-1].content

        # 获取对话上下文
        context_messages = state["messages"][-5:]  # 最近 5 条消息作为上下文
        context = "\n".join([f"{msg.__class__.__name__[:-7]}：{msg.content}" for msg in context_messages])

        prompt = f"""你是一位专业的 AI 导师，正在教授 {subject}。

之前的对话上下文：
{context}

学生问道："{user_question}"

请提供清晰、详细的解释，直接回答他们的问题。适当使用示例。
要鼓励他人、有教育意义。如果问题偏离主题，温和地引导他们回到 {subject}。"""

        response = self._call_llm(prompt)

        # 保存到数据库
        self.db.add_message(
            state["conversation_id"],
            "user",
            user_question,
            "question"
        )
        self.db.add_message(
            state["conversation_id"],
            "assistant",
            response,
            "answer"
        )

        answer_message = AIMessage(content=response)

        return {
            **state,
            "messages": state["messages"] + [answer_message],
            "current_mode": "qa"
        }

    def _create_evaluation(self, state: TutorialState) -> TutorialState:
        """创建评测问题来测试用户的理解"""
        subject = state["subject"]
        evaluation_count = state.get("evaluation_count", 0)

        # 获取教程内容作为上下文
        tutorial_content = ""
        for msg in state["messages"]:
            if isinstance(msg, AIMessage):
                tutorial_content += msg.content + "\n"

        prompt = f"""你是一位专业的 AI 导师。根据关于 {subject} 的教程内容，创建一个思考性的评测问题。

教程内容摘要：
{tutorial_content[:1000]}...

创建一道评测问题，要求：
1. 测试对核心概念的理解
2. 难度适中
3. 需要学生展示理解能力
4. 可以在 1-3 句话内回答

格式如下：
问题：[你的问题]

这是第 {evaluation_count + 1} 道评测问题。"""

        response = self._call_llm(prompt)

        # 保存到数据库
        self.db.add_message(
            state["conversation_id"],
            "assistant",
            response,
            "evaluation_question"
        )

        eval_message = AIMessage(content=response)

        return {
            **state,
            "messages": state["messages"] + [eval_message],
            "current_mode": "evaluation",
            "evaluation_count": evaluation_count + 1
        }

    def _evaluate_answer(self, state: TutorialState) -> TutorialState:
        """评估用户对评测问题的回答"""
        subject = state["subject"]
        user_answer = state["messages"][-1].content
        eval_question = state["messages"][-2].content

        prompt = f"""你是一位专业的 AI 导师，评估学生关于 {subject} 的回答。

评测问题：{eval_question}
学生的回答：{user_answer}

请提供建设性的反馈：
1. 认可学生回答正确的部分
2. 温和地纠正任何误解
3. 必要时提供额外说明
4. 鼓励继续学习

要 supportive and educational. 评价他们的理解程度并提供具体反馈。"""

        response = self._call_llm(prompt)

        # 保存到数据库
        self.db.add_message(
            state["conversation_id"],
            "user",
            user_answer,
            "evaluation_answer"
        )
        self.db.add_message(
            state["conversation_id"],
            "assistant",
            response,
            "evaluation_feedback"
        )

        feedback_message = AIMessage(content=response)

        return {
            **state,
            "messages": state["messages"] + [feedback_message],
            "current_mode": "qa"
        }

    def _call_llm(self, prompt: str) -> str:
        """使用现有 API 配置调用 LLM"""
        try:
            completion = client.chat.completions.create(
                model="MiniMax-M2.7",
                messages=[{"role": "user", "content": prompt}],
            )
            return completion.choices[0].message.content
        except Exception as e:
            return f"抱歉，遇到了错误：{str(e)}。请重试。"

    def _route_after_tutorial(self, state: TutorialState) -> str:
        """教程生成后的路由 - 等待用户输入"""
        return "end"

    def _route_after_question(self, state: TutorialState) -> str:
        """处理问题后的路由"""
        return "end"

    def _route_after_evaluation(self, state: TutorialState) -> str:
        """创建评测问题后的路由"""
        return "end"

    def _route_after_evaluation_answer(self, state: TutorialState) -> str:
        """评估回答后的路由"""
        return "end"

    def start_tutorial(self, session_id: str, subject: str) -> Dict[str, Any]:
        """开始新的教程会话"""
        # 在数据库中创建会话
        conversation_id = self.db.create_conversation(session_id, subject)

        # 初始化状态
        initial_state = TutorialState(
            messages=[],
            subject=subject,
            conversation_id=conversation_id,
            current_mode="tutorial",
            evaluation_count=0,
            user_understanding={}
        )

        # 生成教程
        result = self.graph.invoke(initial_state)

        return {
            "conversation_id": conversation_id,
            "response": result["messages"][-1].content,
            "mode": result["current_mode"]
        }

    def continue_conversation(self, conversation_id: int, user_input: str, input_type: str = "question") -> Dict[str, Any]:
        """继续现有对话"""
        # 获取对话历史
        history = self.db.get_conversation_history(conversation_id)

        # 重构状态
        messages = []

        # 从数据库获取对话信息
        import sqlite3
        conn = sqlite3.connect(self.db.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT subject FROM conversations WHERE id = ?", (conversation_id,))
        result = cursor.fetchone()
        conn.close()

        if not result:
            return {"error": "对话未找到"}

        subject = result[0]

        # 将历史记录转换为消息
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))

        # 添加新用户消息
        messages.append(HumanMessage(content=user_input))

        # 确定当前状态
        current_mode = "qa"
        evaluation_count = len([msg for msg in history if msg.get("message_type") == "evaluation_question"])

        # 检查这是否是评测答案
        if history and history[-1].get("message_type") == "evaluation_question":
            current_mode = "evaluation_answer"

        state = TutorialState(
            messages=messages,
            subject=subject,
            conversation_id=conversation_id,
            current_mode=current_mode,
            evaluation_count=evaluation_count,
            user_understanding={}
        )

        # 根据输入类型和当前模式处理
        if current_mode == "evaluation_answer":
            result = self._evaluate_answer(state)
        elif input_type == "evaluation_request":
            result = self._create_evaluation(state)
        else:
            result = self._handle_question(state)

        return {
            "response": result["messages"][-1].content,
            "mode": result["current_mode"]
        }