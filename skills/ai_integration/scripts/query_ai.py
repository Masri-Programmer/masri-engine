#!/usr/bin/env python3
"""
Masri Skill Helper — Query AI

A command line utility for querying configured LLMs.
Can read settings from a local config.json file or environment variables.
"""

import sys
import os

# Adjust path to import from core
sys.path.append(str(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))))

from core.ai_client import AIClient, AIClientError

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "../config.json")

def load_config():
    """Load settings from local config.json or fall back to environment variables."""
    config = {}
    if os.path.exists(CONFIG_PATH):
        try:
            import json
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                config = json.load(f)
        except Exception as e:
            print(f"[WARN] Failed to load local config.json: {e}", file=sys.stderr)

    provider = config.get("provider") or os.environ.get("AI_PROVIDER", "ollama").lower()
    model = config.get("model") or os.environ.get("AI_MODEL", "")
    url = config.get("url") or os.environ.get("AI_API_URL", "")
    
    # Resolve default url if not provided
    if not url:
        if provider == "ollama":
            url = "http://localhost:11434"
            if not model:
                model = "llama3"
        elif provider == "openai":
            url = "https://api.openai.com"
            if not model:
                model = "gpt-4o"
        elif provider == "gemini":
            url = "https://generativelanguage.googleapis.com"
            if not model:
                model = "gemini-1.5-flash"
        elif provider == "anthropic":
            url = "https://api.anthropic.com"
            if not model:
                model = "claude-3-5-sonnet-20240620"

    token = config.get("private_token") or os.environ.get("AI_API_KEY", "")
    if not token:
        if provider == "openai":
            token = os.environ.get("OPENAI_API_KEY", "")
        elif provider == "gemini":
            token = os.environ.get("GEMINI_API_KEY", "")
        elif provider == "anthropic":
            token = os.environ.get("ANTHROPIC_API_KEY", "")

    temperature = float(config.get("temperature", os.environ.get("AI_TEMPERATURE", 0.7)))
    max_tokens = int(config.get("max_tokens", os.environ.get("AI_MAX_TOKENS", 2048)))

    return AIClient(
        provider=provider,
        model=model,
        url=url,
        private_token=token,
        temperature=temperature,
        max_tokens=max_tokens
    )


def main():
    if len(sys.argv) < 2:
        print("Usage: query_ai.py <prompt> [system_instruction]")
        sys.exit(1)

    prompt = sys.argv[1]
    system_instruction = sys.argv[2] if len(sys.argv) > 2 else None

    client = load_config()

    print(f"Connecting to provider '{client.provider}' using model '{client.model}' at '{client.url}'...", file=sys.stderr)
    try:
        response = client.generate_completion(prompt, system_instruction)
        print(response)
    except AIClientError as e:
        print(f"AI API Error: {e.status_code} - {e.body}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
