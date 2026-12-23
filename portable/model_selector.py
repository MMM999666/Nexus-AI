import psutil
import subprocess
import urllib.request
import json

def get_vram_nvidia_gb():
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, check=True
        )
        vram_mb = int(result.stdout.strip().split('\n')[0])
        return vram_mb / 1024.0
    except Exception:
        return 0.0

def get_local_models():
    try:
        req = urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=3)
        data = json.loads(req.read().decode())
        return " ".join([m["name"] for m in data.get("models", [])])
    except Exception:
        return ""

def choose_optimal_model(coding_mode=False):
    ram_gb = psutil.virtual_memory().total / (1024 ** 3)
    vram_gb = get_vram_nvidia_gb()
    models = get_local_models()

    if coding_mode and (vram_gb >= 6 or ram_gb >= 12) and "qwen2.5-coder:7b" in models:
        return "qwen2.5-coder:7b"
    if (vram_gb >= 10 or ram_gb >= 15) and "qwen2.5:14b" in models:
        return "qwen2.5:14b"
    if (vram_gb >= 6 or ram_gb >= 11) and "qwen2.5-coder:7b" in models:
        return "qwen2.5-coder:7b"
    if "qwen2.5:3b" in models:
        return "qwen2.5:3b"
    return "llama3.2:3b"
