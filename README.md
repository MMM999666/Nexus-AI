# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn, TTS, image- en video-generatie. Draait volledig lokaal via Ollama + Qdrant.

## Functies
- Lokale LLM (Ollama)
- RAG + persistent vectorgeheugen
- Verificatie- en correctieloop
- Ingebouwde tools: calculator, bestanden, systeeminfo
- **TTS** via Piper
- **Image-generatie** via Automatic1111 of ComfyUI
- **ComfyUI-integratie** voor image én video-workflows (Wan, AnimateDiff, etc.)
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
   - Installeer ComfyUI en start het (standaard poort 8188)
   - Download de gewenste modellen (FLUX, Wan, etc.)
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
print(nexus.generate("TOOL: generate_image(cyberpunk kat)"))
print(nexus.generate("TOOL: comfy_generate(een cyberpunk stad bij nacht)"))
```

## ComfyUI / Video
- Start ComfyUI op `http://127.0.0.1:8188`
- De tool `comfy_generate` queue't een basale image-workflow
- Voor video (Wan, AnimateDiff, etc.): laad je eigen workflow JSON in ComfyUI en pas de tool aan, of gebruik de ComfyUI interface direct
- Alles blijft 100% lokaal
