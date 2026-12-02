# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn, TTS, image/video (ComfyUI), **zelf-monitoring**, **auto-improve**, **autonome modus** en **open-source chip-design tools** (LLM-gestuurde Verilog + OpenLane).

## Functies
- Lokale LLM (Ollama)
- RAG + persistent vectorgeheugen
- Verificatie- en correctieloop
- Ingebouwde tools: calculator, bestanden, systeeminfo, TTS, image, ComfyUI
- **Chip-design tools**
  - LLM-gestuurde Verilog-generatie (echte code)
  - Yosys-synthese
  - Icarus Verilog-simulatie
  - OpenLane-flow wrapper
- **Zelf-monitoring**: logging, health check, performance review
- **Auto-improve**: analyseert problemen en stelt verbeteringen voor
- **Autonome modus**: maakt een plan en voert stappen zelfstandig uit
- Kennis-ingestie (tekstbestanden uit `knowledge/` map)
- ComfyUI-integratie voor image én video-workflows
- Eigen tools registreren
- Multi-turn gesprek
- Export naar Markdown (Obsidian)
- Interactieve CLI

## Installatie

1. Installeer Ollama: https://ollama.com
2. `ollama pull qwen3.5:4b`
3. Clone de repo en installeer:
   ```bash
   git clone https://github.com/MMM999666/Nexus-AI.git
   cd Nexus-AI
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
4. (Optioneel) TTS:
   ```bash
   pip install piper-tts
   python -m piper.download_voices en_US-lessac-medium
   ```
5. (Optioneel) ComfyUI:
   - Installeer ComfyUI en start het (poort 8188)
6. (Optioneel) Chip tools:
   - Yosys: `apt install yosys` of van https://github.com/YosysHQ/yosys
   - Icarus Verilog: `apt install iverilog`
   - OpenLane: https://openlane.readthedocs.io (vaak via Docker)
7. (Optioneel) Kennis: plaats `.txt` bestanden in de map `knowledge/`
8. Start:
   ```bash
   python nexus.py
   ```

## Gebruik
```python
from nexus import Nexus

nexus = Nexus()
print(nexus.generate("TOOL: generate_verilog(4-bit counter met enable en reset)"))
print(nexus.generate("TOOL: yosys_synth(top.v)"))
print(nexus.generate("TOOL: openlane_flow(top)"))
```

### CLI extra commando's
- `health` — controleert Ollama en ComfyUI
- `review` — toont succes/fouten statistieken
- `improve` — auto-improve suggesties
- `auto <doel>` — start autonome modus

## Chip design
Nexus kan nu:
- **Echte Verilog** genereren met de lokale LLM
- Yosys-synthese aanroepen
- Icarus-simulatie aanroepen
- OpenLane-flow starten (als geïnstalleerd)
- Kennis uit `knowledge/` gebruiken

**Beperkingen (eerlijk):**
- Geen volledige autonome “van spec tot productie-GDSII” op het niveau van Cadence Cerebrus.
- OpenLane + sky130 is de sterkste open lokale flow.
- Verificatie blijft cruciaal — LLM-RTL moet altijd gecontroleerd worden.
- Fysieke fabricage hangt af van externe foundries (TinyTapeout, efabless, etc.).

## Logging
Alles wordt gelogd in `nexus.log`.
