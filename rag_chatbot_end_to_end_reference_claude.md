# Reference — End-to-End RAG Chatbot Pipeline with LangChain

Dokumen ini digunakan sebagai **reference / instruction document untuk Claude** agar dapat membantu membuat sistem **RAG Chatbot end-to-end pipeline dengan LangChain** yang production-ready.

Tujuan utama sistem adalah membangun chatbot berbasis **Retrieval-Augmented Generation (RAG)** menggunakan **FastAPI + LangChain + Qdrant + MongoDB + LLM Provider**.

LangChain digunakan untuk membantu proses:

* document loading
* text splitting
* embedding integration
* vector store integration
* retriever
* prompt template
* LLM chain orchestration
* conversation-aware retrieval

FastAPI tetap digunakan sebagai backend utama agar sistem tetap modular, scalable, dan mudah diintegrasikan dengan frontend atau service lain.

\---

## 1\. Objective

Bangun sistem RAG Chatbot end-to-end dengan LangChain yang memiliki kemampuan berikut:

* Upload dokumen dari user/admin.
* Parse dokumen dari PDF, DOCX, TXT, Markdown, CSV, atau format lain.
* Split dokumen menjadi chunk menggunakan LangChain text splitter.
* Membuat embedding dari setiap chunk.
* Menyimpan embedding ke Qdrant vector database.
* Menyimpan metadata dokumen dan histori chat ke MongoDB.
* Mengambil context relevan menggunakan LangChain retriever.
* Menghasilkan jawaban dengan LLM berbasis context dokumen.
* Menyediakan citation/source dari dokumen.
* Menyediakan chat history untuk percakapan multi-turn.
* Menyediakan logging untuk ingestion, retrieval, dan generation.
* Menyediakan endpoint monitoring untuk debugging kualitas RAG.
* Dapat dijalankan dengan Docker Compose.

\---

## 2\. Recommended Tech Stack

### Backend

* Python
* FastAPI
* Uvicorn
* Pydantic
* Async HTTP client: `httpx`

### RAG Framework

* LangChain
* LangChain Community
* LangChain Qdrant
* LangChain OpenAI 

### Vector Database

* Qdrant

### Metadata Database

* MongoDB

### LLM Provider

* OpenAI API

### Optional Tools

* Redis untuk background job queue
* Celery / RQ / Arq untuk async ingestion worker
* LangSmith untuk tracing LangChain
* Prometheus + Grafana untuk monitoring production
* Docker dan Docker Compose

\---

## 3\. High-Level Architecture

```text
User / Frontend
      |
      v
FastAPI Backend
      |
      |-- Document Upload API
      |-- Chat API
      |-- Session API
      |-- Monitoring API
      |
      v
Document Ingestion Pipeline
      |
      |-- File Validation
      |-- LangChain DocumentLoader
      |-- Text Cleaning
      |-- LangChain TextSplitter
      |-- Chunk Validation
      |-- LangChain Embeddings
      |-- LangChain Qdrant VectorStore
      |-- MongoDB Metadata Storage
      |
      v
Retrieval Pipeline
      |
      |-- User Query
      |-- Query Normalization
      |-- LangChain Retriever
      |-- Qdrant Similarity Search
      |-- Metadata Filtering
      |-- Optional Reranking
      |-- Context Selection
      |
      v
LLM Generation Pipeline
      |
      |-- LangChain PromptTemplate
      |-- Chat Model
      |-- Retrieval Chain
      |-- Answer Generation
      |-- Citation Mapping
      |-- Response Validation
      |
      v
MongoDB + Qdrant + Logs
```

\---

## 4\. Recommended Project Structure

Claude harus membuat project dengan struktur modular seperti berikut:

