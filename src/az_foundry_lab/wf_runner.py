import json
import os
from pathlib import Path

from az_foundry_lab.client import build_foundry_client


def _ask(prompt: str, text: str) -> str:
    deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-5-mini")
    client = build_foundry_client()
    resp = client.responses.create(
        model=deployment,
        input=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": text},
        ],
    )
    return resp.output_text.strip()


def run_en_to_note_flow(raw_text: str, flow_path: Path) -> dict[str, str]:
    flow = json.loads(flow_path.read_text(encoding="utf-8"))
    steps = {s["id"]: s for s in flow.get("steps", []) if s.get("enabled", True)}

    en_clean = _ask(
        steps.get("step1_en_clean", {}).get("instruction", "Clean up the English question."),
        raw_text,
    )
    ja_text = _ask(
        steps.get("step2_ja_translate", {}).get("instruction", "Translate to Japanese."),
        en_clean,
    )
    explanation = _ask(
        steps.get("step3_ai_explain", {}).get("instruction", "Explain the answer briefly."),
        f"{ja_text}\n\n(Reference EN)\n{en_clean}",
    )
    return {
        "en_clean": en_clean,
        "ja_text": ja_text,
        "explanation": explanation,
    }
