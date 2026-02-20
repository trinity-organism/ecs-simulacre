import json
import logging
import shlex
import subprocess
from dataclasses import dataclass
from typing import Protocol

logger = logging.getLogger(__name__)


class Provider(Protocol):
    def generate(self, prompt: str) -> str:
        ...


@dataclass
class CLIProvider:
    name: str
    template: str
    timeout_seconds: int = 120

    def generate(self, prompt: str) -> str:
        escaped = shlex.quote(prompt)
        command = self.template.format(prompt=escaped)
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=self.timeout_seconds,
        )
        if result.returncode != 0:
            raise RuntimeError(f"{self.name} CLI failed: {result.stderr.strip()}")
        output = result.stdout.strip()
        if not output:
            raise RuntimeError(f"{self.name} CLI returned empty output")
        return output


@dataclass
class OpenAIProvider:
    api_key: str
    model: str = "gpt-4.1-mini"

    def generate(self, prompt: str) -> str:
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY missing")
        from openai import OpenAI

        client = OpenAI(api_key=self.api_key)
        response = client.responses.create(
            model=self.model,
            input=prompt,
        )
        return response.output_text.strip()


@dataclass
class AnthropicProvider:
    api_key: str
    model: str = "claude-3-5-sonnet-latest"

    def generate(self, prompt: str) -> str:
        if not self.api_key:
            raise RuntimeError("ANTHROPIC_API_KEY missing")
        import anthropic

        client = anthropic.Anthropic(api_key=self.api_key)
        response = client.messages.create(
            model=self.model,
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in response.content if hasattr(block, "text")).strip()


@dataclass
class GeminiProvider:
    api_key: str
    model: str = "gemini-2.5-pro"

    def generate(self, prompt: str) -> str:
        if not self.api_key:
            raise RuntimeError("GOOGLE_API_KEY missing")
        from google import genai

        client = genai.Client(api_key=self.api_key)
        response = client.models.generate_content(model=self.model, contents=prompt)
        return (response.text or "").strip()


class MockProvider:
    """Fallback provider that keeps the pipeline alive offline."""

    def generate(self, prompt: str) -> str:
        if "JSON strict" in prompt or "nodes" in prompt.lower():
            payload = {
                "nodes": [
                    {"id": "SYSTEME_LIMBIQUE", "label": "Concept", "desc": "Cluster émotion-mémoire"},
                    {"id": "AMYGDALE", "label": "Concept", "desc": "Régulation de la saillance émotionnelle"},
                ],
                "edges": [
                    {"source": "SYSTEME_LIMBIQUE", "target": "AMYGDALE", "relation": "CONTAINS"},
                ],
            }
            return json.dumps(payload, ensure_ascii=True)
        return "Le système limbique coordonne émotion, mémoire et réponse contextuelle."


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, Provider] = {}
        self._fallback = MockProvider()

    def register(self, name: str, provider: Provider) -> None:
        self._providers[name] = provider

    def generate(self, name: str, prompt: str) -> str:
        provider = self._providers.get(name)
        if provider is None:
            logger.warning("Provider '%s' inconnu, fallback mock", name)
            return self._fallback.generate(prompt)
        try:
            return provider.generate(prompt)
        except Exception as exc:
            logger.warning("Provider '%s' indisponible (%s), fallback mock", name, exc)
            return self._fallback.generate(prompt)
