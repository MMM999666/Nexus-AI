import uuid
import json
import requests
import os
import math
import subprocess
import base64
from pathlib import Path
from typing import List, Dict, Any, Optional, Callable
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
        image_api_url: str = "http://127.0.0.1:7860/sdapi/v1/txt2img",
        comfy_url: str = "http://127.0.0.1:8188",
    ):
        self.client = QdrantClient(path=path)
        self.embedder = SentenceTransformer("all-MiniLM-L6-v2")
        self.collection_name = "nexus_memory"
        self.model = model
        self.verifier_model = verifier_model or model
        self.ollama_url = "http://localhost:11434/api/generate"
        self.image_api_url = image_api_url
        self.comfy_url = comfy_url.rstrip("/")
        self.memory_export_dir = Path("./memory_export")
        self.output_dir = Path("./outputs")
        self.memory_export_dir.mkdir(exist_ok=True)
        self.output_dir.mkdir(exist_ok=True)
        self.tools: Dict[str, Callable] = {}
        self.history: List[Dict[str, str]] = []

        self._register_builtin_tools()

        if config_path and Path(config_path).exists():
            self._load_config(config_path)

        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE),
            )

    def _register_builtin_tools(self) -> None:
        self.register_tool("calculator", self._tool_calculator)
        self.register_tool("read_file", self._tool_read_file)
        self.register_tool("write_file", self._tool_write_file)
        self.register_tool("list_dir", self._tool_list_dir)
        self.register_tool("system_info", self._tool_system_info)
        self.register_tool("tts", self._tool_tts)
        self.register_tool("generate_image", self._tool_generate_image)
        self.register_tool("comfy_generate", self._tool_comfy_generate)

    def _tool_calculator(self, expression: str) -> str:
        try:
            allowed = {"__builtins__": {}, "math": math, "abs": abs, "round": round}
            result = eval(expression, allowed)
            return str(result)
        except Exception as e:
            return f"Rekenfout: {e}"

    def _tool_read_file(self, path: str) -> str:
        try:
            return Path(path).read_text(encoding="utf-8")[:8000]
        except Exception as e:
            return f"Leesfout: {e}"

    def _tool_write_file(self, path: str, content: str) -> str:
        try:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            Path(path).write_text(content, encoding="utf-8")
            return f"Geschreven naar {path}"
        except Exception as e:
            return f"Schrijffout: {e}"

    def _tool_list_dir(self, path: str = ".") -> str:
        try:
            items = list(Path(path).iterdir())
            return "\n".join(str(i) for i in items[:50])
        except Exception as e:
            return f"Fout: {e}"

    def _tool_system_info(self) -> str:
        return f"Model: {self.model}\nWerkmap: {os.getcwd()}\nTools: {list(self.tools.keys())}"

    def _tool_tts(self, text: str, voice: str = "en_US-lessac-medium") -> str:
        try:
            out_file = self.output_dir / f"tts_{uuid.uuid4().hex[:8]}.wav"
            cmd = ["python", "-m", "piper", "-m", voice, "-f", str(out_file), "--", text]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            if result.returncode == 0:
                return f"Audio opgeslagen: {out_file}"
            return f"TTS-fout: {result.stderr}"
        except FileNotFoundError:
            return "Piper niet gevonden. Installeer met: pip install piper-tts"
        except Exception as e:
            return f"TTS-fout: {e}"

    def _tool_generate_image(self, prompt: str) -> str:
        try:
            payload = {"prompt": prompt, "steps": 20, "width": 512, "height": 512}
            response = requests.post(self.image_api_url, json=payload, timeout=120)
            if response.status_code == 200:
                data = response.json()
                if "images" in data and data["images"]:
                    img_data = base64.b64decode(data["images"][0])
                    out_file = self.output_dir / f"img_{uuid.uuid4().hex[:8]}.png"
                    out_file.write_bytes(img_data)
                    return f"Afbeelding opgeslagen: {out_file}"
            return f"Image API fout: {response.status_code}"
        except requests.exceptions.ConnectionError:
            return "Image API niet bereikbaar (poort 7860)."
        except Exception as e:
            return f"Image-fout: {e}"

    def _tool_comfy_generate(self, prompt: str, workflow_type: str = "image") -> str:
        """Genereer image of video via ComfyUI API (poort 8188)."""
        try:
            # Eenvoudige prompt queue (werkt met standaard ComfyUI API)
            payload = {
                "prompt": {
                    "3": {
                        "inputs": {"text": prompt, "clip": ["4", 1]},
                        "class_type": "CLIPTextEncode"
                    },
                    "4": {
                        "inputs": {"ckpt_name": "v1-5-pruned-emaonly.safetensors"},
                        "class_type": "CheckpointLoaderSimple"
                    },
                    "5": {
                        "inputs": {"width": 512, "height": 512, "batch_size": 1},
                        "class_type": "EmptyLatentImage"
                    },
                    "6": {
                        "inputs": {
                            "seed": 42,
                            "steps": 20,
                            "cfg": 8,
                            "sampler_name": "euler",
                            "scheduler": "normal",
                            "denoise": 1,
                            "model": ["4", 0],
                            "positive": ["3", 0],
                            "negative": ["3", 0],
                            "latent_image": ["5", 0]
                        },
                        "class_type": "KSampler"
                    },
                    "7": {
                        "inputs": {"samples": ["6", 0], "vae": ["4", 2]},
                        "class_type": "VAEDecode"
                    },
                    "8": {
                        "inputs": {"filename_prefix": "nexus", "images": ["7", 0]},
                        "class_type": "SaveImage"
                    }
                }
            }
            if workflow_type == "video":
                return "Video-workflow vereist een specifiek ComfyUI workflow JSON. Zie README."

            response = requests.post(f"{self.comfy_url}/prompt", json=payload, timeout=30)
            if response.status_code == 200:
                prompt_id = response.json().get("prompt_id")
                return f"ComfyUI taak gestart (ID: {prompt_id}). Check output map van ComfyUI."
            return f"ComfyUI fout: {response.status_code} - {response.text[:200]}"
        except requests.exceptions.ConnectionError:
            return "ComfyUI niet bereikbaar op poort 8188. Start ComfyUI eerst."
        except Exception as e:
            return f"ComfyUI-fout: {e}"

    def _load_config(self, config_path: str) -> None:
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            self.model = cfg.get("model", self.model)
            self.verifier_model = cfg.get("verifier_model", self.verifier_model)
            self.image_api_url = cfg.get("image_api_url", self.image_api_url)
            self.comfy_url = cfg.get("comfy_url", self.comfy_url)
        except Exception as e:
            print(f"Config laden mislukt: {e}")

    def register_tool(self, name: str, func: Callable) -> None:
        self.tools[name] = func

    def _embed(self, text: str) -> List[float]:
        return self.embedder.encode(text, normalize_embeddings=True).tolist()

    def _call_llm(self, prompt: str, model: Optional[str] = None) -> str:
        payload = {
            "model": model or self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.3},
        }
        try:
            response = requests.post(self.ollama_url, json=payload, timeout=180)
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except requests.exceptions.ConnectionError:
            return "[Fout: Ollama draait niet. Start Ollama eerst.]"
        except Exception as e:
            return f"[LLM-fout: {e}]"

    def add_memory(self, prompt: str, verbeterd: str, score: float = 0.9) -> None:
        try:
            vector = self._embed(f"{prompt} {verbeterd}")
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={"prompt": prompt, "verbeterd": verbeterd, "score": float(score)},
            )
            self.client.upsert(collection_name=self.collection_name, points=[point])
        except Exception as e:
            print(f"Geheugen opslaan mislukt: {e}")

    def search_memory(self, query: str, top_k: int = 3, min_score: float = 0.65) -> List[Dict[str, Any]]:
        try:
            vector = self._embed(query)
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=vector,
                limit=top_k,
                score_threshold=min_score,
            )
            return [hit.payload for hit in results]
        except Exception:
            return []

    def export_memory_to_markdown(self, filename: str = "nexus_memory.md") -> str:
        try:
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
        except Exception as e:
            return f"Export mislukt: {e}"

    def generate(self, prompt: str, max_iterations: int = 2, use_tools: bool = True) -> str:
        memories = self.search_memory(prompt)
        context = "\n---\n".join(
            f"Eerder: {m.get('prompt','')}\nAntwoord: {m.get('verbeterd','')}" for m in memories
        ) or "Geen relevante herinneringen."

        tool_info = ""
        if use_tools and self.tools:
            tool_info = "\n\nBeschikbare tools: " + ", ".join(self.tools.keys())
            tool_info += "\nGebruik tools door te antwoorden met: TOOL: naam(argumenten)"

        full_prompt = f"""Je bent Nexus, een lokale AI-assistent.

Context uit geheugen:
{context}
{tool_info}

Vraag: {prompt}

Antwoord duidelijk en nauwkeurig:"""

        antwoord = self._call_llm(full_prompt)

        if use_tools and antwoord.startswith("TOOL:"):
            try:
                tool_call = antwoord[5:].strip()
                if "(" in tool_call:
                    name, args = tool_call.split("(", 1)
                    name = name.strip()
                    args = args.rstrip(")")
                    if name in self.tools:
                        result = self.tools[name](args) if args else self.tools[name]()
                        antwoord = f"Tool resultaat ({name}): {result}\n\nVervolg: {self._call_llm(f'Gebruik dit resultaat om te antwoorden: {result}\n\nVraag: {prompt}')}"
            except Exception as e:
                antwoord += f"\n[Tool-fout: {e}]"

        for _ in range(max_iterations):
            if antwoord.startswith("["):
                break
            verify_prompt = f"Controleer dit antwoord. Antwoord alleen met GOED of FOUT: <reden>\n\n{antwoord}"
            verificatie = self._call_llm(verify_prompt, model=self.verifier_model)
            if verificatie.upper().startswith("GOED"):
                break
            antwoord = self._call_llm(f"Verbeter:\n{antwoord}\n\nKritiek: {verificatie}\n\nVerbeterd:")

        self.add_memory(prompt, antwoord)
        self.history.append({"role": "user", "content": prompt})
        self.history.append({"role": "assistant", "content": antwoord})
        return antwoord


if __name__ == "__main__":
    print("Nexus-AI gestart. Typ 'exit' om te stoppen.\n")
    nexus = Nexus()
    while True:
        try:
            user = input("Jij: ").strip()
            if user.lower() in ("exit", "quit", "stop"):
                break
            if not user:
                continue
            print("Nexus:", nexus.generate(user))
            print()
        except KeyboardInterrupt:
            break
    print("\nTot ziens.")
