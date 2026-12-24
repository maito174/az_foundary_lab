import argparse
from datetime import datetime
from pathlib import Path

from foundry_lab.adapters import TextAdapter
from foundry_lab.schemas import EvalReport


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="samples/q_foundry_session.txt")
    parser.add_argument("--out-dir", default="runs")
    args = parser.parse_args()

    raw_text = Path(args.input).read_text(encoding="utf-8")
    run_id = datetime.now().strftime("RUN_%Y%m%d_%H%M%S")

    adapter = TextAdapter()
    normalized = adapter.normalize(raw_text)

    has_choices = any(
        token in normalized.question_text for token in ("A.", "B.", "C.", "はい", "いいえ")
    )
    report = EvalReport(
        run_id=run_id,
        adapter=adapter.name,
        schema_valid=bool(normalized.question_text.strip()),
        has_answer_choices=has_choices,
        notes="欠損あり" if normalized.missing_info else "主要項目抽出OK",
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{run_id}.md"

    md = (
        f"---\nrun_id: {run_id}\nadapter: {report.adapter}\n---\n\n"
        f"# Foundry Lab Eval ({run_id})\n\n"
        f"- schema_valid: `{report.schema_valid}`\n"
        f"- has_answer_choices: `{report.has_answer_choices}`\n"
        f"- notes: `{report.notes}`\n"
        f"- key_terms: `{', '.join(normalized.key_terms)}`\n\n"
        f"```text\n{normalized.question_text.strip()}\n```\n"
    )
    out_path.write_text(md, encoding="utf-8")
    print(f"レポート出力: {out_path}")


if __name__ == "__main__":
    main()