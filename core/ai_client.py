"""
Masri Engine — AI Client

An abstraction for calling LLM endpoints (Ollama, OpenAI, Gemini, Anthropic)
using only Python's standard library. Parameters are configured via ProjectConfig.
"""

import json
import urllib.request
import urllib.error
import urllib.parse
from typing import Optional, List, Dict, Any


class AIClientError(Exception):
    """Raised when an LLM API call fails."""
    def __init__(self, status_code: Optional[int], body: str, url: str):
        self.status_code = status_code
        self.body = body
        self.url = url
        super().__init__(f"AI API Error {status_code}: {body} (URL: {url})")


class AIClient:
    """
    Standardized AI/LLM client that routes prompt generations to Ollama,
    OpenAI, Gemini, or Anthropic.
    """

    def __init__(self, provider: str, model: str, url: str, private_token: str = "",
                 temperature: float = 0.7, max_tokens: int = 2048):
        """
        Initialize the AI Client.

        Args:
            provider: One of 'ollama', 'openai', 'gemini', 'anthropic'
            model: Model identifier (e.g. 'llama3', 'gpt-4o', etc.)
            url: Base URL for requests
            private_token: API key (not needed for local Ollama)
            temperature: Sampling temperature
            max_tokens: Max completion tokens
        """
        self.provider = provider.lower()
        self.model = model
        self.url = url.rstrip("/")
        self.private_token = private_token
        self.temperature = temperature
        self.max_tokens = max_tokens

    @classmethod
    def from_config(cls, config) -> Optional["AIClient"]:
        """
        Instantiate AIClient from a ProjectConfig object.
        Returns None if AI is not configured.
        """
        if not hasattr(config, "ai") or config.ai is None:
            return None
        return cls(
            provider=config.ai.provider,
            model=config.ai.model,
            url=config.ai.url,
            private_token=config.ai.private_token,
            temperature=config.ai.temperature,
            max_tokens=config.ai.max_tokens
        )

    def generate_completion(self, prompt: str, system_instruction: Optional[str] = None) -> str:
        """
        Generate a text completion from the LLM.

        Args:
            prompt: User message prompt.
            system_instruction: Optional system instruction.

        Returns:
            The generated assistant text response.
        """
        if self.provider == "ollama":
            return self._call_ollama(prompt, system_instruction)
        elif self.provider == "openai":
            return self._call_openai(prompt, system_instruction)
        elif self.provider == "gemini":
            return self._call_gemini(prompt, system_instruction)
        elif self.provider == "anthropic":
            return self._call_anthropic(prompt, system_instruction)
        else:
            raise ValueError(f"Unsupported AI provider: {self.provider}")

    # ------------------------------------------------------------------
    # HTTP Request Helper
    # ------------------------------------------------------------------

    def _post(self, url: str, payload: dict, headers: Dict[str, str] = None) -> dict:
        """Helper to post JSON data and return decoded JSON."""
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=body, method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("User-Agent", "Masri-Engine-Agent")

        if headers:
            for k, v in headers.items():
                req.add_header(k, v)

        try:
            with urllib.request.urlopen(req) as response:
                return json.load(response)
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            raise AIClientError(e.code, error_body, url)
        except Exception as e:
            raise AIClientError(None, str(e), url)

    # ------------------------------------------------------------------
    # Provider implementations
    # ------------------------------------------------------------------

    def _call_ollama(self, prompt: str, system_instruction: Optional[str]) -> str:
        url = f"{self.url}/api/chat"
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "options": {
                "temperature": self.temperature
            },
            "stream": False
        }

        res = self._post(url, payload)
        return res.get("message", {}).get("content", "").strip()

    def _call_openai(self, prompt: str, system_instruction: Optional[str]) -> str:
        url = f"{self.url}/v1/chat/completions"
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }

        headers = {}
        if self.private_token:
            headers["Authorization"] = f"Bearer {self.private_token}"

        res = self._post(url, payload, headers)
        choices = res.get("choices", [])
        if not choices:
            raise AIClientError(200, f"Empty choices response: {res}", url)
        return choices[0].get("message", {}).get("content", "").strip()

    def _call_gemini(self, prompt: str, system_instruction: Optional[str]) -> str:
        # Gemini expects url endpoint: /v1beta/models/{model}:generateContent?key={api_key}
        # Model default is gemini-1.5-pro or similar. If no model specified, use gemini-1.5-flash
        model_name = self.model if self.model else "gemini-1.5-flash"
        
        # Build URL
        url = f"{self.url}/v1beta/models/{model_name}:generateContent"
        if self.private_token:
            url += f"?key={self.private_token}"

        payload: Dict[str, Any] = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}]
                }
            ],
            "generationConfig": {
                "temperature": self.temperature,
                "maxOutputTokens": self.max_tokens
            }
        }

        if system_instruction:
            payload["systemInstruction"] = {
                "parts": [{"text": system_instruction}]
            }

        res = self._post(url, payload)
        candidates = res.get("candidates", [])
        if not candidates:
            raise AIClientError(200, f"No candidates returned: {res}", url)
        parts = candidates[0].get("content", {}).get("parts", [])
        if not parts:
            raise AIClientError(200, f"No parts in candidate content: {res}", url)
        return parts[0].get("text", "").strip()

    def _call_anthropic(self, prompt: str, system_instruction: Optional[str]) -> str:
        url = f"{self.url}/v1/messages"
        
        payload: Dict[str, Any] = {
            "model": self.model if self.model else "claude-3-5-sonnet-20240620",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }

        if system_instruction:
            payload["system"] = system_instruction

        headers = {
            "anthropic-version": "2023-06-01"
        }
        if self.private_token:
            headers["x-api-key"] = self.private_token

        res = self._post(url, payload, headers)
        content_items = res.get("content", [])
        if not content_items:
            raise AIClientError(200, f"No content in Anthropic response: {res}", url)
        return content_items[0].get("text", "").strip()