```text
rag-chatbot/
  app/
    main.py
    core/
      config.py
      logging.py
      security.py
      exceptions.py
    api/
      routes/
        document\_routes.py
        chat\_routes.py
        session\_routes.py
        monitoring\_routes.py
    schemas/
      document\_schema.py
      chat\_schema.py
      session\_schema.py
      monitoring\_schema.py
    services/
      ingestion\_service.py
      document\_loader\_service.py
      text\_splitter\_service.py
      embedding\_service.py
      vector\_store\_service.py
      retriever\_service.py
      prompt\_service.py
      llm\_service.py
      rag\_chain\_service.py
      chat\_service.py
      evaluation\_service.py
    repositories/
      document\_repository.py
      chunk\_repository.py
      chat\_repository.py
      retrieval\_log\_repository.py
    workers/
      ingestion\_worker.py
    utils/
      file\_utils.py
      text\_utils.py
      token\_utils.py
      citation\_utils.py
  tests/
    test\_ingestion.py
    test\_retrieval.py
    test\_chat.py
  docker-compose.yml
  Dockerfile
  requirements.txt
  .env.example
  README.md
```

Prinsip utama:

* Jangan taruh semua logic di `main.py`.
* Routes hanya mengatur request/response.
* Services berisi business logic.
* Repositories berisi akses database.
* LangChain logic dipisah ke service khusus agar mudah diganti/di-debug.

\---

## 5\. End-to-End Pipeline Overview

```text
1. User upload document
2. FastAPI menerima file
3. File divalidasi
4. Metadata dokumen disimpan ke MongoDB
5. LangChain DocumentLoader membaca isi dokumen
6. Text dibersihkan dan dinormalisasi
7. LangChain TextSplitter membuat chunk
8. Chunk divalidasi dan diberi metadata
9. Embedding dibuat dengan LangChain Embeddings
10. Chunk + embedding disimpan ke Qdrant
11. Status dokumen di MongoDB diubah menjadi indexed
12. User mengirim pertanyaan
13. LangChain Retriever mengambil chunk relevan dari Qdrant
14. Context dimasukkan ke PromptTemplate
15. LLM menghasilkan jawaban
16. Jawaban + citation + retrieval log disimpan
17. Response dikirim ke user
```

\---

## 6\. Document Ingestion Pipeline with LangChain

### Step 1 — Upload Document

Endpoint:

```text
POST /documents/upload
```

Request:

```text
multipart/form-data
file: PDF/DOCX/TXT/MD/CSV
user\_id: string
workspace\_id: optional string
```

Metadata yang disimpan ke MongoDB:

```json
{
  "document\_id": "doc\_001",
  "filename": "company\_policy.pdf",
  "file\_type": "pdf",
  "file\_size": 123456,
  "uploaded\_by": "user\_001",
  "workspace\_id": "workspace\_001",
  "status": "uploaded",
  "created\_at": "2026-05-26T00:00:00Z",
  "updated\_at": "2026-05-26T00:00:00Z"
}
```

Status dokumen:

```text
uploaded -> processing -> indexed -> failed
```

\---

### Step 2 — File Validation

Validasi:

* Format file didukung.
* Ukuran file tidak melebihi limit.
* File tidak kosong.
* File tidak corrupt.
* File tidak duplikat berdasarkan hash.

Error code:

* INVALID\_FILE\_TYPE
* FILE\_TOO\_LARGE
* EMPTY\_FILE
* DUPLICATE\_DOCUMENT
* DOCUMENT\_VALIDATION\_FAILED

\---

### Step 3 — LangChain Document Loader

Gunakan loader sesuai tipe file.

Contoh mapping:

```text
PDF  -> PyPDFLoader / PyMuPDFLoader
DOCX -> Docx2txtLoader
TXT  -> TextLoader
MD   -> UnstructuredMarkdownLoader / TextLoader
CSV  -> CSVLoader
HTML -> BSHTMLLoader / UnstructuredHTMLLoader
```

Contoh service:

```python
from langchain\_community.document\_loaders import PyPDFLoader, TextLoader, CSVLoader, Docx2txtLoader

class DocumentLoaderService:
    def load(self, file\_path: str, file\_type: str):
        if file\_type == "pdf":
            loader = PyPDFLoader(file\_path)
        elif file\_type == "docx":
            loader = Docx2txtLoader(file\_path)
        elif file\_type == "txt":
            loader = TextLoader(file\_path, encoding="utf-8")
        elif file\_type == "csv":
            loader = CSVLoader(file\_path)
        else:
            raise ValueError("Unsupported file type")

        return loader.load()
```

