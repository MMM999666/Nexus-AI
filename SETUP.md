# Nexus-AI — Setup Guide

## 1. Basis installatie

```bash
git clone https://github.com/MMM999666/Nexus-AI.git
cd Nexus-AI
pip install -r requirements.txt
```

## 2. Ollama installeren
Download van https://ollama.com en installeer een model:

```bash
ollama pull llama3.2
# of sterker model
ollama pull qwen2.5
```

## 3. Chip-design tools (optioneel maar aanbevolen)

### OSS CAD Suite
Download van: https://github.com/YosysHQ/oss-cad-suite-build/releases

Zorg dat `yosys`, `iverilog` en `sby` in je PATH staan.

### Docker (voor OpenLane)
Installeer Docker Desktop.

## 4. Starten

```bash
python nexus.py
```

## 5. Portable versie
Zie map `portable/` voor USB-stick versie.

## Configuratie
Kopieer `config.example.json` naar `config.json` en pas aan indien nodig.