def _cli_main():
    """CLI utility for querying AI models directly."""
    import sys
    import os

    if len(sys.argv) < 2:
        print("Usage: python3 -m core.ai_client <prompt> [system_instruction]")
        print("\nConfiguration is read from environment variables:")
        print("  AI_PROVIDER: 'ollama', 'openai', 'gemini', 'anthropic' (default: 'ollama')")
        print("  AI_MODEL: model name (e.g. 'llama3', 'gpt-4o', 'gemini-1.5-flash')")
        print("  AI_API_URL: custom endpoint URL (falls back to provider defaults)")
        print("  AI_API_KEY / OPENAI_API_KEY / GEMINI_API_KEY / ANTHROPIC_API_KEY")
        sys.exit(1)

    provider = os.environ.get("AI_PROVIDER", "ollama")
    model = os.environ.get("AI_MODEL", "")
    
    # Resolve default url if not provided
    url = os.environ.get("AI_API_URL", "")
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

    token = os.environ.get("AI_API_KEY", "")
    if not token:
        if provider == "openai":
            token = os.environ.get("OPENAI_API_KEY", "")
        elif provider == "gemini":
            token = os.environ.get("GEMINI_API_KEY", "")
        elif provider == "anthropic":
            token = os.environ.get("ANTHROPIC_API_KEY", "")

    prompt = sys.argv[1]
    system_instruction = sys.argv[2] if len(sys.argv) > 2 else None

    print(f"Querying provider '{provider}' using model '{model}' at '{url}'...")
    try:
        client = AIClient(provider, model, url, token)
        response = client.generate_completion(prompt, system_instruction)
        print("\nResponse:")
        print(response)
    except Exception as e:
        print(f"\nError details: {e}")
        sys.exit(1)


if __name__ == "__main__":
    _cli_main()
