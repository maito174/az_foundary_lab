import argparse
from datetime import datetime
from pathlib import Path

from az_foundry_lab.wf_runner import run_en_to_note_flow


def write_obsidian_note(
    out_dir: Path,
    run_id: str,
    source_name: str,
    en_text: str,
    ja_text: str,
    explanation: str,
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    note_path = out_dir / f"{run_id}_{source_name}.md"
    content = (
        f"---\n"
        f"run_id: {run_id}\n"
        f"exam: AI-103\n"
        f"source: {source_name}\n"
        f"---\n\n"
        f"# {source_name} ({run_id})\n\n"
        f"## 解説・ポイント\n{explanation.strip()}\n\n"
        f"## 日本語問題\n{ja_text.strip()}\n\n"
        f"## 英語基準\n```text\n{en_text.strip()}\n```\n"
    )
    note_path.write_text(content, encoding="utf-8")
    return note_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="samples/q01_en.txt")
    parser.add_argument("--flow", default="workflows/en_to_note.flow.json")
    parser.add_argument("--out-dir", default="runs")
    parser.add_argument("--obsidian-dir", default="")
    args = parser.parse_args()

    input_path = Path(args.input)
    raw_text = input_path.read_text(encoding="utf-8")
    run_id = datetime.now().strftime("RUN_%Y%m%d_%H%M%S")

    out = run_en_to_note_flow(raw_text, Path(args.flow))

    run_md = (
        f"---\nrun_id: {run_id}\nsource: {input_path.name}\n---\n\n"
        f"# {run_id}\n\n"
        f"## 1. EN Clean\n```text\n{out['en_clean']}\n```\n\n"
        f"## 2. JA Question\n{out['ja_text']}\n\n"
        f"## 3. AI Explanation\n{out['explanation']}\n"
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    run_path = out_dir / f"{run_id}.md"
    run_path.write_text(run_md, encoding="utf-8")
    print(f"ログ出力: {run_path}")

    if args.obsidian_dir:
        obs_dir = Path(args.obsidian_dir)
        obs_dir.mkdir(parents=True, exist_ok=True)
        note_path = obs_dir / f"AI103_{run_id}_{input_path.stem}.md"
        note_md = (
            f"---\nrun_id: {run_id}\nexam: AI-103\nsource: {input_path.stem}\n---\n\n"
            f"# {input_path.stem} ({run_id})\n\n"
            f"## 解説・ポイント\n{out['explanation']}\n\n"
            f"## 日本語問題\n{out['ja_text']}\n\n"
            f"## 英語基準\n```text\n{out['en_clean']}\n```\n"
        )
        note_path.write_text(note_md, encoding="utf-8")
        print(f"Obsidianノート出力: {note_path}")


if __name__ == "__main__":
    main()
