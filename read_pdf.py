from pypdf import PdfReader

pdf_path = "NIPS-2017-attention-is-all-you-need-Paper.pdf"

reader = PdfReader(pdf_path)

print("PDF 一共有", len(reader.pages), "页")

text = ""

for page in reader.pages:
    text += page.extract_text()

print("\n论文前1000个字符：")
print(text[:1000])