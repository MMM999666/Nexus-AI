"""Open-source chip design tools for Nexus-AI.
Wrappers for Yosys, Icarus Verilog and simple Verilog generation.
Requires tools to be installed on the host system.
"""
import subprocess
import shutil
from pathlib import Path
from typing import Optional


class ChipTools:
    def __init__(self, work_dir: str = "./chip_work"):
        self.work_dir = Path(work_dir)
        self.work_dir.mkdir(exist_ok=True)

    def _run(self, cmd: list, timeout: int = 120) -> str:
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
        """Laat de LLM (via Nexus) later invullen; hier alleen een skeleton."""
        path = self.work_dir / f"{module_name}.v"
        skeleton = f"""// Gegenereerd door Nexus ChipTools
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
        return f"Skeleton geschreven naar {path}"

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

    def openroad_status(self) -> str:
        """Check of OpenROAD beschikbaar is."""
        if shutil.which("openroad"):
            return "OpenROAD gevonden. Gebruik voor RTL-to-GDS (zie OpenLane)."
        return "OpenROAD niet gevonden. Installeer via OpenLane of OpenROAD docs."

    def example_flow(self, description: str) -> str:
        """Eenvoudige voorbeeldflow: skeleton + synthese-check."""
        gen = self.generate_verilog(description)
        synth = self.yosys_synth("top.v")
        return f"{gen}\n\n--- Synthese ---\n{synth}"
