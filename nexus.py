import uuid
import json
import requests
import os
import math
import subprocess
import base64
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional, Callable
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from chip_tools import ChipTools


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler("nexus.log"), logging.StreamHandler()]
)
logger = logging.getLogger("Nexus")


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
        self.workflows_dir = Path("./workflows")
        self.knowledge_dir = Path("./knowledge")
        # ChipTools krijgt de LLM-functie voor echte Verilog-generatie
        self.chip = ChipTools(llm_call=self._call_llm)
        for d in [self.memory_export_dir, self.output_dir, self.workflows_dir, self.knowledge_dir]:
            d.mkdir(exist_ok=True)
        self.tools: Dict[str, Callable] = {}
        self.history: List[Dict[str, str]] = []
        self.error_count = 0
        self.success_count = 0

        self._register_builtin_tools()

        if config_path and Path(config_path).exists():
            self._load_config(config_path)

        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE),
            )
        logger.info("Nexus geïnitialiseerd (met LLM-gestuurde ChipTools)")

    def _register_builtin_tools(self) -> None:
        self.register_tool("calculator", self._tool_calculator)
        self.register_tool("read_file", self._tool_read_file)
        self.register_tool("write_file", self._tool_write_file)
        self.register_tool("list_dir", self._tool_list_dir)
        self.register_tool("system_info", self._tool_system_info)
        self.register_tool("tts", self._tool_tts)
        self.register_tool("generate_image", self._tool_generate_image)
        self.register_tool("comfy_generate", self._tool_comfy_generate)
        self.register_tool("health_check", self._tool_health_check)
        self.register_tool("review_performance", self._tool_review_performance)
        self.register_tool("ingest_knowledge", self._tool_ingest_knowledge)
        # Chip design tools
        self.register_tool("generate_verilog", self._tool_generate_verilog)
        self.register_tool("yosys_synth", self._tool_yosys_synth)
        self.register_tool("iverilog_sim", self._tool_iverilog_sim)
        self.register_tool("chip_status", self._tool_chip_status)
        self.register_tool("chip_example_flow", self._tool_chip_example_flow)
        self.register_tool("openlane_flow", self._tool_openlane_flow)

    def _tool_calculator(self, expression: str) -> str:
        try:
            allowed = {"__builtins__": {}, "math": math, "abs": abs, "round": round}
            return str(eval(expression, allowed))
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
            return "\n".join(str(i) for i in Path(path).iterdir()[:50])
        except Exception as e:
            return f"Fout: {e}"

    def _tool_system_info(self) -> str:
        return (
            f"Model: {self.model}\nWerkmap: {os.getcwd()}\n"
            f"Tools: {list(self.tools.keys())}\n"
            f"Success: {self.success_count} | Errors: {self.error_count}"
        )

    def _tool_tts(self, text: str, voice: str = "en_US-lessac-medium") -> str:
        try:
            out_file = self.output_dir / f"tts_{uuid.uuid4().hex[:8]}.wav"
            result = subprocess.run(
                ["python", "-m", "piper", "-m", voice, "-f", str(out_file), "--", text],
                capture_output=True, text=True, timeout=60
            )
            return f"Audio opgeslagen: {out_file}" if result.returncode == 0 else f"TTS-fout: {result.stderr}"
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

    def _tool_comfy_generate(self, prompt: str, workflow: str = "default_image") -> str:
        try:
            workflow_path = self.workflows_dir / f"{workflow}.json"
            if workflow_path.exists():
                with open(workflow_path, "r", encoding="utf-8") as f:
                    payload = {"prompt": json.load(f)}
            else:
                payload = {
                    "prompt": {
                        "3": {"inputs": {"text": prompt, "clip": ["4", 1]}, "class_type": "CLIPTextEncode"},
                        "4": {"inputs": {"ckpt_name": "v1-5-pruned-emaonly.safetensors"}, "class_type": "CheckpointLoaderSimple"},
                        "5": {"inputs": {"width": 512, "height": 512, "batch_size": 1}, "class_type": "EmptyLatentImage"},
                        "6": {
                            "inputs": {
                                "seed": 42, "steps": 20, "cfg": 8, "sampler_name": "euler",
                                "scheduler": "normal", "denoise": 1,
                                "model": ["4", 0], "positive": ["3", 0], "negative": ["3", 0], "latent_image": ["5", 0]
                            },
                            "class_type": "KSampler"
                        },
                        "7": {"inputs": {"samples": ["6", 0], "vae": ["4", 2]}, "class_type": "VAEDecode"},
                        "8": {"inputs": {"filename_prefix": "nexus", "images": ["7", 0]}, "class_type": "SaveImage"}
                    }
                }
            response = requests.post(f"{self.comfy_url}/prompt", json=payload, timeout=30)
            if response.status_code == 200:
                return f"ComfyUI taak gestart (ID: {response.json().get('prompt_id')}, workflow: {workflow})."
            return f"ComfyUI fout: {response.status_code}"
        except requests.exceptions.ConnectionError:
            return "ComfyUI niet bereikbaar op poort 8188."
        except Exception as e:
            return f"ComfyUI-fout: {e}"

    def _tool_health_check(self) -> str:
        checks = []
        try:
            r = requests.get("http://localhost:11434/api/tags", timeout=5)
            checks.append("Ollama: OK" if r.status_code == 200 else "Ollama: fout")
        except Exception:
            checks.append("Ollama: niet bereikbaar")
        try:
            r = requests.get(f"{self.comfy_url}/system_stats", timeout=5)
            checks.append("ComfyUI: OK" if r.status_code == 200 else "ComfyUI: fout")
        except Exception:
            checks.append("ComfyUI: niet bereikbaar")
        return "\n".join(checks)

    def _tool_review_performance(self) -> str:
        return (
            f"Succesvolle antwoorden: {self.success_count}\n"
            f"Fouten: {self.error_count}\n"
            f"Geschiedenis lengte: {len(self.history)}"
        )

    def _tool_ingest_knowledge(self, path: str = "./knowledge") -> str:
        count = 0
        try:
            for file in Path(path).rglob("*.txt"):
                text = file.read_text(encoding="utf-8")[:4000]
                self.add_memory(f"Kennis uit {file.name}", text, score=0.8)
                count += 1
            return f"{count} kennisbestanden toegevoegd aan geheugen."
        except Exception as e:
            return f"Ingest-fout: {e}"

    # --- Chip design tools ---
    def _tool_generate_verilog(self, description: str) -> str:
        return self.chip.generate_verilog(description)

    def _tool_yosys_synth(self, verilog_file: str) -> str:
        return self.chip.yosys_synth(verilog_file)

    def _tool_iverilog_sim(self, files: str) -> str:
        parts = [p.strip() for p in files.split(",") if p.strip()]
        if not parts:
            return "Geef verilog_file[,tb_file]"
        return self.chip.iverilog_sim(parts[0], parts[1] if len(parts) > 1 else None)

    def _tool_chip_status(self) -> str:
        return self.chip.openlane_status()

    def _tool_chip_example_flow(self, description: str) -> str:
        return self.chip.example_flow(description)

    def _tool_openlane_flow(self, design: str = "top") -> str:
        return self.chip.openlane_flow(design)

    def _load_config(self, config_path: str) -> None:
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            self.model = cfg.get("model", self.model)
            self.verifier_model = cfg.get("verifier_model", self.verifier_model)
            self.image_api_url = cfg.get("image_api_url", self.image_api_url)
            self.comfy_url = cfg.get("comfy_url", self.comfy_url)
        except Exception as e:
            logger.error(f"Config laden mislukt: {e}")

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
            self.error_count += 1
            return "[Fout: Ollama draait niet.]"
        except Exception as e:
            self.error_count += 1
            return f"[LLM-fout: {e}]"

    def add_memory(self, prompt: str, verbeterd: str, score: float = 0.9) -> None:
        try:
            vector = self._embed(f"{prompt} {verbeterd}")
            point = PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "prompt": prompt,
                    "verbeterd": verbeterd,
                    "score": float(score),
                    "timestamp": datetime.now().isoformat(),
                },
            )
            self.client.upsert(collection_name=self.collection_name, points=[point])
        except Exception as e:
            logger.error(f"Geheugen opslaan mislukt: {e}")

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
                lines.append(f"*Score: {payload.get('score', 'n/a')} | {payload.get('timestamp', '')}*\n---\n")
            path = self.memory_export_dir / filename
            path.write_text("\n".join(lines), encoding="utf-8")
            return str(path)
        except Exception as e:
            return f"Export mislukt: {e}"

    def generate(self, prompt: str, max_iterations: int = 2, use_tools: bool = True) -> str:
        logger.info(f"Generate: {prompt[:80]}...")
        memories = self.search_memory(prompt)
        context = "\n---\n".join(
            f"Eerder: {m.get('prompt','')}\nAntwoord: {m.get('verbeterd','')}" for m in memories
        ) or "Geen relevante herinneringen."

        tool_info = ""
        if use_tools and self.tools:
            tool_info = "\n\nBeschikbare tools: " + ", ".join(self.tools.keys())
            tool_info += "\nGebruik tools door te antwoorden met: TOOL: naam(argumenten)"

        full_prompt = f"""Je bent Nexus, een lokale AI-assistent met zelfverbetering en tools.
Inclusief chip-design tools (LLM-Verilog, Yosys, Icarus, OpenLane).

Context uit geheugen:
{context}
{tool_info}

Vraag: {prompt}

Antwoord duidelijk en nauwkeurig. Gebruik tools als dat nodig is."""

        antwoord = self._call_llm(full_prompt)

        if use_tools and "TOOL:" in antwoord:
            try:
                for line in antwoord.splitlines():
                    if line.strip().startswith("TOOL:"):
                        tool_call = line.strip()[5:].strip()
                        if "(" in tool_call:
                            name, args = tool_call.split("(", 1)
                            name = name.strip()
                            args = args.rstrip(")").strip()
                            if name in self.tools:
                                result = self.tools[name](args) if args else self.tools[name]()
                                antwoord += f"\n\n[Tool {name} resultaat]: {result}"
            except Exception as e:
                antwoord += f"\n[Tool-fout: {e}]"
                self.error_count += 1

        for _ in range(max_iterations):
            if antwoord.startswith("["):
                break
            verify_prompt = f"Controleer dit antwoord kritisch. Antwoord alleen met GOED of FOUT: <reden>\n\n{antwoord}"
            verificatie = self._call_llm(verify_prompt, model=self.verifier_model)
            if verificatie.upper().startswith("GOED"):
                break
            antwoord = self._call_llm(
                f"Verbeter het antwoord.\nVraag: {prompt}\nHuidig: {antwoord}\nKritiek: {verificatie}\n\nVerbeterd:"
            )

        self.add_memory(prompt, antwoord)
        self.history.append({"role": "user", "content": prompt})
        self.history.append({"role": "assistant", "content": antwoord})
        self.success_count += 1
        return antwoord

    def auto_improve(self) -> str:
        recent = self.search_memory("fout OR error OR probleem", top_k=5)
        if not recent:
            return "Geen recente problemen gevonden."
        summary = "\n".join(m.get("prompt", "") + " -> " + m.get("verbeterd", "")[:100] for m in recent)
        return self._call_llm(
            f"Analyseer deze interacties en stel 2-3 concrete verbeteringen voor:\n\n{summary}"
        )

    def autonomous_run(self, goal: str, max_steps: int = 5) -> str:
        logger.info(f"Autonome run gestart: {goal}")
        plan_prompt = f"""Maak een concreet stappenplan (max {max_steps} stappen) om dit doel te bereiken.
Gebruik beschikbare tools waar mogelijk (inclusief chip-tools).

Doel: {goal}

Plan:"""
        plan = self._call_llm(plan_prompt)
        results = [f"Plan:\n{plan}"]

        for step in range(1, max_steps + 1):
            step_prompt = f"""Voer de volgende stap van het plan uit.

Doel: {goal}
Plan:
{plan}

Vorige resultaten:
{chr(10).join(results[-2:])}

Stap {step}: Geef een concrete actie of antwoord. Gebruik TOOL: als nodig."""
            step_result = self.generate(step_prompt, max_iterations=1)
            results.append(f"Stap {step}: {step_result[:500]}")
            if "KLAAR" in step_result.upper() or "DONE" in step_result.upper():
                break

        final = "\n\n".join(results)
        self.add_memory(f"Autonoom doel: {goal}", final)
        return final


if __name__ == "__main__":
    print("Nexus-AI gestart (met LLM ChipTools). Typ 'exit' om te stoppen.\n")
    print("Commando's: health, review, improve, auto <doel>\n")
    nexus = Nexus()
    while True:
        try:
            user = input("Jij: ").strip()
            if user.lower() in ("exit", "quit", "stop"):
                break
            if not user:
                continue
            if user.lower() == "health":
                print("Nexus:", nexus._tool_health_check())
            elif user.lower() == "review":
                print("Nexus:", nexus._tool_review_performance())
            elif user.lower() == "improve":
                print("Nexus:", nexus.auto_improve())
            elif user.lower().startswith("auto "):
                goal = user[5:].strip()
                print("Nexus (autonoom):\n", nexus.autonomous_run(goal))
            else:
                print("Nexus:", nexus.generate(user))
            print()
        except KeyboardInterrupt:
            break
    print("\nTot ziens.")
