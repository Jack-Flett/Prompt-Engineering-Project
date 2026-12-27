"""Ollama üzerinde çalışan yerel modele istek gönderir."""
import json
import os
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434") + "/api/chat"
AYARLAR = {"temperature": 0, "seed": 42, "num_ctx": 8192, "num_predict": 1000}


def sor(model, sistem, kullanici, sema=None, zaman_asimi=180):
    """Modelin cevabını, süresini ve token sayılarını döndürür."""
    istek = {
        "model": model,
        "messages": [
            {"role": "system", "content": sistem},
            {"role": "user", "content": kullanici},
        ],
        "stream": False,
        "options": AYARLAR,
    }
    if model.startswith("qwen"):
        istek["think"] = False  # akıl yürütme modunu kapat
    if sema:
        istek["format"] = sema
    talep = urllib.request.Request(
        OLLAMA_URL, json.dumps(istek).encode(), {"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(talep, timeout=zaman_asimi) as yanit:
        veri = json.load(yanit)
    return {
        "metin": veri["message"]["content"],
        "sure_sn": round((veri["total_duration"] - veri["load_duration"]) / 1e9, 2),
        "girdi_token": veri.get("prompt_eval_count"),
        "cikti_token": veri.get("eval_count"),
        "bitis": veri.get("done_reason"),
    }
