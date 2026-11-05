from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

from pdf_pages import load_pdf_pages
from chunk_pages import split_pages

BASE_DIR = Path(__file__).resolve().parent
PDF_PATH = BASE_DIR / "NIPS-2017-attention-is-all-you-need-Paper.pdf"
DB_PATH = BASE_DIR / "chroma_db"

# 1. 读取论文并分块
pages = load_pdf_pages(PDF_PATH)
chunks = split_pages(pages)
texts = [chunk["text"] for chunk in chunks]

# 2. 使用旧项目相同的本地模型计算向量
print("正在加载模型并计算向量……")
model = SentenceTransformer("all-MiniLM-L6-v2")
vectors = model.encode(
    texts,
    normalize_embeddings=True,
    show_progress_bar=True,
)

# 3. 打开保存在磁盘上的数据库
client = chromadb.PersistentClient(path=str(DB_PATH))
collection = client.get_or_create_collection(
    name="attention_minilm_v1",
    embedding_function=None,
    metadata={"hnsw:space": "cosine"},
)

# 4. 保存原文、向量和出处
collection.upsert(
    ids=[f"chunk-{i}" for i in range(len(chunks))],
    documents=texts,
    embeddings=vectors.tolist(),
    metadatas=[
        {"page": chunk["page"], "source": chunk["source"]}
        for chunk in chunks
    ],
)

print("保存完成，记录数：", collection.count())
print("数据库位置：", DB_PATH)