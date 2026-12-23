# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn, TTS, image/video (ComfyUI), **zelf-monitoring**, **auto-improve**, **autonome modus** en **production-grade open-source chip-design tools**.

## Functies
- Lokale LLM (Ollama)
- RAG + persistent vectorgeheugen
- Verificatie- en correctieloop
- Ingebouwde tools: calculator, bestanden, systeeminfo, TTS, image, ComfyUI
- **Chip-design tools (hoogste open-source niveau)**
  - Advanced multi-agent Verilog (Planner → Writer → Reviewer, geïnspireerd door VerilogCoder / PromptV / HaVen)
  - Automatische testbench-generatie + self-checking
  - Volledige verification loop (RTL → TB → sim → critique → auto-fix)
  - Formal properties + SymbiYosys check
  - Yosys-synthese
  - Icarus Verilog-simulatie
  - LibreLane / OpenLane config + flow wrapper (sky130)
- Autonome modus
- Kennis-ingestie (inclusief Verilog syntax & testbench guides)

## Installatie
```bash
git clone https://github.com/MMM999666/Nexus-AI.git
cd Nexus-AI
pip install -r requirements.txt
```

Extra voor chip-tools (aanbevolen):
- [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build/releases) (yosys, iverilog, sby, etc.)
- Docker (voor LibreLane/OpenLane)
- Ollama met een sterk model (qwen3.5, llama3.2, of beter)

## Gebruik
```bash
python nexus.py
```

### Chip design voorbeelden
```
TOOL: full_verification_flow(4-bit up/down counter met enable, synchronous reset en overflow detectie)
```

```
TOOL: generate_verilog_multi(8-bit adder met carry)
TOOL: generate_formal_properties(8-bit adder met carry)
TOOL: yosys_synth(top.v)
```

```
auto Genereer een simple ALU, verifieer volledig en maak OpenLane config
```

## Chip design tools
- `generate_verilog` — enkelvoudige generatie
- `generate_verilog_multi` — advanced multi-agent (Planner/Writer/Reviewer)
- `generate_testbench` — self-checking testbench
- `full_verification_flow` — complete loop met auto-fix
- `generate_formal_properties` — formal assertions
- `formal_check` — SymbiYosys
- `yosys_synth` / `iverilog_sim`
- `generate_openlane_config` / `openlane_flow` (LibreLane preferred)

## Kennisbestanden
- `knowledge/sky130_guidelines.txt` — sky130 PDK notes
- `knowledge/verilog_syntax.txt` — praktische Verilog syntax handleiding
- `knowledge/verilog_testbench.txt` — testbench opzetten

Laad ze in met: `TOOL: ingest_knowledge`

**Beperkingen**: Geen volledige autonome productie-GDSII zonder externe foundry. Altijd menselijke review van gegenereerde RTL. Fysieke productie via TinyTapeout of vergelijkbare open shuttles. Gebruik de hoogste kwaliteit verificatie.

Gebaseerd op best practices uit VerilogCoder, HaVen, PromptV, RTLLM, SymbiYosys en LibreLane.

## Portable USB Stick versie

Er is nu ook een volledig portable versie die vanaf een USB-stick draait (Windows / Linux / macOS):

- Zie map `portable/`
- Startscripts: `portable/start_windows.bat` en `portable/start_linux_mac.sh`
- Automatische model selectie op basis van RAM/VRAM
- Document RAG (PDF, Word, Excel, TXT)
- Word/PDF export
- Promptfoo red-team workflow (`.github/workflows/ai-security.yml`)
- Garak (NVIDIA) instructies in `portable/Garak.md`

Ideaal voor offline/portable gebruik van de lokale AI.