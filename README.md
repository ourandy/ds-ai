Activate environment

```
py -m venv .venv

pip install -r requirements.txt
```

Create a .env file with the following:

```
CONTEXT_DIR=./context
PROMPT_MD=prompt.md
LSPORTS_JSON=lsports.json
MODEL=gemma3
TIMEOUT=600

# Optional: respect if you run a remote/local Ollama daemon
# OLLAMA_HOST=http://127.0.0.1:11434
```

Run `py transform.py`