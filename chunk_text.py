from pypdf import PdfReader

pdf_path = "NIPS-2017-attention-is-all-you-need-Paper.pdf"

reader = PdfReader(pdf_path)

text = ""

for page in reader.pages:
    text += page.extract_text()

chunk_size = 1000
overlap = 200

chunks = []

start = 0

while start < len(text):
    end = start + chunk_size
    chunk = text[start:end]
    chunks.append(chunk)

    start = end - overlap

print("总字符数：", len(text))
print("Chunk 数量：", len(chunks))

for i, chunk in enumerate(chunks[:3]):
    print("\n========== Chunk", i + 1, "==========")
    print(chunk)