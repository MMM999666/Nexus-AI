"""Open-source chip design tools for Nexus-AI.
Wrappers for Yosys, Icarus Verilog, OpenLane and multi-agent LLM Verilog generation.
Requires tools to be installed on the host system.
"""
import subprocess
import shutil
from pathlib import Path
from typing import Optional, Callable


class ChipTools:
    def __init__(self, work_dir: str = "./chip_work", llm_call: Optional[Callable] = None):
        self.work_dir = Path(work_dir)
        self.work_dir.mkdir(exist_ok=True)
        self.llm_call = llm_call

    def _run(self, cmd: list, timeout: int = 300) -> str:
        try:
            result = subprocess.run(
                cmd,
                cwd=self.work_dir,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            out = result.stdout + result.stderr
            if result.returncode != 0:
                return f"[FOUT exit {result.returncode}]\n{out}"
            return out or "OK"
        except FileNotFoundError:
            return f"Tool niet gevonden: {cmd[0]}. Installeer de tool eerst."
        except Exception as e:
            return f"Fout: {e}"

    def _clean_verilog(self, code: str) -> str:
        if "```" in code:
            parts = code.split("```")
            code = parts[1] if len(parts) > 1 else code
            lines = code.splitlines()
            if lines and lines[0].strip().lower() in ("verilog", "v", "systemverilog"):
                code = "\n".join(lines[1:])
        code = code.strip()
        if not code.startswith("module") and "module" in code:
            idx = code.find("module")
            code = code[idx:]
        return code.strip()

    def generate_verilog(self, description: str, module_name: str = "top") -> str:
        """Enkelvoudige generatie met geavanceerde prompt."""
        path = self.work_dir / f"{module_name}.v"

        if self.llm_call:
            prompt = f"""Je bent een senior Verilog RTL-engineer.
Schrijf een complete, synthetiseerbare Verilog-module.

Module: {module_name}
Specificatie: {description}

Eisen: synthetiseerbaar met Yosys, geen placeholders, alleen pure Verilog, geen uitleg.
Geef alleen de code."""
            code = self._clean_verilog(self.llm_call(prompt))
            path.write_text(code, encoding="utf-8")
            return f"Verilog geschreven naar {path}\n\n--- Code ---\n{code[:2000]}"
        else:
            skeleton = f"module {module_name}(input clk, input rst);\n// TODO\nendmodule\n"
            path.write_text(skeleton, encoding="utf-8")
            return f"Skeleton naar {path}"

    def generate_verilog_multiagent(self, description: str, module_name: str = "top", max_rounds: int = 2) -> str:
        """Multi-agent: Writer schrijft, Reviewer controleert en verbetert."""
        if not self.llm_call:
            return "Geen LLM beschikbaar voor multi-agent."

        path = self.work_dir / f"{module_name}.v"
        log = []

        # Agent 1: Writer
        writer_prompt = f"""Je bent de Writer-agent, een senior Verilog RTL-engineer.
Schrijf een complete, synthetiseerbare Verilog-module.

Module naam: {module_name}
Specificatie: {description}

Eisen:
- Volledig synthetiseerbaar met Yosys
- Correcte clock/reset als sequentieel
- Geen placeholders of TODO
- Alleen pure Verilog-code, geen uitleg

Code:"""
        code = self._clean_verilog(self.llm_call(writer_prompt))
        log.append(f"=== Writer (ronde 0) ===\n{code[:1000]}")

        # Agent 2: Reviewer (meerdere rondes)
        for round_num in range(1, max_rounds + 1):
            reviewer_prompt = f"""Je bent de Reviewer-agent, een strenge Verilog-verificatie-expert.

Controleer de volgende code op:
- Syntactische correctheid
- Syntheseerbaarheid (geen delays, geen initial voor logica)
- Volledigheid t.o.v. specificatie: {description}
- Correcte reset-gedrag, edge cases, poorten

Huidige code:
{code}

Als de code goed is, antwoord alleen met: GOED
Als er problemen zijn, geef de volledige verbeterde Verilog-code (alleen code, geen uitleg)."""

            feedback = self.llm_call(reviewer_prompt).strip()
            log.append(f"=== Reviewer ronde {round_num} ===\n{feedback[:800]}")

            if feedback.upper().startswith("GOED"):
                log.append("Reviewer keurde goed.")
                break
            else:
                code = self._clean_verilog(feedback)
                log.append("Code verbeterd door reviewer.")

        path.write_text(code, encoding="utf-8")
        summary = "\n\n".join(log)
        return f"Multi-agent Verilog geschreven naar {path}\n\n{summary}\n\n--- Finale code ---\n{code[:2000]}"

    def yosys_synth(self, verilog_file: str) -> str:
        if not shutil.which("yosys"):
            return "Yosys niet gevonden."
        script = self.work_dir / "synth.ys"
        script.write_text(f"read_verilog {verilog_file}\nsynth -top top\nstat\n")
        return self._run(["yosys", "-s", str(script)])

    def iverilog_sim(self, verilog_file: str, tb_file: Optional[str] = None) -> str:
        if not shutil.which("iverilog"):
            return "Icarus niet gevonden."
        files = [verilog_file]
        if tb_file:
            files.append(tb_file)
        return self._run(["iverilog", "-o", "sim.out"] + files)

    def openlane_status(self) -> str:
        if shutil.which("openlane") or shutil.which("flow.tcl"):
            return "OpenLane gevonden."
        if shutil.which("docker"):
            return "Docker gevonden."
        return "OpenLane niet gevonden."

    def openlane_flow(self, design_name: str = "top", config_file: Optional[str] = None) -> str:
        if shutil.which("openlane"):
            cmd = ["openlane", design_name]
            if config_file:
                cmd.extend(["--config", config_file])
            return self._run(cmd, timeout=600)
        return "OpenLane niet beschikbaar. " + self.openlane_status()

    def example_flow(self, description: str) -> str:
        gen = self.generate_verilog_multiagent(description)
        synth = self.yosys_synth("top.v")
        return f"{gen}\n\n--- Synthese ---\n{synth}"
