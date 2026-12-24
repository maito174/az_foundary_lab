from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("foundry-notes")

REPO_ROOT = Path(__file__).resolve().parents[1]
ALLOWED_ROOTS = {
    "runs": (REPO_ROOT / "runs").resolve(),
    "notes": (REPO_ROOT / "notes").resolve(),
}


def _resolve_safe(rel_path: str, root_key: str = "notes") -> Path:
    root = ALLOWED_ROOTS[root_key]
    root.mkdir(parents=True, exist_ok=True)
    target = (root / rel_path).resolve()
    if root != target and root not in target.parents:
        raise ValueError(f"許可されていないパスです: {rel_path}")
    if target.suffix.lower() != ".md":
        raise ValueError("Markdown (.md) のみ対象です")
    return target


@mcp.tool()
def list_notes(root_key: str = "notes") -> list[str]:
    """指定ルート配下の Markdown ファイル一覧を返します。"""
    root = ALLOWED_ROOTS[root_key]
    if not root.exists():
        return []
    return sorted(str(p.relative_to(root)) for p in root.rglob("*.md"))


@mcp.tool()
def read_note(rel_path: str, root_key: str = "runs") -> str:
    """指定ノートの本文を読み込みます。"""
    target = _resolve_safe(rel_path, root_key=root_key)
    return target.read_text(encoding="utf-8")


@mcp.tool()
def rewrite_note(rel_path: str, content: str, mode: str = "overwrite") -> str:
    """notes/ 配下の Markdown を書き換える（overwrite）か追記します（append）。"""
    target = _resolve_safe(rel_path, root_key="notes")
    target.parent.mkdir(parents=True, exist_ok=True)

    if mode == "overwrite":
        target.write_text(content, encoding="utf-8")
        return f"書き換え完了: notes/{rel_path}"
    if mode == "append":
        existing = target.read_text(encoding="utf-8") if target.exists() else ""
        sep = "" if not existing or existing.endswith("\n") else "\n"
        target.write_text(existing + sep + content, encoding="utf-8")
        return f"追記完了: notes/{rel_path}"
    raise ValueError("mode は 'overwrite' または 'append' を指定してください")


if __name__ == "__main__":
    mcp.run()