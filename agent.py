from openai import OpenAI
from pypdf import PdfReader
import os
from dotenv import load_dotenv


# =========================
# 1. 读取论文
# =========================

pdf_path = "NIPS-2017-attention-is-all-you-need-Paper.pdf"

reader = PdfReader(pdf_path)

text = ""

for page in reader.pages:
    text += page.extract_text()


# =========================
# 2. 切 Chunk
# =========================

chunk_size = 1000
overlap = 200

chunks = []

start = 0

while start < len(text):
    end = start + chunk_size

    chunks.append(text[start:end])

    start = end - overlap


# =========================
# 3. Tool 1：计算器
# =========================

def calculate(expression):
    return eval(expression)


# =========================
# 4. Tool 2：论文搜索
# =========================

def search_paper(query):

    results = []

    for i, chunk in enumerate(chunks):

        if query.lower() in chunk.lower():

            results.append({
                "chunk": i,
                "text": chunk
            })

    return results[:3]


# =========================
# 5. DeepSeek
# =========================

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)


# =========================
# 6. 用户任务
# =========================

task = input("请输入一个任务：")


# =========================
# 7. 让 LLM 决定工具
# =========================

prompt = f"""
你是一个 AI Agent。

你可以使用两个工具：

1. calculate
作用：计算数学表达式
参数：expression

2. search_paper
作用：搜索 Attention Is All You Need 论文
参数：query

用户任务：

{task}

请分析用户的任务，并判断需要使用哪个工具。

如果需要进行数学计算，使用 calculate。

如果需要从 Attention Is All You Need 论文中寻找信息，使用 search_paper。

如果需要同时进行数学计算和论文搜索，可以使用两个工具。

严格按照下面的格式回答：

TOOL: 工具名称
INPUT: 工具输入

如果需要多个工具，请分别列出。
"""


response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ]
)


decision = response.choices[0].message.content

print("\nAgent 的决定：")
print(decision)


# =========================
# 8. 执行 Tool
# =========================

if "TOOL: calculate" in decision:

    expression = decision.split("INPUT:")[1].strip()

    result = calculate(expression)

    print("\nTool 执行结果：")
    print(result)


    # 把 Tool 的结果交给 DeepSeek

    final_prompt = f"""
用户的任务是：

{task}

你决定使用 calculate 工具。

工具输入：
{expression}

工具返回的结果：
{result}

请根据工具返回的结果，给用户一个简洁的最终答案。
"""


    final_response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {
                "role": "user",
                "content": final_prompt
            }
        ]
    )


    print("\n==============================")
    print("最终答案：")
    print(final_response.choices[0].message.content)