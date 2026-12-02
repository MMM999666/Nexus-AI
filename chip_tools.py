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
        """Genereer echte Verilog met geavanceerde prompt engineering."""
        path = self.work_dir / f"{module_name}.v"

        if self.llm_call:
            # Geavanceerde prompt: rol + structured CoT + constraints + few-shot style
            prompt = f"""Je bent een senior Verilog RTL-engineer met 15+ jaar ervaring in digitale chipdesign.
Je schrijft alleen synthetiseerbare, correcte en schone Verilog die direct door Yosys kan worden gesynthetiseerd.

### Taak
Schrijf een complete Verilog-module voor de volgende specificatie.

Module naam: {module_name}
Specificatie: {description}

### Werkwijze (volg deze stappen intern)
1. Analyseer de specificatie: is het combinatorisch of sequentieel?
2. Bepaal de juiste poorten (inputs, outputs, clock, reset).
3. Kies de juiste stijl (always_ff / always_comb / assign).
4. Denk na over edge cases (reset gedrag, overflow, enable).
5. Schrijf daarna pas de code.

### Harde eisen
- Alleen geldige Verilog-2001 of later (geen SystemVerilog tenzij strikt nodig)
- Volledig synthetiseerbaar met Yosys (geen delays, geen initial blocks voor logica)
- Altijd clock en asynchronous of synchronous reset toevoegen als het sequentieel is
- Duidelijke comments bij belangrijke logica
- Geen TODO, geen placeholders, geen onvolledige modules
- Geen testbench, alleen de module zelf
- Code moet direct compileerbaar zijn

### Outputformaat
Geef **alleen** de pure Verilog-code. Geen uitleg ervoor of erna. Geen markdown code blocks.

Begin nu."""

            code = self.llm_call(prompt)

            # Schoon de output op
            if "```" in code:
                parts = code.split("```")
                code = parts[1] if len(parts) > 1 else code
                lines = code.splitlines()
                if lines and (lines[0].strip().lower() in ("verilog", "v", "systemverilog")):
                    code = "\n".join(lines[1:])
            code = code.strip()

            # Fallback als het model te veel uitleg geeft
            if not code.startswith("module") and "module" in code:
                idx = code.find("module")
                code = code[idx:]

            path.write_text(code, encoding="utf-8")
            return f"LLM-gegenereerde Verilog (geavanceerde prompt) geschreven naar {path}\n\n--- Code ---\n{code[:2000]}"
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
