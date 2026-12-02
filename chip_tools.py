"""Advanced open-source chip design tools for Nexus-AI.
Multi-agent RTL generation + testbench + verification loop + formal + OpenLane.
Integrates best practices from VerilogCoder, HaVen, RTLLM, OpenLane, SymbiYosys.
Requires local tools: yosys, iverilog, optionally sby, openlane/docker.
"""
import subprocess
import shutil
import json
from pathlib import Path
from typing import Optional, Callable, Dict, Any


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
            out = (result.stdout or "") + (result.stderr or "")
            if result.returncode != 0:
                return f"[FOUT exit {result.returncode}]\n{out}"
            return out or "OK"
        except FileNotFoundError:
            return f"Tool niet gevonden: {cmd[0]}. Installeer eerst."
        except Exception as e:
            return f"Fout: {e}"

    def _clean_verilog(self, code: str) -> str:
        if not code:
            return ""
        if "```" in code:
            parts = code.split("```")
            code = parts[1] if len(parts) > 1 else code
            lines = code.splitlines()
            if lines and lines[0].strip().lower() in ("verilog", "v", "systemverilog", "sv"):
                code = "\n".join(lines[1:])
        code = code.strip()
        if not code.startswith("module") and "module" in code:
            idx = code.find("module")
            code = code[idx:]
        # Remove trailing non-code
        if "endmodule" in code:
            end = code.rfind("endmodule")
            code = code[:end + len("endmodule")]
        return code.strip()

    def generate_verilog(self, description: str, module_name: str = "top") -> str:
        """Enkelvoudige generatie."""
        path = self.work_dir / f"{module_name}.v"
        if not self.llm_call:
            skeleton = f"module {module_name}(input clk, input rst);\n// TODO\nendmodule\n"
            path.write_text(skeleton, encoding="utf-8")
            return f"Skeleton naar {path}"
        prompt = f"""Je bent een senior Verilog RTL-engineer.
Schrijf een complete, synthetiseerbare Verilog-module.

Module: {module_name}
Specificatie: {description}

Eisen: synthetiseerbaar met Yosys, geen placeholders, alleen pure Verilog, geen uitleg.
Geef alleen de code."""
        code = self._clean_verilog(self.llm_call(prompt))
        path.write_text(code, encoding="utf-8")
        return f"Verilog naar {path}\n\n--- Code ---\n{code[:2000]}"

    def generate_testbench(self, description: str, module_name: str = "top", verilog_path: Optional[str] = None) -> str:
        """Genereer een testbench met LLM."""
        if not self.llm_call:
            return "Geen LLM voor testbench."
        tb_path = self.work_dir / f"{module_name}_tb.v"
        code_snippet = ""
        if verilog_path and Path(verilog_path).exists():
            code_snippet = Path(verilog_path).read_text(encoding="utf-8")[:1500]

        prompt = f"""Je bent een expert in Verilog testbenches.
Schrijf een complete, self-checking testbench voor de volgende module.

Module naam: {module_name}
Specificatie: {description}

Huidige module code (indien beschikbaar):
{code_snippet}

Eisen:
- Instantieer de DUT
- Genereer clock
- Test belangrijke cases (reset, normal, edge cases)
- Self-checking met $display en $finish bij fouten
- Alleen pure Verilog, geen uitleg

Geef alleen de testbench-code."""
        tb = self._clean_verilog(self.llm_call(prompt))
        # Ensure it starts with module
        if not tb.startswith("module"):
            tb = f"module {module_name}_tb;\n{tb}\nendmodule\n"
        tb_path.write_text(tb, encoding="utf-8")
        return f"Testbench naar {tb_path}\n\n--- TB ---\n{tb[:1500]}"

    def generate_verilog_multiagent(self, description: str, module_name: str = "top", max_rounds: int = 2) -> str:
        """Multi-agent Writer + Reviewer."""
        if not self.llm_call:
            return "Geen LLM."
        path = self.work_dir / f"{module_name}.v"
        log = []

        writer_prompt = f"""Je bent de Writer-agent, senior Verilog RTL-engineer.
Schrijf complete synthetiseerbare Verilog.

Module: {module_name}
Specificatie: {description}

Eisen: Yosys-synthetiseerbaar, correcte reset, geen TODO, alleen code.
Code:"""
        code = self._clean_verilog(self.llm_call(writer_prompt))
        log.append(f"=== Writer ===\n{code[:800]}")

        for r in range(1, max_rounds + 1):
            reviewer_prompt = f"""Je bent de Reviewer-agent, strenge Verilog expert.
Controleer op syntax, synthesizability, volledigheid t.o.v.: {description}

Code:
{code}

Als goed: alleen GOED
Anders: volledige verbeterde code (alleen code)."""
            feedback = self.llm_call(reviewer_prompt).strip()
            log.append(f"=== Reviewer {r} ===\n{feedback[:600]}")
            if feedback.upper().startswith("GOED"):
                log.append("Goedgekeurd.")
                break
            code = self._clean_verilog(feedback)
            log.append("Verbeterd.")

        path.write_text(code, encoding="utf-8")
        return f"Multi-agent naar {path}\n\n" + "\n\n".join(log) + f"\n\n--- Finale ---\n{code[:1800]}"

    def full_verification_flow(self, description: str, module_name: str = "top") -> str:
        """Volledige loop: multi-agent RTL + testbench + sim + critique."""
        results = []
        # 1. Multi-agent RTL
        rtl_result = self.generate_verilog_multiagent(description, module_name)
        results.append(f"=== RTL ===\n{rtl_result[:1000]}")
        v_path = self.work_dir / f"{module_name}.v"

        # 2. Testbench
        tb_result = self.generate_testbench(description, module_name, str(v_path))
        results.append(f"=== TB ===\n{tb_result[:800]}")
        tb_path = self.work_dir / f"{module_name}_tb.v"

        # 3. Simulate if tools available
        sim_result = self.iverilog_sim(str(v_path.name), str(tb_path.name))
        results.append(f"=== SIM ===\n{sim_result[:800]}")

        # 4. Optional critique if sim failed
        if "[FOUT" in sim_result or "error" in sim_result.lower():
            if self.llm_call:
                fix_prompt = f"""De simulatie faalde. Verbeter de Verilog of testbench.

RTL:
{v_path.read_text(encoding='utf-8')[:1200] if v_path.exists() else ''}

TB:
{tb_path.read_text(encoding='utf-8')[:800] if tb_path.exists() else ''}

Fout:
{sim_result[:500]}

Geef alleen de verbeterde Verilog-code."""
                fixed = self._clean_verilog(self.llm_call(fix_prompt))
                v_path.write_text(fixed, encoding="utf-8")
                results.append("=== Auto-fix toegepast ===")

        return "\n\n".join(results)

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

    def formal_check(self, verilog_file: str) -> str:
        """Probeer SymbiYosys als beschikbaar."""
        if not shutil.which("sby"):
            return "SymbiYosys (sby) niet gevonden. Installeer OSS CAD Suite."
        sby = self.work_dir / "formal.sby"
        sby.write_text(f"""[tasks]
bmc
[options]
bmc: mode bmc
bmc: depth 10
[engines]
smtbmc
[script]
read -formal {verilog_file}
prep -top top
[files]
{verilog_file}
""")
        return self._run(["sby", "-f", str(sby)], timeout=120)

    def generate_openlane_config(self, design_name: str = "top", clock_period: int = 10) -> str:
        """Genereer een basis OpenLane config.json."""
        config = {
            "DESIGN_NAME": design_name,
            "VERILOG_FILES": [f"{design_name}.v"],
            "CLOCK_PORT": "clk",
            "CLOCK_PERIOD": clock_period,
            "pdk": "sky130A",
            "STD_CELL_LIBRARY": "sky130_fd_sc_hd"
        }
        path = self.work_dir / "config.json"
        path.write_text(json.dumps(config, indent=2), encoding="utf-8")
        return f"OpenLane config naar {path}\n\n{json.dumps(config, indent=2)}"

    def openlane_status(self) -> str:
        if shutil.which("openlane") or shutil.which("flow.tcl"):
            return "OpenLane gevonden."
        if shutil.which("docker"):
            return "Docker gevonden — OpenLane kan via Docker."
        return "OpenLane niet gevonden."

    def openlane_flow(self, design_name: str = "top") -> str:
        status = self.openlane_status()
        if "gevonden" not in status.lower() and "docker" not in status.lower():
            return status
        # Prefer dockerized if available
        if shutil.which("docker"):
            return self._run(["docker", "run", "--rm", "-v", f"{self.work_dir}:/work", "efabless/openlane", "flow.tcl", "-design", design_name], timeout=600)
        return self._run(["openlane", design_name], timeout=600)

    def example_flow(self, description: str) -> str:
        return self.full_verification_flow(description)
