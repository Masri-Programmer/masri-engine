---
name: AI Integration
description: Configures and interacts with local or cloud AI models (Ollama, OpenAI, Gemini, Anthropic/Claude).
---

# Skill: AI Integration

## Purpose
This skill exposes artificial intelligence and large language model capabilities to the Masri Engine. It enables natural language processing, code analysis, comment drafting, planning, and task execution workflows.

## Supported Providers
1. **Ollama**: For local, offline code execution and completion (e.g. using `llama3` or `codellama`).
2. **OpenAI**: For using models like `gpt-4o` or standard OpenAI-compatible endpoints.
3. **Gemini** (Antigravity): For using Google's Gemini API keys (e.g., `gemini-1.5-pro` or `gemini-1.5-flash`).
4. **Anthropic** (Claude Code): For Anthropic Claude models (e.g., `claude-3-5-sonnet`).

## Setup & Configuration

You can configure the AI client in the `project.config.json` file under the `ai` block:

```json
{
  "ai": {
    "provider": "ollama",
    "model": "llama3",
    "url": "http://localhost:11434",
    "temperature": 0.7,
    "max_tokens": 2048
  }
}
```

Or you can use environment variables globally (zero-config mode):

```env
# Provider options: ollama, openai, gemini, anthropic
AI_PROVIDER=gemini
AI_MODEL=gemini-1.5-flash
AI_API_KEY=AIzaSyYourGeminiApiKeyHere
```

### Provider Credentials

- **Ollama**: Requires a running Ollama server instance locally (usually at `http://localhost:11434`). No API key is needed.
- **OpenAI**: Requires `OPENAI_API_KEY` (or `AI_API_KEY`).
- **Gemini (Antigravity)**: Requires `GEMINI_API_KEY` (or `AI_API_KEY`).
- **Anthropic**: Requires `ANTHROPIC_API_KEY` (or `AI_API_KEY`).

## Python API Usage

To use the AI integration from within the agent engine, use `engine.ai`:

```python
# Check if AI is configured for the active project
if engine.ai:
    prompt = "Summarize the following code changes: ..."
    system = "You are an expert developer auditing code."
    
    # Generate completion
    response = engine.ai.generate_completion(prompt, system_instruction=system)
    print(response)
```

## CLI Usage

You can use the AI query helper directly from the command line:

```bash
# Test local Ollama
$env:AI_PROVIDER="ollama"
$env:AI_MODEL="llama3"
python -m core.ai_client "Write a quick commit message for fixing a typo in README.md"

# Test Gemini (Antigravity) API
$env:AI_PROVIDER="gemini"
$env:AI_MODEL="gemini-1.5-flash"
$env:GEMINI_API_KEY="your-gemini-key"
python -m core.ai_client "Hello Gemini!"
```
