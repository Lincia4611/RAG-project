from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from openai import OpenAI
import os
from dotenv import load_dotenv


# ---------- 1. 读取 PDF ----------

pdf_path = "NIPS-2017-attention-is-all-you-need-Paper.pdf"

reader = PdfReader(pdf_path)

text = ""

for page in reader.pages:
    text += page.extract_text()


# ---------- 2. 切成 Chunks ----------

chunk_size = 1000
overlap = 200

chunks = []

start = 0

while start < len(text):
    end = start + chunk_size
    chunk = text[start:end]
    chunks.append(chunk)

    start = end - overlap


print("Chunk 数量：", len(chunks))


# ---------- 3. 加载 Embedding 模型 ----------

model = SentenceTransformer("all-MiniLM-L6-v2")


# ---------- 4. 给所有 Chunk 做 Embedding ----------

chunk_embeddings = model.encode(chunks)


# ---------- 5. 用户的问题 ----------

query = input("\n请输入你的问题：")


query_embedding = model.encode([query])


# ---------- 6. 计算相似度 ----------

similarities = cosine_similarity(
    query_embedding,
    chunk_embeddings
)[0]


# ---------- 7. 找出最相关的 3 个 Chunk ----------

top_k = 3

top_indices = similarities.argsort()[-top_k:][::-1]


# ---------- 8. 组成 Context ----------

context = ""

for index in top_indices:
    context += f"[Chunk {index}]\n"
    context += chunks[index]
    context += "\n\n"

# ---------- 9. 连接 DeepSeek ----------

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")

client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)


# ---------- 10. 让 DeepSeek 根据论文回答 ----------

prompt = f"""
You are answering questions based on the paper "Attention Is All You Need".

Use the following retrieved passages from the paper to answer the question.

Retrieved passages:
{context}

Question:
{query}

Answer based only on the retrieved passages.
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


# ---------- 11. 输出答案 ----------

print("\n==============================")
print("DeepSeek 的回答：")
print(response.choices[0].message.content)

print("\n==============================")
print("参考来源：")

for index in top_indices:
    print(f"- Chunk {index}，相似度：{similarities[index]:.4f}")