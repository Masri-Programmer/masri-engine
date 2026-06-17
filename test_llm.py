#!/usr/bin/env python3
"""
Masri Engine — AI Integration Test Script

This script validates configuration loading and tests connectivity to the configured
LLM (Ollama, OpenAI, Gemini, or Anthropic).
"""

import sys
import os

# Adjust path to import from core
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.config_loader import load_project_config
from core.engine import AgentEngine

def main():
    print("Masri Engine - AI Integration Verification")
    print("==========================================")

    # 1. Load config
    project_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "projects/_github_example"))
    print(f"Loading project config from: {project_dir}")
    
    try:
        config = load_project_config(project_dir)
        print(f"Project name: {config.project_name}")
        print(f"Platform: {config.platform.upper()}")
        
        if config.ai:
            print(f"AI Provider: {config.ai.provider.upper()}")
            print(f"AI Model: {config.ai.model}")
            print(f"AI URL: {config.ai.url}")
        else:
            print("AI Config: None (Using defaults or env vars)")
            
    except Exception as e:
        print(f"Error loading config: {e}")
        sys.exit(1)

    # 2. Instantiate Engine
    print("\nInitializing Agent Engine...")
    try:
        engine = AgentEngine(config)
        print("Engine initialized successfully!")
    except Exception as e:
        print(f"Error initializing engine: {e}")
        sys.exit(1)

    # 3. Test LLM connectivity
    if not engine.ai:
        print("\n[WARN] AI integration is not configured.")
        print("Set environment variables and run again.")
        print("Example (Ollama):")
        print("  $env:AI_PROVIDER='ollama'; $env:AI_MODEL='llama3'; python test_llm.py")
        sys.exit(0)

    print(f"\nTesting LLM connectivity to {engine.ai.provider}...")
    prompt = "Tell me in one short sentence why configuration-driven agent engines are great."
    system = "You are a helpful AI assistant."
    
    try:
        response = engine.ai.generate_completion(prompt, system_instruction=system)
        print(f"\nResponse from {engine.ai.provider}:")
        print("-" * 50)
        print(response)
        print("-" * 50)
        print("✅ LLM connectivity test passed successfully!")
    except Exception as e:
        print(f"\n❌ LLM connectivity test failed: {e}")
        print("\nTips to debug:")
        if engine.ai.provider == "ollama":
            print("  - Ensure Ollama is running locally (e.g. run: ollama serve / ollama run llama3)")
            print(f"  - Verify URL is correct: {engine.ai.url}")
        else:
            print("  - Check if your API key environment variable is set correctly.")
            print("  - Ensure you have an internet connection.")

if __name__ == "__main__":
    main()
