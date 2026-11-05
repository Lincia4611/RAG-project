# Course RAG：带页码引用的论文问答

一个用于学习检索增强生成（RAG）的命令行项目。程序读取《Attention Is All You Need》，将论文按页分块并保存到本地向量库；提问时检索相关原文，再调用 DeepSeek 生成带 PDF 页码引用的中文回答。

本项目已完成基础功能，当前每次运行处理一个问题。尚不支持连续对话、多篇论文管理或网页界面。

## 工作流程

```text
建立索引（首次使用）
PDF → 按页提取文字 → 分块 → 本地计算向量 → 保存到 Chroma

提问（日常使用）
问题 → 本地计算问题向量 → 检索最相关的 3 段
     → 将原文与页码交给 DeepSeek → 输出中文回答及引用
```

## 技术与配置

| 部分 | 当前实现 |
| --- | --- |
| PDF 解析 | pypdf |
| 分块 | 按页切分，每段最多 1000 字符，同页相邻段落重叠 200 字符 |
| Embedding | Sentence Transformers：`all-MiniLM-L6-v2` |
| 向量库 | Chroma，本地目录 `chroma_db/` |
| 检索 | 余弦距离，返回最多 3 段 |
| 回答模型 | DeepSeek API：`deepseek-flash` |
| 密钥配置 | 项目根目录 `.env` 中的 `DEEPSEEK_API_KEY` |

Embedding 在本地运行，不使用 DeepSeek API。首次加载需要联网下载模型。生成回答需要访问 DeepSeek，并按账户规则计费；问题和检索出的原文片段会发送到该服务。

## 文件说明

### 当前主流程

| 文件 | 用途 |
| --- | --- |
| `pdf_pages.py` | 读取 PDF，保留文字、文件名和 PDF 页码 |
| `chunk_pages.py` | 按页分块，保留每段的来源信息 |
| `build_index.py` | 调用读取、分块函数，计算并保存文章向量 |
| `search_index.py` | 加载已有索引，检索资料并调用 DeepSeek 回答 |

运行 `build_index.py` 会自动调用前两个文件中的函数，不需要先逐个运行它们。

### 早期练习与旧版代码

| 文件 | 用途 |
| --- | --- |
| `read_pdf.py` | 最初的 PDF 读取练习 |
| `chunk_text.py` | 将全文拼接后分块的练习 |
| `embedding_test.py` | 句子向量与余弦相似度实验 |
| `test_llm.py` | DeepSeek 连接测试 |
| `retrieve.py` | 旧版完整 RAG，每次启动重新处理全文和计算文章向量 |
| `agent.py` | 未完成的工具选择实验，不属于当前问答入口 |

`agent.py` 的计算器直接使用 `eval()`，不应对不受信任的输入运行；当前基础 RAG 不依赖它。

## 安装与运行

以下命令在 Windows PowerShell 中、项目根目录下执行。当前本地运行环境为 Python 3.14.3；其他 Python 版本尚未在本项目中验证。

### 1. 准备虚拟环境

已有 `.venv` 且能运行项目时，跳过创建步骤。新环境可使用：

```powershell
py -3.14 -m venv .venv
```

安装当前主流程所需依赖。以下版本来自已运行环境；尚未另外验证全新环境安装：

```powershell
.\.venv\Scripts\python.exe -m pip install "pypdf==6.19.0" "sentence-transformers==6.0.1" "chromadb==1.0.20" "openai==3.14.1" "python-dotenv==1.2.3"
```

代码使用 OpenAI Python SDK 连接 DeepSeek 的兼容接口，不需要 OpenAI API Key。

### 2. 准备论文

将论文 PDF 放在项目根目录，文件名保持为：

```text
NIPS-2017-attention-is-all-you-need-Paper.pdf
```