Output dari LangChain loader berupa list `Document`:

```python
Document(
    page\_content="text content...",
    metadata={"source": "file.pdf", "page": 1}
)
```

\---

### Step 4 — Text Cleaning

Sebelum split, lakukan cleaning ringan.

Cleaning yang disarankan:

* Normalize whitespace.
* Remove repeated header/footer jika memungkinkan.
* Remove karakter rusak.
* Preserve heading, bullet, table label, dan page number.

Jangan terlalu agresif karena bisa menghilangkan konteks penting.

\---

### Step 5 — LangChain Text Splitter

Gunakan `RecursiveCharacterTextSplitter` sebagai default.

Rekomendasi awal:

```text
chunk\_size: 800–1200 characters atau 500–1000 tokens
chunk\_overlap: 100–200 characters/tokens
```

Contoh:

```python
from langchain\_text\_splitters import RecursiveCharacterTextSplitter

class TextSplitterService:
    def \_\_init\_\_(self):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk\_size=1000,
            chunk\_overlap=150,
            separators=\["\\n\\n", "\\n", ". ", " ", ""]
        )

    def split(self, documents):
        return self.splitter.split\_documents(documents)
```

Setiap chunk harus punya metadata tambahan:

```python
chunk.metadata.update({
    "document\_id": document\_id,
    "user\_id": user\_id,
    "workspace\_id": workspace\_id,
    "filename": filename,
    "chunk\_index": index,
})
```

\---

### Step 6 — Chunk Validation

Validasi chunk sebelum embedding:

* `page\_content` tidak kosong.
* Panjang chunk tidak terlalu pendek.
* Panjang chunk tidak terlalu panjang.
* Metadata wajib tersedia.
* Tidak terlalu banyak chunk duplikat.

Contoh metadata wajib:

```text
document\_id
user\_id
workspace\_id
filename
chunk\_index
source
page
```

\---

### Step 7 — LangChain Embeddings

Embedding model bisa diganti sesuai provider.

OpenAI example:

```python
from langchain\_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small"
)
```

Google Gemini example:

```python
from langchain\_google\_genai import GoogleGenerativeAIEmbeddings

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/text-embedding-004"
)
```

Local Sentence Transformer example:

```python
from langchain\_huggingface import HuggingFaceEmbeddings

embeddings = HuggingFaceEmbeddings(
    model\_name="sentence-transformers/all-MiniLM-L6-v2"
)
```

Important:

* Gunakan embedding model yang sama untuk indexing dan query.
* Pastikan dimension sesuai dengan Qdrant collection.
* Gunakan batching untuk dokumen besar.
* Tambahkan retry handling jika pakai API provider.

\---

### Step 8 — Qdrant Vector Store with LangChain

Gunakan Qdrant sebagai vector database.

Contoh setup:

```python
from langchain\_qdrant import QdrantVectorStore
from qdrant\_client import QdrantClient

client = QdrantClient(
    url=settings.QDRANT\_URL,
    api\_key=settings.QDRANT\_API\_KEY
)

vector\_store = QdrantVectorStore(
    client=client,
    collection\_name=settings.QDRANT\_COLLECTION\_NAME,
    embedding=embeddings
)
```

Index documents:

```python
vector\_store.add\_documents(chunks)
```

Collection:

```text
collection\_name: rag\_documents
metric: cosine
vector\_size: sesuai embedding model
```

Payload metadata yang harus masuk Qdrant:

```json
{
  "document\_id": "doc\_001",
  "user\_id": "user\_001",
  "workspace\_id": "workspace\_001",
  "filename": "company\_policy.pdf",
  "page": 3,
  "chunk\_index": 12,
  "source": "company\_policy.pdf"
}
```

\---

## 7\. Retrieval Pipeline with LangChain

### Step 1 — Receive User Query

Endpoint:

```text
POST /chat
```

Request body:

```json
{
  "user\_id": "user\_001",
  "workspace\_id": "workspace\_001",
  "session\_id": "session\_001",
  "query": "Apa isi kebijakan refund?",
  "document\_ids": \["doc\_001"]
}
```

