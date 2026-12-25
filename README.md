# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn, TTS, image/video (ComfyUI), **zelf-monitoring**, **auto-improve**, **autonome modus** en **production-grade open-source chip-design tools**.

## Functies
- Lokale LLM (Ollama)
- RAG + persistent vectorgeheugen
- Verificatie- en correctieloop
- Ingebouwde tools: calculator, bestanden, systeeminfo, TTS, image, ComfyUI
- **Chip-design tools**
  - Multi-agent Verilog (Planner → Writer → Reviewer)
  - Automatische testbench + self-checking
  - Formal properties + SymbiYosys
  - Yosys-synthese + Icarus Verilog
  - LibreLane / OpenLane (sky130)
- Autonome modus
- Portable USB-stick versie

## Installatie
Zie [SETUP.md](SETUP.md)

```bash
git clone https://github.com/MMM999666/Nexus-AI.git
cd Nexus-AI
pip install -r requirements.txt
python nexus.py
```

## Portable versie
Zie map `portable/`
