from pydantic import BaseModel, Field


class NormalizedQuestion(BaseModel):
    adapter: str
    lang: str = Field(description="'en' or 'ja'")
    question_text: str
    choices: list[str] = Field(default_factory=list)
    key_terms: list[str] = Field(default_factory=list)
    missing_info: list[str] = Field(default_factory=list)


class EvalReport(BaseModel):
    run_id: str
    adapter: str
    schema_valid: bool
    has_answer_choices: bool
    notes: str