\---

### Step 2 — Create Retriever

Gunakan Qdrant vector store sebagai retriever.

```python
retriever = vector\_store.as\_retriever(
    search\_type="similarity",
    search\_kwargs={
        "k": 5,
        "filter": {
            "must": \[
                {"key": "user\_id", "match": {"value": user\_id}},
                {"key": "workspace\_id", "match": {"value": workspace\_id}}
            ]
        }
    }
)
```

Untuk MMR:

```python
retriever = vector\_store.as\_retriever(
    search\_type="mmr",
    search\_kwargs={
        "k": 6,
        "fetch\_k": 20,
        "lambda\_mult": 0.5
    }
)
```

Rekomendasi awal:

```text
similarity top\_k: 5–10
MMR fetch\_k: 20
score\_threshold: 0.3–0.5, tergantung embedding model
```

\---

### Step 3 — Metadata Filtering

Filtering wajib untuk production agar data user tidak bocor.

Filter minimal:

* user\_id
* workspace\_id
* document\_id jika user memilih dokumen tertentu

Filtering ini penting untuk:

* Multi-user isolation
* Multi-tenant isolation
* Retrieval hanya dari dokumen yang relevan

\---

### Step 4 — Optional Reranking

Jika retrieval masih noisy, tambahkan reranking.

Pilihan:

* Cohere Rerank
* Cross encoder reranker
* LLM-based reranking
* Hybrid search: vector + keyword
* MMR untuk mengurangi context duplikat

Claude boleh membuat reranker sebagai service terpisah:

```text
reranker\_service.py
```

\---

## 8\. RAG Chain with LangChain

Gunakan LangChain Expression Language atau chain modular.

### Basic Prompt Template

```python
from langchain\_core.prompts import ChatPromptTemplate

prompt = ChatPromptTemplate.from\_template("""
Kamu adalah chatbot berbasis dokumen.
Jawab pertanyaan user hanya berdasarkan context yang diberikan.
Jika informasi tidak tersedia di context, katakan bahwa informasi tersebut tidak ditemukan dalam dokumen.
Jangan mengarang jawaban.
Sertakan sumber dokumen atau halaman jika tersedia.

Context:
{context}

Pertanyaan:
{question}

Jawaban:
""")
```

\---

### Basic RAG Chain

```python
from langchain\_core.output\_parsers import StrOutputParser
from langchain\_core.runnables import RunnablePassthrough

rag\_chain = (
    {
        "context": retriever,
        "question": RunnablePassthrough()
    }
    | prompt
    | llm
    | StrOutputParser()
)

answer = rag\_chain.invoke(user\_query)
```

\---

### RAG Chain with Retrieved Documents

Untuk citation, jangan hanya ambil final answer. Simpan juga retrieved documents.

```python
retrieved\_docs = retriever.invoke(user\_query)
context\_text = format\_documents(retrieved\_docs)
answer = llm\_chain.invoke({
    "context": context\_text,
    "question": user\_query
})
```

Output response:

```json
{
  "answer": "Jawaban berdasarkan dokumen...",
  "sources": \[
    {
      "document\_id": "doc\_001",
      "filename": "company\_policy.pdf",
      "page": 3,
      "chunk\_index": 12
    }
  ]
}
```

\---

## 9\. Conversation-Aware RAG

Untuk multi-turn chat, gunakan history-aware retriever.

Tujuan:

* Query lanjutan seperti “kalau yang tadi bagaimana?” bisa dipahami.
* Sistem bisa melakukan query rewrite berdasarkan chat history.

Contoh flow:

```text
chat\_history + user\_query
      |
      v
query reformulation
      |
      v
retriever
      |
      v
context + original question
      |
      v
LLM answer
```

Prompt reformulation:

```python
contextualize\_q\_prompt = ChatPromptTemplate.from\_messages(\[
    ("system", "Given a chat history and the latest user question, rewrite the question into a standalone question. Do not answer it."),
    ("placeholder", "{chat\_history}"),
    ("human", "{input}"),
])
```

Gunakan `create\_history\_aware\_retriever` dan `create\_retrieval\_chain` jika cocok dengan versi LangChain yang digunakan.

