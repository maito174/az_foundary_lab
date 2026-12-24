import os
from abc import ABC, abstractmethod

from .client import build_foundry_client
from .schemas import NormalizedQuestion


class FoundryAdapter(ABC):
    name: str

    @abstractmethod
    def normalize(self, raw_input: str) -> NormalizedQuestion:
        raise NotImplementedError


class TextAdapter(FoundryAdapter):
    name = "foundry_text"

    def normalize(self, raw_input: str) -> NormalizedQuestion:
        deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-5-mini")
        client = build_foundry_client()

        resp = client.responses.parse(
            model=deployment,
            input=[
                {
                    "role": "system",
                    "content": "試験問題を構造化してください。推測で事実を補完しないでください。",
                },
                {"role": "user", "content": raw_input},
            ],
            text_format=NormalizedQuestion,
        )
        return resp.output_parsed
