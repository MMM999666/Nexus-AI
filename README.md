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

**1. Volledige verification flow (aanbevolen)**
```
TOOL: full_verification_flow(4-bit up/down counter met enable, synchronous reset en overflow detectie)
```
Dit genereert RTL + self-checking testbench, simuleert met Icarus, en doet auto-fix als er fouten zijn.

**2. Multi-agent Verilog + formal properties**
```
TOOL: generate_verilog_multi(8-bit adder met carry-in en carry-out)
TOOL: generate_formal_properties(8-bit adder met carry)
TOOL: formal_check(adder.v)
```

**3. Simpele module + synthesen**
```
TOOL: generate_verilog(16-bit synchronous FIFO met full en empty flags)
TOOL: generate_testbench(16-bit synchronous FIFO)
TOOL: iverilog_sim(fifo.v,fifo_tb.v)
TOOL: yosys_synth(fifo.v)
```

**4. OpenLane / LibreLane configuratie**
```
TOOL: generate_openlane_config(top)
TOOL: openlane_flow(top)
```

**5. Autonome modus (meerdere stappen)**
```
auto Genereer een simple 8-bit ALU met AND, OR, ADD en SUB, verifieer volledig met testbench en formal properties, en maak een OpenLane config
```

**6. Kennis laden + gerichte vraag**
```
TOOL: ingest_knowledge
TOOL: generate_verilog_multi(sky130-compatibele 4-bit ripple-carry adder volgens de geladen guidelines)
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