# RAG Project - Qdrant + OpenAI

Retrieval-Augmented Generation (RAG) using Qdrant vector database and OpenAI.

## Stack

- **Vector DB:** Qdrant
- **Embeddings:** OpenAI (text-embedding-3-small)
- **LLM:** OpenAI (gpt-4o-mini)
- **Framework:** LangChain

## Prerequisites

1. **OpenAI API Key** - https://platform.openai.com/api-keys
2. **Qdrant** - Local or Cloud
   - Local: `docker run -p 6333:6333 qdrant/qdrant`
   - Cloud: https://cloud.qdrant.io

## Setup

### 1. Clone & Install

```bash
git clone git@github.com:syllg/RAG-langchain.git
cd RAG-langchain
conda activate rag
pip install -r requirements.txt
```

### 2. Setup Environment

```bash
cp .env.example .env
```

Edit `.env` with your keys:

```env
OPENAI_API_KEY=sk-...
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=  # Leave empty for local
```

### 3. Run Qdrant (Local)

```bash
docker run -p 6333:6333 qdrant/qdrant
```

### 4. Run RAG

```bash
python src/rag.py
```

## Usage

```python
from src.rag import RAGPipeline

# Initialize
rag = RAGPipeline()

# Ingest documents
docs = ["Your document text here..."]
rag.ingest_documents(docs)

# Query
answer = rag.query("Your question?")
print(answer)
```

## Structure

```
rag-project/
├── src/
│   ├── rag.py          # Main RAG implementation
│   └── main.py         # Entry point
├── data/               # Documents to index
├── .env                # Environment variables (DO NOT COMMIT)
├── .env.example        # Example env file
├── requirements.txt
└── README.md
```

## Notes

- `.env` is gitignored - never commit secrets!
- Qdrant collections are persistent by default
- Embeddings cost: ~$0.02 per 1M tokens (text-embedding-3-small)

## Related

- [Qdrant Docs](https://qdrant.tech/documentation/)
- [LangChain Qdrant](https://python.langchain.com/docs/integrations/vectorstores/qdrant/)
- [OpenAI Embeddings](https://platform.openai.com/docs/guides/embeddings)