\---

## 10\. LLM Service

LLM provider harus dibuat configurable.

OpenAI example:

```python
from langchain\_openai import ChatOpenAI

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.2
)
```

Important:

* Temperature rendah untuk RAG.
* Tambahkan timeout dan retry.
* Provider harus bisa diganti lewat environment variable.
* Jangan hardcode API key.

\---

## 11\. API Endpoints

### Document API

```text
POST /documents/upload
GET /documents
GET /documents/{document\_id}
DELETE /documents/{document\_id}
POST /documents/{document\_id}/reindex
GET /documents/{document\_id}/chunks
```

### Chat API

```text
POST /chat
GET /chat/sessions
POST /chat/sessions
GET /chat/sessions/{session\_id}
DELETE /chat/sessions/{session\_id}
```

### Monitoring API

```text
GET /monitoring/health
GET /monitoring/ingestion-status
GET /monitoring/retrieval-logs
GET /monitoring/chat-quality
GET /monitoring/vector-store-stats
```

\---

## 12\. MongoDB Collections

### documents

```json
{
  "document\_id": "doc\_001",
  "filename": "company\_policy.pdf",
  "file\_type": "pdf",
  "uploaded\_by": "user\_001",
  "workspace\_id": "workspace\_001",
  "status": "indexed",
  "chunk\_count": 120,
  "created\_at": "2026-05-26T00:00:00Z",
  "updated\_at": "2026-05-26T00:00:00Z"
}
```

### chunks

```json
{
  "chunk\_id": "chunk\_001",
  "document\_id": "doc\_001",
  "chunk\_index": 1,
  "page": 3,
  "text\_preview": "short preview...",
  "token\_count": 650,
  "qdrant\_point\_id": "point\_001"
}
```

### chat\_sessions

```json
{
  "session\_id": "session\_001",
  "user\_id": "user\_001",
  "workspace\_id": "workspace\_001",
  "title": "Question about company policy",
  "created\_at": "2026-05-26T00:00:00Z"
}
```

### chat\_messages

```json
{
  "message\_id": "msg\_001",
  "session\_id": "session\_001",
  "role": "user",
  "content": "Apa isi kebijakan refund?",
  "sources": \[],
  "created\_at": "2026-05-26T00:00:00Z"
}
```

### retrieval\_logs

```json
{
  "query": "Apa isi kebijakan refund?",
  "rewritten\_query": "Apa kebijakan refund dalam dokumen company policy?",
  "retrieved\_chunks": \[
    {
      "chunk\_id": "chunk\_001",
      "document\_id": "doc\_001",
      "filename": "company\_policy.pdf",
      "page": 3,
      "score": 0.82
    }
  ],
  "selected\_context\_count": 5,
  "llm\_model": "gpt-4o-mini",
  "latency\_ms": 1200,
  "created\_at": "2026-05-26T00:00:00Z"
}
```

\---

## 13\. Environment Variables

```env
APP\_ENV=development
APP\_NAME=rag-chatbot

MONGODB\_URI=mongodb://mongo:27017
MONGODB\_DB=rag\_chatbot

QDRANT\_URL=http://qdrant:6333
QDRANT\_API\_KEY=
QDRANT\_COLLECTION\_NAME=rag\_documents

LLM\_PROVIDER=openai
OPENAI\_API\_KEY=
ANTHROPIC\_API\_KEY=
GOOGLE\_API\_KEY=

CHAT\_MODEL=gpt-4o-mini
EMBEDDING\_PROVIDER=openai
EMBEDDING\_MODEL=text-embedding-3-small

CHUNK\_SIZE=1000
CHUNK\_OVERLAP=150
RETRIEVAL\_TOP\_K=5

LANGCHAIN\_TRACING\_V2=false
LANGCHAIN\_API\_KEY=
LANGCHAIN\_PROJECT=rag-chatbot
```

\---

## 14\. Docker Compose Requirement

Services minimal:

```text
api
mongo
qdrant
```

Optional:

```text
redis
worker
prometheus
grafana
```

Claude harus membuat `docker-compose.yml` minimal seperti:

