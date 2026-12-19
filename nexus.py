import uuid
import json
import requests
import os
import math
import subprocess
import base64
import logging
import shutil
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
        model: str = "qwen3:1.7b",
        verifier_model: Optional[str] = None,
        config_path: Optional[str] = None,
        image_api_url: str = "http://127.0.0.1:7860/sdapi/v1/txt2img",
        comfy_url: str = "http://127.0.0.1:8188",
    ):
        # Try to clean lock if previous crash
        lock_path = Path(path) / ".lock"
        if lock_path.exists():
            try:
                shutil.rmtree(path, ignore_errors=True)
                logger.warning("Oude Qdrant lock verwijderd")
            except Exception:
                pass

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
        logger.info("Nexus geïnitialiseerd (met production-grade ChipTools + AI infra tools)")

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
        self.register_tool("generate_verilog", self._tool_generate_verilog)
        self.register_tool("generate_verilog_multi", self._tool_generate_verilog_multi)
        self.register_tool("generate_testbench", self._tool_generate_testbench)
        self.register_tool("full_verification_flow", self._tool_full_verification_flow)
        self.register_tool("generate_formal_properties", self._tool_generate_formal_properties)
        self.register_tool("yosys_synth", self._tool_yosys_synth)
        self.register_tool("iverilog_sim", self._tool_iverilog_sim)
        self.register_tool("formal_check", self._tool_formal_check)
        self.register_tool("generate_openlane_config", self._tool_generate_openlane_config)
        self.register_tool("chip_status", self._tool_chip_status)
        self.register_tool("openlane_flow", self._tool_openlane_flow)
        self.register_tool("chip_example_flow", self._tool_chip_example_flow)
        self.register_tool("estimate_cooling", self._tool_estimate_cooling)
        self.register_tool("estimate_emissions", self._tool_estimate_emissions)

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
            import pyttsx3
            engine = pyttsx3.init()
            engine.say(text[:500])
            engine.runAndWait()
            return "Uitgesproken via pyttsx3"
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
        except Exception as e:
            return f"Image-fout: {e}"

    def _tool_comfy_generate(self, prompt: str, workflow: str = "default_image") -> str:
        try:
            response = requests.post(f"{self.comfy_url}/prompt", json={"prompt": prompt}, timeout=30)
            return f"ComfyUI: {response.status_code}"
        except Exception as e:
            return f"ComfyUI-fout: {e}"

    def _tool_health_check(self) -> str:
        checks = []
        try:
            r = requests.get("http://localhost:11434/api/tags", timeout=5)
            checks.append("Ollama: OK" if r.status_code == 200 else "Ollama: fout")
        except Exception:
            checks.append("Ollama: niet bereikbaar")
        return "\n".join(checks)

    def _tool_review_performance(self) -> str:
        return f"Succes: {self.success_count} | Fouten: {self.error_count}"

    def _tool_ingest_knowledge(self, path: str = "./knowledge") -> str:
        count = 0
        try:
            for file in Path(path).rglob("*.txt"):
                text = file.read_text(encoding="utf-8")[:4000]
                self.add_memory(f"Kennis uit {file.name}", text, score=0.8)
                count += 1
            return f"{count} bestanden geladen."
        except Exception as e:
            return f"Fout: {e}"

    def _tool_generate_verilog(self, description: str) -> str:
        return self.chip.generate_verilog(description)

    def _tool_generate_verilog_multi(self, description: str) -> str:
        return self.chip.generate_verilog_multiagent(description)

    def _tool_generate_testbench(self, description: str) -> str:
        return self.chip.generate_testbench(description)

    def _tool_full_verification_flow(self, description: str) -> str:
        return self.chip.full_verification_flow(description)

    def _tool_generate_formal_properties(self, description: str) -> str:
        return self.chip.generate_formal_properties(description)

    def _tool_yosys_synth(self, verilog_file: str) -> str:
        return self.chip.yosys_synth(verilog_file)

    def _tool_iverilog_sim(self, files: str) -> str:
        parts = [p.strip() for p in files.split(",") if p.strip()]
        if not parts:
            return "Geef verilog_file[,tb_file]"
        return self.chip.iverilog_sim(parts[0], parts[1] if len(parts) > 1 else None)

    def _tool_formal_check(self, verilog_file: str) -> str:
        return self.chip.formal_check(verilog_file)

    def _tool_generate_openlane_config(self, design: str = "top") -> str:
        return self.chip.generate_openlane_config(design)

    def _tool_chip_status(self) -> str:
        return self.chip.openlane_status()

    def _tool_openlane_flow(self, design: str = "top") -> str:
        return self.chip.openlane_flow(design)

    def _tool_chip_example_flow(self, description: str) -> str:
        return self.chip.example_flow(description)

    def _tool_estimate_cooling(self, power_kw: str) -> str:
        try:
            p = float(power_kw)
            overhead = 1.2
            cooling_kw = p * overhead
            # Rough liquid cooling estimate: delta-T 7C, specific heat water
            flow_lpm = (cooling_kw * 60) / (4.186 * 7)  # approx
            return (f"Power: {p} kW\n"
                    f"Estimated cooling capacity needed: {cooling_kw:.1f} kW (with 20% overhead)\n"
                    f"Approx liquid flow rate (7°C delta-T): {flow_lpm:.0f} L/min\n"
                    f"Recommendation: Direct-to-chip liquid cooling for >50 kW/rack. CDU recommended.")
        except Exception as e:
            return f"Fout: geef power in kW, pl. 100. {e}"

    def _tool_estimate_emissions(self, args: str) -> str:
        # Simple: number of turbines or power
        try:
            num = int(args.split()[0]) if args else 30
            # Rough based on Colossus estimates
            nox_tpy = num * 80  # approx
            co_tpy = num * 130
            form_tpy = num * 0.7
            return (f"Rough estimate for {num} temporary gas turbines:\n"
                    f"NOx: ~{nox_tpy} tpy\n"
                    f"CO: ~{co_tpy} tpy\n"
                    f"Formaldehyde: ~{form_tpy:.1f} tpy\n"
                    f"Note: SCR can reduce NOx by >90%. Actual satellite data showed much higher for non-SCR.")
        except Exception as e:
            return f"Fout: geef aantal turbinák, pl. 30. {e}"

    def _load_config(self, config_path: str) -> None:
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            self.model = cfg.get("model", self.model)
        except Exception as e:
            logger.error(f"Config fout: {e}")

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
            logger.error(f"Geheugen fout: {e}")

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

    def generate(self, prompt: str, max_iterations: int = 2, use_tools: bool = True) -> str:
        memories = self.search_memory(prompt)
        context = "\n---\n".join(
            f"Eerder: {m.get('prompt','')}\nAntwoord: {m.get('verbeterd','')}" for m in memories
        ) or "Geen herinneringen."

        tool_info = ""
        if use_tools and self.tools:
            tool_info = "\nTools: " + ", ".join(self.tools.keys())
            tool_info += "\nGebruik: TOOL: naam(argumenten)"

        full_prompt = f"""Je bent Nexus.
{context}
{tool_info}

Vraag: {prompt}
"""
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
                                antwoord += f"\n\n[Tool {name}]: {result}"
            except Exception as e:
                antwoord += f"\n[Tool-fout: {e}]"

        self.add_memory(prompt, antwoord)
        self.success_count += 1
        return antwoord

    def autonomous_run(self, goal: str, max_steps: int = 5) -> str:
        plan = self._call_llm(f"Maak een plan voor: {goal}")
        results = [f"Plan:\n{plan}"]
        for step in range(1, max_steps + 1):
            step_result = self.generate(f"Voer stap {step} uit van plan voor {goal}. Gebruik tools.")
            results.append(f"Stap {step}: {step_result[:400]}")
            if "KLAAR" in step_result.upper():
                break
        return "\n\n".join(results)


if __name__ == "__main__":
    print("Nexus-AI met production-grade chip tools + AI infra. Typ 'exit' om te stoppen.\n")
    nexus = Nexus()
    while True:
        try:
            user = input("Jij: ").strip()
            if user.lower() in ("exit", "quit", "stop"):
                break
            if not user:
                continue
            if user.lower().startswith("auto "):
                print(nexus.autonomous_run(user[5:].strip()))
            else:
                print("Nexus:", nexus.generate(user))
            print()
        except KeyboardInterrupt:
            break
    print("Tot ziens.")
