import os
import time
from openai import OpenAI
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

# MiniMax API Key
API_KEY = os.getenv("MINIMAX_API_KEY", "")

# 创建客户端
client = OpenAI(
    base_url="https://api.minimax.chat/v1",
    api_key=API_KEY,
)

def send_request(prompt):
    """发送请求到 API 并返回结果"""
    print(f"正在发送请求...")
    start_time = time.time()

    completion = client.chat.completions.create(
        model="MiniMax-M2.7",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    end_time = time.time()
    elapsed_time = end_time - start_time

    response = completion.choices[0].message.content
    print(f"回复：{response}")
    print(f"生成时间：{elapsed_time:.2f} 秒")

    return response

def main():
    prompt = "生命的意义是什么？"

    print("开始请求...")
    overall_start_time = time.time()

    response = send_request(prompt)

    overall_end_time = time.time()
    overall_elapsed_time = overall_end_time - overall_start_time

    print(f"\n===== 总结 =====")
    print(f"总执行时间：{overall_elapsed_time:.2f} 秒")

if __name__ == "__main__":
    main()