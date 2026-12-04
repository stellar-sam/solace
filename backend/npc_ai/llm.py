"""LLM providers. Each factory returns generate(prompt, max_tokens, temperature) -> str."""

import os

from . import config


def _ollama():
    import requests

    def generate(prompt, max_tokens, temperature):
        response = requests.post(
            config.OLLAMA_URL,
            json={
                "model": config.OLLAMA_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                # Hidden reasoning counts against num_predict and left replies empty.
                "think": False,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            },
            timeout=120,
        )
        response.raise_for_status()
        return response.json()["message"]["content"].strip()

    return generate


def _local():
    from gpt4all import GPT4All

    model = GPT4All(
        config.GPT4ALL_MODEL,
        model_path=str(config.MODELS_DIR),
        device=config.GPT4ALL_DEVICE,
    )

    def generate(prompt, max_tokens, temperature):
        return model.generate(prompt, max_tokens=max_tokens, temp=temperature)

    return generate


def _gemini():
    from google import genai

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("Set GEMINI_API_KEY (environment or backend/.env).")
    client = genai.Client(api_key=api_key)

    # max_tokens and temperature are not forwarded to Gemini.
    def generate(prompt, max_tokens, temperature):
        return client.models.generate_content(
            model=config.GEMINI_MODEL, contents=prompt
        ).text

    return generate


PROVIDERS = {"ollama": _ollama, "local": _local, "gemini": _gemini}
