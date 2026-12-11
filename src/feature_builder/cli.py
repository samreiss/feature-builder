"""Command-line entry point; only implemented operations are exposed."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from feature_builder import __version__
from feature_builder.adapters.codex import CodexAdapter
from feature_builder.config import load_project_config
from feature_builder.exceptions import FeatureBuilderError
from feature_builder.persistence.database import connect_database
from feature_builder.persistence.repositories import FeatureRepository

app = typer.Typer(no_args_is_help=True, help="Safe software engineering orchestration.")
console = Console()


def _project(path: Path):
    try:
        config = load_project_config(path)
        return config
    except FeatureBuilderError as error:
        raise typer.BadParameter(str(error)) from error


@app.command()
def doctor() -> None:
    """Report local runtime and integration readiness without changing state."""
    result = {
        "feature_builder": __version__,
        "python": shutil.which("python3"),
        "git": shutil.which("git"),
        "gh": shutil.which("gh"),
        "codex": shutil.which("codex"),
        "codex_execution": "disabled until CLI behavior is validated",
    }
    try:
        import sys

        result["python_version"] = sys.version.split()[0]
        result["python_compatible"] = sys.version_info >= (3, 13)
    except ImportError:
        result["python_compatible"] = False
    console.print_json(json.dumps(result))


@app.command()
def validate(
    project: Annotated[Path, typer.Option("--project", exists=True, dir_okay=False)],
) -> None:
    """Validate a project YAML file without executing external commands."""
    config = _project(project)
    console.print(f"[green]Valid[/green] project {config.id}: {config.name}")


@app.command()
def projects(
    project: Annotated[
        list[Path] | None,
        typer.Argument(help="Project YAML paths; defaults to projects/*.yaml"),
    ] = None,
) -> None:
    """List and validate project configuration files."""
    paths = project or sorted(Path("projects").glob("*.yaml"))
    table = Table("Project", "Name", "Repository", "Configuration")
    for path in paths:
        config = _project(path)
        table.add_row(config.id, config.name, config.repository, str(path))
    console.print(table)


@app.command()
def status(
    database: Annotated[
        Path, typer.Option("--database", help="SQLite state database")
    ] = Path("./runtime/feature-builder.sqlite3"),
) -> None:
    """Show durable feature execution state."""
    if not database.exists():
        console.print("No execution database has been created.")
        return
    connection = connect_database(database)
    rows = connection.execute(
        "SELECT id,project_id,issue_number,title,state,blocker FROM features "
        "ORDER BY created_at"
    ).fetchall()
    table = Table("ID", "Project", "Issue", "Feature", "State", "Blocker")
    for row in rows:
        table.add_row(
            row["id"], row["project_id"], str(row["issue_number"] or ""),
            row["title"], row["state"], row["blocker"] or "",
        )
    console.print(table)


@app.command()
def blockers(
    database: Annotated[
        Path, typer.Option("--database", help="SQLite state database")
    ] = Path("./runtime/feature-builder.sqlite3"),
) -> None:
    """List blocked features and their recorded reasons."""
    if not database.exists():
        console.print("No execution database has been created.")
        return
    connection = connect_database(database)
    rows = connection.execute(
        "SELECT id,project_id,title,blocker FROM features WHERE state='BLOCKED' "
        "ORDER BY updated_at"
    ).fetchall()
    for row in rows:
        console.print(
            f"{row['id']} [{row['project_id']}] {row['title']}: "
            f"{row['blocker'] or 'No blocker detail recorded'}"
        )


@app.command()
def codex_doctor(
    project: Annotated[Path, typer.Option("--project", exists=True, dir_okay=False)],
) -> None:
    """Inspect Codex CLI version/help; never starts an engineering task."""
    config = _project(project)
    executable = shutil.which(config.codex.executable)
    if executable is None:
        raise typer.Exit(code=2)
    try:
        version, help_text = CodexAdapter(executable).inspect(Path.cwd())
    except FeatureBuilderError as error:
        console.print(f"[red]{error}[/red]")
        raise typer.Exit(code=2) from error
    console.print(f"Codex version: {version}\n{help_text}")


if __name__ == "__main__":
    app()

