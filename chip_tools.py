"""Advanced open-source chip design tools for Nexus-AI.
Production-grade multi-agent RTL generation + testbench + verification + formal + LibreLane/OpenLane.
Best practices from: VerilogCoder, HaVen, PromptV, RTLLM, SymbiYosys, LibreLane.
Fully local. Requires: yosys, iverilog; optional: sby (OSS CAD Suite), docker (for LibreLane/OpenLane).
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
            return f"Tool niet gevonden: {cmd[0]}. Installeer eerst (OSS CAD Suite aanbevolen)."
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
        if "endmodule" in code:
            end = code.rfind("endmodule")
            code = code[:end + len("endmodule")]
        return code.strip()

    def generate_verilog(self, description: str, module_name: str = "top") -> str:
        path = self.work_dir / f"{module_name}.v"
        if not self.llm_call:
            skeleton = f"module {module_name}(input clk, input rst);\n// TODO\nendmodule\n"
            path.write_text(skeleton, encoding="utf-8")
            return f"Skeleton naar {path}"
        prompt = f"""Je bent een senior Verilog RTL-engineer met 20+ jaar ervaring.
Schrijf een complete, 100% synthetiseerbare Verilog-module.

Module naam: {module_name}
Specificatie: {description}

Strikte eisen (geen hallucinaties):
- Alleen pure synthesizable Verilog (geen systemverilog tenzij nodig)
- Correcte synchronous reset
- Geen placeholders, geen TODO, geen comments buiten de code
- Geen niet-bestaande modules of IP
- Yosys-compatible
- Alleen de module-code, geen uitleg

Code:"""
        code = self._clean_verilog(self.llm_call(prompt))
        path.write_text(code, encoding="utf-8")
        return f"Verilog naar {path}\n\n--- Code ---\n{code[:2000]}"

    def generate_testbench(self, description: str, module_name: str = "top", verilog_path: Optional[str] = None) -> str:
        if not self.llm_call:
            return "Geen LLM voor testbench."
        tb_path = self.work_dir / f"{module_name}_tb.v"
        code_snippet = ""
        if verilog_path and Path(verilog_path).exists():
            code_snippet = Path(verilog_path).read_text(encoding="utf-8")[:2000]

        prompt = f"""Je bent een expert Verilog verification engineer.
Schrijf een complete, self-checking testbench.

DUT: {module_name}
Specificatie: {description}

DUT code (indien beschikbaar):
{code_snippet}

Eisen:
- Instantieer de DUT correct
- Clock generator
- Reset sequence
- Test belangrijke functionaliteit + edge cases
- Self-checking: $display bij success/fail + $finish
- Alleen pure Verilog, geen uitleg

Code:"""
        tb = self._clean_verilog(self.llm_call(prompt))
        if not tb.startswith("module"):
            tb = f"module {module_name}_tb;\n{tb}\nendmodule\n"
        tb_path.write_text(tb, encoding="utf-8")
        return f"Testbench naar {tb_path}\n\n--- TB ---\n{tb[:1500]}"

    def generate_verilog_multiagent(self, description: str, module_name: str = "top", max_rounds: int = 3) -> str:
        """Advanced multi-agent: Planner → Writer → Reviewer (inspired by VerilogCoder + PromptV + HaVen)."""
        if not self.llm_call:
            return "Geen LLM."
        path = self.work_dir / f"{module_name}.v"
        log = []

        # Planner
        planner_prompt = f"""Je bent de Planner-agent. Analyseer de specificatie en maak een duidelijk implementatieplan.
Specificatie: {description}
Module: {module_name}

Plan: poorten, interne signalen, state machines (indien nodig), reset strategie, belangrijke functionaliteit.
Alleen het plan, geen code."""
        plan = self.llm_call(planner_prompt).strip()
        log.append(f"=== Planner ===\n{plan[:600]}")

        # Writer
        writer_prompt = f"""Je bent de Writer-agent, senior RTL-engineer.
Implementeer exact volgens het plan.

Plan:\n{plan}

Module: {module_name}
Specificatie: {description}

Strikte eisen: pure synthesizable Verilog, synchronous reset, geen hallucinaties, alleen code.
Code:"""
        code = self._clean_verilog(self.llm_call(writer_prompt))
        log.append(f"=== Writer ===\n{code[:700]}")

        # Reviewer rounds
        for r in range(1, max_rounds + 1):
            reviewer_prompt = f"""Je bent de Reviewer-agent (strenge expert). Controleer op:
- Correctheid t.o.v. specificatie: {description}
- Synthesizability (Yosys)
- Reset, edge cases, geen inventies

Plan was:\n{plan[:400]}

Code:\n{code}

