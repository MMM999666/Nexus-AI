# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn, TTS, image/video (ComfyUI), **zelf-monitoring**, **auto-improve**, **autonome modus** en **production-grade open-source chip-design tools**.

## Belangrijke documenten
- [PRODUCT.md](PRODUCT.md) — Productbeschrijving
- [PITCH.md](PITCH.md) — Korte pitch
- [BUSINESS_PLAN.md](BUSINESS_PLAN.md) — Business plan outline
- [SUBSIDIE.md](SUBSIDIE.md) — Subsidie-notities (VLAIO / Roemenië)
- [SETUP.md](SETUP.md) — Installatie- en setupgids
- [CHECKLIST.md](CHECKLIST.md) — Readiness checklist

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

**Status:** Functioneel prototype, klaar voor subsidie en eerste stappen richting commercialisering.