获取原文：[Attention Is All You Need，NeurIPS 2017](https://papers.nips.cc/paper/7181-attention-is-all-you-need)。当前脚本仅处理这个文件，不会自动处理目录中的其他 PDF。

### 3. 配置 DeepSeek 密钥

在项目根目录创建本地文件 `.env`：

```dotenv
DEEPSEEK_API_KEY=在这里填写你自己的密钥
```

不要将真实密钥写入 Python 文件、README 或提交到 GitHub。需要提供配置示例时，可另建 `.env.example`，只写 `DEEPSEEK_API_KEY=`，不填真实值。

建议 `.gitignore` 至少包含以下内容；请检查并补齐，README 本身不会修改忽略规则：

```gitignore
.venv/
.env
.env.*
!.env.example
__pycache__/
chroma_db/
```

### 4. 建立索引

```powershell
.\.venv\Scripts\python.exe build_index.py
```

当前论文及分块设置下，已验证生成 43 条记录，保存到 `chroma_db/`。不需要手动调用保存接口。

固定编号配合 `upsert`，使相同论文、相同分块设置下的重复运行更新原记录，不累加重复项。但该脚本每次运行仍会重新计算全部文章向量，因此日常提问无需运行它。

### 5. 提问

```powershell
.\.venv\Scripts\python.exe search_index.py
```

看到输入提示后输入问题，例如：

```text
What is multi-head attention?
```

程序先显示检索到的原文和 PDF 页码，再显示 DeepSeek 的中文回答。当前每次启动只回答一个问题；换问题时重新运行 `search_index.py`。文章向量直接从磁盘加载，模型仍需要在每次进程启动时加载。

## 已完成的手工验证

以下为本地实际运行时观察到的结果，不代表所有问题都能可靠回答：

| 测试 | 观察结果 |
| --- | --- |
| 按页读取与分块 | 生成 43 段，第一段为 PDF 第 1 页、1000 字符 |
| 独立启动检索程序 | 从保存的数据库加载 43 条记录 |
| `What is multi-head attention?` | 检索到 PDF 第 4、5、2 页；回答解释机制、公式与参数，并标注引用 |
| `According to this paper, what were the training costs of GPT-4?` | 回答指出参考资料不足，没有给出费用数字 |

## 已知限制

- 页码指 PDF 文件中的页面顺序，从 1 开始，可能与文档印刷页码不同。
- 按字符切分可能截断句子或公式；PDF 提取也可能产生空格缺失、连字等问题。
- 当前向量模型主要面向英文文本，建议先使用英文问题检索该英文论文，回答可用中文。
- 检索固定返回最多 3 段，没有相关性阈值；有返回结果不代表资料包含答案。
- 提示词要求资料不足时说明，但不能保证所有情况都能正确拒答。引用标记由模型生成，需要对照输出原文人工核对。
- 更换 Embedding 模型后不能混用旧向量，即使向量维度相同。
- 修改论文或分块设置时，固定编号可能留下旧记录。当前版本不自动清理；应停止相关脚本，将 `chroma_db/` 改名备份后重新建立索引，避免新旧数据混杂。
- 当前没有对话记忆、连续提问循环、多文档管理或正式自动评测。

## 常见问题

**运行脚本后没有输出**：检查文件是否已保存，以及磁盘上的文件是否为空。

**提示找不到索引或数据库为空**：先成功运行 `build_index.py`，再运行 `search_index.py`。

**出现 HF Hub 未认证警告**：模型加载成功时，该警告不阻止当前使用。匿名请求可能受下载速率限制，不需要把 HF Token 写进代码。

**找不到 DeepSeek 密钥**：检查项目根目录的 `.env` 是否包含 `DEEPSEEK_API_KEY`。不要通过打印真实密钥排查。

**API 请求失败或超时**：检查网络、账户额度和密钥权限。当前设置请求超时 60 秒、不自动重试；解决原因后再手动运行。

## 学习来源与署名

- RAG 学习参考：[langchain-ai/rag-from-scratch](https://github.com/langchain-ai/rag-from-scratch)。配套基础 Notebook 实验保留在独立的 `my-rag-project` 项目中；本项目当前主流程直接使用 pypdf、Sentence Transformers、Chroma 和 DeepSeek SDK 接口实现。
- 论文：Ashish Vaswani 等，*Attention Is All You Need*，NeurIPS 2017。论文内容、图表及署名归原作者及相关权利人所有。
- Embedding 模型：[sentence-transformers/all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)。
- DeepSeek 接口：[官方文档](https://api-docs.deepseek.com/)。

参考或复制第三方代码时，应保留适用的许可证、版权声明和作者署名。本文不为第三方材料另行授予许可。