```yaml
services:
  api:
    build: .
    ports:
      - "8000:8000"
    env\_file:
      - .env
    depends\_on:
      - mongo
      - qdrant

  mongo:
    image: mongo:7
    ports:
      - "27017:27017"
    volumes:
      - mongo\_data:/data/db

  qdrant:
    image: qdrant/qdrant:latest
    ports:
      - "6333:6333"
      - "6334:6334"
    volumes:
      - qdrant\_data:/qdrant/storage

volumes:
  mongo\_data:
  qdrant\_data:
```

\---

## 15\. Error Handling

Gunakan error response yang konsisten.

```json
{
  "error": true,
  "message": "Document processing failed.",
  "detail\_code": "DOCUMENT\_PARSING\_FAILED"
}
```

Kategori error:

* INVALID\_FILE\_TYPE
* FILE\_TOO\_LARGE
* DOCUMENT\_PARSING\_FAILED
* TEXT\_SPLITTING\_FAILED
* EMBEDDING\_FAILED
* VECTOR\_INDEXING\_FAILED
* RETRIEVAL\_FAILED
* LLM\_GENERATION\_FAILED
* SESSION\_NOT\_FOUND
* UNAUTHORIZED\_ACCESS

\---

## 16\. Logging and Monitoring

Wajib log setiap step penting:

### Ingestion Logs

* document uploaded
* parsing started/finished
* chunking started/finished
* embedding started/finished
* indexing started/finished
* failed reason

### Retrieval Logs

* original query
* rewritten query jika ada
* retrieved chunk ids
* scores
* selected context
* retrieval latency

### LLM Logs

* model used
* prompt token estimate
* completion token estimate
* response latency
* error jika gagal

Metrik penting:

* ingestion success rate
* average chunk per document
* retrieval latency
* LLM latency
* end-to-end response latency
* top-k similarity score
* no-answer rate
* hallucination report dari user feedback

\---

## 17\. RAG Quality Debugging Checklist

Jika jawaban chatbot buruk, Claude harus debug dengan urutan berikut:

### 1\. Document Status

* Apakah dokumen sudah indexed?
* Apakah dokumen yang benar digunakan?
* Apakah user/workspace filter benar?

### 2\. Parsing Quality

* Apakah text berhasil diekstrak?
* Apakah ada halaman kosong?
* Apakah tabel rusak?
* Apakah file scan butuh OCR?

### 3\. Chunking Quality

* Apakah chunk terlalu pendek?
* Apakah chunk terlalu panjang?
* Apakah chunk kehilangan heading?
* Apakah metadata page/source tersedia?

### 4\. Embedding Quality

* Apakah embedding model konsisten?
* Apakah dimension cocok dengan Qdrant?
* Apakah semua chunk berhasil di-index?

### 5\. Retrieval Quality

* Apakah top-k chunk relevan?
* Apakah score threshold terlalu rendah?
* Apakah filter terlalu sempit?
* Apakah perlu MMR, hybrid search, atau reranking?

### 6\. Prompt Quality

* Apakah prompt memaksa jawaban berdasarkan context?
* Apakah fallback no-answer tersedia?
* Apakah citation diminta?

### 7\. LLM Output

* Apakah LLM menjawab di luar context?
* Apakah jawaban terlalu yakin?
* Apakah perlu response validation?

\---

## 18\. Production Requirements

Sistem harus memiliki:

* Authentication.
* Authorization.
* Multi-user isolation.
* Workspace / tenant isolation.
* File size limit.
* Async ingestion untuk dokumen besar.
* Timeout handling.
* Retry handling untuk embedding dan LLM.
* Structured logging.
* Health check endpoint.
* Dockerized deployment.
* Environment variable configuration.
* Safe secret management.
* Rate limiting untuk chat endpoint.
* Clear error response.
* Retrieval logs untuk debugging.

\---

## 19\. Security Considerations

* Jangan expose API key di frontend.
* Jangan hardcode secret.
* Sanitasi file upload.
* Batasi file size.
* Validasi MIME type.
* Jangan jalankan file user sebagai script.
* Filter retrieval berdasarkan user\_id/workspace\_id.
* Jangan mencampur dokumen antar user.
* Jangan simpan data sensitif secara berlebihan di logs.

