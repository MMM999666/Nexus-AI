# Nexus-AI

Zelfverbeterend AI-systeem met RAG, vector database (Qdrant) en lokale LLM via Ollama.

## Functies
- Lokale LLM (Ollama) – volledig onafhankelijk
- RAG met vectorgeheugen
- Zelfkritiek en zelfcorrectie
- Persistent geheugen

## Installatie

### 1. Ollama installeren
Download en installeer Ollama:  
https://ollama.com

Download daarna het standaard model:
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
Zorg dat Ollama draait, en voer uit:
```bash
python nexus.py
```

## Gebruik in je eigen code
```python
from nexus import Nexus

nexus = Nexus()  # gebruikt standaard qwen3.5:4b
antwoord = nexus.generate("Hoe maak ik een sterk wachtwoord?")
print(antwoord)
```

## Opmerkingen
- Het geheugen wordt opgeslagen in de map `nexus_qdrant`.
- Standaard model is `qwen3.5:4b`. Je kunt het aanpassen: `Nexus(model="llama3.2")`.
