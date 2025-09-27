from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv
from extract import load_context

def run_ollama(model: str, prompt: str, timeout: int | None = 300) -> str:
    """
    Call `ollama run <model>` with the composed prompt on stdin.
    """
    proc = subprocess.run(
        ["ollama", "run", model],
        input=prompt.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
        check=False,
        env=os.environ.copy(),  # inherit env (e.g., OLLAMA_HOST)
    )
    if proc.returncode != 0:
        raise RuntimeError(
            "ollama run failed "
            f"(exit {proc.returncode}). Stderr:\n{proc.stderr.decode('utf-8', errors='replace')}"
        )
    return proc.stdout.decode("utf-8", errors="replace")

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Transform LSports payload → NDJSON via Ollama using env-configured context."
    )
    p.add_argument("--model", help="Ollama model (env MODEL or default gemma3)")
    p.add_argument("--context-dir", help="Directory holding prompt.md and lsports.json")
    p.add_argument("--prompt-file", help="Prompt filename (default from env or prompt.md)")
    p.add_argument("--json-file", help="JSON filename (default from env or lsports.json)")
    p.add_argument("--out", default="-", help="Output path or '-' for stdout (default: -)")
    p.add_argument("--timeout", type=int, default=None, help="Timeout seconds (default from env or 300)")
    return p.parse_args(argv)

def main(argv: list[str] | None = None) -> int:
    # Load .env first
    load_dotenv(override=False)

    args = parse_args(argv)

    # Resolve config with env → CLI fallback order documented inline
    # Paths
    context_dir = Path(
        args.context_dir
        or os.getenv("CONTEXT_DIR", "context")
    ).resolve()

    prompt_file = args.prompt_file or os.getenv("PROMPT_MD", "prompt.md")
    json_file   = args.json_file   or os.getenv("LSPORTS_JSON", "lsports.json")

    # Model + runtime
    model   = args.model or os.getenv("MODEL", "gemma3")
    timeout = args.timeout if args.timeout is not None else int(os.getenv("TIMEOUT", "300"))

    try:
        composed_prompt = load_context(context_dir, prompt_file, json_file)
        ndjson = run_ollama(model=model, prompt=composed_prompt, timeout=timeout)
    except Exception as e:
        print(f"[transform] Error: {e}", file=sys.stderr)
        return 1

    # Output
    out = args.out
    if out == "-" or not out.strip():
        sys.stdout.write(ndjson)
    else:
        Path(out).write_text(ndjson, encoding="utf-8")
        print(f"Wrote NDJSON → {out}")

    return 0

if __name__ == "__main__":
    raise SystemExit(main())
