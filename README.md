# Nexus-AI

Zelfverbeterend AI-systeem met RAG, vector database (Qdrant), verificatie-loop en lokale LLM via Ollama.

## Functies
- Lokale LLM (Ollama) – volledig onafhankelijk
- RAG met vectorgeheugen
- Verificatie-loop (zelfkritiek + correctie)
- Multi-model support (hoofdmodel + verifier)
- Export naar Markdown (Obsidian-vriendelijk)
- Persistent geheugen

## Installatie

### 1. Ollama installeren
Download en installeer Ollama:  
https://ollama.com

Download het model:
```bash
ollama pull qwen3.5:4b
```

### 2. Repository clonen
```bash
git clone https://github.com/MMM999666/Nexus-AI.git
cd Nexus-AI
```

### 3. Python-omgeving
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Starten
```bash
python nexus.py
```

## Gebruik
```python
from nexus import Nexus

nexus = Nexus()
# of met config:
# nexus = Nexus(config_path="config.json")

antwoord = nexus.generate("Hoe maak ik een sterk wachtwoord?")
print(antwoord)

# Export geheugen naar Markdown
path = nexus.export_memory_to_markdown()
print(path)
```

## Config (optioneel)
Kopieer `config.example.json` naar `config.json` en pas aan.
