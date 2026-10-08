from sentence_transformers import SentenceTransformer
from .config import EMBEDDING_MODEL, TOP_K
from .ingestion import _collection

_embedder = SentenceTransformer(EMBEDDING_MODEL)

def retrieve_chunks(question: str, top_k: int = TOP_K):
    if _collection.count() == 0:
        return []
    query_embedding = _embedder.encode([question], normalize_embeddings=True).tolist()
    result = _collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, _collection.count()),
        include=["documents", "metadatas", "distances"]
    )
    output = []
    for i, doc in enumerate(result["documents"][0]):
        distance = float(result["distances"][0][i])
        output.append({
            "text": doc,
            "source": result["metadatas"][0][i].get("source", "Unknown"),
            "page": result["metadatas"][0][i].get("page", 1),
            "chunk": result["metadatas"][0][i].get("chunk", 0),
            "distance": round(distance, 4),
            "similarity": round(max(0.0, 1.0 - distance), 4)
        })
    return output
