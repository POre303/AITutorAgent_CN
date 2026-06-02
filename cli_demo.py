#!/usr/bin/env python3
"""
AI 教程代理命令行界面
"""

import uuid
from tutorial_agent import TutorialAgent
from database import TutorialDatabase

class CLITutorialDemo:
    """教程代理的命令行界面"""

    def __init__(self):
        self.agent = TutorialAgent()
        self.session_id = str(uuid.uuid4())
        self.current_conversation_id = None
        self.subject = ""

    def run(self):
        """主循环"""
        print("🤖 AI 教程代理 - 命令行界面")
        print("=" * 50)
        print("输入 'help' 查看命令，或 'quit' 退出。\n")

        while True:
            try:
                user_input = input("> ").strip()

                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 再见！学习愉快！")
                    break
                elif user_input.lower() == 'help':
                    self.show_help()
                elif user_input.lower().startswith('learn '):
                    subject = user_input[6:].strip()
                    self.start_tutorial(subject)
                elif user_input.lower() == 'history':
                    self.show_history()
                elif user_input.lower().startswith('load '):
                    conv_id = user_input[5:].strip()
                    self.load_conversation(conv_id)
                elif user_input.lower() in ['test', 'quiz', 'evaluate']:
                    self.request_evaluation()
                elif self.current_conversation_id and user_input:
                    self.ask_question(user_input)
                elif not user_input:
                    continue
                else:
                    print("❌ 请先输入 'learn <主题>' 开始教程，或输入 'help' 查看帮助")

            except KeyboardInterrupt:
                print("\n👋 再见！")
                break
            except Exception as e:
                print(f"❌ 错误：{str(e)}")

    def show_help(self):
        """显示帮助信息"""
        print("\n📚 可用命令：")
        print("  learn <主题>  - 开始新教程（例如：'learn Python 函数'）")
        print("  test/quiz     - 请求评测题目")
        print("  history       - 显示历史学习会话")
        print("  load <id>     - 加载指定 ID 的历史会话")
        print("  help          - 显示此帮助信息")
        print("  quit/exit/q   - 退出程序")
        print("\n在教程会话中：")
        print("  直接输入您的问题即可！")
        print("  例如：'能进一步解释吗？'、'给我更多示例'\n")

    def start_tutorial(self, subject: str):
        """开始新教程"""
        if not subject:
            print("❌ 请指定您想学习的主题。")
            return

        try:
            print(f"🚀 正在开始教程：{subject}")
            print("⏳ 正在生成教程内容...\n")

            result = self.agent.start_tutorial(self.session_id, subject)

            self.current_conversation_id = result["conversation_id"]
            self.subject = subject

            print("🤖 AI 导师：")
            print("=" * 40)
            print(result["response"])
            print("=" * 40)
            print("\n💬 您现在可以提问或输入 'test' 进行评测！\n")

        except Exception as e:
            print(f"❌ 启动教程出错：{str(e)}")

    def ask_question(self, question: str):
        """就当前教程提问"""
        try:
            print("⏳ 正在思考...\n")

            input_type = "question"
            if any(word in question.lower() for word in ['test', 'quiz', '评测', '测试']):
                input_type = "evaluation_request"

            result = self.agent.continue_conversation(
                self.current_conversation_id,
                question,
                input_type
            )

            print("🤖 AI 导师：")
            print("=" * 40)
            print(result["response"])
            print("=" * 40)
            print()

        except Exception as e:
            print(f"❌ 处理问题出错：{str(e)}")

    def request_evaluation(self):
        """请求评测题目"""
        if not self.current_conversation_id:
            print("❌ 请先输入 'learn <主题>' 开始教程")
            return

        self.ask_question("请出一道题测试我的理解。")

    def show_history(self):
        """显示历史学习会话"""
        try:
            db = TutorialDatabase()
            conversations = db.get_conversations_by_session(self.session_id)

            if not conversations:
                print("📭 暂无历史学习会话。")
                return

            print("\n📚 您的学习历史：")
            print("=" * 40)
            for conv in conversations:
                print(f"ID: {conv['id']} | 主题：{conv['subject']}")
                print(f"  开始时间：{conv['created_at']}")
                print()

            print("💡 使用 'load <id>' 继续之前的会话。\n")

        except Exception as e:
            print(f"❌ 加载历史出错：{str(e)}")

    def load_conversation(self, conv_id_str: str):
        """加载历史对话"""
        try:
            conv_id = int(conv_id_str)

            db = TutorialDatabase()
            history = db.get_conversation_history(conv_id)

            if not history:
                print("❌ 对话未找到。")
                return

            import sqlite3
            conn = sqlite3.connect(db.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT subject FROM conversations WHERE id = ?", (conv_id,))
            result = cursor.fetchone()
            conn.close()

            if not result:
                print("❌ 对话未找到。")
                return

            self.current_conversation_id = conv_id
            self.subject = result[0]

            print(f"📖 已加载关于：{self.subject} 的对话")
            print("=" * 40)

            for msg in history[-5:]:
                role_icon = "👤" if msg["role"] == "user" else "🤖"
                print(f"{role_icon} {msg['role'].title()}：{msg['content'][:100]}...")
                print()

            print("💬 您可以继续提问了！\n")

        except ValueError:
            print("❌ 请提供有效的对话 ID（数字）。")
        except Exception as e:
            print(f"❌ 加载对话出错：{str(e)}")

def main():
    """运行 CLI 演示"""
    demo = CLITutorialDemo()
    demo.run()

if __name__ == "__main__":
    main()