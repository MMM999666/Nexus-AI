import uuid
import requests
from typing import List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer


class Nexus:
    def __init__(self, path: str = "./nexus_qdrant", model: str = "qwen3.5:4b"):
        self.client = QdrantClient(path=path)
        self.embedder = SentenceTransformer("all-MiniLM-L6-v2")
        self.collection_name = "nexus_memory"
        self.model = model
        self.ollama_url = "http://localhost:11434/api/generate"

        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE),
            )

    def _embed(self, text: str) -> List[float]:
        return self.embedder.encode(text, normalize_embeddings=True).tolist()

    def _call_llm(self, prompt: str) -> str:
        """Lokale LLM-aanroep via Ollama."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }
        try:
            response = requests.post(self.ollama_url, json=payload, timeout=120)
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except Exception as e:
            return f"[LLM-fout: {e}]"

    def add_memory(self, prompt: str, verbeterd: str, score: float = 0.9) -> None:
        vector = self._embed(f"{prompt} {verbeterd}")
        point = PointStruct(
            id=str(uuid.uuid4()),
            vector=vector,
            payload={
                "prompt": prompt,
                "verbeterd": verbeterd,
                "score": float(score),
            },
        )
        self.client.upsert(collection_name=self.collection_name, points=[point])

    def search_memory(self, query: str, top_k: int = 3, min_score: float = 0.65) -> List[Dict[str, Any]]:
        vector = self._embed(query)
        results = self.client.search(
            collection_name=self.collection_name,
            query_vector=vector,
            limit=top_k,
            score_threshold=min_score,
        )
        return [hit.payload for hit in results]

    def generate(self, prompt: str) -> str:
        # 1. RAG
        memories = self.search_memory(prompt)
        context = "\n---\n".join(
            f"Eerder: {m.get('prompt','')}\nAntwoord: {m.get('verbeterd','')}"
            for m in memories
        ) or "Geen relevante herinneringen."

        # 2. Eerste antwoord
        eerste_prompt = f"""Gebruik onderstaande context alleen als die relevant is.

Context:
{context}

Vraag: {prompt}

Geef een duidelijk en nauwkeurig antwoord:"""
        eerste_antwoord = self._call_llm(eerste_prompt)

        # 3. Zelfkritiek
        kritiek_prompt = f"""Beoordeel het volgende antwoord kritisch en kort.
Zeg wat er goed is en wat beter kan.

Antwoord:
{eerste_antwoord}

Kritiek:"""
        kritiek = self._call_llm(kritiek_prompt)

        # 4. Verbeteren
        verbeter_prompt = f"""Verbeter het antwoord op basis van de kritiek.

Originele vraag: {prompt}
Eerste antwoord: {eerste_antwoord}
Kritiek: {kritiek}

Verbeterd antwoord:"""
        verbeterd = self._call_llm(verbeter_prompt)

        # 5. Opslaan
        self.add_memory(prompt, verbeterd, score=0.9)

        return verbeterd


if __name__ == "__main__":
    nexus = Nexus()

    print("=== Test 1 ===")
    print(nexus.generate("Hoe maak ik een sterk wachtwoord?"))
    print("\n=== Test 2 (met geheugen) ===")
    print(nexus.generate("Geef tips voor wachtwoordbeveiliging."))
