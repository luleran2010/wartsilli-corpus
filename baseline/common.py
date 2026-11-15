"""Shared helpers for the baseline and scorer: config, Ollama calls."""
import json, os, re, urllib.request
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
THINK = re.compile(r"<think>.*?</think>", re.S)


def load_cfg():
    cfg = yaml.safe_load((ROOT / "config/baseline.yaml").read_text(encoding="utf-8"))
    h = os.environ.get("OLLAMA_HOST")
    if h:
        cfg["ollama_host"] = h if h.startswith("http") else f"http://{h}"
    return cfg


def _post(cfg, path, body, timeout=900):
    req = urllib.request.Request(cfg["ollama_host"].rstrip("/") + path, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def embed(cfg, texts):
    return _post(cfg, "/api/embed", {"model": cfg["embed_model"], "input": texts})["embeddings"]


def chat(cfg, prompt, model=None, fmt=None):
    body = {"model": model or cfg["chat_model"], "stream": False, "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": cfg["temperature"], "num_ctx": cfg["num_ctx"], "seed": 42}}
    if cfg.get("think") is not None:
        body["think"] = cfg["think"]
    if fmt:
        body["format"] = fmt
    return THINK.sub("", _post(cfg, "/api/chat", body)["message"]["content"]).strip()
