# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn, TTS en image-generatie. Draait volledig lokaal via Ollama + Qdrant.

## Functies
- Lokale LLM (Ollama)
- RAG + persistent vectorgeheugen
- Verificatie- en correctieloop
- Ingebouwde tools: calculator, bestanden, systeeminfo
- **TTS** via Piper (optioneel)
- **Image-generatie** via lokale Automatic1111/ComfyUI API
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
   source venv/bin/activate  # of venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. (Optioneel) TTS:
   ```bash
   pip install piper-tts
   python -m piper.download_voices en_US-lessac-medium
   ```
5. (Optioneel) Image-generatie: start Automatic1111 of ComfyUI op `http://127.0.0.1:7860`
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
print(nexus.generate("TOOL: generate_image(een cyberpunk kat)"))
```

## Opmerkingen
- Video-generatie is nog niet ingebouwd (vereist zwaardere engines zoals Wan of AnimateDiff).
- Alles blijft 100% lokaal.
