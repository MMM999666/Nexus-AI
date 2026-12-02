# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn, TTS, image/video (ComfyUI), **zelf-monitoring**, **auto-improve**, **autonome modus** en **open-source chip-design tools** (inclusief multi-agent Verilog).

## Functies
- Lokale LLM (Ollama)
- RAG + persistent vectorgeheugen
- Verificatie- en correctieloop
- Ingebouwde tools: calculator, bestanden, systeeminfo, TTS, image, ComfyUI
- **Chip-design tools**
  - LLM-gestuurde Verilog-generatie
  - **Multi-agent Verilog** (Writer + Reviewer)
  - Yosys-synthese
  - Icarus Verilog-simulatie
  - OpenLane-flow wrapper
- Autonome modus
- Kennis-ingestie

## Installatie
Zie eerdere instructies. Extra: Yosys, Icarus, optioneel OpenLane.

## Gebruik multi-agent
```bash
python nexus.py
```

Probeer:
```
TOOL: generate_verilog_multi(4-bit up/down counter met enable, synchronous reset en overflow)
```

Of:
```
auto Genereer een 8-bit adder met multi-agent en synthesiseer hem
```

## Chip design
- `generate_verilog` — enkelvoudige generatie
- `generate_verilog_multi` — Writer schrijft, Reviewer controleert en verbetert (meerdere rondes)
- Daarna `yosys_synth` of `iverilog_sim`

**Beperkingen**: Geen volledige autonome productie-GDSII. Verifieer altijd de RTL.
