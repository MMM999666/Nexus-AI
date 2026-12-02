# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn, TTS, image/video (ComfyUI), **zelf-monitoring** en **auto-improve**. Draait volledig lokaal via Ollama + Qdrant.

## Functies
- Lokale LLM (Ollama)
- RAG + persistent vectorgeheugen
- Verificatie- en correctieloop
- Ingebouwde tools: calculator, bestanden, systeeminfo, TTS, image, ComfyUI
- **Zelf-monitoring**: logging, health check, performance review
- **Auto-improve**: analyseert problemen en stelt verbeteringen voor
- ComfyUI-integratie voor image én video-workflows (Wan, AnimateDiff, etc.)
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
6. Start:
   ```bash
   python nexus.py
   ```

## Gebruik
```python
from nexus import Nexus

nexus = Nexus()
print(nexus.generate("Wat is 15 * 23?"))
print(nexus.generate("TOOL: tts(Hallo wereld)"))
print(nexus.generate("TOOL: comfy_generate(cyberpunk stad)"))
print(nexus.auto_improve())
```

### CLI extra commando's
- `health` — controleert Ollama, ComfyUI, geheugen
- `review` — toont succes/fouten statistieken
- `improve` — auto-improve suggesties

## ComfyUI / Video
- Start ComfyUI op `http://127.0.0.1:8188`
- Plaats eigen workflow JSON's in `./workflows/` (bijv. `video.json`)
- Gebruik: `TOOL: comfy_generate(prompt | video)` of pas de tool aan
- Alles blijft 100% lokaal

## Logging
Alles wordt gelogd in `nexus.log`.
