import os
from pathlib import Path

from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from dotenv import load_dotenv
from openai import OpenAI

_ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(dotenv_path=_ENV_PATH, override=False)


def build_foundry_client() -> OpenAI:
    """Microsoft Foundry / Azure OpenAI プロジェクト向けクライアントを生成する。"""
    base_url = os.environ["AZURE_OPENAI_BASE_URL"]
    api_key = os.environ.get("AZURE_OPENAI_API_KEY")

    if api_key:
        return OpenAI(base_url=base_url, api_key=api_key)

    credential = DefaultAzureCredential()
    token_provider = get_bearer_token_provider(
        credential,
        "https://ai.azure.com/.default",
    )
    return OpenAI(base_url=base_url, api_key=token_provider())
