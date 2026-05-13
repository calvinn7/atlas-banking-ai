"""RAG service — ChromaDB-backed FAQ search for banking policies."""

import json
from pathlib import Path
from typing import Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from config import settings

DATA_DIR = Path(__file__).parent.parent / "data"


class RAGService:
    """Manages a ChromaDB collection of banking FAQ entries."""

    _collection = None

    @classmethod
    def init(cls) -> None:
        """Initialise (or re-use) the ChromaDB collection and seed it with FAQ data."""
        if cls._collection is not None:
            return

        client = chromadb.PersistentClient(path=settings.CHROMA_DIR)
        cls._collection = client.get_or_create_collection(
            name="banking_faq",
            metadata={"hnsw:space": "cosine"},
        )

        # Seed the collection if empty
        if cls._collection.count() == 0:
            cls._seed()
        print(f"✅ ChromaDB banking_faq loaded — {cls._collection.count()} entries")

    @classmethod
    def _seed(cls) -> None:
        """Load FAQ JSON and upsert into the collection."""
        faq_path = DATA_DIR / "banking_faq.json"
        with open(faq_path, "r") as f:
            faqs = json.load(f)

        ids = [item["id"] for item in faqs]
        documents = [
            f"Question: {item['question']}\nAnswer: {item['answer']}"
            for item in faqs
        ]
        metadatas = [
            {"category": item["category"], "question": item["question"]}
            for item in faqs
        ]

        cls._collection.upsert(ids=ids, documents=documents, metadatas=metadatas)

    @classmethod
    def search(cls, query: str, limit: int = 3) -> list[dict]:
        """Semantic search over the banking FAQ collection."""
        if cls._collection is None:
            cls.init()

        results = cls._collection.query(
            query_texts=[query],
            n_results=limit,
            include=["documents", "metadatas", "distances"],
        )

        hits: list[dict] = []
        if results and results.get("ids"):
            for i, doc_id in enumerate(results["ids"][0]):
                hits.append(
                    {
                        "id": doc_id,
                        "content": results["documents"][0][i],
                        "category": results["metadatas"][0][i].get("category", ""),
                        "question": results["metadatas"][0][i].get("question", ""),
                        "relevance": round(1 - results["distances"][0][i], 3),
                    }
                )
        return hits
