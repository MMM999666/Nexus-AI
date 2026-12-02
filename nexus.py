import uuid
import json
import requests
from pathlib import Path
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer


class Nexus:
    def __init__(
        self,
        path: str = "./nexus_qdrant",
        model: str = "qwen3.5:4b",
        verifier_model: Optional[str] = None,
        config_path: Optional[str] = None,
    ):
        self.client = QdrantClient(path=path)
        self.embedder = SentenceTransformer("all-MiniLM-L6-v2")
        self.collection_name = "nexus_memory"
        self.model = model
        self.verifier_model = verifier_model or model
        self.ollama_url = "http://localhost:11434/api/generate"
        self.memory_export_dir = Path("./memory_export")
        self.memory_export_dir.mkdir(exist_ok=True)

        if config_path and Path(config_path).exists():
            self._load_config(config_path)

        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE),
            )

    def _load_config(self, config_path: str) -> None:
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        self.model = cfg.get("model", self.model)
        self.verifier_model = cfg.get("verifier_model", self.verifier_model)

    def _embed(self, text: str) -> List[float]:
        return self.embedder.encode(text, normalize_embeddings=True).tolist()

    def _call_llm(self, prompt: str, model: Optional[str] = None) -> str:
        payload = {
            "model": model or self.model,
            "prompt": prompt,
            "stream": False,
        }
        try:
            response = requests.post(self.ollama_url, json=payload, timeout=180)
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

    def export_memory_to_markdown(self, filename: str = "nexus_memory.md") -> str:
        """Exporteer geheugen naar Markdown (Obsidian-vriendelijk)."""
        all_points = self.client.scroll(collection_name=self.collection_name, limit=1000)[0]
        lines = ["# Nexus Memory Export\n"]
        for point in all_points:
            payload = point.payload or {}
            lines.append(f"## {payload.get('prompt', 'Onbekende vraag')}\n")
            lines.append(f"{payload.get('verbeterd', '')}\n")
            lines.append(f"*Score: {payload.get('score', 'n/a')}*\n---\n")

        path = self.memory_export_dir / filename
        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def generate(self, prompt: str, max_iterations: int = 2) -> str:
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
        antwoord = self._call_llm(eerste_prompt)

        # 3. Verificatie-loop
        for _ in range(max_iterations):
            verify_prompt = f"""Controleer dit antwoord kritisch.
Is het correct, compleet en zonder fouten?
Antwoord alleen met: GOED of FOUT: <reden>

Antwoord:
{antwoord}"""
            verificatie = self._call_llm(verify_prompt, model=self.verifier_model)

            if verificatie.upper().startswith("GOED"):
                break

            improve_prompt = f"""Verbeter het antwoord op basis van de verificatie.

Vraag: {prompt}
Huidig antwoord: {antwoord}
Verificatie: {verificatie}

Verbeterd antwoord:"""
            antwoord = self._call_llm(improve_prompt)

        # 4. Opslaan
        self.add_memory(prompt, antwoord, score=0.9)
        return antwoord


if __name__ == "__main__":
    nexus = Nexus()

    print("=== Test 1 ===")
    print(nexus.generate("Hoe maak ik een sterk wachtwoord?"))
    print()

    print("=== Export geheugen ===")
    export_path = nexus.export_memory_to_markdown()
    print(f"Geëxporteerd naar: {export_path}")
