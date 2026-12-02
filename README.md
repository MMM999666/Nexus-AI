# Nexus-AI

Lokale AI-agent met RAG, tools, verificatie-loop, multi-turn en export. Draait volledig lokaal via Ollama + Qdrant.

## Functies
- Lokale LLM (Ollama)
- RAG + persistent vectorgeheugen
- Verificatie- en correctieloop
- Ingebouwde tools: calculator, bestanden lezen/schrijven, map listing, systeeminfo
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
4. Start:
   ```bash
   python nexus.py
   ```

## Gebruik als library
```python
from nexus import Nexus

nexus = Nexus()
print(nexus.generate("Wat is 15 * 23?"))  # gebruikt calculator-tool
print(nexus.export_memory_to_markdown())
```

## Eigen tool toevoegen
```python
def mijn_tool(arg: str) -> str:
    return f"Resultaat: {arg}"

nexus.register_tool("mijn_tool", mijn_tool)
```

## Beperkingen
- Afbeeldingen, video en spraak vereisen extra engines (ComfyUI, TTS, etc.)
- Geen cloud-afhankelijkheden
