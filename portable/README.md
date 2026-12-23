# Nexus-AI Portable (USB Stick)

Draagbare versie van Nexus-AI die volledig vanaf een USB-stick (256 GB+) draait op Windows, Linux of macOS.

## Structuur op de stick
```
E:\LocalAI\          (of /Volumes/USB/LocalAI/)
├── bin/win/ollama.exe   (of linux/mac binary)
├── python_win/           (Windows embeddable Python + packages)
├── models/               (Ollama modellen)
├── documente/             (jouw PDF/Word/Excel)
├── resultaten/            (gegenereerde rapporten)
├── portable/             (deze map)
│   ├── main.py
│   ├── model_selector.py
│   └── promptfooconfig.yaml
├── start_windows.bat
└── start_linux_mac.sh
```

## Snel starten
1. Zet Ollama portable binary in `bin/`
2. Download modellen met `OLLAMA_MODELS=./models ollama pull qwen2.5:3b` etc.
3. Windows: dubbelklik `start_windows.bat`
4. Linux/macOS: `chmod +x start_linux_mac.sh && ./start_linux_mac.sh`

## Beveiliging
- Promptfoo red-team tests (zie workflow)
- Garak (NVIDIA): `pip install garak && garak --model_type ollama --model_name qwen2.5:3b`