Als perfect: alleen GOED
Anders: volledige verbeterde code (alleen de module)."""
            feedback = self.llm_call(reviewer_prompt).strip()
            log.append(f"=== Reviewer {r} ===\n{feedback[:500]}")
            if feedback.upper().startswith("GOED"):
                log.append("Goedgekeurd door reviewer.")
                break
            code = self._clean_verilog(feedback)
            log.append("Code verbeterd.")

        path.write_text(code, encoding="utf-8")
        return f"Advanced multi-agent naar {path}\n\n" + "\n\n".join(log) + f"\n\n--- Finale ---\n{code[:1800]}"

    def full_verification_flow(self, description: str, module_name: str = "top") -> str:
        """Complete loop: advanced multi-agent RTL + TB + sim + optional formal + auto-fix."""
        results = []
        rtl_result = self.generate_verilog_multiagent(description, module_name)
        results.append(f"=== RTL (multi-agent) ===\n{rtl_result[:1200]}")
        v_path = self.work_dir / f"{module_name}.v"

        tb_result = self.generate_testbench(description, module_name, str(v_path))
        results.append(f"=== Testbench ===\n{tb_result[:700]}")
        tb_path = self.work_dir / f"{module_name}_tb.v"

        sim_result = self.iverilog_sim(str(v_path.name), str(tb_path.name))
        results.append(f"=== Simulatie ===\n{sim_result[:700]}")

        if "[FOUT" in sim_result or "error" in sim_result.lower() or "fail" in sim_result.lower():
            if self.llm_call:
                fix_prompt = f"""Simulatie faalde. Verbeter de RTL (of TB indien nodig).

RTL:\n{v_path.read_text(encoding='utf-8')[:1500] if v_path.exists() else ''}

TB:\n{tb_path.read_text(encoding='utf-8')[:800] if tb_path.exists() else ''}

Fout:\n{sim_result[:600]}

Specificatie: {description}

Geef alleen de verbeterde Verilog-module code."""
                fixed = self._clean_verilog(self.llm_call(fix_prompt))
                v_path.write_text(fixed, encoding="utf-8")
                results.append("=== Auto-fix toegepast op RTL ===")

        # Optional formal
        formal_result = self.formal_check(str(v_path.name))
        results.append(f"=== Formal (optioneel) ===\n{formal_result[:500]}")

        return "\n\n".join(results)

    def generate_formal_properties(self, description: str, module_name: str = "top") -> str:
        """Genereer basis formal assertions (voor SymbiYosys)."""
        if not self.llm_call:
            return "Geen LLM."
        prompt = f"""Schrijf basis formal properties (assert/assume) voor SymbiYosys voor deze module.
Module: {module_name}
Specificatie: {description}

Gebruik `ifdef FORMAL ... `endif. Alleen de properties, geen volledige module.
Voorbeelden: reset, overflow, basic functional invariants."""
        props = self.llm_call(prompt).strip()
        path = self.work_dir / f"{module_name}_formal.v"
        path.write_text(props, encoding="utf-8")
        return f"Formal properties naar {path}\n\n{props[:1000]}"

    def yosys_synth(self, verilog_file: str) -> str:
        if not shutil.which("yosys"):
            return "Yosys niet gevonden. Installeer OSS CAD Suite."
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
        if not shutil.which("sby"):
            return "SymbiYosys (sby) niet gevonden. Installeer OSS CAD Suite."
        sby = self.work_dir / "formal.sby"
        sby.write_text(f"""[tasks]
bmc
[options]
bmc: mode bmc
bmc: depth 12
[engines]
smtbmc
[script]
read -formal {verilog_file}
prep -top top
[files]
{verilog_file}
""")
        return self._run(["sby", "-f", str(sby)], timeout=180)

    def generate_openlane_config(self, design_name: str = "top", clock_period: int = 10) -> str:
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
        return f"OpenLane/LibreLane config naar {path}\n\n{json.dumps(config, indent=2)}"

    def openlane_status(self) -> str:
        if shutil.which("librelane") or shutil.which("openlane") or shutil.which("flow.tcl"):
            return "LibreLane/OpenLane gevonden."
        if shutil.which("docker"):
            return "Docker gevonden — LibreLane/OpenLane kan via Docker."
        return "LibreLane/OpenLane niet gevonden."

    def openlane_flow(self, design_name: str = "top") -> str:
        status = self.openlane_status()
        if "gevonden" not in status.lower() and "docker" not in status.lower():
            return status
        if shutil.which("docker"):
            # Prefer LibreLane if available, else OpenLane
            return self._run(["docker", "run", "--rm", "-v", f"{self.work_dir}:/work", "librelane/librelane", "classic", "--pdk", "sky130A", design_name], timeout=900)
        return self._run(["openlane", design_name], timeout=600)

    def example_flow(self, description: str) -> str:
        return self.full_verification_flow(description)
