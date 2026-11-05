from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "The Transformer uses self-attention.",
    "Self-attention is an important mechanism in the Transformer.",
    "I like eating pizza."
]

embeddings = model.encode(sentences)

similarity = cosine_similarity(embeddings)

print("相似度矩阵：")
print(similarity)