\---

## 20\. Suggested Development Phases

### Phase 1 — MVP LangChain RAG

* FastAPI setup
* Upload document
* LangChain loader
* LangChain text splitter
* Embedding
* Qdrant indexing
* Basic chat endpoint
* Basic retriever
* Basic prompt + LLM response

### Phase 2 — Better Retrieval

* Citation support
* Metadata filtering
* Retrieval logs
* MMR retriever
* Score tuning
* No-answer fallback

### Phase 3 — Conversation RAG

* Chat session
* Chat history storage
* History-aware retriever
* Query reformulation
* Multi-turn answer generation

### Phase 4 — Production Readiness

* Auth
* Async worker
* Docker Compose
* Monitoring endpoints
* Structured logging
* Rate limiting
* Error handling improvement

### Phase 5 — Advanced RAG

* Hybrid search
* Reranking
* Evaluation dataset
* User feedback loop
* LangSmith tracing
* Admin dashboard

\---

## 21\. Claude Instruction

Saat membantu membuat sistem ini, Claude harus mengikuti aturan berikut:

1. Gunakan LangChain untuk RAG orchestration, bukan semua logic manual.
2. Tetap gunakan FastAPI sebagai backend utama.
3. Tetap pisahkan routes, services, repositories, schemas, dan utils.
4. Jangan membuat satu file besar berisi seluruh aplikasi.
5. Gunakan Qdrant sebagai vector store.
6. Gunakan MongoDB untuk metadata, chat history, dan retrieval logs.
7. Buat provider LLM dan embedding configurable lewat `.env`.
8. Gunakan metadata filtering untuk user/workspace isolation.
9. Simpan retrieved documents agar citation bisa dibuat.
10. Tambahkan logging di setiap step ingestion dan retrieval.
11. Tambahkan fallback jika jawaban tidak ditemukan di context.
12. Hindari hallucination dengan prompt yang ketat.
13. Buat kode yang siap production, bukan hanya demo notebook.

\---

## 22\. Expected Deliverables from Claude

Claude harus membantu menghasilkan:

* Project folder structure.
* FastAPI application.
* Document upload endpoint.
* LangChain document loader service.
* LangChain text splitter service.
* Embedding service.
* Qdrant vector store service.
* MongoDB repository layer.
* LangChain retriever service.
* RAG chain service.
* Chat session service.
* Prompt template.
* Retrieval logging.
* Dockerfile.
* Docker Compose.
* `.env.example`.
* README setup guide.
* Basic tests.
* Debugging checklist.

\---

## 23\. Acceptance Criteria

Sistem dianggap berhasil jika:

* User dapat upload dokumen.
* Dokumen berhasil diproses menggunakan LangChain loader.
* Dokumen berhasil di-split menjadi chunk.
* Chunk berhasil di-embedding.
* Embedding berhasil disimpan ke Qdrant.
* Metadata dokumen tersimpan di MongoDB.
* User dapat bertanya melalui chat endpoint.
* Retriever mengambil chunk relevan dari Qdrant.
* LLM menjawab berdasarkan context dokumen.
* Jawaban menyertakan source/citation.
* Jika informasi tidak tersedia, sistem tidak mengarang jawaban.
* Chat history tersimpan.
* Retrieval logs tersedia untuk debugging.
* Sistem dapat dijalankan dengan Docker Compose.

\---

## 24\. Important Notes

LangChain membantu mempercepat development, tetapi kualitas RAG tetap bergantung pada:

1. Kualitas parsing dokumen.
2. Kualitas chunking.
3. Kualitas metadata.
4. Kualitas retrieval.
5. Kualitas prompt.
6. Kualitas evaluation dan monitoring.

Jangan hanya fokus pada LLM. Jika retrieved context salah, jawaban chatbot tetap akan salah walaupun menggunakan model LLM yang bagus.

Untuk production, hindari membuat sistem yang hanya menggunakan `RetrievalQA` sederhana tanpa logging, citation, metadata filtering, dan debugging visibility.

