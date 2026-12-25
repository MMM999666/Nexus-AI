# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn, TTS, image/video (ComfyUI), **zelf-monitoring**, **auto-improve**, **autonome modus** en **production-grade open-source chip-design tools**.

## Belangrijke documenten
- [PRODUCT.md](PRODUCT.md) — Productbeschrijving (voor subsidies en commercialisering)
- [SETUP.md](SETUP.md) — Duidelijke installatie- en setupgids
- [SUBSIDIE.md](SUBSIDIE.md) — Notities voor VLAIO en Roemeense SRL

## Functies
- Lokale LLM (Ollama)
- RAG + persistent vectorgeheugen
- Verificatie- en correctieloop
- Ingebouwde tools: calculator, bestanden, systeeminfo, TTS, image, ComfyUI
- **Chip-design tools (hoogste open-source niveau)**
  - Advanced multi-agent Verilog (Planner → Writer → Reviewer)
  - Automatische testbench-generatie + self-checking
  - Volledige verification loop
  - Formal properties + SymbiYosys
  - Yosys-synthese + Icarus Verilog
  - LibreLane / OpenLane (sky130)
- Autonome modus
- Portable USB-stick versie

## Installatie
Zie [SETUP.md](SETUP.md) voor de volledige gids.

```bash
git clone https://github.com/MMM999666/Nexus-AI.git
cd Nexus-AI
pip install -r requirements.txt
python nexus.py
```

## Portable versie
Zie map `portable/` voor de USB-stick versie.

**Status:** Functioneel prototype, klaar voor verdere productisering en subsidieaanvragen.
