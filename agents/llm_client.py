import os
import requests
import openai


def _normalize_provider(provider=None):
    provider = (provider or os.getenv("AI_PROVIDER", "")).strip().lower()

    def _configured_provider():
        if os.getenv("OPENAI_API_KEY"):
            return "openai"
        if os.getenv("GOOGLE_API_KEY"):
            return "gemini"
        if os.getenv("OLLAMA_URL"):
            return "ollama"
        return None

    if provider:
        if provider not in {"openai", "gemini", "ollama"}:
            raise RuntimeError(
                "Unsupported AI provider. Use OPENAI, GEMINI, or OLLAMA."
            )

        if provider == "openai":
            if os.getenv("OPENAI_API_KEY"):
                return "openai"
            return _configured_provider() or "stub"

        if provider == "gemini":
            if os.getenv("GOOGLE_API_KEY"):
                return "gemini"
            return _configured_provider() or "stub"

        if provider == "ollama":
            if os.getenv("OLLAMA_URL"):
                return "ollama"
            return _configured_provider() or "stub"

    return _configured_provider() or "stub"


def available_providers():
    return ["openai", "gemini", "ollama"]

def call_llm(prompt, provider=None, temperature=0.7, max_tokens=800):
    provider = _normalize_provider(provider)

    # ---------------- OPENAI ----------------
    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise RuntimeError("OPENAI_API_KEY not found.")

        openai.api_key = api_key

        response = openai.ChatCompletion.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response.choices[0].message["content"].strip()

    # ---------------- GEMINI ----------------
    elif provider == "gemini":
        api_key = os.getenv("GOOGLE_API_KEY")

        if not api_key:
            raise RuntimeError("GOOGLE_API_KEY not found.")

        try:
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                "gemini-1.5-flash:generateContent?key="
                + api_key
            )

            response = requests.post(
                url,
                json={
                    "contents": [
                        {
                            "parts": [
                                {
                                    "text": prompt
                                }
                            ]
                        }
                    ]
                },
                timeout=60,
            )

            response.raise_for_status()

            data = response.json()

            return data["candidates"][0]["content"]["parts"][0]["text"]

        except Exception as e:
            return f"Gemini Error: {str(e)}"

    # ---------------- OLLAMA ----------------
    elif provider == "ollama":
        try:
            url = os.getenv(
                "OLLAMA_URL",
                "http://127.0.0.1:11434/api/generate"
            )

            model = os.getenv(
                "OLLAMA_MODEL",
                "llama3"
            )

            response = requests.post(
                url,
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60,
            )

            response.raise_for_status()

            data = response.json()

            return data.get(
                "response",
                "No response generated."
            )

        except requests.exceptions.ConnectionError:
            return (
                "Ollama is not running.\n\n"
                "Start Ollama using:\n"
                "ollama serve\n\n"
                "Then pull a model:\n"
                "ollama pull llama3"
            )

        except Exception as e:
            return f"Ollama Error: {str(e)}"

    # ---------------- STUB MODE ----------------
    elif provider == "stub":
        return (
            "AI Provider Not Configured.\n\n"
            "Configure one of:\n"
            "- OPENAI_API_KEY\n"
            "- GOOGLE_API_KEY\n"
            "- OLLAMA_URL\n\n"
            "The application is running in fallback mode."
        )

    raise RuntimeError("Invalid provider.")


'''def call_llm(prompt, provider=None, temperature=0.7, max_tokens=800):
    provider = _normalize_provider(provider)

    # ---------------- OPENAI ----------------
    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise RuntimeError("OPENAI_API_KEY not found.")

        openai.api_key = api_key

        response = openai.ChatCompletion.create(
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response.choices[0].message["content"].strip()

    # ---------------- GEMINI ----------------
    if provider == "gemini":
        api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY not found.")

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-1.5-flash:generateContent?key="
        + api_key
    )

    response = requests.post(
        url,
        json={
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt
                        }
                    ]
                }
            ]
        },
        timeout=60,
    )

    response.raise_for_status()

    data = response.json()

    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        raise RuntimeError(
            f"Invalid Gemini response: {data}"
        )

    # ---------------- OLLAMA ----------------
    if provider == "ollama":
        try:
            url = os.getenv(
                "OLLAMA_URL",
                "http://127.0.0.1:11434/api/generate"
            )

            model = os.getenv(
                "OLLAMA_MODEL",
                "llama3"
            )

            response = requests.post(
                url,
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=60,
            )

            response.raise_for_status()

            data = response.json()

            return data.get(
                "response",
                "No response generated."
            )

        except requests.exceptions.ConnectionError:
            return (
                "Ollama is not running.\n\n"
                "Start Ollama using:\n"
                "ollama serve\n\n"
                "Then pull a model:\n"
                "ollama pull llama3"
            )

        except Exception as e:
            return f"Ollama Error: {str(e)}"

    # ---------------- STUB MODE ----------------
    if provider == "stub":
        return (
            "AI Provider Not Configured.\n\n"
            "Configure one of:\n"
            "- OPENAI_API_KEY\n"
            "- GOOGLE_API_KEY\n"
            "- OLLAMA_URL\n\n"
            "The application is running in fallback mode."
        )

    raise RuntimeError("Invalid provider.")'''
