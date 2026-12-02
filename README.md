# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn, TTS, image/video (ComfyUI), **zelf-monitoring**, **auto-improve** en **autonome modus**. Draait volledig lokaal via Ollama + Qdrant.

## Functies
- Lokale LLM (Ollama)
- RAG + persistent vectorgeheugen
- Verificatie- en correctieloop
- Ingebouwde tools: calculator, bestanden, systeeminfo, TTS, image, ComfyUI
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
   - Download modellen (FLUX, Wan, etc.)
   - Optioneel: plaats workflow JSON's in de `workflows/` map
6. (Optioneel) Kennis: plaats `.txt` bestanden in de map `knowledge/`
7. Start:
   ```bash
   python nexus.py
   ```

## Gebruik
```python
from nexus import Nexus

nexus = Nexus()
print(nexus.generate("Wat is 15 * 23?"))
print(nexus.autonomous_run("Maak een plan om een lokale AI-assistent te verbeteren"))
print(nexus.auto_improve())
```

### CLI extra commando's
- `health` — controleert Ollama en ComfyUI
- `review` — toont succes/fouten statistieken
- `improve` — auto-improve suggesties
- `auto <doel>` — start autonome modus

## Belangrijk over “alles weten”
Nexus is een **lokale agent**. Het kan:
- Jouw eigen kennisbestanden laden (`knowledge/` map)
- Tools gebruiken
- Zichzelf controleren en verbeteren
- Autonoom plannen en stappen uitvoeren

Het kan **niet** magisch alle kennis van de mensheid hebben. Hoe meer goede lokale modellen, workflows en kennisbestanden je toevoegt, hoe sterker het wordt.

## Logging
Alles wordt gelogd in `nexus.log`.
