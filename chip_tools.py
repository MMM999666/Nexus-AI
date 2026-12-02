"""Open-source chip design tools for Nexus-AI.
Wrappers for Yosys, Icarus Verilog, OpenLane and LLM-driven Verilog generation.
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

    def generate_verilog(self, description: str, module_name: str = "top") -> str:
        """Genereer echte Verilog met LLM als beschikbaar, anders skeleton."""
        path = self.work_dir / f"{module_name}.v"

        if self.llm_call:
            prompt = f"""Schrijf complete, synthetiseerbare Verilog-code voor de volgende beschrijving.
Module naam: {module_name}
Beschrijving: {description}

Eisen:
- Alleen geldige Verilog (geen SystemVerilog tenzij nodig)
- Inclusief clock en reset als dat logisch is
- Duidelijke comments
- Geen placeholders of TODO
- Zorg dat het syntheseerbaar is met Yosys

Geef alleen de Verilog-code, niets anders."""
            code = self.llm_call(prompt)
            # Extract code if wrapped in markdown
            if "```" in code:
                parts = code.split("```")
                code = parts[1] if len(parts) > 1 else code
                if code.startswith("verilog") or code.startswith("v"):
                    code = "\n".join(code.splitlines()[1:])
            path.write_text(code.strip(), encoding="utf-8")
            return f"LLM-gegenereerde Verilog geschreven naar {path}\n\n--- Code ---\n{code[:1500]}"
        else:
            skeleton = f"""// Gegenereerd door Nexus ChipTools (geen LLM)
// Beschrijving: {description}
module {module_name}(
    input clk,
    input rst,
    // TODO: ports toevoegen
);

// TODO: logica

endmodule
"""
            path.write_text(skeleton, encoding="utf-8")
            return f"Skeleton geschreven naar {path} (geen LLM beschikbaar)"

    def yosys_synth(self, verilog_file: str) -> str:
        """Synthese met Yosys (als geïnstalleerd)."""
        if not shutil.which("yosys"):
            return "Yosys niet gevonden. Installeer met: apt install yosys of van GitHub."
        script = self.work_dir / "synth.ys"
        script.write_text(f"read_verilog {verilog_file}\nsynth -top top\nstat\n")
        return self._run(["yosys", "-s", str(script)])

    def iverilog_sim(self, verilog_file: str, tb_file: Optional[str] = None) -> str:
        """Simulatie met Icarus Verilog."""
        if not shutil.which("iverilog"):
            return "Icarus Verilog niet gevonden. Installeer iverilog."
        files = [verilog_file]
        if tb_file:
            files.append(tb_file)
        return self._run(["iverilog", "-o", "sim.out"] + files)

    def openlane_status(self) -> str:
        """Check OpenLane / OpenROAD."""
        if shutil.which("openlane") or shutil.which("flow.tcl"):
            return "OpenLane gevonden."
        if shutil.which("docker"):
            return "Docker gevonden. OpenLane kan via Docker draaien (zie docs)."
        return "OpenLane/OpenROAD niet gevonden. Installeer OpenLane of gebruik Docker."

    def openlane_flow(self, design_name: str = "top", config_file: Optional[str] = None) -> str:
        """Probeer een OpenLane-flow te starten (vereist installatie)."""
        if shutil.which("openlane"):
            cmd = ["openlane", design_name]
            if config_file:
                cmd.extend(["--config", config_file])
            return self._run(cmd, timeout=600)
        return (
            "OpenLane niet direct beschikbaar.\n"
            "Typische installatie:\n"
            "1. Clone OpenLane\n"
            "2. Gebruik Docker: make mount\n"
            "3. Of volg https://openlane.readthedocs.io\n"
            "Status: " + self.openlane_status()
        )

    def example_flow(self, description: str) -> str:
        """Voorbeeldflow: LLM Verilog + synthese."""
        gen = self.generate_verilog(description)
        synth = self.yosys_synth("top.v")
        return f"{gen}\n\n--- Synthese ---\n{synth}"
