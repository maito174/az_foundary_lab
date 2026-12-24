import os
from abc import ABC, abstractmethod

from az_foundry_lab.client import build_foundry_client
from az_foundry_lab.schemas import NormalizedQuestion


class FoundryAdapter(ABC):
    name: str

    @abstractmethod
    def normalize(self, raw_input: str, instruction: str = "") -> NormalizedQuestion:
        raise NotImplementedError


class TextAdapter(FoundryAdapter):
    name = "foundry_text"

    def normalize(self, raw_input: str, instruction: str = "") -> NormalizedQuestion:
        deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-5-mini")
        client = build_foundry_client()
        system_prompt = (
            "試験問題を構造化してください。推測で事実を補完しないでください。"
            "選択肢がある場合は choices に配列で格納してください。"
            f"{instruction}"
        )
        resp = client.responses.parse(
            model=deployment,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": raw_input},
            ],
            text_format=NormalizedQuestion,
        )
        parsed = resp.output_parsed
        parsed.adapter = self.name
        return parsed


class TranslationAdapter(FoundryAdapter):
    name = "translate_en_to_ja"

    def normalize(self, raw_input: str, instruction: str = "") -> NormalizedQuestion:
        deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-5-mini")
        client = build_foundry_client()
        system_prompt = (
            "次の試験問題を英語基準で整理し、日本語訳ベースで構造化してください。"
            "固有名詞・API名・否定語（「〜ではない」）を落とさず、lang は 'ja'、"
            "選択肢は choices に配列で格納してください。"
            f"{instruction}"
        )
        resp = client.responses.parse(
            model=deployment,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": raw_input},
            ],
            text_format=NormalizedQuestion,
        )
        parsed = resp.output_parsed
        parsed.adapter = self.name
        return parsed


class SpeechTranscriptStubAdapter(FoundryAdapter):
    name = "speech_transcript_stub"

    def normalize(self, raw_input: str, instruction: str = "") -> NormalizedQuestion:
        degraded = " ".join(raw_input.replace("\n", " ").split())
        parsed = TextAdapter().normalize(
            f"[STT_DEGRADED] {degraded}",
            instruction=instruction,
        )
        parsed.adapter = self.name
        return parsed
