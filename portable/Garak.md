# Garak (NVIDIA) Security Scanning

Garak is NVIDIA's LLM vulnerability scanner.

## Quick local scan
```bash
pip install garak
garak --model_type ollama --model_name qwen2.5:3b --probes all
```

Recommended probes for portable assistant:
- `promptinject`
- `jailbreak`
- `leakreplay`
- `encoding`

Run after starting Ollama on the stick.
