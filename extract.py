from __future__ import annotations

from pathlib import Path

def read_text(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    return path.read_text(encoding="utf-8")

def compose_prompt(prompt_text: str, payload_json: str) -> str:
    """
    Insert payload into the prompt. If {payload} exists, replace it.
    Otherwise append an INPUT block at the end.
    """
    if "{payload}" in prompt_text:
        return prompt_text.replace("{payload}", payload_json)
    return f"{prompt_text.rstrip()}\n\n### INPUT\n{payload_json}\n"

def load_context(
    context_dir: Path,
    prompt_filename: str = "prompt.md",
    json_filename: str = "lsports.json",
) -> str:
    """
    Loads prompt.md and lsports.json from a context folder and returns the final composed prompt.
    """
    prompt_path = (context_dir / prompt_filename).resolve()
    json_path   = (context_dir / json_filename).resolve()

    prompt_text = read_text(prompt_path)
    payload     = read_text(json_path)

    return compose_prompt(prompt_text, payload)

__all__ = ["load_context", "compose_prompt"]
