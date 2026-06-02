# AI 教程代理 (AITutorAgent_CN)

一个基于 LangGraph 的智能 AI 教程代理，支持交互式学习、问答和知识评测。

## 功能特点

- 📖 **全面教程**：自动生成结构化的学习内容
- 💬 **互动问答**：就学习内容提问，获得详细解答
- 🧠 **知识评测**：通过练习题测试理解程度
- 📊 **进度追踪**：保存和加载历史学习会话
- 🌐 **双语界面**：支持中文和英文（项目已中文化）

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
# 复制环境变量模板
copy .env.example .env   # Windows
# 或
cp .env.example .env    # macOS/Linux

# 编辑 .env 文件，填入你的 MiniMax API Key
MINIMAX_API_KEY=your-api-key-here
```

### 3. 运行

```bash
# Web 界面
streamlit run streamlit_app.py

# 或命令行界面
python cli_demo.py
```

## 项目结构

```
AITutorAgent_CN/
├── config.py          # 配置文件
├── database.py        # 数据库模块
├── database/          # 数据库存储目录
├── LLM_api.py         # LLM API 配置
├── tutorial_agent.py  # 核心教程代理逻辑
├── streamlit_app.py   # Web 界面
├── cli_demo.py        # 命令行界面
├── requirements.txt   # Python 依赖
├── .env.example       # 环境变量模板
├── .gitignore         # Git 忽略规则
└── README.md          # 本文件
```

## 使用方法

### Web 界面

1. 在侧边栏输入想学习的主题
2. 点击"开始教程"生成学习内容
3. 提问或请求评测
4. 查看历史会话继续学习

### 命令行界面

```
learn <主题>   - 开始新教程
test/quiz      - 请求评测
history        - 显示学习历史
load <id>      - 加载历史会话
help           - 显示帮助
quit           - 退出
```

## 注意事项

- 请勿将 `.env` 文件提交到 GitHub
- API Key 通过环境变量读取，不在代码中硬编码
- 详见 `.gitignore` 忽略敏感文件