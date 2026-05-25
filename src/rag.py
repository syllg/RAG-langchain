#!/usr/bin/env python3
"""
RAG Project - Qdrant + OpenAI Implementation
"""

import os
from dotenv import load_dotenv
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from langchain.schema import Document
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate

# Load environment variables
load_dotenv()

# Config
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY", None)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "rag-docs")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

class RAGPipeline:
    def __init__(self):
        # Initialize OpenAI
        self.embeddings = OpenAIEmbeddings(
            model=EMBEDDING_MODEL,
            api_key=OPENAI_API_KEY
        )
        self.llm = ChatOpenAI(
            model=LLM_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=0.7
        )
        
        # Initialize Qdrant Client
        self.qdrant_client = QdrantClient(
            url=QDRANT_URL,
            api_key=QDRANT_API_KEY,
            prefer_grpc=False
        )
        
        # Initialize Vector Store
        self.vector_store = QdrantVectorStore(
            client=self.qdrant_client,
            collection_name=COLLECTION_NAME,
            embedding=self.embeddings
        )
        
        # Text Splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )
        
        # Setup retriever
        self.retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 3}
        )
        
        # Setup RAG chain
        self._setup_rag_chain()
    
    def _setup_rag_chain(self):
        """Setup RAG retrieval chain"""
        system_prompt = (
            "You are an assistant for question-answering tasks. "
            "Use the following pieces of retrieved context to answer "
            "the question. If you don't know the answer, say that you "
            "don't know. Use three sentences maximum and keep the "
            "answer concise.\n\n"
            "{context}"
        )
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}"),
        ])
        
        question_answer_chain = create_stuff_documents_chain(self.llm, prompt)
        self.rag_chain = create_retrieval_chain(self.retriever, question_answer_chain)
    
    def ingest_documents(self, documents: list[str], metadata: list[dict] = None):
        """Ingest documents into vector store"""
        # Split documents
        chunks = []
        for i, doc in enumerate(documents):
            splits = self.text_splitter.split_text(doc)
            for split in splits:
                meta = metadata[i] if metadata else {"source": f"doc_{i}"}
                chunks.append(Document(page_content=split, metadata=meta))
        
        # Add to vector store
        self.vector_store.add_documents(chunks)
        print(f"✅ Ingested {len(chunks)} chunks")
    
    def query(self, question: str) -> str:
        """Query the RAG system"""
        result = self.rag_chain.invoke({"input": question})
        return result["answer"]
    
    def search(self, query: str, k: int = 3):
        """Similarity search without LLM"""
        docs = self.vector_store.similarity_search(query, k=k)
        return docs


def main():
    """Example usage"""
    print("🚀 Initializing RAG Pipeline...")
    rag = RAGPipeline()
    
    # Example: Ingest documents
    docs = [
        "Python is a programming language. It is used for web development, data science, and automation.",
        "Machine learning is a subset of AI. It uses algorithms to learn from data."
    ]
    
    print("📚 Ingesting documents...")
    rag.ingest_documents(docs)
    
    # Example: Query
    print("\n❓ Query: What is Python used for?")
    answer = rag.query("What is Python used for?")
    print(f"💡 Answer: {answer}")
    
    print("\n✅ RAG Pipeline ready!")


if __name__ == "__main__":
    main()
