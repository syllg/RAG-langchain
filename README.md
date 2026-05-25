# RAG Project

Local Retrieval-Augmented Generation project.

## Structure

```
rag-project/
├── src/              # Source code
├── data/             # Documents to index
├── models/           # Local LLM models (if any)
├── embeddings/       # Vector embeddings storage
└── tests/            # Test files
```

## Setup

```bash
cd rag-project
pip install -r requirements.txt
```

## Usage

```bash
python src/main.py
```

## Notes

- Data sensitif tetap di folder `data/` (local only)
- Embeddings disimpan di `embeddings/`
- Jangan commit credentials ke repo
